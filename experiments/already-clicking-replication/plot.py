"""Generate 3-panel summary figure for T-3944 replication and directional masking test.

Usage (from repository root):
    python3 experiments/already-clicking-replication/plot.py experiments/already-clicking-replication/results experiments/already-clicking-replication/replication_and_masking.png
"""
import json
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main():
    res_dir = pathlib.Path(sys.argv[1])
    out_png = pathlib.Path(sys.argv[2])
    s = json.loads((res_dir / "summary.json").read_text())
    ble = s["BLE2019-705"]
    sav = s["SAV2018-509"]

    plt.rcParams.update({"font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.3), dpi=180)

    # Panel A: Cross-recorder replication & table-only rule
    ax = axes[0]
    labels = ["BLE2018-384\n(T-3944 even)", "BLE2019-705\n(new yr/unit)", "SAV2018-509\n(330 km N)"]
    x = np.arange(3)
    w = 0.28
    adj_vals = [48.0, 100 * ble["subsets"]["all"]["adj1216"], 100 * sav["subsets"]["all"]["adj1216"]]
    adj_lo = [48.0 - 41.0, 100 * (ble["subsets"]["all"]["adj1216"] - ble["subsets"]["all"]["adj1216_ci"][0]), 100 * (sav["subsets"]["all"]["adj1216"] - sav["subsets"]["all"]["adj1216_ci"][0])]
    adj_hi = [54.0 - 48.0, 100 * (ble["subsets"]["all"]["adj1216_ci"][1] - ble["subsets"]["all"]["adj1216"]), 100 * (sav["subsets"]["all"]["adj1216_ci"][1] - sav["subsets"]["all"]["adj1216"])]

    rule_vals = [26.0, 100 * ble["subsets"]["rule_all"]["raw"], 100 * sav["subsets"]["rule_all"]["raw"]]
    rule_lo = [26.0 - 17.0, 100 * (ble["subsets"]["rule_all"]["raw"] - ble["subsets"]["rule_all"]["raw_ci"][0]), 100 * (sav["subsets"]["rule_all"]["raw"] - sav["subsets"]["rule_all"]["raw_ci"][0])]
    rule_hi = [32.0 - 26.0, 100 * (ble["subsets"]["rule_all"]["raw_ci"][1] - ble["subsets"]["rule_all"]["raw"]), 100 * (sav["subsets"]["rule_all"]["raw_ci"][1] - sav["subsets"]["rule_all"]["raw"])]

    ax.bar(x - w / 2, adj_vals, width=w, color="#2b6cb0", label="All (12–16° bg-adj)", yerr=[adj_lo, adj_hi], capsize=3, error_kw={"lw": 1.1})
    ax.bar(x + w / 2, rule_vals, width=w, color="#dd6b20", label="Rule: ≥18 dB & b60=0", yerr=[rule_lo, rule_hi], capsize=3, error_kw={"lw": 1.1})
    ax.axhline(35, color="#dd6b20", ls="--", lw=1, alpha=0.65)
    ax.text(0.49, 36.8, "35% cap", color="#dd6b20", fontsize=8, ha="center")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.5)
    ax.set_ylim(0, 82)
    ax.set_ylabel("Beginnings with faint train before (%)")
    ax.set_title("A. Replication & cross-site transfer", fontweight="bold", pad=8)
    ax.legend(frameon=False, fontsize=8, loc="upper left")

    # Panel B: Unconfounded paired angular masking curve (BLE2019-705)
    ax = axes[1]
    deltas = [15, 20, 30, 60, 90]
    m = ble["p5a"]["curve"]
    y58 = [100 * m["5.8"][str(d)]["found_rate"] for d in deltas]
    y28 = [100 * m["2.8"][str(d)]["found_rate"] for d in deltas]
    y00 = [100 * m["none"][str(d)]["found_rate"] for d in deltas]
    y58_pull = [100 * m["5.8"][str(d)]["n_off_pulled"] / m["5.8"][str(d)]["n"] for d in deltas]

    ax.plot(deltas, y58, "o-", color="#2b6cb0", lw=2, label="Planted 5.8 dB found")
    ax.plot(deltas, y28, "s-", color="#38a169", lw=2, label="Planted 2.8 dB found")
    ax.plot(deltas, y00, "^--", color="#718096", lw=1.4, label="Nothing planted (ctrl)")
    ax.bar(deltas, y58_pull, width=4.0, color="#e53e3e", alpha=0.35, label="5.8 dB off > 5° (unsigned)")
    ax.annotate("−30.4 pp (n=115: 68 vs 103)\n41/47 misses off > 5°", xy=(15, y58[0]), xytext=(26, 68),
                arrowprops=dict(arrowstyle="->", color="#c53030", lw=1.1), fontsize=7.6, color="#c53030", fontweight="bold")
    ax.set_xticks(deltas)
    ax.set_xticklabels([f"{d}°" for d in deltas])
    ax.set_xlim(10, 96)
    ax.set_ylim(0, 102)
    ax.set_xlabel("Angle from active companion whale")
    ax.set_ylabel("Detection / failure rate (%)")
    ax.set_title("B. Directional masking (BLE2019-705)", fontweight="bold", pad=8)
    ax.legend(frameon=False, fontsize=7.5, loc="center right", bbox_to_anchor=(1.0, 0.50))

    # Panel C: Companion-minus-solo gap decomposition (BLE2019-705, no-noise)
    ax = axes[2]
    p5b = ble["p5b"]
    p5a = ble["p5a"]
    steps_lbl = [
        "Raw\n(comp − solo)",
        "Loudness-\nstandardized",
        "Loudness +\nmasking adj.",
        "Far comp ≥45°\n(loud-std)",
    ]
    pts = [
        100 * p5b["raw_diff"],
        100 * p5b["loud_std_diff"],
        100 * p5a["p_lstd_diff"],
        100 * p5b["far_comp_loud_std_diff"],
    ]
    cis = [
        (100 * p5b["raw_diff_ci"][0], 100 * p5b["raw_diff_ci"][1]),
        (100 * p5b["loud_std_ci"][0], 100 * p5b["loud_std_ci"][1]),
        (100 * p5a["p_lstd_diff_ci"][0], 100 * p5a["p_lstd_diff_ci"][1]),
        (100 * p5b["far_comp_loud_std_ci"][0], 100 * p5b["far_comp_loud_std_ci"][1]),
    ]
    y_pos = np.arange(len(steps_lbl))[::-1]
    colors = ["#c53030", "#dd6b20", "#2b6cb0", "#2f855a"]
    ax.axvline(0, color="black", lw=1, ls="--", alpha=0.7)
    for yp, pt, (lo, hi), col in zip(y_pos, pts, cis, colors):
        ax.errorbar(pt, yp, xerr=[[pt - lo], [hi - pt]], fmt="o", color=col, capsize=4, lw=1.8, ms=6)
        ax.text(pt, yp + 0.16, f"{pt:+.1f} pp", ha="center", va="bottom", fontsize=8.2, color=col, fontweight="bold")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(steps_lbl, fontsize=8.5)
    ax.set_xlim(-42, 22)
    ax.set_ylim(-0.6, 3.7)
    ax.set_xlabel("Companion − solo faint-train gap (pp, 95% weekly CI)")
    ax.set_title("C. Decomposition of companion gap", fontweight="bold", pad=8)

    fig.tight_layout(pad=1.3)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=180)
    print(f"Saved {out_png}")


if __name__ == "__main__":
    main()
