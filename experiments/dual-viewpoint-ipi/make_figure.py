#!/usr/bin/env python3
"""Generate the 3-panel summary figure experiments/dual-viewpoint-ipi/dual-viewpoint-ipi.png.

Reads only full-tracks.tsv and full-results.json (zero raw audio required).
Shows all 204/204 clear tracks without clipping and uses within-ocean cross-week decoys (Rule 19).
"""
from __future__ import annotations

import csv
import json
import pathlib
import random
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import score  # noqa: E402


def main():
    with open(ROOT / "full-tracks.tsv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    res = json.loads((ROOT / "full-results.json").read_text(encoding="utf-8"))

    atl_dir, atl_echo, atl_pred, atl_shift = [], [], [], []
    pac_dir, pac_echo, pac_pred, pac_shift = [], [], [], []
    all_items = []
    for r in rows:
        sel = score.select_cross_pair(r, q_min=2.0, mode="primary")
        if sel is None:
            continue
        a, b, _q, kind = sel
        d_ipi, e_ipi = (a, b) if kind == "D1-E2" else (b, a)
        pred = float(r["bot_shift_pred_ms"])
        shift = e_ipi - d_ipi
        wk = f"{r['ocean']}:{r['iso_week']}"
        all_items.append((d_ipi, e_ipi, wk, r["ocean"]))
        if r["ocean"] == "Atlantic":
            atl_dir.append(d_ipi)
            atl_echo.append(e_ipi)
            atl_pred.append(pred)
            atl_shift.append(shift)
        else:
            pac_dir.append(d_ipi)
            pac_echo.append(e_ipi)
            pac_pred.append(pred)
            pac_shift.append(shift)

    # Sample within-ocean cross-week decoy pairs deterministically (Rule 19)
    rng = random.Random(20261225)
    dec_x, dec_y = [], []
    n_it = len(all_items)
    for _ in range(1500):
        i = rng.randrange(n_it)
        j = rng.randrange(n_it)
        if all_items[i][3] == all_items[j][3] and all_items[i][2] != all_items[j][2]:
            dec_x.append(all_items[i][0])
            dec_y.append(all_items[j][1])
            if len(dec_x) >= 750:
                break

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.3,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#444444",
        "axes.linewidth": 0.9,
    })

    fig, axes = plt.subplots(1, 3, figsize=(16.0, 5.0), dpi=200, gridspec_kw={"width_ratios": [1.05, 1.05, 1.22]})
    fig.patch.set_facecolor("white")

    c_atl = "#1f6aa5"
    c_pac = "#d95f02"
    c_dec = "#c2c7ce"
    c_red = "#c0392b"

    # ---- Panel A: Direct vs Surface-Echo IPI ----
    ax = axes[0]
    ax.scatter(dec_x, dec_y, s=9, color=c_dec, alpha=0.42, edgecolors="none", label="Within-ocean decoys", zorder=1)
    xs = np.linspace(1.8, 10.1, 200)
    ax.fill_between(xs, xs - 0.15, xs + 0.15, color="#dceaf7", alpha=0.65, zorder=2, label="±0.15 ms match band")
    ax.plot(xs, xs, color="#222222", lw=1.0, ls="--", zorder=3)
    ax.axvline(3.74, color="#95a5a6", lw=0.85, ls="--", zorder=2)
    ax.axvline(4.3, color="#555555", lw=0.85, ls=":", zorder=2)
    ax.text(3.66, 2.08, "3.74 ms\n(untested\nbelow)", fontsize=7.0, color="#666666", ha="right", va="bottom")
    ax.text(4.38, 2.08, "4.3 ms\n(T-2788)", fontsize=7.2, color="#555555", ha="left", va="bottom")

    ax.scatter(atl_dir, atl_echo, s=25, color=c_atl, alpha=0.82, edgecolors="white", linewidths=0.4,
               label=f"North Atlantic (n={len(atl_dir)}, 83.8%)", zorder=4)
    ax.scatter(pac_dir, pac_echo, s=28, marker="D", color=c_pac, alpha=0.88, edgecolors="white", linewidths=0.4,
               label=f"North Pacific (n={len(pac_dir)}, 86.0%)", zorder=5)

    ax.set_xlim(1.9, 10.1)
    ax.set_ylim(1.9, 10.1)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("Direct-path IPI (ms)", fontweight="bold")
    ax.set_ylabel("Surface-echo IPI (ms, disjoint half)", fontweight="bold")
    ax.set_title("A. Direct vs. surface-echo pulse spacing", fontweight="bold", loc="left", pad=8)
    ax.legend(loc="upper left", fontsize=7.5, frameon=True, facecolor="white", framealpha=0.92, edgecolor="#dddddd")
    ax.text(9.95, 2.12, "Combined: 172/204 (84.3%)\nmatched: 3.74–9.16 ms\nwithin-ocean decoy: 15.7%",
            ha="right", va="bottom", fontsize=7.6,
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#f8f9fa", edgecolor="#cccccc", lw=0.8))

    # ---- Panel B: Seabed-bounce falsification (ALL 204/204 points visible up to 26 ms) ----
    ax = axes[1]
    xp = np.linspace(0.5, 27.0, 250)
    ax.fill_between(xp, xp - 0.5, xp + 0.5, color="#fadbd8", alpha=0.65, zorder=1)
    ax.plot(xp, xp, color=c_red, lw=1.25, ls="--", zorder=2, label="Linear 20 m seabed shift\n(+(2h/z_h)·Δt; 0/204 linear, 1/204 exact)")
    ax.axhline(0.0, color="#222222", lw=1.05, zorder=2, label="Zero shift (internal IPI)")
    ax.axhspan(-0.15, 0.15, color="#dceaf7", alpha=0.6, zorder=1)

    ax.scatter(atl_pred, atl_shift, s=22, color=c_atl, alpha=0.78, edgecolors="white", linewidths=0.35, zorder=4)
    ax.scatter(pac_pred, pac_shift, s=26, marker="D", color=c_pac, alpha=0.85, edgecolors="white", linewidths=0.35, zorder=5)

    ax.set_xlim(0.5, 27.0)
    ax.set_ylim(-3.8, 16.5)
    ax.set_xlabel("Predicted 20 m seabed-bounce shift (ms, all 204)", fontweight="bold")
    ax.set_ylabel("Observed (echo − direct) IPI shift (ms)", fontweight="bold")
    ax.set_title("B. Matches do not follow 20 m seabed shift", fontweight="bold", loc="left", pad=8)
    ax.legend(loc="upper left", fontsize=7.5, frameon=True, facecolor="white", framealpha=0.92, edgecolor="#dddddd")
    ax.text(26.3, 6.2, "Observed median: 0.00 ms\nLinear pred med: +4.84 ms (max +25.9)\nExact geom med: +4.54 ms\n(>0.30 ms misses: 16/21 echo > dir)",
            ha="right", va="center", fontsize=7.4,
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#f8f9fa", edgecolor="#cccccc", lw=0.8), zorder=6)

    # ---- Panel C: Match rates vs within-ocean cross-week decoys & controls ----
    ax = axes[2]
    atl = res["oceans"]["Atlantic"]
    pac = res["oceans"]["Pacific"]
    comb = res["oceans"]["Combined"]

    ps_items = []
    for r in rows:
        if r["ocean"] == "Pacific" and "_ps" in r["deployment"].lower():
            sel = score.select_cross_pair(r, q_min=2.0, mode="primary")
            if sel is not None:
                a, b, _q, _k = sel
                ps_items.append({
                    "a": a, "b": b, "ocean": "Pacific",
                    "week": f"Pacific:{r['iso_week']}", "dep": r["deployment"],
                    "dt_stratum": score.dt_stratum(float(r["dt_med_ms"])),
                })
    ps_p = score.evaluate_panel(ps_items, 0.15, do_perm=True, seed=20261225)

    bars = [
        ("North Atlantic\n(154 tracks, 14 wks)", atl["primary"]["rate"] * 100, atl["primary"]["decoy_rate"] * 100,
         atl["primary"]["ci95"], c_atl),
        ("North Pacific\n(50 tracks, 19 wks)", pac["primary"]["rate"] * 100, pac["primary"]["decoy_rate"] * 100,
         pac["primary"]["ci95"], c_pac),
        ("Point Sur alone (post-hoc)\n(41 tracks, 18 wks)", ps_p["rate"] * 100, ps_p["decoy_rate"] * 100,
         ps_p["ci95"], "#e67e22"),
        ("Viewpoint ≥ 6 dB\n(193 tracks, 32 wks)", comb["viewpoint_swing_6db"]["rate"] * 100,
         comb["viewpoint_swing_6db"]["decoy_rate"] * 100, comb["viewpoint_swing_6db"]["ci95"], "#2c7fb8"),
        ("dSNR crosses 0 dB\n(118 tracks, 27 wks)", comb["viewpoint_sign_flip"]["rate"] * 100,
         comb["viewpoint_sign_flip"]["decoy_rate"] * 100, comb["viewpoint_sign_flip"]["ci95"], "#2c7fb8"),
        ("Short IPI < 4.3 ms (Atl)\n(85 tracks, 7 wks)", atl["small_whales_lt_4_3ms"]["rate"] * 100,
         atl["small_whales_lt_4_3ms"]["decoy_rate"] * 100, atl["small_whales_lt_4_3ms"]["ci95"], "#2b8cbe"),
        ("Large IPI ≥ 4.3 ms\n(118 tracks, 31 wks)", comb["large_whales_ge_4_3ms"]["rate"] * 100,
         comb["large_whales_ge_4_3ms"]["decoy_rate"] * 100, comb["large_whales_ge_4_3ms"]["ci95"], "#2b8cbe"),
        ("Noise control (−0.15 s)\n(0/4 clear, 0/561 total)", 0.0, None, None, "#7f8c8d"),
    ]

    y = np.arange(len(bars))[::-1]
    h = 0.36
    ax.axvline(75.0, color="#27ae60", lw=1.0, ls="--", zorder=1)

    for idx, (lbl, obs, dec, ci, col) in enumerate(bars):
        yi = y[idx]
        if dec is not None:
            ax.barh(yi + h / 2, obs, height=h, color=col, alpha=0.90, zorder=3)
            ax.barh(yi - h / 2, dec, height=h, color=c_dec, alpha=0.95, zorder=3)
            if ci is not None:
                lo, hi = ci[0] * 100, ci[1] * 100
                ax.errorbar(obs, yi + h / 2, xerr=[[obs - lo], [hi - obs]], fmt="none",
                            ecolor="#111111", elinewidth=1.0, capsize=2.2, zorder=4)
            ax.text(min(100.5, (ci[1] * 100 if ci else obs) + 1.5), yi + h / 2, f"{obs:.1f}%",
                    va="center", ha="left", fontsize=7.6, fontweight="bold", color="#222222")
            ax.text(dec + 1.5, yi - h / 2, f"{dec:.1f}%", va="center", ha="left", fontsize=7.3, color="#666666")
        else:
            ax.barh(yi, 0.5, height=h, color=col, alpha=0.8, zorder=3)
            ax.text(2.0, yi, "0.0% (0/4 clear; 0/561 total)", va="center", ha="left", fontsize=7.6, color="#555555")

    handles = [
        Line2D([0], [0], color="#27ae60", lw=1.2, ls="--", label="Rule 23 GO bar (75%)"),
        Patch(facecolor="#2c7fb8", alpha=0.90, label="Same echo track (≤ 0.15 ms)"),
        Patch(facecolor=c_dec, alpha=0.95, label="Within-ocean decoy"),
    ]

    ax.set_yticks(y)
    ax.set_yticklabels([b[0] for b in bars], fontsize=7.9)
    ax.set_xlim(0, 114)
    ax.set_xlabel("Cross-path match rate (%)", fontweight="bold")
    ax.set_title("C. Match rate vs. within-ocean decoys (95% wk-CI)", fontweight="bold", loc="left", pad=8)
    ax.legend(handles=handles, loc="lower right", fontsize=7.4, frameon=True, facecolor="white", framealpha=0.94, edgecolor="#dddddd")

    fig.tight_layout(w_pad=2.0)
    out_png = ROOT / "dual-viewpoint-ipi.png"
    fig.savefig(out_png, dpi=200, bbox_inches="tight")
    print(f"Wrote {out_png} ({out_png.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
