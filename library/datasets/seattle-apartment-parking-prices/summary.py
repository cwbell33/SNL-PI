"""Summarize the parking survey by neighborhood. Writes summary.csv and parking_prices.svg.

Run from the repository folder (Python 3, standard library): python library/datasets/seattle-apartment-parking-prices/summary.py
A building's price is the one posted, or the middle of its range. In the citywide figures each building counts for the homes it
stands for: homes in its area divided by the buildings drawn there. The likely range redraws the sample 4,000 times within areas."""
import csv
import random
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8")))
sample = {r["parcel"]: r for r in read("sample.csv")}
rows = [{**sample[r["parcel"]], **r} for r in read("parking_prices.csv")]
assert len(rows) == len(sample) == len({r["parcel"] for r in rows}), "every sampled building needs exactly one row"
frame = {}
for b in read("buildings.csv"):
    frame[b["area"]] = frame.get(b["area"], 0) + int(b["homes"])
areas = list(dict.fromkeys(r["area"] for r in sample.values()))
for r in rows:
    r["weight"] = frame[r["area"]] / sum(x["area"] == r["area"] for x in rows)
    r["price"] = (float(r["price_low"]) + float(r["price_high"])) / 2 if r["outcome"] == "price" else None


def middle(group):
    """Weighted median price of the buildings that posted one."""
    priced = sorted((r["price"], r["weight"]) for r in group if r["price"] is not None)
    total, run = sum(w for _, w in priced), 0
    for i, (p, w) in enumerate(priced):
        run += w
        if abs(run - total / 2) < 1e-6 * total:
            return (p + priced[i + 1][0]) / 2
        if run > total / 2:
            return p


def count(group, outcome):
    return sum(r["outcome"] == outcome for r in group)


def line(name, group):
    market = [r for r in group if r["kind_of_housing"] == "market"]
    prices = [r["price"] for r in market if r["price"] is not None]
    return {"area": name, "buildings_drawn": len(group), "ordinary_apartments": len(market), "price_posted": len(prices), "parking_but_no_price": count(market, "parking, no price"),
            "no_parking": count(market, "no parking"), "nothing_found": count(market, "nothing found"),
            "lowest": min(prices), "middle": middle(market), "highest": max(prices)}


market = [r for r in rows if r["kind_of_housing"] == "market"]
priced = [r for r in market if r["price"] is not None]
out = [line(a, [r for r in rows if r["area"] == a]) for a in areas] + [line("All of Seattle", rows)]
with open(HERE / "summary.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, out[0].keys(), lineterminator="\n")
    w.writeheader()
    w.writerows(out)
for o in out:
    print(*o.values(), sep=" | ")

rng, draws = random.Random(1), []
for _ in range(4000):
    draws.append(middle([r for a in areas for g in [[r for r in market if r["area"] == a]] for r in rng.choices(g, k=len(g))]))
draws.sort()
print("citywide middle", middle(market), "likely range (95%)", draws[100], "to", draws[-101])
plain = sorted(r["price"] for r in priced)
print("each building counted once", (plain[len(plain) // 2] + plain[(len(plain) - 1) // 2]) / 2)
total = sum(r["weight"] for r in priced)
quart = lambda q: next(p for p, c in ((p, sum(r["weight"] for r in priced if r["price"] <= p)) for p in plain) if c >= q * total)
print("quarter points", quart(.25), quart(.75))
central = areas[:3]
for name, test in {"three central areas": lambda r: r["area"] in central, "other five areas": lambda r: r["area"] not in central,
                   "built 2010 or later": lambda r: int(r["year_built"]) >= 2010, "built before 2010": lambda r: int(r["year_built"]) < 2010,
                   "page read": lambda r: "read" in r["evidence"], "search excerpt only": lambda r: "excerpt" in r["evidence"]}.items():
    print(f"{name}: {sum(map(test, priced))} prices from {sum(map(test, market))} buildings, middle {middle([r for r in priced if test(r)])}")
share = lambda o: sum(r["weight"] for r in market if r["outcome"] == o) / sum(r["weight"] for r in market)
print("share of ordinary apartment homes:", {o: round(share(o), 3) for o in ("price", "parking, no price", "no parking", "nothing found")})

# Chart: one dot per building, one row per area
W, LEFT, TOP, ROW, MAX = 760, 250, 74, 44, 450
x = lambda p: LEFT + p / MAX * (W - LEFT - 30)
H = TOP + ROW * len(areas) + 74
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Manrope, Arial, sans-serif" font-size="13" fill="#101418">', f'<rect width="{W}" height="{H}" fill="#fff"/>',
     '<text x="16" y="26" font-size="17" font-weight="700">What Seattle apartment buildings charge for a parking space</text>',
     f'<text x="16" y="47" fill="#4a5560">Dollars per month. Each dot is one of {len(priced)} buildings with a posted price. The bar marks the middle.</text>']
for t in range(0, MAX + 1, 100):
    s.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{TOP - 8}" y2="{TOP + ROW * len(areas)}" stroke="#e3e7ea"/><text x="{x(t):.1f}" y="{TOP + ROW * len(areas) + 18}" text-anchor="middle" fill="#4a5560">${t}</text>')
for i, o in enumerate(out[:-1]):
    y = TOP + ROW * i + ROW / 2
    s.append(f'<text x="16" y="{y - 2:.1f}">{escape(o["area"].replace("South Lake Union, Queen Anne and Magnolia", "South Lake Union, Queen Anne"))}</text><text x="16" y="{y + 14:.1f}" font-size="11" fill="#4a5560">{o["price_posted"]} of {o["ordinary_apartments"]} posted a price</text>')
    s.append(f'<rect x="{x(o["middle"]) - 2:.1f}" y="{y - 15:.1f}" width="4" height="30" rx="2" fill="#101418"/>')
    seen = {}
    for r in sorted((r for r in priced if r["area"] == o["area"]), key=lambda r: r["price"]):
        n = seen[r["price"]] = seen.get(r["price"], 0) + 1
        s.append(f'<circle cx="{x(r["price"]):.1f}" cy="{y + (n - 1) * 9:.1f}" r="6" fill="#2a78d6" fill-opacity=".9" stroke="#fff" stroke-width="2"><title>{escape(r["building"])}: ${r["price"]:g}</title></circle>')
s.append(f'<text x="16" y="{H - 28}" font-size="11" fill="#4a5560">A random sample of {len(rows)} buildings with 20 or more homes; {len(market)} are ordinary apartments. Prices looked up December 28, 2026.</text>')
s.append(f'<text x="16" y="{H - 12}" font-size="11" fill="#4a5560">Sources: building and rental listing pages; King County Assessor for the list of buildings.</text></svg>')
(HERE / "parking_prices.svg").write_text("\n".join(s) + "\n", encoding="utf-8")
