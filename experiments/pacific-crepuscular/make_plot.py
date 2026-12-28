#!/usr/bin/env python3
"""Render 2x2 summary figure for cross-ocean crepuscular test (T-4577)."""
from __future__ import annotations

import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main() -> None:
    root = pathlib.Path("experiments/pacific-crepuscular")
    s = json.loads((root / "summary.json").read_text(encoding="utf-8"))
    prof = json.loads((root / "profiles.json").read_text(encoding="utf-8"))

    plt.rcParams.update({
        "font.size": 9.3,
        "axes.titlesize": 10.3,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "grid.alpha": 0.25,
    })

    fig, axes = plt.subplots(2, 2, figsize=(12.6, 8.8), dpi=160)
    fig.patch.set_facecolor("white")

    # A: Atlantic 11 HARPs sunrise & sunset profiles (all vs dolphin-free)
    ax = axes[0, 0]
    rh = np.array([b["rel_hour"] for b in prof["atlantic"]["sunrise"]["bins"]]) + 0.5
    ax.axvline(0, color="#374151", lw=1.1, ls=":")
    ax.plot(rh, [b["mean_y"] * 100 for b in prof["atlantic"]["sunrise"]["bins"]], "-o", color="#ea580c", lw=2.0, ms=4.5, label="Sunrise (all bins)")
    ax.plot(rh, [b["mean_y"] * 100 for b in prof["atlantic"]["sunset"]["bins"]], "-s", color="#4f46e5", lw=2.0, ms=4.5, label="Sunset (all bins)")
    ax.plot(rh, [b["mean_y"] * 100 for b in prof["atlantic_dolphin_free"]["sunrise"]["bins"]], "--o", color="#f97316", lw=1.5, ms=3.5, alpha=0.85, label="Sunrise (dolphin-free)")
    ax.plot(rh, [b["mean_y"] * 100 for b in prof["atlantic_dolphin_free"]["sunset"]["bins"]], "--s", color="#818cf8", lw=1.5, ms=3.5, alpha=0.85, label="Sunset (dolphin-free)")
    ax.set_xlim(-4.2, 5.2)
    ax.set_xticks(range(-4, 6))
    ax.set_ylim(4.8, 11.5)
    ax.set_xlabel("Hours relative to horizon crossing (bin midpoint)")
    ax.set_ylabel("Mean 5-min bin share (%)")
    ax.set_title("A. Atlantic 11 HARPs: step across horizon, no twilight peak")
    ax.grid(True)
    ax.legend(fontsize=7.5, frameon=True, framealpha=0.95, loc="lower left", ncol=2)

    # B: Monterey MARS sunrise & sunset profiles
    ax = axes[0, 1]
    ax.axvline(0, color="#374151", lw=1.1, ls=":")
    ax.plot(rh, [b["mean_y"] * 100 for b in prof["mars"]["sunrise"]["bins"]], "-o", color="#ea580c", lw=2.1, ms=4.8, label="Sunrise (n=2,519 d)")
    ax.plot(rh, [b["mean_y"] * 100 for b in prof["mars"]["sunset"]["bins"]], "-s", color="#4f46e5", lw=2.1, ms=4.8, label="Sunset (n=2,519 d)")
    ax.set_xlim(-4.2, 5.2)
    ax.set_xticks(range(-4, 6))
    ax.set_ylim(2.4, 5.5)
    ax.set_xlabel("Hours relative to horizon crossing (bin midpoint)")
    ax.set_ylabel("Mean 5-min bin share (%)")
    ax.set_title("B. Monterey MARS (S470O): broad midday high, twilight lower")
    ax.grid(True)
    ax.legend(fontsize=8.0, frameon=True, framealpha=0.95, loc="upper left")

    # C: Forest plot of crepuscular & diel metrics for both cohorts
    ax = axes[1, 0]
    at = s["atlantic"]
    ms = s["mars"]
    df = at["sensitivities"]["dolphin_free"]
    items = [
        ("ATL C1 TW vs non-TW", at["C1_vs_all"]["rel_pct"], at["C1_vs_all"]["rel_ci_lo"], at["C1_vs_all"]["rel_ci_hi"], "#dc2626"),
        ("ATL C1 dolphin-free", df["C1_vs_all"]["rel_pct"], df["C1_vs_all"]["rel_ci_lo"], df["C1_vs_all"]["rel_ci_hi"], "#b91c1c"),
        ("ATL C1a TW vs night", at["C1a_vs_night"]["rel_pct"], at["C1a_vs_night"]["rel_ci_lo"], at["C1a_vs_night"]["rel_ci_hi"], "#2563eb"),
        ("ATL C1b TW vs midday", at["C1b_vs_midday"]["rel_pct"], at["C1b_vs_midday"]["rel_ci_lo"], at["C1b_vs_midday"]["rel_ci_hi"], "#0f766e"),
        ("ATL C3 sun vs dark (all)", at["C3_diel_sun_vs_dark"]["rel_pct"], at["C3_diel_sun_vs_dark"]["rel_ci_lo"], at["C3_diel_sun_vs_dark"]["rel_ci_hi"], "#4b5563"),
        ("ATL C3 dolphin-free", df["C3_diel_sun_vs_dark"]["rel_pct"], df["C3_diel_sun_vs_dark"]["rel_ci_lo"], df["C3_diel_sun_vs_dark"]["rel_ci_hi"], "#6b7280"),
        ("ATL C4 same-hr sun", at["C4_same_hour_sun_centered"]["weighted_rel_pct"], at["C4_same_hour_sun_centered"]["weighted_rel_ci95"][0], at["C4_same_hour_sun_centered"]["weighted_rel_ci95"][1], "#7c3aed"),
        ("MARS C1 TW vs non-TW", ms["C1_vs_all"]["rel_pct"], ms["C1_vs_all"]["rel_ci_lo"], ms["C1_vs_all"]["rel_ci_hi"], "#dc2626"),
        ("MARS C1a TW vs night", ms["C1a_vs_night"]["rel_pct"], ms["C1a_vs_night"]["rel_ci_lo"], ms["C1a_vs_night"]["rel_ci_hi"], "#2563eb"),
        ("MARS C1b TW vs midday", ms["C1b_vs_midday"]["rel_pct"], ms["C1b_vs_midday"]["rel_ci_lo"], ms["C1b_vs_midday"]["rel_ci_hi"], "#0f766e"),
        ("MARS C3 sun vs dark", ms["C3_diel_sun_vs_dark"]["rel_pct"], ms["C3_diel_sun_vs_dark"]["rel_ci_lo"], ms["C3_diel_sun_vs_dark"]["rel_ci_hi"], "#4b5563"),
        ("MARS C4 same-hr sun", ms["C4_same_hour_sun_centered"]["weighted_rel_pct"], ms["C4_same_hour_sun_centered"]["weighted_rel_ci95"][0], ms["C4_same_hour_sun_centered"]["weighted_rel_ci95"][1], "#7c3aed"),
    ]
    yp = np.arange(len(items))[::-1]
    ax.axvline(0, color="#6b7280", lw=1.0)
    ax.axvline(10, color="#dc2626", lw=1.0, ls="--", alpha=0.8, label="+10% C1 bar")
    ax.axhline(4.5, color="#d1d5db", lw=1.0, ls="-")
    for y, (_, est, lo, hi, col) in zip(yp, items):
        ax.errorbar(est, y, xerr=[[est - lo], [hi - est]], fmt="o", color=col, ecolor=col, elinewidth=1.8, capsize=3, ms=5)
    ax.set_yticks(yp)
    ax.set_yticklabels([x[0] for x in items], fontsize=8.0)
    ax.set_xlim(-38, 40)
    ax.set_xlabel("Relative contrast (%) with 95% 7-day block CI")
    ax.set_title("C. Crepuscular peaks FAIL; diurnal contrast holds in both")
    ax.grid(True, axis="x")
    ax.legend(fontsize=7.6, loc="lower right", frameon=True, framealpha=0.95)

    # D: Atlantic per-site C1_vs_all across latitude (plus MARS)
    ax = axes[1, 1]
    ps = at["per_site"]
    order = sorted(ps, key=lambda k: ps[k]["lat"])
    lats = [ps[k]["lat"] for k in order]
    c1s = [ps[k]["C1_vs_all"]["rel_pct"] for k in order]
    los = [ps[k]["C1_vs_all"]["rel_pct"] - ps[k]["C1_vs_all"]["rel_ci_lo"] for k in order]
    his = [ps[k]["C1_vs_all"]["rel_ci_hi"] - ps[k]["C1_vs_all"]["rel_pct"] for k in order]
    ax.axhline(0, color="#6b7280", lw=1.0)
    ax.axhline(10, color="#dc2626", lw=1.0, ls="--", alpha=0.7, label="+10% C1 bar")
    ax.errorbar(lats, c1s, yerr=[los, his], fmt="o", color="#0369a1", ecolor="#0369a1", elinewidth=1.6, capsize=3, ms=5.5, label="Atlantic HARPs (11)")
    for k, la, v in zip(order, lats, c1s):
        offsets = {"JAX": (-0.38, 3.0), "BS": (0.38, 3.0), "BP": (0.0, 3.5), "GS": (0.0, 3.2),
                   "HAT": (0.0, 7.5), "NFC": (0.0, 9.0), "WC": (0.0, -9.8), "BC": (0.0, -9.2),
                   "NC": (0.0, 7.8), "OC": (0.0, 7.8), "HZ": (0.0, 7.8)}
        dx, dy = offsets.get(k, (0.0, 3.2))
        ax.text(la + dx, v + dy, k, fontsize=6.8, ha="center", color="#1e3a8a")
    ms_c1 = ms["C1_vs_all"]
    ax.errorbar([36.71], [ms_c1["rel_pct"]], yerr=[[ms_c1["rel_pct"] - ms_c1["rel_ci_lo"]], [ms_c1["rel_ci_hi"] - ms_c1["rel_pct"]]],
                fmt="D", color="#d97706", ecolor="#d97706", elinewidth=1.8, capsize=3, ms=6, label="Monterey MARS")
    ax.set_xlim(29.5, 42.0)
    ax.set_ylim(-28, 62)
    ax.set_xlabel("Latitude (°N)")
    ax.set_ylabel("C1 twilight vs non-twilight contrast (%)")
    ax.set_title("D. C1 across latitude (6/6 north Atlantic & MARS ≤ 0; HAT > 0)")
    ax.grid(True)
    ax.legend(fontsize=7.8, loc="upper right", frameon=True, framealpha=0.95)

    fig.suptitle(
        "T-4577 · Cross-ocean crepuscular (dawn + dusk) peak test (11 Atlantic HARPs & Monterey S470O)\n"
        "Atlantic: C1 +0.39% [−1.81, +2.64] → FAIL  |  Monterey: C1 −12.46% [−18.87, −5.79] → FAIL  (both strongly diurnal)",
        fontsize=11.6, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.935])
    out = root / "results.png"
    fig.savefig(out, dpi=160)
    print(f"Saved {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
