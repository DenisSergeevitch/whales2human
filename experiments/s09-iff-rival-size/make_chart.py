"""Generate 4-panel summary chart for S09 biometric rival-size (IFF) test.

Reads only results/summary.json and results/nights.csv. No raw data needed.

Usage:
  python3 -I experiments/s09-iff-rival-size/make_chart.py \
    --results-dir experiments/s09-iff-rival-size/results \
    --out experiments/s09-iff-rival-size/iff-result.png
"""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results-dir", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    rdir = Path(args.results_dir)
    s = json.loads((rdir / "summary.json").read_text())
    with open(rdir / "nights.csv", newline="") as f:
        nights = list(csv.DictReader(f))

    a1 = s["arm1_yield"]
    a2 = s["arm2_did"]
    a3 = s["arm3_territorial"]

    plt.rcParams.update({
        "font.size": 9.5,
        "axes.titlesize": 10.5,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })

    fig = plt.figure(figsize=(13.2, 8.6), dpi=180, facecolor="white")
    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.40, wspace=0.28,
                           left=0.14, right=0.97, top=0.87, bottom=0.08)

    fig.suptitle(
        'S09 Biometric Rival-Size ("IFF") Test — 38 Unseen Nights (T-2686 Tables): Well-Powered Null',
        fontsize=12.5, fontweight="bold", y=0.96, color="#1a1a1a",
    )
    fig.text(
        0.5, 0.922,
        f"224 Rule-19 visits · 3 split-track pairs dropped · Arm 1: {a1['verdict']} · Arm 2: {a2['verdict']}",
        ha="center", fontsize=9.8, color="#555555",
    )

    # ---- Panel A: Arm 1 forest plot ----
    ax_a = fig.add_subplot(gs[0, 0])
    p_null = a1["p_perm_null"] * 100
    lono_worst_p = (a1["p_perm_null"] + a1["min_lono_delta"]) * 100
    # Find which night gives worst lono
    ny_rows = [r for r in nights if int(r["n_yield"]) > 0]
    worst_row = min(ny_rows, key=lambda r: float(r["lono_delta_yield"]))
    worst_label = f"Excl. {worst_row['night']}\n(n={a1['n_pairs'] - int(worst_row['n_yield'])})"

    labels_a = [
        f"Same-group obs.\n(n={a1['n_pairs']}, {a1['n_nights']} nights)",
        f"Across-group A vs B\n(4 km, n={a1['n_across_group_ab']})",
        f"Equally loud (<=3 dB)\n(n={a1['loud_matched_n']})",
        f"Strict |dIPI|>=0.50 ms\n(n={a1['strict_dv05_n']})",
        worst_label,
        f"Arm 3: Intruder first\n(n={a3['n_pairs']}, secondary)",
    ]
    vals_a = [
        a1["p_obs"] * 100,
        a1["p_across_group_ab"] * 100,
        a1["loud_matched_p"] * 100,
        a1["strict_dv05_p"] * 100,
        lono_worst_p,
        a3["p_intruder_first"] * 100,
    ]
    colors_a = ["#1f5a99", "#c0392b", "#4c78a8", "#4c78a8", "#d97706", "#6b7280"]
    ys = np.arange(len(labels_a))

    ax_a.axvline(p_null, color="#444444", ls="--", lw=1.3, label=f"Arm 1 perm null ({p_null:.1f}%)")
    ax_a.axvline(50.0, color="#cccccc", ls=":", lw=1.0, label="50% coin flip")
    # Whole-night CI whisker only on row 0
    ci_lo, ci_hi = a1["ci95_p_obs"][0] * 100, a1["ci95_p_obs"][1] * 100
    ax_a.plot([ci_lo, ci_hi], [0, 0], color="#1f5a99", lw=2.6, zorder=2)
    ax_a.plot([ci_lo, ci_lo], [-0.14, 0.14], color="#1f5a99", lw=2.0)
    ax_a.plot([ci_hi, ci_hi], [-0.14, 0.14], color="#1f5a99", lw=2.0)

    for y, v, c in zip(ys, vals_a, colors_a):
        ax_a.scatter([v], [y], color=c, s=68, zorder=3, edgecolors="white", linewidth=0.8)
        if y == 0:
            ax_a.text(ci_hi + 1.5, y, f"{v:.1f}%", va="center", ha="left", fontsize=8.5, color="#222222")
        elif v < p_null:
            ax_a.text(v - 1.8, y, f"{v:.1f}%", va="center", ha="right", fontsize=8.5, color="#222222")
        else:
            ax_a.text(v + 1.8, y, f"{v:.1f}%", va="center", ha="left", fontsize=8.5, color="#222222")

    ax_a.set_yticks(ys)
    ax_a.set_yticklabels(labels_a, fontsize=8.3)
    ax_a.set_xlim(25, 92)
    ax_a.set_ylim(len(labels_a) - 0.1, -0.8)
    ax_a.set_xlabel("Share leaving first (%)")
    ax_a.set_title("A. Arm 1 Yielding vs. Controls (p_1s = 0.085)")
    ax_a.legend(loc="lower right", frameon=True, fontsize=7.8, facecolor="white", edgecolor="#dddddd")
    ax_a.grid(axis="x", color="#eeeeee", lw=0.7)

    # ---- Panel B: Night-by-night Arm 1 instability ----
    ax_b = fig.add_subplot(gs[0, 1])
    x_idx = np.arange(len(ny_rows))
    p_ns = [float(r["p_small_first"]) * 100 for r in ny_rows]
    n_ns = [int(r["n_yield"]) for r in ny_rows]
    short_dates = [r["night"][5:] for r in ny_rows]
    bar_colors = []
    for r in ny_rows:
        if r["night"] == "2023-12-08":
            bar_colors.append("#d97706")
        elif r["night"] == "2023-12-06":
            bar_colors.append("#c0392b")
        else:
            bar_colors.append("#5b84b1")

    bars = ax_b.bar(x_idx, p_ns, color=bar_colors, width=0.68, edgecolor="white", linewidth=0.7, zorder=3)
    ax_b.axhline(p_null, color="#444444", ls="--", lw=1.3, zorder=4, label=f"Perm null ({p_null:.1f}%)")
    ax_b.axhline(a1["p_obs"] * 100, color="#1f5a99", ls="-.", lw=1.1, zorder=4, label=f"Pooled obs. ({a1['p_obs']*100:.1f}%)")
    for b, cnt in zip(bars, n_ns):
        ax_b.text(b.get_x() + b.get_width() / 2, 6.0, f"n={cnt}",
                  ha="center", va="bottom", fontsize=6.2, color="white", fontweight="bold", zorder=5)
    ax_b.set_xticks(x_idx)
    ax_b.set_xticklabels(short_dates, rotation=35, ha="right", fontsize=8.0)
    ax_b.set_ylim(0, 124)
    ax_b.set_ylabel("Small leaves first (%)")
    ax_b.set_title("B. Arm 1 Night-by-Night Instability (2023-12-06 vs 12-08)")
    ax_b.legend(loc="upper center", ncol=2, frameon=True, fontsize=7.8, facecolor="white", edgecolor="#dddddd")
    ax_b.grid(axis="y", color="#eeeeee", lw=0.7)

    # ---- Panel C: Arm 2 DiD (two stacked clean strips with separate units) ----
    gs_c = gridspec.GridSpecFromSubplotSpec(2, 1, subplot_spec=gs[1, 0], hspace=0.62)

    ax_c1 = fig.add_subplot(gs_c[0, 0])
    dg = a2["did_gap_s"]
    dg_lo, dg_hi = a2["ci95_did_gap"]
    ax_c1.axvline(0.0, color="#444444", ls="--", lw=1.2)
    ax_c1.axvline(0.08, color="#888888", ls=":", lw=1.1, label="Powered gate (±0.08 s)")
    ax_c1.axvline(-0.08, color="#888888", ls=":", lw=1.1)
    ax_c1.plot([dg_lo, dg_hi], [0, 0], color="#1f5a99", lw=3.0)
    ax_c1.scatter([dg], [0], color="#1f5a99", s=78, zorder=4, edgecolors="white")
    ax_c1.text(0.0, 0.28, f"{dg:+.5f} s  [95% boot CI: {dg_lo:+.3f}, {dg_hi:+.3f}]",
               ha="center", va="bottom", fontsize=7.9, color="#1f5a99", fontweight="bold",
               bbox=dict(facecolor="white", edgecolor="none", pad=1.4, alpha=0.92), zorder=5)
    ax_c1.set_xlim(-0.145, 0.145)
    ax_c1.set_ylim(-0.55, 0.65)
    ax_c1.set_yticks([0])
    ax_c1.set_yticklabels(["DiD gap\n(s)"])
    ax_c1.set_title(f"C. Arm 2 Overlap-vs-Solo DiD (n={a2['n_pairs']}, {a2['n_nights']} nights) · p_sign_gap={a2['p_sign_gap']:.3f}")
    ax_c1.legend(loc="lower right", frameon=True, fontsize=7.4, facecolor="white", edgecolor="#dddddd")
    ax_c1.grid(axis="x", color="#eeeeee", lw=0.7)

    ax_c2 = fig.add_subplot(gs_c[1, 0])
    dl = a2["did_lev_db"]
    dl_lo, dl_hi = a2["ci95_did_lev"]
    ax_c2.axvline(0.0, color="#444444", ls="--", lw=1.2)
    ax_c2.axvline(1.5, color="#888888", ls=":", lw=1.1, label="Powered gate (±1.5 dB)")
    ax_c2.axvline(-1.5, color="#888888", ls=":", lw=1.1)
    ax_c2.plot([dl_lo, dl_hi], [0, 0], color="#2a9d8f", lw=3.0)
    ax_c2.scatter([dl], [0], color="#2a9d8f", s=78, zorder=4, edgecolors="white")
    ax_c2.text(0.0, 0.28, f"{dl:+.4f} dB  [95% boot CI: {dl_lo:+.2f}, {dl_hi:+.2f}]",
               ha="center", va="bottom", fontsize=7.9, color="#1e756a", fontweight="bold",
               bbox=dict(facecolor="white", edgecolor="none", pad=1.4, alpha=0.92), zorder=5)
    ax_c2.set_xlim(-2.2, 2.2)
    ax_c2.set_ylim(-0.55, 0.65)
    ax_c2.set_yticks([0])
    ax_c2.set_yticklabels(["DiD level\n(dB)"])
    ax_c2.set_xlabel("Relative change in Small minus Big (overlap − solo)   ·   p_sign_lev = " + f"{a2['p_sign_lev']:.3f}")
    ax_c2.legend(loc="lower right", frameon=True, fontsize=7.4, facecolor="white", edgecolor="#dddddd")
    ax_c2.grid(axis="x", color="#eeeeee", lw=0.7)

    # ---- Panel D: Planted detection power ----
    ax_d = fig.add_subplot(gs[1, 1])
    cats = ["Null (0)", "Moderate", "Gate target", "Large"]
    x = np.arange(len(cats))
    w = 0.27

    pw1 = [a1["power"]["+0pp"], a1["power"]["+10pp"], a1["power"]["+15pp"], a1["power"]["+20pp"]]
    pw2g = [a2["power_gap"]["0.00s"], a2["power_gap"]["0.05s"], a2["power_gap"]["0.08s"], a2["power_gap"]["0.10s"]]
    pw2l = [a2["power_lev"]["0.0dB"], a2["power_lev"]["-1.0dB"], a2["power_lev"]["-1.5dB"], a2["power_lev"]["-2.0dB"]]

    b1 = ax_d.bar(x - w, pw1, width=w, color="#1f5a99", label="Arm 1 Yield (0 / +10 / +15 / +20 pp)")
    b2 = ax_d.bar(x, pw2g, width=w, color="#e07a5f", label="Arm 2 Gap (0 / 0.05 / 0.08 / 0.10 s)")
    b3 = ax_d.bar(x + w, pw2l, width=w, color="#2a9d8f", label="Arm 2 Level (0 / −1.0 / −1.5 / −2.0 dB)")

    ax_d.axhline(80.0, color="#333333", ls="--", lw=1.2, label="80% pre-registered gate")
    for grp in (b1, b2, b3):
        for bar in grp:
            h = bar.get_height()
            lbl = "100%" if h >= 99.95 else f"{h:.1f}%"
            ax_d.text(bar.get_x() + bar.get_width() / 2, h + 1.5, lbl,
                      ha="center", va="bottom", fontsize=5.8, color="#222222")

    ax_d.set_xticks(x)
    ax_d.set_xticklabels(cats, fontsize=8.8)
    ax_d.set_ylim(0, 128)
    ax_d.set_ylabel("Detection rate (%, 2,000 planted reps)")
    ax_d.set_title("D. Planted Power & False-Positive Check")
    ax_d.legend(loc="upper left", frameon=True, fontsize=7.2, facecolor="white", edgecolor="#dddddd")
    ax_d.grid(axis="y", color="#eeeeee", lw=0.7)

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out, dpi=180, facecolor="white")
    plt.close(fig)
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
