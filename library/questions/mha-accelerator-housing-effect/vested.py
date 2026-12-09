"""Estimate w, the share of vested homes that proceed with the 80% cut, from supply elasticities.

Standard library only. Run from the repository folder:

    python library/questions/mha-accelerator-housing-effect/vested.py

Every input comes from estimate.md, which gives its source. The elasticities describe how the
stock of homes responds to price over about a decade, so the stock change is turned into a
change in yearly new construction (estimate.md, Step 3) before it is applied to a.
"""

FEES = 173.0                 # $ million owed by vested projects (fiscal note)
HOMES = 10_474               # homes in vested projects (fiscal note)
CUT = 0.80                   # vested projects pay 20% of the fee
ELASTICITY = (0.3, 0.88)     # Baum-Snow and Han (2024); Saiz (2010)
BUILD_RATE = (0.012, 0.020)  # new homes a year as a share of all homes (Step 3)
FEE_SHARE = {"typical (Medium, M)": 0.032, "lowest (Low, M)": 0.020, "highest (High, M2)": 0.076}
A = (0.15, 0.36)             # share proceeding without the cut (Step 5)
A_BY_AGE = (0.06, 0.64)      # widest share by application age (Step 5)
STOCK = 408_579              # all homes in Seattle (ACS 2025, DP04)
RENT = 6_023.4               # total gross rent, $ million a year (ACS 2025, B25065 x 12)
RENT_FLOW = 0.19             # % fall in rents per 1% more homes built in a year (Mense 2025)
COST_PER_AFFORDABLE = (0.313, 0.080)  # $ million of MHA money per income-restricted home (Step 5)
DISCOUNT = (0.03, 0.07)      # illustrative discount rates; not from a source
YEARS = (5, 10, 30)          # how long the extra homes stay extra
WEIGHTS = (1, 2 ** 1.25)   # an affordable tenant's dollar: counted equally, or by the UK Green Book weight at half the income (assumed)


def increase(elasticity, fee_share, build_rate):
    """Proportional rise in new construction from cutting the fee."""
    return elasticity * fee_share * CUT / (10 * build_rate)


def revenue(a, g):
    """Change in City revenue, $ million: 20% of the fee on w, instead of all of it on a."""
    w = min(a * (1 + g), 1)
    return FEES * ((1 - CUT) * w - a)


def cost_benefit():
    """Citywide rent savings from the extra homes against the MHA revenue lost."""
    # Step 3's method: a lasting 1% more homes lowers rents RENT_FLOW / (10 x build rate) percent.
    response = (RENT_FLOW / (10 * BUILD_RATE[1]), RENT_FLOW / (10 * BUILD_RATE[0]))
    cases = {}
    for name, a, elasticity, build, r in (
            ("low", A[0], ELASTICITY[0], BUILD_RATE[1], response[0]),
            ("high", A[1], ELASTICITY[1], BUILD_RATE[0], response[1])):
        g = increase(elasticity, FEE_SHARE["typical (Medium, M)"], build)
        homes = HOMES * a * g
        cases[name] = (homes, -revenue(a, g), homes / STOCK * r * RENT)
    print(f"Rents fall {response[0]:.2f}% to {response[1]:.2f}% per 1% more homes")
    for name, (homes, loss, saving) in cases.items():
        print(f"{name}: {homes:,.0f} homes, rents down {saving / RENT:.3%}, saving ${saving:.1f} million a year, "
              f"revenue lost ${loss:.1f} million, repaid in {loss / saving:.1f} years; "
              f"affordable homes that money funds {loss / COST_PER_AFFORDABLE[0]:.0f} to "
              f"{loss / COST_PER_AFFORDABLE[1]:.0f}")
        for rate in DISCOUNT:
            values = []
            for years in YEARS:
                total = saving * (1 - (1 + rate) ** -years) / rate
                values.append(f"{years} years ${total:.0f} million (ratio {total / loss:.1f})")
            print(f"   at {rate:.0%}: " + "; ".join(values))
        # Monthly saving each affordable home must give its tenant to match the rent savings.
        for homes_funded in (loss / COST_PER_AFFORDABLE[1], loss / COST_PER_AFFORDABLE[0]):
            needed = ", ".join(f"weight {w:.2f}: ${saving / homes_funded / w / 12 * 1e6:,.0f}" for w in WEIGHTS)
            print(f"   break-even a month with {homes_funded:.0f} affordable homes: {needed}")
        # Check: Mense's own short-run reading, extra homes as a share of one year's building.
        build = BUILD_RATE[1] if name == "low" else BUILD_RATE[0]
        short = RENT_FLOW * (homes / 2) / (STOCK * build) * RENT
        print(f"   short-run reading: ${short:.0f} million in each of the two years the homes arrive")


def main():
    for label, share in FEE_SHARE.items():
        low = increase(ELASTICITY[0], share, BUILD_RATE[1])
        high = increase(ELASTICITY[1], share, BUILD_RATE[0])
        print(f"{label}: w is a plus {low:.1%} to {high:.1%}")
        for a in A:
            print(f"  a = {a:.0%}: w = {a * (1 + low):.1%} to {a * (1 + high):.1%}; "
                  f"extra homes {HOMES * a * low:,.0f} to {HOMES * a * high:,.0f}; "
                  f"revenue {revenue(a, low):.1f} to {revenue(a, high):.1f}")

    low = increase(ELASTICITY[0], FEE_SHARE["typical (Medium, M)"], BUILD_RATE[1])
    high = increase(ELASTICITY[1], FEE_SHARE["typical (Medium, M)"], BUILD_RATE[0])
    for g in (low, high):
        per_home = -revenue(A[0], g) / (HOMES * A[0] * g)
        print(f"Revenue given up per extra home when w is a plus {g:.1%}: ${per_home * 1000:,.0f} thousand")
    print(f"Widest shares by age: revenue {revenue(A_BY_AGE[1], low):.1f} to {revenue(A_BY_AGE[0], high):.1f}")
    print(f"Break-even needs w = {1 / (1 - CUT):.0f} times a, an elasticity of "
          f"{4 * 10 * BUILD_RATE[0] / (0.032 * CUT):.0f} to {4 * 10 * BUILD_RATE[1] / (0.032 * CUT):.0f}")
    cost_benefit()


if __name__ == "__main__":
    main()
