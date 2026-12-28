#!/usr/bin/env python3
"""Generate publication-grade 4-panel result figure for S2760C multi-site pilot-whale silence test.

Reads ONLY files under experiments/s2760c-multisite-pilot-silence/results/.
Usage:
  python3 -I experiments/s2760c-multisite-pilot-silence/make_chart.py \
    experiments/s2760c-multisite-pilot-silence/results \
    experiments/s2760c-multisite-pilot-silence/pilot-silence-result.png
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def read_rows(path: Path) -> list[dict]:
    with path.open(newline="") as fh:
        return list(csv.DictReader(fh))


def species_stats(rows: list[dict], seed: int = 12345) -> dict:
    by_sp = defaultdict(list)
    for r in rows:
        by_sp[r["species"]].append(r)
    out = {}
    for sp, srows in by_sp.items():
        oa = sum(float(r["o_aft"]) for r in srows)
        ea = sum(float(r["exp_aft"]) for r in srows)
        ob = sum(float(r["o_bef"]) for r in srows)
        eb = sum(float(r["exp_bef"]) for r in srows)
        dab = (1.0 - oa / ea) - (1.0 - ob / eb)
        wks = sorted({int(r["week"]) for r in srows})
        wi = {w: i for i, w in enumerate(wks)}
        G = np.zeros((len(wks), 4), float)
        for r in srows:
            G[wi[int(r["week"])]] += [
                float(r["o_aft"]), float(r["exp_aft"]),
                float(r["o_bef"]), float(r["exp_bef"]),
            ]
        rng = np.random.default_rng(seed)
        wd = rng.multinomial(len(wks), np.full(len(wks), 1.0 / len(wks)), size=4000) @ G
        with np.errstate(all="ignore"):
            bd = dab + 1.25 * (((1.0 - wd[:, 0] / wd[:, 1]) - (1.0 - wd[:, 2] / wd[:, 3])) - dab)
        lo, hi = [float(x) for x in np.nanpercentile(bd, [2.5, 97.5])]
        out[sp] = dict(
            n=len(srows), oa=oa, ea=ea, ob=ob, eb=eb,
            loss_a=1.0 - oa / ea, loss_b=1.0 - ob / eb,
            dab=dab, lo=lo, hi=hi,
        )
    return out


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: make_chart.py <results_dir> <out_png>")
    res_dir = Path(sys.argv[1])
    out_png = Path(sys.argv[2])

    summary = json.loads((res_dir / "summary.json").read_text())
    a1 = summary["arm1_beaked_direct_ab"]
    a2 = summary["arm2_sperm_direct_ab"]
    strata = read_rows(res_dir / "strata.csv")

    a1_p_sp = species_stats(read_rows(res_dir / "arm1_pilot.csv"), seed=12345)
    a3_sp = species_stats(read_rows(res_dir / "arm3_spatial.csv"), seed=12346)

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })

    fig, axes = plt.subplots(2, 2, figsize=(13.6, 8.9))
    fig.suptitle(
        "S2760C Multi-Site Pilot-Whale Silence Test (11 Atlantic HARPs, CC0 Zenodo 10017459)\n"
        "Pre-registered Verdict: FAILED — Arm 1 NO SILENCE ≥ 25% | Arm 2 NO SILENCE ≥ 15%",
        fontsize=12.5, fontweight="bold", y=0.975, color="#1f2937",
    )

    # ---- Panel A: Pre-registered Primary Results ----
    ax = axes[0, 0]
    items = [
        ("Arm 1: Beaked after Pilot\n(n = 11,654 · 8 sites)", a1["d_ab_pilot"], a1["ci95_pilot"], "#1d4ed8"),
        ("Arm 1: Pilot (weighted)\n(matched to dolphins)", a1["d_ab_pilot_w"], a1["ci95_pilot_w"], "#3b82f6"),
        ("Arm 1: Dolphin (weighted)\n(visitor control)", a1["d_ab_dolphin_w"], a1["ci95_dolphin_w"], "#0ea5e9"),
        ("Arm 3: Spatial Placebo\n(n = 7,268 · 50–150 km)", a1["d_ab_spatial"], a1["ci95_spatial"], "#64748b"),
        ("Arm 2: Sperm after Pilot\n(n = 5,706 · 11 sites)", a2["d_ab_pilot"], a2["ci95_pilot"], "#b91c1c"),
        ("Arm 2: Pilot (weighted)\n(matched to dolphins)", a2["d_ab_pilot_w"], a2["ci95_pilot_w"], "#dc2626"),
        ("Arm 2: Dolphin (weighted)\n(visitor control)", a2["d_ab_dolphin_w"], a2["ci95_dolphin_w"], "#f97316"),
    ]
    ys = np.arange(len(items))[::-1]
    ax.axvspan(-0.25, 0.25, color="#dbeafe", alpha=0.35, zorder=0, label="Arm 1 bound (±0.25)")
    ax.axvspan(-0.15, 0.15, color="#fee2e2", alpha=0.35, zorder=0, label="Arm 2 bound (±0.15)")
    ax.axvline(0.0, color="#111827", lw=1.0, ls="-", zorder=1)
    ax.axhline(2.5, color="#cbd5e1", lw=0.8, ls="--", zorder=1)

    for y, (lbl, val, ci, col) in zip(ys, items):
        ax.plot([ci[0], ci[1]], [y, y], color=col, lw=2.3, solid_capstyle="round", zorder=3)
        ax.scatter([val], [y], color=col, s=55, zorder=4, edgecolor="white", linewidth=0.7)
        tx = ci[1] + 0.012
        ax.text(tx, y, f"{val*100:+.1f}%", va="center", ha="left", fontsize=7.8, color="#1f2937")

    ax.set_yticks(ys)
    ax.set_yticklabels([x[0] for x in items], fontsize=8)
    ax.set_xlim(-0.33, 0.30)
    ax.set_xlabel("Direct After − Before silence shift Δ_AB (fraction; >0 = quieter after)")
    ax.set_title("A. Pre-registered primary results (1.25× stretched 95% CI)", fontweight="bold", loc="left", fontsize=10.2)
    ax.legend(loc="lower left", fontsize=7.2, frameon=True, facecolor="white", framealpha=0.85)
    ax.grid(axis="x", color="#e5e7eb", lw=0.6)

    # ---- Panel B: Post-hoc Arm 1 species breakdown ----
    ax = axes[0, 1]
    sp_order = ["Cuvier", "True", "Sowerby", "Blainville", "Gervais"]
    ys2 = np.arange(len(sp_order))[::-1]
    ax.axvline(0.0, color="#111827", lw=1.0, zorder=1)
    ax.axvspan(-0.25, 0.25, color="#f1f5f9", alpha=0.8, zorder=0)

    off_p, off_s = 0.14, -0.14
    for y, sp in zip(ys2, sp_order):
        d_p = a1_p_sp[sp]
        d_s = a3_sp[sp]
        col_p = "#0f766e" if sp == "Cuvier" else "#1d4ed8"
        ax.plot([d_p["lo"], d_p["hi"]], [y + off_p, y + off_p], color=col_p, lw=2.3, solid_capstyle="round", zorder=3)
        ax.scatter([d_p["dab"]], [y + off_p], color=col_p, s=55, zorder=4, edgecolor="white", linewidth=0.7,
                   label="Own site (Pilot)" if sp == "Sowerby" else None)
        ax.plot([d_s["lo"], d_s["hi"]], [y + off_s, y + off_s], color="#64748b", lw=1.8, ls="--", zorder=2)
        ax.scatter([d_s["dab"]], [y + off_s], color="#64748b", s=40, marker="s", zorder=4, edgecolor="white", linewidth=0.6,
                   label="Spatial placebo" if sp == "Sowerby" else None)
        ax.text(d_p["hi"] + 0.05, y + off_p, f"{d_p['dab']*100:+.1f}% (n={d_p['n']:,})",
                va="center", ha="left", fontsize=7.5, color=col_p,
                fontweight="bold" if sp == "Cuvier" else "normal",
                bbox=dict(boxstyle="square,pad=0.08", facecolor="white", edgecolor="none", alpha=0.85))

    ax.set_yticks(ys2)
    ax.set_yticklabels([
        "Cuvier* (7/7 > 0)" if sp == "Cuvier" else sp for sp in sp_order
    ], fontsize=8.5)
    ax.set_xlim(-2.45, 1.25)
    ax.set_xlabel("Direct After − Before Δ_AB (stretched 95% CI)")
    ax.set_title("B. Post-hoc Arm 1 species breakdown", fontweight="bold", loc="left", fontsize=10.2)
    ax.legend(loc="lower left", fontsize=7.5, frameon=True, facecolor="white", framealpha=0.85)
    ax.grid(axis="x", color="#e5e7eb", lw=0.6)
    ax.text(0.015, 0.96, "*Exploratory (not a discovery):\n  Cuvier CI crosses 0 [−6.6%, +39.8%];\n  Gervais (n=216) drags pooled Arm 1 down.",
            transform=ax.transAxes, va="top", ha="left", fontsize=7.0, color="#0f766e",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#f0fdfa", edgecolor="#99f6e4", lw=0.7))

    # ---- Panel C: Arm 2 Sperm Whales by Site (North -> South) ----
    ax = axes[1, 0]
    sperm_rows = [r for r in strata if r["arm"] == "arm2_sperm"]
    # strata.csv already ordered HZ..JAX (North to South)
    ys3 = np.arange(len(sperm_rows))[::-1]
    vals = [float(r["d_ab_pilot"]) for r in sperm_rows]
    ns = [int(r["n_ab_pilot"]) for r in sperm_rows]
    sites = [r["site"] for r in sperm_rows]
    colors = ["#b91c1c" if v < 0 else "#94a3b8" for v in vals]

    ax.axvspan(a2["ci95_pilot"][0], a2["ci95_pilot"][1], color="#fee2e2", alpha=0.6, zorder=0,
               label=f"Pooled 95% CI [{a2['ci95_pilot'][0]*100:+.2f}%, {a2['ci95_pilot'][1]*100:+.2f}%]")
    ax.axvline(a2["d_ab_pilot"], color="#991b1b", lw=1.4, ls="--", zorder=2,
               label=f"Pooled = {a2['d_ab_pilot']*100:+.1f}%")
    ax.axvline(0.0, color="#111827", lw=1.0, zorder=2)

    for y, v, n, col in zip(ys3, vals, ns, colors):
        ax.barh(y, v, height=0.62, color=col, alpha=0.85, zorder=3)
        if v >= 0:
            ax.text(v + 0.025, y, f"{v*100:+.1f}% (n={n:,})", va="center", ha="left", fontsize=7.2, color="#1f2937")
        else:
            ax.text(v - 0.025, y, f"{v*100:+.1f}% (n={n:,})", va="center", ha="right", fontsize=7.2, color="#1f2937")

    ax.set_yticks(ys3)
    ax.set_yticklabels(sites, fontsize=8)
    ax.set_xlim(-0.88, 1.62)
    ax.set_xlabel("Site Δ_AB after pilot-whale visits (11/11 leave-one-site-out < 0)")
    ax.set_title("C. Arm 2 Atlantic sperm whales by site (north → south)", fontweight="bold", loc="left", fontsize=10.2)
    ax.legend(loc="lower right", fontsize=7.4, frameon=True, facecolor="white", framealpha=0.85)
    ax.grid(axis="x", color="#e5e7eb", lw=0.6)

    # ---- Panel D: Before vs After Component Decomposition ----
    ax = axes[1, 1]
    cuv_p = a1_p_sp["Cuvier"]
    groups = [
        ("T-2769 ref\nCuvier@HAT\n(matched)", 9.5, 23.8),
        ("Cuvier\nnon-HAT*\n(n=3,845)", cuv_p["loss_b"] * 100.0, cuv_p["loss_a"] * 100.0),
        ("Arm 1\nAll beaked\n(n=11,654)", a1["loss_before_pilot"] * 100.0, a1["loss_after_pilot"] * 100.0),
        ("Arm 3\nSpatial plc\n(n=7,268)", 14.5, 5.0),
        ("Arm 2\nSperm\n(n=5,706)", a2["loss_before_pilot"] * 100.0, a2["loss_after_pilot"] * 100.0),
    ]
    # Compute exact Arm 3 loss_before and loss_after from arm3_spatial.csv
    a3_rows = read_rows(res_dir / "arm3_spatial.csv")
    oa3 = sum(float(r["o_aft"]) for r in a3_rows)
    ea3 = sum(float(r["exp_aft"]) for r in a3_rows)
    ob3 = sum(float(r["o_bef"]) for r in a3_rows)
    eb3 = sum(float(r["exp_bef"]) for r in a3_rows)
    groups[3] = (
        "Arm 3\nSpatial plc\n(n=7,268)",
        (1.0 - ob3 / eb3) * 100.0,
        (1.0 - oa3 / ea3) * 100.0,
    )

    x = np.arange(len(groups))
    w = 0.35
    bef_vals = [g[1] for g in groups]
    aft_vals = [g[2] for g in groups]

    b1 = ax.bar(x - w / 2, bef_vals, width=w, color="#94a3b8", label="Before (−75 to −15 min)", zorder=3)
    b2 = ax.bar(x + w / 2, aft_vals, width=w, color="#2563eb", label="After (+15 to +75 min)", zorder=3)
    ax.axhline(0.0, color="#111827", lw=1.0, zorder=2)

    for bars in (b1, b2):
        for rect in bars:
            h = rect.get_height()
            va = "bottom" if h >= 0 else "top"
            dy = 0.7 if h >= 0 else -0.7
            ax.text(rect.get_x() + rect.get_width() / 2, h + dy, f"{h:+.1f}%",
                    ha="center", va=va, fontsize=7.0, color="#1f2937")

    ax.set_xticks(x)
    ax.set_xticklabels([g[0] for g in groups], fontsize=7.8)
    ax.set_ylim(-7.5, 41)
    ax.set_ylabel("Missing whale bins vs clock-matched baseline (%)")
    ax.set_title("D. Before vs After missingness (>0% = quieter)", fontweight="bold", loc="left", fontsize=10.2)
    ax.legend(loc="upper right", fontsize=7.5, frameon=True, facecolor="white", framealpha=0.85)
    ax.grid(axis="y", color="#e5e7eb", lw=0.6)

    fig.text(
        0.5, 0.012,
        "Source: Cohen et al. (2023) Zenodo 10017459 / Dryad D1WS32 (CC0 1.0). "
        "T-2769 ref values from theories/current/quiet-for-pilot-whales.md (matched-before method, HAT excluded from Arm 1 & Arm 3).",
        ha="center", fontsize=7.6, color="#4b5563",
    )
    fig.tight_layout(rect=[0, 0.03, 1, 0.935])
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=180)
    plt.close(fig)
    print(f"Wrote {out_png}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
