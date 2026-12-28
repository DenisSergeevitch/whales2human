"""Render 3-panel result chart for experiments/s09-poly-gaze/gaze-result.png."""
import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.8,
    "axes.titlesize": 10.9,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "figure.facecolor": "white",
    "axes.facecolor": "#fbfcfd",
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
})

C_BLUE = "#0072B2"
C_ORANGE = "#D55E00"
C_GREEN = "#009E73"
C_PURPLE = "#CC79A7"
C_GRAY = "#6b7280"
C_DARK = "#1f2937"


def main():
    res_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("experiments/s09-poly-gaze/results")
    out_png = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("experiments/s09-poly-gaze/gaze-result.png")
    sm = json.loads((res_dir / "summary.json").read_text())
    with open(res_dir / "nights.csv", newline="") as f:
        nt_rows = list(csv.DictReader(f))
    with open(res_dir / "events.csv", newline="") as f:
        ev_rows = list(csv.DictReader(f))

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.8, 5.1))
    fig.subplots_adjust(wspace=0.33, top=0.79)

    # Panel A: Primary, secondary, placebo, and circular-shift null summary
    def se_diff(rows, col):
        pos = np.array([float(r[col]) for r in rows if float(r["g_head"]) > 0], float)
        neg = np.array([float(r[col]) for r in rows if float(r["g_head"]) < 0], float)
        if len(pos) < 2 or len(neg) < 2:
            return np.nan, np.nan
        return float(pos.mean() - neg.mean()), float(np.hypot(pos.std(ddof=1) / np.sqrt(len(pos)), neg.std(ddof=1) / np.sqrt(len(neg))))

    d_hflf, se_hflf = se_diff(ev_rows, "d_hflf")
    d_slmf, se_slmf = se_diff(ev_rows, "d_slmf")
    d_pa, se_pa = se_diff([r for r in ev_rows if r["cue"] == "pause"], "d_slhf")
    d_re, se_re = se_diff([r for r in ev_rows if r["cue"] == "restart"], "d_slhf")

    labels_a = ["Primary\nD_SLHF", "Placebo\n(−30 s)", "Spreading-free\nD_HFLF", "Mid-band\nD_SLMF", "Pause\nonly", "Restart\nonly"]
    vals_a = [
        sm["D_slhf"],
        sm["D_placebo"],
        d_hflf,
        d_slmf,
        d_pa,
        d_re,
    ]
    lo_a = [
        sm["D_slhf"] - sm["ci95_slhf"][0],
        sm["D_placebo"] - sm["ci95_placebo"][0],
        1.96 * se_hflf,
        1.96 * se_slmf,
        1.96 * se_pa,
        1.96 * se_re,
    ]
    hi_a = [
        sm["ci95_slhf"][1] - sm["D_slhf"],
        sm["ci95_placebo"][1] - sm["D_placebo"],
        1.96 * se_hflf,
        1.96 * se_slmf,
        1.96 * se_pa,
        1.96 * se_re,
    ]
    cols_a = [C_ORANGE, C_GRAY, C_GREEN, C_BLUE, "#60a5fa", C_PURPLE]
    ya = np.arange(len(labels_a))
    ax1.axvline(0.0, color=C_DARK, lw=1.0, ls=":")
    if sm.get("null_p95") is not None:
        ax1.axvline(sm["null_p95"], color=C_ORANGE, lw=1.2, ls="--", alpha=0.75, label=f"999-shift p95 ({sm['null_p95']:+.2f} dB)")
        ax1.axvline(sm["null_median"], color=C_GRAY, lw=0.9, ls="-.", alpha=0.65, label=f"999-shift med ({sm['null_median']:+.2f} dB)")
    for i in range(len(labels_a)):
        if vals_a[i] is None or not np.isfinite(vals_a[i]):
            continue
        ax1.errorbar(vals_a[i], ya[i], xerr=[[lo_a[i]], [hi_a[i]]], fmt="o", color=cols_a[i], lw=2.2, ms=7.2, capsize=4.0)
    ax1.set_yticks(ya)
    ax1.set_yticklabels(labels_a, fontsize=8.4)
    ax1.set_ylim(6.35, -0.55)
    ax1.set_xlabel("D_gaze = mean(Δy | g>0) − mean(Δy | g<0) (dB)")
    ax1.set_title(f"A. Primary & Controls (p_shift={sm['p_shift']:.3f})")
    ax1.legend(loc="lower right", fontsize=7.2, frameon=True, facecolor="white", framealpha=0.95)
    ax1.grid(axis="y", visible=False)

    # Panel B: Night-by-night D_slhf and leave-one-night-out (nights with finite D_slhf)
    scorable = [r for r in nt_rows if r["D_slhf"] != ""]
    if scorable:
        ny = [r["night"][5:] + f"\n(n={r['n']})" for r in scorable]
        vd = [float(r["D_slhf"]) for r in scorable]
        vl = [float(r["lono_D_slhf"]) for r in scorable if r["lono_D_slhf"] != ""]
        yb = np.arange(len(ny))
        ax2.axvline(0.0, color=C_DARK, lw=1.0, ls=":")
        ax2.axvline(sm["D_slhf"], color=C_ORANGE, lw=1.2, ls="--", alpha=0.8, label=f"Overall ({sm['D_slhf']:+.2f} dB)")
        bars = ax2.barh(yb, vd, color=[C_GREEN if v > 0 else C_BLUE for v in vd], height=0.62, edgecolor="white", label="Night D_SLHF")
        if len(vl) == len(ny):
            ax2.scatter(vl, yb, color=C_DARK, marker="D", s=38, zorder=5, label="Leave-one-out")
        ax2.set_yticks(yb)
        ax2.set_yticklabels(ny, fontsize=8.2)
        ax2.invert_yaxis()
        ax2.set_xlabel("D_SLHF (dB)")
        ax2.set_title(f"B. Per-Night & Leave-One-Out ({len(scorable)} scorable)")
        ax2.legend(loc="best", fontsize=7.2, frameon=True, facecolor="white", framealpha=0.94)
        ax2.grid(axis="y", visible=False)
    else:
        ax2.text(0.5, 0.5, "No multi-sign nights", ha="center", va="center", transform=ax2.transAxes)

    # Panel C: Actual planted head-turn power on scored Test g_head & sd_slhf
    alphas = [0, 10, 15, 20, 30]
    cal_path = res_dir / "calibration.json"
    if cal_path.exists():
        cal = json.loads(cal_path.read_text())
        pw_pre = cal["power_by_slope"]["test_pre_dec11_no_b3"]
        pw_lo = cal["power_by_slope"]["test_pre_dec11_no_b3_ci_lo"]
        pw_dev = cal["power_by_slope"]["dev_with_b3"]
        s_pre = cal["degree_bounds"]["test_pre_dec11_no_b3"]["slope_db_per_deg"]
        s_lo = cal["degree_bounds"]["test_pre_dec11_no_b3_ci_lo"]["slope_db_per_deg"]
        s_dev = cal["degree_bounds"]["dev_with_b3"]["slope_db_per_deg"]
        ax3.plot(alphas, [pw_dev["100%_of_events"][str(a)] for a in alphas], "--", color=C_GRAY, lw=1.4, alpha=0.85,
                 label=f"Dev with-B3 ({s_dev:.3f}): 100% of events")
        ax3.plot(alphas, [pw_pre["100%_of_events"][str(a)] for a in alphas], "-^", color=C_GREEN, lw=2.3, ms=5.8,
                 label=f"Test no-B3 ({s_pre:.4f}): 100% of events")
        ax3.plot(alphas, [pw_lo["100%_of_events"][str(a)] for a in alphas], ":o", color=C_ORANGE, lw=1.9, ms=4.5,
                 label=f"Test CI-low ({s_lo:.4f}): 100% of events")
        ax3.plot(alphas, [pw_pre["50%_per_event"][str(a)] for a in alphas], "-s", color=C_BLUE, lw=2.0, ms=5.0,
                 label=f"Test no-B3 ({s_pre:.4f}): 50% chance/event")
        ax3.set_title(f"C. Power by Slope (n={sm['n_primary']}, sd={sm['sd_slhf']:.2f} dB)")
        ax3.set_ylim(-3, 150)
        leg_fs = 6.5
    else:
        p50 = [sm["power"]["50%"][str(a)] for a in alphas]
        p100 = [sm["power"]["100%"][str(a)] for a in alphas]
        ax3.plot(alphas, p50, "-s", color=C_BLUE, lw=2.2, ms=5.8, label="50% chance/event")
        ax3.plot(alphas, p100, "-^", color=C_GREEN, lw=2.3, ms=6.2, label="100% of events")
        ax3.set_title(f"C. Actual Power (n={sm['n_primary']}, sd={sm['sd_slhf']:.2f} dB)")
        ax3.set_ylim(-2, 132)
        leg_fs = 7.3
    ax3.axhline(80, color=C_DARK, lw=1.0, ls=":", label="80% target power")
    ax3.axhline(5, color=C_GRAY, lw=0.8, ls="--", alpha=0.55, label="5% false-positive line")
    ax3.set_xlabel("Planted Turn Toward Neighbor (deg)")
    ax3.set_ylabel("Detection Power at α = 0.05 (%)")
    ax3.set_yticks([0, 20, 40, 60, 80, 100])
    ax3.legend(loc="upper left", fontsize=leg_fs, frameon=True, facecolor="white", framealpha=0.95)

    fig.suptitle(
        f"S09 Cross-Cluster Broadband Acoustic Gaze — Verdict: {sm['verdict']}\n"
        f"({sm['files_used']} verified Test FLACs, {sm['n_nights']} nights, {sm['n_listener_tracks']} listener tracks, {sm['n_primary']} events; frozen plan b864ca336)",
        fontsize=11.4, fontweight="bold", y=0.98,
    )
    fig.savefig(out_png)
    plt.close(fig)
    print(f"Saved {out_png}")


if __name__ == "__main__":
    main()
