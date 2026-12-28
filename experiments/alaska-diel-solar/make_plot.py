#!/usr/bin/env python3
"""Render 2x2 summary figure for Gulf of Alaska solar diel test (T-2995, S2672G)."""
from __future__ import annotations

import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main() -> None:
    root = pathlib.Path("experiments/alaska-diel-solar")
    summary = json.loads((root / "summary.json").read_text(encoding="utf-8"))
    profiles = json.loads((root / "profiles.json").read_text(encoding="utf-8"))

    plt.rcParams.update({
        "font.size": 9.5,
        "axes.titlesize": 10.5,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "grid.alpha": 0.25,
    })

    fig, axes = plt.subplots(2, 2, figsize=(12.2, 8.6), dpi=160)
    fig.patch.set_facecolor("white")

    # (a) 24-hour True Solar Time profile: Summer (May-Jul) vs Winter (Nov-Jan)
    ax = axes[0, 0]
    hrs = np.arange(24) + 0.5
    s_y = [d["mean_y"] * 100.0 for d in profiles["tst_24h"]["summer_MJJ"]]
    w_y = [d["mean_y"] * 100.0 for d in profiles["tst_24h"]["winter_NDJ"]]
    ax.axvspan(3.0, 5.0, color="#f59e0b", alpha=0.14, label="Summer dawn/dusk (~3–4, ~20–21 TST)")
    ax.axvspan(19.0, 21.0, color="#f59e0b", alpha=0.14)
    ax.axvspan(7.5, 9.5, color="#3b82f6", alpha=0.12, label="Winter dawn/dusk (~8, ~15–16 TST)")
    ax.axvspan(14.5, 16.5, color="#3b82f6", alpha=0.12)
    ax.plot(hrs, s_y, "-o", color="#d97706", lw=2.0, ms=4, label="Summer (May–Jul)")
    ax.plot(hrs, w_y, "-s", color="#2563eb", lw=2.0, ms=4, label="Winter (Nov–Jan)")
    ax.set_xlim(0, 24)
    ax.set_xticks([0, 3, 6, 9, 12, 15, 18, 21, 24])
    ax.set_ylim(11.8, 21.6)
    ax.set_xlabel("Local true solar time (hours)")
    ax.set_ylabel("Mean hourly 5-min bin share (%)")
    ax.set_title("A. 24-hour solar profile shifts ~5–6 h with season")
    ax.grid(True)
    ax.legend(fontsize=7.3, frameon=True, framealpha=0.95, loc="lower center", ncol=2)

    # (b) Forest plot of P1 rel_pct across sites, without CB, pooled, civil twilight, and P2 discordant
    ax = axes[0, 1]
    items = [
        ("Pooled P1 (3,573 d)", summary["P1_primary"], "#111827"),
        ("Civil twil. α > −6° (3,411 d)", summary["sensitivities"]["civil_twilight_m6"], "#0f766e"),
        ("P2 discordant (3,371 d)", summary["P2_discordant_solar"]["combined_discordant"], "#7c3aed"),
        ("Without CB (1,674 d)", summary["P3_without_CB"], "#0369a1"),
        ("CB · Kenai (1,899 d)", summary["P3_per_site"]["CB"], "#4b5563"),
        ("PT · Pratt Smt (679 d)", summary["P3_per_site"]["PT"], "#4b5563"),
        ("QN · Quinn Smt (700 d)", summary["P3_per_site"]["QN"], "#4b5563"),
        ("KOA · Kodiak (156 d)", summary["P3_per_site"]["KOA"], "#4b5563"),
        ("AB · Abyssal (139 d)", summary["P3_per_site"]["AB"], "#4b5563"),
    ]
    y_pos = np.arange(len(items))[::-1]
    ax.axvline(0, color="#6b7280", lw=1.0)
    ax.axvline(10, color="#dc2626", lw=1.0, ls="--", alpha=0.8, label="±10% bar")
    ax.axvline(-10, color="#dc2626", lw=1.0, ls="--", alpha=0.8)
    for y, (lbl, d, col) in zip(y_pos, items):
        est = d["rel_pct"]
        lo = d["rel_ci_lo"]
        hi = d["rel_ci_hi"]
        ax.errorbar(est, y, xerr=[[est - lo], [hi - est]], fmt="o", color=col, ecolor=col, elinewidth=1.8, capsize=3, ms=5.5)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([x[0] for x in items], fontsize=8.5)
    ax.set_xlim(-16, 78)
    ax.set_xlabel("Relative sunlit − dark contrast (%) with 95% 7-day block CI")
    ax.set_title("B. Sunlit vs dark across sites & controls (all 5/5 sites > 0)")
    ax.grid(True, axis="x")
    ax.legend(fontsize=7.8, loc="upper right", frameon=True, framealpha=0.95)

    exp = json.loads((root / "exploratory_same_hour.json").read_text(encoding="utf-8"))

    # (c) P2 vs fixed-clock null P2 & post-review exploratory same-(site, TST hour) check
    ax = axes[1, 0]
    p2_comb = summary["P2_discordant_solar"]["combined_discordant"]
    fc_site = exp["fixed_clock_null_P2_site_specific"]["combined_discordant"]
    same_ctr = exp["same_clock_hour_day_centered"]

    labels = [
        "Frozen P2\ncombined\n(confounded)\n3,371 d",
        "Fixed-clock\nnull P2\n(same profile\nall year)",
        "Same-(site,\nTST hour)\nday-centered\n(exploratory)",
    ]
    vals = [p2_comb["rel_pct"], fc_site["rel_pct"], same_ctr["weighted_rel_pct"]]
    lo_err = [
        p2_comb["rel_pct"] - p2_comb["rel_ci_lo"],
        0.0,
        same_ctr["weighted_rel_pct"] - same_ctr["weighted_rel_ci95"][0],
    ]
    hi_err = [
        p2_comb["rel_ci_hi"] - p2_comb["rel_pct"],
        0.0,
        same_ctr["weighted_rel_ci95"][1] - same_ctr["weighted_rel_pct"],
    ]
    cols = ["#7c3aed", "#9ca3af", "#0f766e"]
    x_pos = np.arange(len(labels))
    bars = ax.bar(x_pos, vals, color=cols, alpha=0.85, width=0.55)
    ax.errorbar(x_pos, vals, yerr=[lo_err, hi_err], fmt="none", ecolor="#111827", elinewidth=1.8, capsize=4)
    ax.axhline(0, color="#6b7280", lw=1.0)
    ax.axhline(10, color="#dc2626", lw=1.0, ls="--", alpha=0.7)
    for b, v, hi in zip(bars, vals, hi_err):
        ax.text(b.get_x() + b.get_width() / 2.0, v + hi + 0.55, f"{v:+.2f}%", ha="center", va="bottom", fontsize=8.8, fontweight="bold")
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels, fontsize=8.2)
    ax.set_ylim(-2.5, 16.5)
    ax.set_ylabel("Sunlit − dark relative contrast (%)")
    ax.set_title("C. P2 fixed-clock confound & exploratory same-hour check")
    ax.grid(True, axis="y")

    # (d) Aligned to exact sunrise (n=3,553) and sunset (n=3,547)
    ax = axes[1, 1]
    rel_h = np.array([b["rel_hour"] for b in profiles["sunrise"]["bins"]]) + 0.5
    sr_y = [b["mean_y"] * 100.0 for b in profiles["sunrise"]["bins"]]
    ss_y = [b["mean_y"] * 100.0 for b in profiles["sunset"]["bins"]]
    ax.axvline(0, color="#374151", lw=1.2, ls=":", label="Sunrise / sunset (α = 0°)")
    ax.plot(rel_h, sr_y, "-o", color="#ea580c", lw=2.2, ms=5, label=f"Sunrise (n={profiles['sunrise']['n_transitions']:,})")
    ax.plot(rel_h, ss_y, "-s", color="#4f46e5", lw=2.2, ms=5, label=f"Sunset (n={profiles['sunset']['n_transitions']:,})")
    ax.set_xlim(-4.2, 5.2)
    ax.set_xticks(range(-4, 6))
    ax.set_ylim(14.2, 19.3)
    ax.set_xlabel("Hours relative to horizon crossing (bin midpoint)")
    ax.set_ylabel("Mean hourly 5-min bin share (%)")
    ax.set_title("D. Symmetric peaks at sunrise & sunset (post-scoring shape)")
    ax.grid(True)
    ax.legend(fontsize=8.2, frameon=True, framealpha=0.9, loc="lower center")

    fig.suptitle(
        "T-2995 · Gulf of Alaska sperm whale clicks (S2672G, 5 HARPs, 85,576 h)\n"
        "Primary P1: +7.02% [+2.28, +11.81], p=0.0046 → INCONCLUSIVE vs ±10% bar (post hoc twilight peak at dawn & dusk)",
        fontsize=11.8, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.935])
    out = root / "results.png"
    fig.savefig(out, dpi=160)
    print(f"Saved {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
