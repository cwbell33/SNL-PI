"""Draw the two figures in estimate.md from the cataloged datasets.

Standard library only. Run from the repository folder:

    python library/questions/mha-accelerator-housing-effect/figures.py

It writes, next to this file:
- figure-1-fee-to-rents.svg: the chain of steps in estimate.md, from the fee's share of a
  home's price to the rent savings, with each step's numbers recomputed here from the
  datasets and the published estimates cited in the estimate.
- figure-2-permit-applications.svg: homes in applications for new housing each year,
  by project size (SDCI open data).

It also prints the recomputed numbers, so they can be checked against estimate.md.
"""
import csv
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
DATA = HERE.parent.parent / "datasets"

# Okabe-Ito colors, which stay distinct for common kinds of color blindness.
BLUE, ORANGE, GREEN, GREY, DARK = "#0072B2", "#E69F00", "#009E73", "#6b6b6b", "#222222"
FONT = "font-family='Segoe UI, Helvetica, Arial, sans-serif'"

# Published estimates the estimate uses (sources in literature.md).
ELASTICITY_LOW, ELASTICITY_HIGH = 0.3, 0.88  # Baum-Snow and Han (2024); Saiz (2010), Table VI
RENT_PER_SUPPLY = 0.19  # Mense (2025): 1% more new supply in a year, about 0.19% lower average rents
CUT_NEW, CUT_VESTED = 0.6, 0.8  # CB 121334: 60% for new projects, 80% for vested projects


def rows(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def text(x, y, s, size=13, weight="normal", color=DARK, anchor="start"):
    return (f"<text x='{x}' y='{y}' {FONT} font-size='{size}' font-weight='{weight}' fill='{color}' "
            f"text-anchor='{anchor}'>{escape(s)}</text>")


def figure_permits():
    data = rows(DATA / "seattle-new-housing-permits-monthly-sdci" / "permits_by_month.csv")
    sizes = ["1-4 homes", "5-19 homes", "20 or more homes"]
    colors = {"1-4 homes": GREEN, "5-19 homes": ORANGE, "20 or more homes": BLUE}
    homes = defaultdict(lambda: defaultdict(int))
    last_month = max(r["month"] for r in data)
    for r in data:
        if r["date_basis"] == "applied":
            homes[r["year"]][r["size_class"]] += int(r["homes"])
    years = sorted(homes)
    top = 20000
    width, height, left, right, bottom, plot_top = 760, 470, 70, 20, 380, 90
    step = (width - left - right) / len(years)
    scale = (bottom - plot_top) / top
    out = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height}' viewBox='0 0 {width} {height}' role='img' "
           f"aria-label='Bar chart of homes in new-housing permit applications in Seattle by year, 2012 to 2026'>",
           f"<rect width='{width}' height='{height}' fill='white'/>",
           text(left, 28, "Figure 2. Applications for new housing in Seattle have fallen sharply", 17, "bold"),
           text(left, 50, "Homes in building permit applications for new housing, by the year the City accepted the "
                          "application as complete", 13, color=GREY)]
    for tick in range(0, top + 1, 5000):
        y = bottom - tick * scale
        out.append(f"<line x1='{left}' x2='{width - right}' y1='{y:.1f}' y2='{y:.1f}' stroke='#e3e3e3'/>")
        out.append(text(left - 8, y + 4, f"{tick:,}", 12, color=GREY, anchor="end"))
    for i, year in enumerate(years):
        x, base = left + i * step + 4, bottom
        for size in sizes:
            h = homes[year][size] * scale
            out.append(f"<rect x='{x:.1f}' y='{base - h:.1f}' width='{step - 8:.1f}' height='{h:.1f}' "
                       f"fill='{colors[size]}'/>")
            base -= h
        label = year if year != last_month[:4] else f"{year}*"
        out.append(text(x + (step - 8) / 2, bottom + 18, label, 12, anchor="middle"))
        total = sum(homes[year].values())
        out.append(text(x + (step - 8) / 2, base - 5, f"{total / 1000:.1f}k", 11, color=GREY, anchor="middle"))
    out.append(f"<line x1='{left}' x2='{width - right}' y1='{bottom}' y2='{bottom}' stroke='{DARK}'/>")
    lx = left
    for size in reversed(sizes):
        out.append(f"<rect x='{lx}' y='64' width='12' height='12' fill='{colors[size]}'/>")
        out.append(text(lx + 17, 75, f"{size} on one permit", 12))
        lx += 230
    month_name = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
                  "October", "November", "December"][int(last_month[5:]) - 1]
    out.append(text(left, bottom + 42, f"* {last_month[:4]} covers January to {month_name} only. Homes are gross "
                                       "homes added; a project can have more than one permit.", 11, color=GREY))
    out.append(text(left, bottom + 60, "Source: City of Seattle open data, \"Building Permits\" (SDCI), new-building "
                                       "permits adding housing; cataloged as", 11, color=GREY))
    out.append(text(left, bottom + 76, "library/datasets/seattle-new-housing-permits-monthly-sdci, data through "
                                       f"{last_month}. Chart: figures.py.", 11, color=GREY))
    out.append("</svg>")
    (HERE / "figure-2-permit-applications.svg").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("Figure 2, homes applied for by year:",
          {y: sum(homes[y].values()) for y in years})


