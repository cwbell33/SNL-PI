"""Draws support.svg from the polls dataset. Run: python library/questions/selling-congestion-pricing/chart.py"""
import csv
from pathlib import Path

HERE = Path(__file__).parent
ROWS = list(csv.DictReader(open(HERE.parents[1] / "datasets/road-pricing-polls-and-votes/polls.csv", encoding="utf-8")))


def pct(place, date, words):
    hit = [r for r in ROWS if r["place"] == place and r["date"] == date and words in r["question"]]
    assert len(hit) == 1, (place, date, len(hit))
    return round(float(hit[0]["support_pct"]))


PAIRS = [
    ("Stockholm", "2005 to 2006, city residents", pct("Stockholm", "2005", "right before"), pct("Stockholm", "2006", "during")),
    ("Gothenburg", "2012 to 2013, area residents", pct("Gothenburg", "2012", "excluding"), pct("Gothenburg", "2013", "after")),
    ("New York City", "Dec. 2024 to March 2025, city voters", pct("New York City", "2024-12", "Siena"), pct("New York City", "2025-03", "Siena")),
    ("Washington's per-mile pilot", "Start and later in 2018-19, volunteers", pct("Washington", "2018", "start"), pct("Washington", "2018-19", "later")),
]
W, LEFT, RIGHT, TOP, STEP = 760, 270, 40, 108, 62
BOTTOM = TOP + STEP * len(PAIRS)
x = lambda v: LEFT + v / 100 * (W - LEFT - RIGHT)
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {BOTTOM + 92}" font-family="Arial, sans-serif" role="img" aria-label="Share in favor of road charges before and after people lived with them: '
       + "; ".join(f"{p} {a}% to {b}%" for p, _, a, b in PAIRS) + '">', f'<rect width="{W}" height="{BOTTOM + 92}" fill="#fff"/>',
       '<text x="20" y="32" font-size="19" font-weight="bold" fill="#101418">Support rose once people lived with road charges</text>',
       '<text x="20" y="54" font-size="13" fill="#4a525a">Percent in favor, before and after charging or the pilot began</text>',
       '<circle cx="28" cy="78" r="6" fill="#fff" stroke="#257de0" stroke-width="2.5"/><text x="40" y="82" font-size="13" fill="#101418">Before</text>',
       '<circle cx="102" cy="78" r="6.5" fill="#257de0"/><text x="114" y="82" font-size="13" fill="#101418">After</text>']
for v in range(0, 101, 25):
    out.append(f'<line x1="{x(v)}" x2="{x(v)}" y1="{TOP - 6}" y2="{BOTTOM - 8}" stroke="{"#8a929a" if v == 50 else "#e3e6e9"}" stroke-width="1"/>'
               f'<text x="{x(v)}" y="{BOTTOM + 10}" font-size="12" text-anchor="middle" fill="#4a525a">{v}%</text>')
for i, (place, note, a, b) in enumerate(PAIRS):
    y = TOP + STEP * i + 24
    out.append(f'<text x="20" y="{y - 1}" font-size="14" font-weight="bold" fill="#101418">{place}</text><text x="20" y="{y + 17}" font-size="12" fill="#4a525a">{note}</text>'
               f'<line x1="{x(a)}" x2="{x(b)}" y1="{y}" y2="{y}" stroke="#257de0" stroke-width="2.5"/><circle cx="{x(a)}" cy="{y}" r="6" fill="#fff" stroke="#257de0" stroke-width="2.5"/>'
               f'<circle cx="{x(b)}" cy="{y}" r="6.5" fill="#257de0"/><text x="{x(a) - 13}" y="{y + 5}" font-size="13" text-anchor="end" fill="#101418">{a}%</text><text x="{x(b) + 13}" y="{y + 5}" font-size="13" fill="#101418">{b}%</text>')
for i, line in enumerate(["Questions differ by place, and New York's wording changed between polls. Another March 2025 New York City poll found 41% in favor.",
                          "Sources: Eliasson (2014); Börjesson, Eliasson and Hamilton (2014); Siena College; Washington State Transportation Commission (2020).",
                          "Data typed in December 28, 2026."]):
    out.append(f'<text x="20" y="{BOTTOM + 40 + 17 * i}" font-size="11.5" fill="#4a525a">{line}</text>')
(HERE / "support.svg").write_text("\n".join(out + ["</svg>"]) + "\n", encoding="utf-8")
print(PAIRS)
