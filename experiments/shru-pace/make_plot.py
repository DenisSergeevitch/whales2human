#!/usr/bin/env python3
"""Generate experiments/shru-pace/results.png summarizing Stage 1, Stage 2 Gulf SHRU,
and Atlantic cross-ocean dense BLE results (read-only over committed JSON/CSV outputs).
"""
from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def qr_partial_r(x: np.ndarray, y: np.ndarray, Z: np.ndarray) -> float:
    if len(x) < Z.shape[1] + 3:
        return float("nan")
    Q, _ = np.linalg.qr(Z, mode="reduced")
    rx = x - Q @ (Q.T @ x)
    ry = y - Q @ (Q.T @ y)
    den = math.sqrt(float(np.dot(rx, rx) * np.dot(ry, ry)))
    return float(np.dot(rx, ry) / den) if den > 1e-24 else float("nan")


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
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.2), constrained_layout=True)
    fig.suptitle(
        "T-2634 · Does Whale A's Click-Pace Change Predict Whale B's Next Pace?",
        fontsize=12, fontweight="bold",
    )

    # Panel A: Forest plot of P1 partial r and 95% cluster-bootstrap CIs
    ax = axes[0, 0]
    items = [
        ("Gulf Stage 2\n(Canyon '18, 3 d, n=134)", s2["combined"]["p1"]["pooled_r"], s2["combined"]["p1"]["ci_lo"], s2["combined"]["p1"]["ci_hi"], "#1f77b4"),
        ("Gulf Stage 2\n(time-rev, n=103)", s2["combined"]["p1_time_reversal"]["r_rev"], None, None, "#7f7f7f"),
        ("Gulf Stage 2\n(other-date decoy, n=46)", s2["combined"]["other_date_decoy"]["p1_pooled_r"], None, None, "#9467bd"),
        ("Gulf Stage 2\n(sin θ ≤ 0, n=14)", s2["combined"]["sens_neg_el_only"]["pooled_r"], None, None, "#2ca02c"),
        ("Atlantic Panel A*\n(T-1152, 3 d, n=447)", atl_a["p1_pooled_r"], atl_a["p1_ci_lo"], atl_a["p1_ci_hi"], "#ff7f0e"),
        ("Atlantic Dense BLE*\n(16 d, echo-veto, n=2,507)", atl_d["p1_pooled_r"], atl_d["p1_ci_lo"], atl_d["p1_ci_hi"], "#d62728"),
        ("Atlantic Dense BLE*\n(drop top-2 d, n=1,720)", atl_d["drop_top2"]["pooled_r"], atl_d["drop_top2"]["ci_lo"], atl_d["drop_top2"]["ci_hi"], "#d62728"),
        ("Atlantic Dense BLE*\n(fwd vs fut A: fut shown)", atl_d["fwd_vs_fut"]["r_fut"], None, None, "#7f7f7f"),
    ]
    ys = np.arange(len(items))[::-1]
    ax.axvline(0.0, color="black", lw=1.0, ls="-")
    ax.axvline(0.10, color="#888888", lw=1.0, ls="--", label="+0.10 gate")
    for y, (lbl, est, lo, hi, col) in zip(ys, items):
        if lo is not None and hi is not None:
            ax.plot([lo, hi], [y, y], color=col, lw=2.2)
            ax.scatter([est], [y], color=col, s=48, zorder=4)
        else:
            ax.scatter([est], [y], color=col, s=44, marker="D", zorder=4)
        ax.text(max(0.11, (hi if hi is not None else est) + 0.015), y, f"{est:+.3f}", va="center", fontsize=8)
    ax.set_yticks(ys)
    ax.set_yticklabels([x[0] for x in items], fontsize=8)
    ax.set_xlim(-0.24, 0.22)
    ax.set_xlabel("Partial r(Δ log ICI_A(t−1→t), Δ log ICI_B(t→t+1) | B history)")
    ax.set_title("A. Primary P1 Estimates & Controls (*reused ADEON)")
    ax.legend(loc="lower left", fontsize=8, frameon=False)
    ax.grid(axis="x", alpha=0.25)

    # Panel B: Per-date partial r vs n_rows (Atlantic Dense BLE + Gulf Stage 2)
    ax = axes[0, 1]
    ax.axhline(0.0, color="black", lw=1.0)
    ax.axhline(0.10, color="#888888", lw=1.0, ls="--", label="+0.10 gate")
    for dk, info in atl_d["per_date"].items():
        ax.scatter(info["n"], info["r"], color="#d62728", s=45, alpha=0.85, zorder=3)
    ax.scatter([], [], color="#d62728", s=45, label=f"Atlantic Dense BLE (13 d ≥ 8, eq-date {atl_d['p1_eq_date_r']:+.3f})")
    for dk, info in s2["combined"]["p1"]["per_date"].items():
        ax.scatter(info["n"], info["r"], color="#1f77b4", s=65, marker="s", zorder=4)
        off = (4, -11) if info["r"] < 0 else (4, 5)
        ax.annotate(dk.split(":")[1], (info["n"], info["r"]), textcoords="offset points", xytext=off, fontsize=7, color="#1f77b4")
    ax.scatter([], [], color="#1f77b4", s=65, marker="s", label=f"Gulf Stage 2 (2 d ≥ 8, eq-date {s2['combined']['p1']['eq_date_r']:+.3f})")
    ax.set_xscale("log")
    ax.set_xlabel("Eligible (A, B, window) rows per station-date (log scale)")
    ax.set_ylabel("Within-date partial r")
    ax.set_ylim(-0.28, 0.36)
    ax.set_title("B. Per-Date Partial r (No Persistent Positive Effect)")
    ax.legend(loc="upper right", fontsize=7.5, frameon=True, framealpha=0.88, edgecolor="none")
    ax.grid(alpha=0.25)

    # Panel C: Circular-shift null distributions vs observed (summary normal approx + obs marker)
    ax = axes[1, 0]
    xx = np.linspace(-0.28, 0.28, 400)
    for lbl, info, obs, col in [
        (f"Atlantic Dense BLE (p_shift={atl_d['shift_null']['p_shift']:.3f})", atl_d["shift_null"], atl_d["p1_pooled_r"], "#d62728"),
        (f"Gulf Stage 2 (p_shift={s2['combined']['shift_null']['p_shift']:.3f})", s2["combined"]["shift_null"], s2["combined"]["p1"]["pooled_r"], "#1f77b4"),
    ]:
        mu, sd = info["null_mean"], info["null_sd"]
        pdf = (1.0 / (sd * math.sqrt(2 * math.pi))) * np.exp(-0.5 * ((xx - mu) / sd) ** 2)
        ax.plot(xx, pdf, color=col, lw=2.0, label=f"{lbl} null N({mu:+.3f}, {sd:.3f})")
        ax.fill_between(xx, pdf, color=col, alpha=0.12)
        ax.axvline(obs, color=col, lw=1.8, ls=":", label=f"  observed r = {obs:+.3f}")
    ax.set_xlabel("Partial r under within-file circular shifts (999 perms)")
    ax.set_ylabel("Gaussian density fit to null")
    ax.set_title("C. Observed vs Within-File Circular-Shift Null")
    ax.legend(loc="upper left", fontsize=7.2, frameon=False)
    ax.grid(alpha=0.25)

    # Panel D: SHRU channel-shift placebo collapse (periodic Ch3 +1.037 s vs staggered non-periodic)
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