def chain_numbers():
    costs = rows(DATA / "seattle-mha-evaluation-2025-tables" / "costs_fees_prices.csv")
    share = next(float(r["share_of_tdc_pct"]) for r in costs if r["building_type"] == "low-rise townhouse"
                 and r["fee_area"] == "Medium" and r["year"] == "2024" and r["item"] == "MHA fee (M)") / 100
    acs = {(r["year"], r["variable"]): float(r["estimate"])
           for r in rows(DATA / "seattle-acs-housing-profile" / "seattle_acs_housing_profile.csv")}
    stock = acs[("2025", "DP04_0001")]
    # Low build rate: homes built 2020 or later, over the six years 2020-2025 (ACS year built).
    build_low = acs[("2025", "DP04_0017")] / 6 / stock
    # High build rate: average homes permitted a year, 2012-2025 (Census Building Permits Survey).
    bps = [float(r["units_total"]) for r in rows(DATA / "seattle-housing-permits-bps" / "seattle_permits_bps.csv")
           if 2012 <= int(r["year"]) <= 2025]
    build_high = sum(bps) / len(bps) / stock
    # estimate.md rounds both rates to a tenth of a percentage point (1.2% and 2.0%) before using them.
    build_low, build_high = round(build_low, 3), round(build_high, 3)
    total_rent = acs[("2025", "B25065_001")] * 12
    price_low, price_high = share * CUT_NEW, share * CUT_VESTED
    stock_low, stock_high = ELASTICITY_LOW * price_low, ELASTICITY_HIGH * price_high
    flow_low, flow_high = stock_low / (10 * build_high), stock_high / (10 * build_low)
    rent_low, rent_high = RENT_PER_SUPPLY * flow_low, RENT_PER_SUPPLY * flow_high
    n = dict(share=share, price_low=price_low, price_high=price_high, stock_low=stock_low, stock_high=stock_high,
             build_low=build_low, build_high=build_high, flow_low=flow_low, flow_high=flow_high,
             rent_low=rent_low, rent_high=rent_high, total_rent=total_rent,
             save_low=rent_low * total_rent, save_high=rent_high * total_rent)
    print("Figure 1, recomputed chain:", {k: (round(v * 100, 2) if v < 1 else round(v / 1e6, 1))
                                          for k, v in n.items()}, "(percent, or $ millions)")
    return n


