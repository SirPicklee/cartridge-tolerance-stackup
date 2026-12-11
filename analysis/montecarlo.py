"""
Cartridge-chamber tolerance stack-up: Monte Carlo analysis.

Setup (once): pip install numpy matplotlib
Usage       : python analysis/montecarlo.py           (1 million samples)
              python analysis/montecarlo.py 200000    (custom sample count)

Input : data/dimensions_762x51.csv  (same data and chains as stackup.py)
Output: results/mc_results.csv, results/mc_<chain>.png
"""
import csv
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")            # render to file, no window
import matplotlib.pyplot as plt

from stackup import read_dimensions, worst_case, CHAINS, DATA, ROOT

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1_000_000
SEED = 42                        # fixed seed -> reproducible results
RESULTS = ROOT / "results"

# ---------------------------------------------------------------------------
# Distribution scenarios
#   normal : centred, tolerance = ±3σ, out-of-tolerance parts are assumed
#            rejected at inspection (truncated normal).
#   uniform: every point in the band equally likely. Pessimistic; closer to
#            poor process control or tool wear.
# ---------------------------------------------------------------------------
SCENARIOS = ["normal", "uniform"]


def sample(dim, dist, n, rng):
    """Generate n virtual parts for one dimension."""
    lo, hi, mean, half = dim["min"], dim["max"], dim["mean"], dim["half"]
    if dist == "uniform":
        return rng.uniform(lo, hi, n)

    # Truncated normal: redraw values that fall outside the tolerance band
    sigma = half / 3
    x = rng.normal(mean, sigma, n)
    out = (x < lo) | (x > hi)
    while out.any():
        x[out] = rng.normal(mean, sigma, out.sum())
        out = (x < lo) | (x > hi)
    return x


def simulate_chain(chain, dims, dist, n, rng):
    """Sample every dimension in the chain independently and sum."""
    clearance = np.zeros(n)
    for sign, key in chain["elements"]:
        clearance += sign * sample(dims[key], dist, n, rng)
    return clearance


def plot_histogram(name, chain, data, wc):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for dist, c in data.items():
        ax.hist(c, bins=200, histtype="step", density=True, label=dist)
    ax.axvline(0, color="red", lw=1.5, label="interference limit (0)")
    ax.axvline(wc[0], color="gray", ls="--", lw=1, label="worst case")
    ax.axvline(wc[1], color="gray", ls="--", lw=1)
    ax.set_xlabel("Clearance [mm]")
    ax.set_ylabel("Probability density")
    ax.set_title(f"{name}: {chain['description']}  (N = {N:,})")
    ax.legend()
    fig.tight_layout()
    fig.savefig(RESULTS / f"mc_{name}.png", dpi=150)
    plt.close(fig)


def main():
    dims = read_dimensions(DATA)
    rng = np.random.default_rng(SEED)
    RESULTS.mkdir(exist_ok=True)
    rows = []

    print(f"Monte Carlo, N = {N:,} samples, seed = {SEED}\n")
    print(f"{'Chain':<20}{'Dist':<9}{'mean':>9}{'sigma':>8}"
          f"{'P0.1%':>9}{'P99.9%':>9}{'interf.':>10}{'ppm':>10}")
    print("-" * 84)

    for name, c in CHAINS.items():
        wc = worst_case(c, dims)
        data = {}
        for dist in SCENARIOS:
            x = simulate_chain(c, dims, dist, N, rng)
            data[dist] = x
            frac = (x < 0).mean()
            p01, p999 = np.percentile(x, [0.1, 99.9])
            print(f"{name:<20}{dist:<9}{x.mean():9.3f}{x.std():8.3f}"
                  f"{p01:9.3f}{p999:9.3f}{frac:10.4%}{frac * 1e6:10.0f}")
            rows.append({
                "chain": name, "distribution": dist, "N": N,
                "mean": round(x.mean(), 4), "sigma": round(x.std(), 4),
                "p0.1": round(p01, 4), "p99.9": round(p999, 4),
                "interference_fraction": frac,
                "interference_ppm": round(frac * 1e6),
            })
        plot_histogram(name, c, data, wc)

    with open(RESULTS / "mc_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(f"\nTable and plots: {RESULTS}")


if __name__ == "__main__":
    main()
