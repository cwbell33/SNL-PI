"""Draw the trip-length figure from the model's output.

Standard library only. Run from the repository folder, after model.py calibrate:

    python library/analysis/puget-sound-commute-gravity-model/figures.py

Writes figure-1-trip-lengths.svg next to this file: the share of commuters by
straight-line distance between home tract and work tract, observed (Census LODES,
2024) and as the two calibrated gravity models put them.
"""
import csv
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
YEAR = "2024"
MAX_KM = 80
# Okabe-Ito colors, which stay distinct for common kinds of color blindness.
BLUE, ORANGE, DARK, GREY = "#0072B2", "#E69F00", "#222222", "#6b6b6b"
FONT = "font-family='Segoe UI, Helvetica, Arial, sans-serif'"


def text(x, y, s, size=13, color=DARK, anchor="start", weight="normal"):
    return (f"<text x='{x:.1f}' y='{y:.1f}' {FONT} font-size='{size}' fill='{color}' text-anchor='{anchor}' "
            f"font-weight='{weight}'>{escape(s)}</text>")


def main():
    with (HERE / "trip_lengths.csv").open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["year"] == YEAR and int(r["to_km"]) <= MAX_KM]
    with (HERE / "parameters.csv").open(encoding="utf-8") as f:
        beta = {(r["cost"], r["deterrence"]): float(r["beta"]) for r in csv.DictReader(f)
                if r["year"] == YEAR and r["beta_from_year"] == YEAR}
    series = [("observed_share", DARK, "Observed (LODES)", "none"),
              ("car_min_exponential_share", BLUE,
               f"Model on car time (beta {beta[('car_min', 'exponential')]:.3f}/min)", "6,4"),
              ("distance_km_exponential_share", ORANGE,
               f"Model on distance (beta {beta[('distance_km', 'exponential')]:.3f}/km)", "2,3")]
    top = max(float(r[k]) for r in rows for k, *_ in series)
    top = (int(top * 100) + 2) / 100
    width, height, left, right, plot_top, bottom = 760, 470, 70, 30, 100, 390
    sx = (width - left - right) / MAX_KM
    sy = (bottom - plot_top) / top
    out = [f"<svg xmlns='http://www.w3.org/2000/svg' width='{width}' height='{height}' viewBox='0 0 {width} {height}' "
           "role='img' aria-label='Line chart of the share of commuters by distance from home to work, observed "
           "and modelled, King, Pierce and Snohomish counties, 2024'>",
           f"<rect width='{width}' height='{height}' fill='white'/>",
           text(left, 30, "How far commuters travel: observed and modelled", 18, weight="bold"),
           text(left, 52, f"Share of commuters by straight-line distance, home tract to work tract, {YEAR}. "
                "King, Pierce and Snohomish counties.", 12, GREY)]
    for k in range(0, int(top * 100) + 1, 2):
        y = bottom - k / 100 * sy
        out.append(f"<line x1='{left}' x2='{width - right}' y1='{y:.1f}' y2='{y:.1f}' stroke='#e5e5e5'/>")
        out.append(text(left - 8, y + 4, f"{k}%", 11, GREY, "end"))
    for km in range(0, MAX_KM + 1, 10):
        x = left + km * sx
        out.append(text(x, bottom + 18, str(km), 11, GREY, "middle"))
    out.append(text(left + (width - left - right) / 2, bottom + 38, "Kilometres, in 2 km bands", 12, GREY, "middle"))
    out.append(f"<line x1='{left}' x2='{width - right}' y1='{bottom}' y2='{bottom}' stroke='{GREY}'/>")
    for key, color, label, dash in series:
        pts = " ".join(f"{left + (int(r['from_km']) + int(r['to_km'])) / 2 * sx:.1f},{bottom - float(r[key]) * sy:.1f}"
                       for r in rows)
        dash_attr = "" if dash == "none" else f" stroke-dasharray='{dash}'"
        out.append(f"<polyline points='{pts}' fill='none' stroke='{color}' stroke-width='2.2'{dash_attr}/>")
    for n, (key, color, label, dash) in enumerate(series):
        y = 76
        x = left + n * 225
        dash_attr = "" if dash == "none" else f" stroke-dasharray='{dash}'"
        out.append(f"<line x1='{x}' x2='{x + 24}' y1='{y - 4}' y2='{y - 4}' stroke='{color}' stroke-width='2.2'{dash_attr}/>")
        out.append(text(x + 30, y, label, 11))
    out.append(text(left, height - 30, "Source: U.S. Census Bureau, LEHD Origin-Destination Employment Statistics "
                    f"(LODES 8), primary jobs, {YEAR}. Flows within a tract left out.", 10, GREY))
    out.append(text(left, height - 15, "Model: this analysis. Car times computed with r5py on OpenStreetMap data, "
                    "© OpenStreetMap contributors (ODbL).", 10, GREY))
    out.append("</svg>")
    (HERE / "figure-1-trip-lengths.svg").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("Wrote figure-1-trip-lengths.svg")


if __name__ == "__main__":
    main()
