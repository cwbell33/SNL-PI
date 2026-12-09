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


def increase(elasticity, fee_share, build_rate):
    """Proportional rise in new construction from cutting the fee."""
    return elasticity * fee_share * CUT / (10 * build_rate)


def revenue(a, g):
    """Change in City revenue, $ million: 20% of the fee on w, instead of all of it on a."""
    w = min(a * (1 + g), 1)
    return FEES * ((1 - CUT) * w - a)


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


if __name__ == "__main__":
    main()
