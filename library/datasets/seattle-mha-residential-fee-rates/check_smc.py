"""Check the payment amounts transcribed from the Seattle Municipal Code against SDCI's rate page.

Standard library only. Run from the repository folder:

    python library/datasets/seattle-mha-residential-fee-rates/check_smc.py

smc_payment_amounts.csv holds Tables A and B for SMC 23.58C.040 (the MHA-R payment
option), transcribed on 2026-12-07 from the code as published by Municode (version
dated Nov 30, 2026; codified through Ordinance 127500). Municode's pages need a
browser, so the tables were copied rather than downloaded.

This script:
- re-checks the transcription: every value matches its "as shown" text, and both
  tables are complete;
- compares the code's amounts with the "Codified in 2023" column SDCI publishes
  (mha_payment_rates.csv, from fetch.py), zone by zone;
- checks that SDCI's 2026 rates are its codified amounts times one common
  inflation factor, as SMC 23.58C.040.A.2 requires.

Differences already confirmed against both sources are printed as notes. Anything
else is printed as a problem, and the script exits with an error.
"""
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent

# Confirmed on 2026-12-07 by reading both sources: the code text and SDCI's page disagree
# on these MHA-R amounts. Which one governs is an open question for SDCI.
KNOWN_DIFFERENCES = {
    ("Medium", "Zones with an (M) suffix"),
    ("Zones listed by name", "DMC145"),
    ("Zones listed by name", "DMR/C145/75"),
    ("Zones listed by name", "DMR/C280/125"),
    ("Zones listed by name", "DMR/R145/65"),
    ("Zones listed by name", "DMR/R280/65"),
    ("Zones listed by name", "SMNG145"),
}
# SDCI's 2026 rate for SM-NG 145 ($18.70) is the code's $16.04 times the common inflation
# factor, not SDCI's own codified figure ($16.24), so that figure looks mistyped on SDCI's page.
FACTOR_FROM_CODE = {("Zones listed by name", "SM-NG 145")}


def load(name):
    with (HERE / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def zone_key(name):
    """Compare zone names despite small differences in how the two sources write them."""
    name = re.sub(r"^all |zones$", "", name.strip().lower()).strip()
    return re.sub(r"[\s-]", "", name).upper()


def area_key(area):
    return area.split()[0] if area != "Zones listed by name" else area


def amount(text):
    found = re.fullmatch(r"\$(\d+\.\d\d)", text.strip())
    return float(found.group(1)) if found else None


def main():
    problems, notes = [], []
    smc = load("smc_payment_amounts.csv")

    for row in smc:
        shown, value = amount(row["as_shown"]), row["dollars_per_sq_ft"]
        if row["as_shown"] == "Not applicable":
            if value:
                problems.append(f"{row['zone_or_tier']}: has a value but the code says Not applicable")
        elif shown is None or not value or abs(shown - float(value)) > 0.001:
            problems.append(f"{row['zone_or_tier']}: {value!r} doesn't match {row['as_shown']!r}")
    counts = {t: sum(r["table"] == t for r in smc) for t in "AB"}
    if counts != {"A": 40, "B": 9}:
        problems.append(f"expected 40 rows in Table A and 9 in Table B, found {counts}")

    sdci = [r for r in load("mha_payment_rates.csv") if r["program"] == "MHA-R"]
    codified = {(area_key(r["area_group"]), zone_key(r["zone_or_tier"])
                 if r["area_group"] == "Zones listed by name" else r["zone_or_tier"]): r
                for r in sdci if r["rate_set"] == "Codified in 2023"}
    for row in smc:
        key = (row["area_group"], zone_key(row["zone_or_tier"])
               if row["area_group"] == "Zones listed by name" else row["zone_or_tier"])
        other = codified.get(key)
        if other is None:
            problems.append(f"{row['zone_or_tier']} ({row['area_group']}): not on SDCI's page")
            continue
        mine, theirs = row["dollars_per_sq_ft"], other["dollars_per_sq_ft"]
        if mine == theirs:
            continue
        line = (f"{row['area_group']}, {row['zone_or_tier']}: code says {row['as_shown']}, "
                f"SDCI's codified column says {other['as_shown']}")
        (notes if key in KNOWN_DIFFERENCES else problems).append(line)

    # SDCI's 2026 rates should all be its codified amounts times the same inflation factor.
    adjusted = {(r["area_group"], r["zone_or_tier"]): float(r["dollars_per_sq_ft"])
                for r in sdci if r["rate_set"] == "2026" and r["dollars_per_sq_ft"]}
    factors = []
    for r in sdci:
        if r["rate_set"] == "Codified in 2023" and r["dollars_per_sq_ft"]:
            later = adjusted.get((r["area_group"], r["zone_or_tier"]))
            if later:
                factors.append((later / float(r["dollars_per_sq_ft"]), r["zone_or_tier"], r["area_group"]))
    middle = sorted(f for f, _, _ in factors)[len(factors) // 2]
    code_amount = {(r["area_group"], zone_key(r["zone_or_tier"])): float(r["dollars_per_sq_ft"])
                   for r in smc if r["dollars_per_sq_ft"]}
    for factor, zone, area in factors:
        if (area, zone) in FACTOR_FROM_CODE:
            from_code = adjusted[(area, zone)] / code_amount[(area, zone_key(zone))]
            line = (f"SDCI's 2026 rate for {zone} is the code's amount x {from_code:.4f}, "
                    f"so SDCI's codified figure for it looks mistyped")
            (notes if abs(from_code - middle) <= 0.005 else problems).append(line)
            continue
        # Rates are rounded to the cent, so small rates can drift a little from the common factor.
        if abs(factor - middle) > 0.005:
            problems.append(f"SDCI 2026 rate for {zone} ({area}) is {factor:.4f} x codified, not about {middle:.4f}")

    print(f"Code amounts: {counts.get('A')} in Table A, {counts.get('B')} in Table B.")
    print(f"SDCI's 2026 rates are its codified amounts x {middle:.4f} (inflation since 2023).")
    for line in notes:
        print("NOTE    " + line)
    for line in problems:
        print("PROBLEM " + line)
    if problems:
        sys.exit(1)
    print("No unexpected differences.")


if __name__ == "__main__":
    main()
