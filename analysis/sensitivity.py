"""
Sensitivity study: cartridge headspace process mean and process capability.

Question: the cartridge maker controls only the cartridge. How far below the
centre of its tolerance band should the cartridge HS process be targeted,
and how much does process capability (Cp) matter, to bring chambering
interference down without excessive scrap?

Model
  - Cartridge HS process: normal, sigma = tolerance band / (6 * Cp),
    mean shifted by delta from band centre. Parts outside 41.32 - 41.50
    are rejected at inspection (scrap, computed analytically).
  - Chamber HS: truncated normal, centred (same as montecarlo.py).
  - Interference: among accepted cartridges, fraction with clearance < 0.
  - Statistical uncertainty of interference: ±sqrt(k)/N (Poisson, k events).

Usage : python analysis/sensitivity.py      (about 1 minute)
Output: results/sensitivity_headspace.csv, results/sensitivity_headspace.png
"""
import csv
import math

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from stackup import read_dimensions, DATA, ROOT
from montecarlo import sample

N = 2_000_000                    # samples per point (resolution 0.5 ppm)
SEED = 42
CP_LEVELS = [1.0, 1.33, 1.67, 2.0]
SHIFTS = np.round(np.arange(0.0, -0.1001, -0.005), 3)   # mm
TARGET_PPM = 100
RESULTS = ROOT / "results"


def normal_cdf(x, mu, sigma):
    return 0.5 * (1 + math.erf((x - mu) / (sigma * math.sqrt(2))))


def sample_cartridge(lo, hi, mu, sigma, n, rng):
    """Normal process; keep only in-tolerance parts (rejected ones redrawn)."""
    x = rng.normal(mu, sigma, n)
    out = (x < lo) | (x > hi)
    while out.any():
        x[out] = rng.normal(mu, sigma, out.sum())
        out = (x < lo) | (x > hi)
    return x


def scrap_fraction(lo, hi, mu, sigma):
    """Analytical fraction of cartridges outside tolerance."""
    return normal_cdf(lo, mu, sigma) + (1 - normal_cdf(hi, mu, sigma))


def main():
    dims = read_dimensions(DATA)
    cart, chamb = dims[("cartridge", "HS")], dims[("chamber", "HS")]
    lo, hi = cart["min"], cart["max"]
    band = hi - lo
    rng = np.random.default_rng(SEED)
    rows = []

    print(f"Cartridge HS: mean shift x process capability, N = {N:,} per point\n")
    print(f"{'Cp':>5}{'shift':>8}{'interf. ppm':>13}{'± ppm':>8}{'scrap ppm':>12}")
    print("-" * 46)

    for cp in CP_LEVELS:
        sigma = band / (6 * cp)
        for d in SHIFTS:
            mu = cart["mean"] + d
            c = sample(chamb, "normal", N, rng) - sample_cartridge(lo, hi, mu, sigma, N, rng)
            k = int((c < 0).sum())
            interf, err = k / N * 1e6, math.sqrt(k) / N * 1e6
            scrap = scrap_fraction(lo, hi, mu, sigma) * 1e6
            print(f"{cp:5.2f}{d:8.3f}{interf:13.1f}{err:8.1f}{scrap:12.1f}")
            rows.append({"cp": cp, "shift_mm": d, "cartridge_mean_mm": round(mu, 3),
                         "interference_ppm": round(interf, 1),
                         "interference_err_ppm": round(err, 1),
                         "scrap_ppm": round(scrap, 1)})
        print()

    # Summary per Cp: best total loss, and cost of meeting the target
    print(f"{'Cp':>5}  {'min (interf.+scrap)':<34}  {'interf. <= ' + str(TARGET_PPM) + ' ppm':<30}")
    print("-" * 74)
    for cp in CP_LEVELS:
        r = [x for x in rows if x["cp"] == cp]
        best = min(r, key=lambda x: x["interference_ppm"] + x["scrap_ppm"])
        hit = next((x for x in r if x["interference_ppm"] <= TARGET_PPM), None)
        best_s = (f"shift {best['shift_mm']:+.3f}: {best['interference_ppm']:.0f} + "
                  f"{best['scrap_ppm']:.0f} ppm")
        hit_s = (f"shift {hit['shift_mm']:+.3f}, scrap {hit['scrap_ppm']:.0f} ppm"
                 if hit else "not reached")
        print(f"{cp:5.2f}  {best_s:<34}  {hit_s:<30}")

    with open(RESULTS / "sensitivity_headspace.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

    # ---- Plot: left interference (with error bars), right scrap ----------
    floor = 1e6 / N
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), sharex=True)
    colors = plt.cm.viridis(np.linspace(0, 0.85, len(CP_LEVELS)))

    for cp, col in zip(CP_LEVELS, colors):
        r = [x for x in rows if x["cp"] == cp]
        x = np.array([v["shift_mm"] for v in r])
        yi = np.array([v["interference_ppm"] for v in r], dtype=float)
        ei = np.array([v["interference_err_ppm"] for v in r], dtype=float)
        ys = np.array([v["scrap_ppm"] for v in r], dtype=float)
        m = yi > 0                                   # zeros cannot go on log axis
        ax1.errorbar(x[m], yi[m], yerr=ei[m], fmt="o-", ms=4, capsize=2,
                     color=col, label=f"Cp = {cp:g}")
        ax2.semilogy(x, np.maximum(ys, 1e-3), "s--", ms=4, color=col, label=f"Cp = {cp:g}")

    for ax, title in [(ax1, "Chambering interference (accepted cartridges)"),
                      (ax2, "Cartridge scrap (out of tolerance)")]:
        ax.set_yscale("log")
        ax.axhline(TARGET_PPM, color="gray", lw=0.7, ls=":")
        ax.invert_xaxis()
        ax.set_xlabel("Cartridge HS mean shift from band centre [mm]")
        ax.set_title(title, fontsize=10)
        ax.legend(fontsize=8)
    ax1.axhline(floor, color="lightgray", lw=0.8)
    ax1.text(0.0, floor * 1.3, f"MC resolution {floor:g} ppm", fontsize=7, color="gray")
    ax1.set_ylabel("ppm")
    fig.suptitle("Headspace: interference vs. scrap for different process capabilities")
    fig.tight_layout()
    fig.savefig(RESULTS / "sensitivity_headspace.png", dpi=150)
    plt.close(fig)
    print(f"\nTable and plot: {RESULTS}")


if __name__ == "__main__":
    main()