def figure_chain():
    n = chain_numbers()
    pct = lambda v: f"{v * 100:.1f}%"
    steps = [
        ("Step 1. The fee", f"About {pct(n['share'])} of the cost of a", "typical Medium-area home"),
        ("Step 2. The cut", f"Cutting it 60-80% is like raising the", f"builder's price {pct(n['price_low'])} to {pct(n['price_high'])}"),
        ("Step 2. More homes", f"{pct(n['stock_low'])} to {pct(n['stock_high'])} more homes", "over about a decade"),
        ("Step 3. New homes a year", f"{pct(n['flow_low'])} to {pct(n['flow_high'])} more", "new homes each year"),
        ("Step 3. Rents", f"Average rents {pct(n['rent_low'])} to", f"{pct(n['rent_high'])} lower"),
        ("Step 4. For renters", f"${n['save_low'] / 1e6:.0f} to ${n['save_high'] / 1e6:.0f} million a year,",
         f"of ${n['total_rent'] / 1e9:.1f} billion total rent"),
    ]
    width, height = 920, 470
    box_w, box_h, gap, left, top = 250, 78, 26, 40, 86
    out = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height}' viewBox='0 0 {width} {height}' role='img' "
           "aria-label='Diagram of the estimate, from the MHA fee to rent savings, with the temporary-cut "
           "and revenue qualifications'>",
           "<defs><marker id='arrow' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' "
           f"orient='auto-start-reverse'><path d='M0,0 L10,5 L0,10 z' fill='{GREY}'/></marker></defs>",
           f"<rect width='{width}' height='{height}' fill='white'/>",
           text(left, 30, "Figure 1. How the estimate gets from the fee to rents", 17, "bold"),
           text(left, 52, "If the cut were permanent, for a typical Medium-area project. Each box is a step in "
                          "estimate.md.", 13, color=GREY)]
    for i, (head, line1, line2) in enumerate(steps):
        y = top + i * (box_h + gap) if i < 3 else top + (i - 3) * (box_h + gap)
        x = left if i < 3 else left + box_w + 90
        out.append(f"<rect x='{x}' y='{y}' width='{box_w}' height='{box_h}' rx='8' fill='#eef5fb' "
                   f"stroke='{BLUE}'/>")
        out += [text(x + 12, y + 22, head, 13, "bold", BLUE), text(x + 12, y + 44, line1, 13),
                text(x + 12, y + 62, line2, 13)]
        if i in (0, 1, 3, 4):
            out.append(f"<line x1='{x + box_w / 2}' y1='{y + box_h}' x2='{x + box_w / 2}' y2='{y + box_h + gap - 2}' "
                       f"stroke='{GREY}' stroke-width='2' marker-end='url(#arrow)'/>")
    y2 = top + 2 * (box_h + gap) + box_h / 2
    out.append(f"<path d='M{left + box_w} {y2} H{left + box_w + 45} V{top + box_h / 2} H{left + box_w + 88}' "
               f"fill='none' stroke='{GREY}' stroke-width='2' marker-end='url(#arrow)'/>")
    qx, qw = left + 2 * box_w + 130, 240
    notes = [
        ("But the cut is temporary (Step 6)", ORANGE,
         ["Research says it mostly brings", "projects forward rather than", "adding them. Read these boxes", "as a ceiling."]),
        ("And it costs MHA money (Step 5)", ORANGE,
         ["Vested projects: from −$138 million", "to +$35 million, one-time.", "New projects pulled into the", "window: ~$9-10 million per 1,000."]),
    ]
    for j, (head, color, lines) in enumerate(notes):
        y = top + j * 150
        out.append(f"<rect x='{qx}' y='{y}' width='{qw}' height='118' rx='8' fill='#fdf3e1' stroke='{color}'/>")
        out.append(text(qx + 12, y + 22, head, 13, "bold", "#8a5a00"))
        out += [text(qx + 12, y + 44 + k * 18, line, 13) for k, line in enumerate(lines)]
    out.append(text(left, height - 52, "Inputs: City of Seattle 2025 MHA evaluation (fee share); Baum-Snow and Han "
                                       "(2024) and Saiz (2010) (supply response); Census ACS 2025 and", 11, color=GREY))
    out.append(text(left, height - 36, "Building Permits Survey (build rate, total rent); Mense (2025) (rents); "
                                       "CB 121334 and its fiscal note (cut sizes, revenue). Datasets in", 11, color=GREY))
    out.append(text(left, height - 20, "library/datasets/; numbers recomputed from them by figures.py, matching estimate.md. "
                                       "Draft: not yet reviewed.", 11, color=GREY))
    out.append("</svg>")
    (HERE / "figure-1-fee-to-rents.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    figure_chain()
    figure_permits()
