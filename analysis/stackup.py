"""
Cartridge-chamber tolerance stack-up: worst-case and RSS.

Usage (from the project root):
    python analysis/stackup.py

Input : data/dimensions_762x51.csv
Output: results/stackup_results.csv
"""
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "dimensions_762x51.csv"
OUT = ROOT / "results" / "stackup_results.csv"


# ---------------------------------------------------------------------------
# 1) Read dimensions
# ---------------------------------------------------------------------------
def read_dimensions(path):
    """Return min, max, mean and half-tolerance for every dimension."""
    dims = {}
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            nominal = float(row["nominal_mm"])
            lo = nominal + float(row["lower_dev_mm"])
            hi = nominal + float(row["upper_dev_mm"])
            dims[(row["part"], row["dim_id"])] = {
                "min": lo,
                "max": hi,
                "mean": (lo + hi) / 2,     # centre of tolerance band
                "half": (hi - lo) / 2,     # ± half tolerance
                "description": row["description"],
            }
    return dims


# ---------------------------------------------------------------------------
# 2) Stack-up chains
#    Clearance = Σ (sign × dimension). +1 increases clearance, -1 reduces it.
#    Positive clearance = fits, negative = interference.
# ---------------------------------------------------------------------------
CHAINS = {
    "1_headspace": {
        "description": "Chamber HS - cartridge HS (at shoulder datum)",
        "elements": [(+1, ("chamber", "HS")), (-1, ("cartridge", "HS"))],
    },
    "2_mouth_clearance": {
        # The cartridge headspaces on the shoulder, so the case mouth position
        # is measured from the shoulder datum.
        # On the chamber, L3 and HS are cut by the same reamer (correlated),
        # so they are treated as a single dimension D = L3 - HS.
        # Clearance = D_chamber - (L3_cartridge - HS_cartridge)
        "description": "Case mouth to end of chamber neck (shoulder-referenced)",
        "elements": [
            (+1, ("chamber", "D")),
            (-1, ("cartridge", "L3")), (+1, ("cartridge", "HS")),
        ],
    },
}

# Diametral clearances: simple two-element chains
for dim_id, name in [("P1", "body at base"), ("P2", "body at shoulder"),
                     ("H", "neck"), ("R1", "rim"),
                     ("G1", "bullet / throat")]:
    CHAINS[f"3_dia_{dim_id}"] = {
        "description": f"Diametral clearance, {name}",
        "elements": [(+1, ("chamber", dim_id)), (-1, ("cartridge", dim_id))],
    }


# ---------------------------------------------------------------------------
# 3) Calculations
# ---------------------------------------------------------------------------
def worst_case(chain, dims):
    """Every dimension at its worst limit: smallest and largest clearance."""
    lo = hi = 0.0
    for sign, key in chain["elements"]:
        d = dims[key]
        if sign > 0:
            lo += d["min"]
            hi += d["max"]
        else:
            lo -= d["max"]
            hi -= d["min"]
    return lo, hi


def rss(chain, dims):
    """
    Statistical stack-up (Root Sum Square).
    Assumption: each dimension is centred, normally distributed, tolerance = ±3σ.
    Result: mean ± sqrt(Σ half_tol²)
    """
    mean = sum(sign * dims[k]["mean"] for sign, k in chain["elements"])
    half = math.sqrt(sum(dims[k]["half"] ** 2 for _, k in chain["elements"]))
    return mean, half


# ---------------------------------------------------------------------------
# 4) Run and print
# ---------------------------------------------------------------------------
def main():
    dims = read_dimensions(DATA)
    results = []

    print(f"{'Chain':<20}{'WC min':>9}{'WC max':>9}{'RSS mean':>10}{'RSS ±':>8}"
          f"{'RSS min':>9}{'RSS max':>9}  Status")
    print("-" * 90)

    for name, c in CHAINS.items():
        wc_lo, wc_hi = worst_case(c, dims)
        r_mean, r_half = rss(c, dims)
        r_lo, r_hi = r_mean - r_half, r_mean + r_half

        if wc_lo >= 0:
            status = "OK (fits even at worst case)"
        elif r_lo >= 0:
            status = "CAUTION (WC interference, RSS OK)"
        else:
            status = "RISK (interference in RSS too)"

        print(f"{name:<20}{wc_lo:9.3f}{wc_hi:9.3f}{r_mean:10.3f}{r_half:8.3f}"
              f"{r_lo:9.3f}{r_hi:9.3f}  {status}")

        results.append({
            "chain": name, "description": c["description"],
            "wc_min": round(wc_lo, 4), "wc_max": round(wc_hi, 4),
            "rss_mean": round(r_mean, 4), "rss_half": round(r_half, 4),
            "rss_min": round(r_lo, 4), "rss_max": round(r_hi, 4),
            "status": status,
        })

    OUT.parent.mkdir(exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=results[0].keys())
        w.writeheader()
        w.writerows(results)
    print(f"\nResults saved: {OUT}")


if __name__ == "__main__":
    main()
