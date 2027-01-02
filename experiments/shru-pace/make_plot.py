#!/usr/bin/env python3
"""Generate experiments/shru-pace/results.png summarizing the corrected (m+1 / b+1)
Stage 1, Stage 2 Gulf SHRU, and Atlantic cross-ocean dense BLE results.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main() -> None:
    s2 = json.loads((HERE / "stage2-summary.json").read_text())
    atl_a = json.loads((HERE / "atlantic-summary.json").read_text())
    atl_d = json.loads((HERE / "atlantic-dense-summary.json").read_text())
    qc1 = json.loads((HERE / "qc-summary.json").read_text())
    qc2 = json.loads((HERE / "stage2-qc.json").read_text())

    plt.rcParams.update({
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
    fig, axes = plt.subplots(2, 2, figsize=(11.8, 8.4), constrained_layout=True)
    fig.suptitle(
        "T-2634 · Corrected Next-Window (m+1 / b+1) Results · Does A's Pace Change Predict B's Next Pace?",
        fontsize=11.5, fontweight="bold",
    )

    # Panel A: Forest plot of corrected P1 partial r (Gulf Stage 2 CI intentionally omitted as invalid 3-date / 95% 1-date sample)
    ax = axes[0, 0]
    items = [
        ("Gulf Stage 2 pooled†\n(3 d, 97/102 on 1 d)", s2["combined"]["p1"]["pooled_r"], None, None, "#1f77b4", "D"),
        ("Gulf Stage 2 single d\n(2018-09-17, n=97)", s2["combined"]["p1"]["per_date"]["canyon_2018:2018-09-17"]["r"], None, None, "#17becf", "s"),
        ("Gulf Stage 2 fwd (n=67)\n(2018-09-17 matched)", s2["combined"]["p1_fwd_vs_fut"]["r_fwd"], None, None, "#7f7f7f", "o"),
        ("Gulf Stage 2\n(other-date decoy, n=35)", s2["combined"]["other_date_decoy"]["p1_pooled_r"], None, None, "#9467bd", "D"),
        ("Atlantic Panel A*\n(T-1152, 3 d, n=346)", atl_a["p1_pooled_r"], atl_a["p1_ci_lo"], atl_a["p1_ci_hi"], "#ff7f0e", "o"),
        ("Atlantic Dense BLE*\n(16 d, echo-veto, n=1,862)", atl_d["p1_pooled_r"], atl_d["p1_ci_lo"], atl_d["p1_ci_hi"], "#d62728", "o"),
        ("Atlantic Dense BLE*\n(drop top-2 d, n=1,254)", atl_d["drop_top2"]["pooled_r"], atl_d["drop_top2"]["ci_lo"], atl_d["drop_top2"]["ci_hi"], "#d62728", "o"),
        ("Atlantic Dense BLE*\n(future A, n=1,019)", atl_d["fwd_vs_fut"]["r_fut"], None, None, "#7f7f7f", "D"),
    ]
    ys = np.arange(len(items))[::-1]
    ax.axvline(0.0, color="black", lw=1.0, ls="-")
    ax.axvline(0.10, color="#888888", lw=1.0, ls="--", label="+0.10 gate")
    for y, (lbl, est, lo, hi, col, mk) in zip(ys, items):
        if lo is not None and hi is not None:
            ax.plot([lo, hi], [y, y], color=col, lw=2.2)
            ax.scatter([est], [y], color=col, s=48, marker=mk, zorder=4)
        else:
            ax.scatter([est], [y], color=col, s=46, marker=mk, zorder=4)
        tx = max(0.115, (hi if hi is not None else est) + 0.015)
        ax.text(tx, y, f"{est:+.3f}", va="center", fontsize=8)
    ax.set_yticks(ys)
    ax.set_yticklabels([x[0] for x in items], fontsize=7.8)
    ax.set_xlim(-0.12, 0.31)
    ax.set_xlabel("Partial r(Δ log ICI_A(m−1→m), Δ log ICI_B(m→m+1+guard) | B history)")
    ax.set_title("A. Corrected P1 Estimates (*reused ADEON; †no valid CI)", fontsize=9.6)
    ax.legend(loc="lower right", fontsize=7.5, frameon=False)
    ax.grid(axis="x", alpha=0.25)

    # Panel B: Per-date partial r vs n_rows (Atlantic Dense BLE + Gulf Stage 2 single active date)
    ax = axes[0, 1]
    ax.axhline(0.0, color="black", lw=1.0)
    ax.axhline(0.10, color="#888888", lw=1.0, ls="--", label="+0.10 gate")
    for dk, info in atl_d["per_date"].items():
        ax.scatter(info["n"], info["r"], color="#d62728", s=45, alpha=0.85, zorder=3)
    ax.scatter([], [], color="#d62728", s=45, label=f"Atlantic Dense BLE (eq-date {atl_d['p1_eq_date_r']:+.3f})")
    for dk, info in s2["combined"]["p1"]["per_date"].items():
        ax.scatter(info["n"], info["r"], color="#1f77b4", s=70, marker="s", zorder=4)
        ax.annotate(f"{dk.split(':')[1]} (n={info['n']})", (info["n"], info["r"]), textcoords="offset points", xytext=(-58, 7), fontsize=7.2, color="#1f77b4")
    ax.scatter([], [], color="#1f77b4", s=70, marker="s", label="Gulf Stage 2 (1 d ≥ 8 rows)")
    ax.set_xscale("log")
    ax.set_xlabel("Eligible (A, B, window) rows per station-date (log scale)")
    ax.set_ylabel("Within-date partial r")
    ax.set_ylim(-0.32, 0.36)
    ax.set_title("B. Per-Date Partial r (No Persistent Positive Effect)")
    ax.legend(loc="upper right", fontsize=7.5, frameon=True, framealpha=0.9, edgecolor="none")
    ax.grid(alpha=0.25)

    # Panel C: Circular-shift null distributions vs observed
    ax = axes[1, 0]
    xx = np.linspace(-0.24, 0.30, 400)
    for lbl, info, obs, col in [
        (f"Atlantic Dense BLE (p={atl_d['shift_null']['p_shift']:.3f}, ≤8.5 min)", atl_d["shift_null"], atl_d["p1_pooled_r"], "#d62728"),
        (f"Gulf Stage 2 (p={s2['combined']['shift_null']['p_shift']:.3f}, 77/102 <30 min*)", s2["combined"]["shift_null"], s2["combined"]["p1"]["pooled_r"], "#1f77b4"),
    ]:
        mu, sd = info["null_mean"], info["null_sd"]
        pdf = (1.0 / (sd * math.sqrt(2 * math.pi))) * np.exp(-0.5 * ((xx - mu) / sd) ** 2)
        ax.plot(xx, pdf, color=col, lw=2.0, label=lbl)
        ax.fill_between(xx, pdf, color=col, alpha=0.12)
        ax.axvline(obs, color=col, lw=1.8, ls=":", label=f"  obs r = {obs:+.3f}")
    ax.set_xlabel("Partial r under within-file circular shifts (999 perms; *strict ≥30m p=1.0)")
    ax.set_ylabel("Gaussian density fit to null")
    ax.set_title("C. Observed vs Within-Track Circular-Shift Null")
    ax.legend(loc="upper left", fontsize=7.0, frameon=False)
    ax.grid(alpha=0.25)

    # Panel D: SHRU channel-shift placebo collapse
    ax = axes[1, 1]
    plac_rows = []
    short_map = {
        "dev": "dev\nCanyon '18",
        "panel1_canyon2018": "P1\nCanyon '18",
        "panel2_canyon2019": "P2\nCanyon '19",
        "panel3_slope2019": "P3\nSlope '19",
        "panel4_slope2018": "P4\nSlope '18",
        "stage2_canyon2018": "S2\nCanyon '18",
    }
    for r in qc1 + qc2:
        if r.get("placebo"):
            tag = f"{short_map.get(r['panel'], r['panel'])}\n{r['date'][5:]}"
            pl = r["placebo"]
            plac_rows.append((tag, 100.0 * pl["ch3_collapse_frac"], 100.0 * pl["stagger_collapse_frac"], pl["ch3_passing_tracks"], pl["stagger_passing_tracks"]))
    xs = np.arange(len(plac_rows))
    w = 0.36
    b1 = ax.bar(xs - w / 2, [p[1] for p in plac_rows], width=w, color="#ff7f0e", label="Ch3 +1.037 s (~2×ICI periodic)")
    b2 = ax.bar(xs + w / 2, [p[2] for p in plac_rows], width=w, color="#2ca02c", label="Staggered [0.41, 1.20, 2.73] s")
    for rect, p in zip(b1, plac_rows):
        ax.text(rect.get_x() + rect.get_width() / 2, rect.get_height() + 0.5, f"{p[3]} trk", ha="center", va="bottom", fontsize=6.5, color="#b35900")
    for rect, p in zip(b2, plac_rows):
        ax.text(rect.get_x() + rect.get_width() / 2, rect.get_height() + 0.5, f"{p[4]} trk", ha="center", va="bottom", fontsize=6.5, color="#1a6b1a")
    ax.set_xticks(xs)
    ax.set_xticklabels([p[0] for p in plac_rows], fontsize=7.0)
    ax.set_ylim(82, 107.5)
    ax.set_ylabel("Coherent click collapse (%)")
    ax.set_title("D. SHRU Hardware/Association Placebos (All 6 Checks)")
    ax.legend(loc="upper center", ncol=2, fontsize=7.1, frameon=False)
    ax.grid(axis="y", alpha=0.25)

    out_path = HERE / "results.png"
    fig.savefig(out_path, dpi=150)
    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
