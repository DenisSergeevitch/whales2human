#!/usr/bin/env python3
"""Generate publication-grade 3-panel summary figure for postcoda-departures."""
import csv, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent


def main():
    effort = list(csv.DictReader(open(HERE / "effort.csv")))
    anchors = list(csv.DictReader(open(HERE / "anchors.csv")))
    deps = [r for r in csv.DictReader(open(HERE / "departures.csv")) if r["turned"] == ""]
    moms = [r for r in csv.DictReader(open(HERE / "moments.csv")) if r["turned"] == "" and r["whole"] == "1"]

    fig = plt.figure(figsize=(15.5, 4.8), dpi=160)
    gs = fig.add_gridspec(1, 3, width_ratios=[1.15, 1.25, 1.25], wspace=0.30)

    # --- Panel A: Cross-sea 6-12 min rate comparison ---
    ax = fig.add_subplot(gs[0, 0])
    labels = ["Gulf T-2886\n(exploratory\nN=87)", "PHR-B T-2994\n(mended\nN=35)", "This test\n(all moments\nN=16)", "This test\n(since ±3m\nN=16)"]
    obs_rates = [16 / 87, 6 / 35, 2 / 16, 2 / 16]
    exp_rates = [6.27 / 87, 1.77 / 35, 0.93 / 16, 1.57 / 16]
    x = np.arange(len(labels))
    w = 0.34
    b1 = ax.bar(x - w / 2, obs_rates, w, color="#d95f02", label="After coda (6–12 min)")
    b2 = ax.bar(x + w / 2, exp_rates, w, color="#7570b3", alpha=0.85, label="Expected control")
    ratios = ["16 vs 6.3\n(2.55×)", "6 vs 1.8\n(3.40×)", "2 vs 0.93\n(2.14×)", "2 vs 1.57\n(1.27×)"]
    for i, txt in enumerate(ratios):
        ax.text(x[i], max(obs_rates[i], exp_rates[i]) + 0.009, txt, ha="center", va="bottom", fontsize=7.8)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("Departures per encounter (6–12 min)", fontsize=9)
    ax.set_ylim(0, 0.255)
    ax.set_title("A. Cross-sea 6–12 min departures", loc="left", fontsize=10.5, fontweight="bold")
    ax.legend(frameon=False, fontsize=7.8, loc="upper right")
    ax.grid(axis="y", alpha=0.25)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # --- Panel B: Minute-by-minute forward departures across [-68, +72] min ---
    ax2 = fig.add_subplot(gs[0, 1])
    ts_min = np.array([float(r["s_after_call"]) / 60.0 for r in deps])
    oceans = [r["ocean"] for r in deps]
    bins = np.arange(-66, 73, 6)
    pac = ts_min[[i for i, o in enumerate(oceans) if o == "Pacific"]]
    atl = ts_min[[i for i, o in enumerate(oceans) if o == "Atlantic"]]
    ax2.axvspan(6, 12, color="#fd8d3c", alpha=0.28, label="Primary window (6–12 min)")
    ax2.hist([pac, atl], bins=bins, stacked=True, color=["#1f78b4", "#33a02c"], edgecolor="white", lw=0.6, label=["Pacific (N=14)", "Atlantic (N=2)"])
    ax2.axvline(0, color="#222222", ls="--", lw=1.0, label="Anchor coda (0 min)")
    ax2.annotate("hawaii_k_28 (+8.3m)\nkauai_a_02 (+7.0m)", xy=(9, 2.04), xytext=(15, 3.45),
                 arrowprops=dict(arrowstyle="->", color="#c44e00", lw=1.0), fontsize=7.6, color="#8c2d04")
    ax2.annotate("wat_bp_02\n(+3.6m, +5.3m)", xy=(3.0, 2.04), xytext=(-44, 2.65),
                 arrowprops=dict(arrowstyle="->", color="#238b45", lw=1.0), fontsize=7.6, color="#005a32")
    ax2.set_xlim(-66, 72)
    ax2.set_ylim(0, 4.35)
    ax2.set_yticks(range(0, 5))
    ax2.set_xlabel("Minutes from anchor coda (6-min bins)", fontsize=9)
    ax2.set_ylabel("Automated surface departures", fontsize=9)
    ax2.set_title("B. All 19 forward departures (16 encounters)", loc="left", fontsize=10.5, fontweight="bold")
    ax2.legend(frameon=False, fontsize=7.5, loc="upper left")
    ax2.grid(axis="y", alpha=0.25)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    # --- Panel C: Exhaustive 22-deployment continuous 200 kHz archive yield ---
    ax3 = fig.add_subplot(gs[0, 2])
    ver_by_dep = {}
    for a in anchors:
        ver_by_dep[a["deployment"]] = ver_by_dep.get(a["deployment"], 0) + 1
    cum_files = np.cumsum([int(r["total_files"]) for r in effort]) / 1000.0
    cum_ver = np.cumsum([ver_by_dep.get(r["deployment"], 0) for r in effort])
    ax3.step(cum_files, cum_ver, where="post", color="#1f78b4", lw=2.2, label="Verified whole encounters")
    ax3.scatter(cum_files, cum_ver, s=18, color="#1f78b4", zorder=4)
    ax3.axhline(40, color="#cb181d", ls="--", lw=1.3, label="Pre-registered N = 40 bar")
    ax3.fill_between([0, cum_files[-1] * 1.03], 0, 40, color="#fee5d9", alpha=0.25)
    # Mark Atlantic/Pacific transition (after deployment 5)
    ax3.axvline(cum_files[4], color="#666666", ls=":", lw=1.0)
    ax3.text(cum_files[4] * 0.5, 29, "Atlantic\n(5 deps:\n2 enc)", ha="center", fontsize=7.5, color="#444444")
    ax3.text(cum_files[4] + (cum_files[-1] - cum_files[4]) * 0.52, 23, "Pacific PIPAN_200\n(17 continuous deps:\n+14 enc -> 16 total)", ha="center", fontsize=7.5, color="#444444")
    ax3.annotate(f"22/22 scanned\n({cum_files[-1]:.1f}k files -> N=16)", xy=(cum_files[-1], cum_ver[-1]),
                 xytext=(cum_files[-1] * 0.44, 6.5),
                 arrowprops=dict(arrowstyle="->", color="#1f78b4", lw=1.0), fontsize=7.8, fontweight="bold", color="#08519c")
    ax3.set_xlim(0, cum_files[-1] * 1.04)
    ax3.set_ylim(0, 48)
    ax3.set_xlabel("Cumulative 200 kHz files indexed across 22 deployments (thousands)", fontsize=8.5)
    ax3.set_ylabel("Cumulative verified encounters", fontsize=9)
    ax3.set_title("C. 22-deployment scan yield (N=16 < 40)", loc="left", fontsize=10.5, fontweight="bold")
    ax3.legend(frameon=False, fontsize=7.8, loc="upper right")
    ax3.grid(alpha=0.25)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)

    out = HERE / "figure.png"
    plt.savefig(out, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
