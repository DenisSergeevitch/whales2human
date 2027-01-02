#!/usr/bin/env python3
"""
Score whether whale A's just-completed coda tempo (Duration, mean_ICI) predicts
whale B's reply latency in S01 Dominica dialogues (sperm-whale-dialogues.csv),
beyond B's own prior rhythm/elapsed time and beyond A's next (unheard) coda.

Follows the frozen plan in experiments/coda-tempo-reply-latency/plan.md.
Usage:
    python3 -I experiments/coda-tempo-reply-latency/score.py \
        --dialogues /path/to/sperm-whale-dialogues.csv \
        --coda-pairs tools/coda-pairs.csv
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

EXPECTED_SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DOUBLE_CLICK_LINES = {110, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219}
LINE_3514 = 3514
MISSING_CLICK_LINES = {52, 129}
DEV_DAY_CODES = {"sw061", "sw078", "sw085", "sw090", "sw106", "sw114", "sw119"}
SEED = 20270102
N_PERM = 2000
N_BOOT = 10000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_second_views(coda_pairs_path: Path) -> set[int]:
    """Replicate tools/coda_pairs.second('dialogues') directly from coda-pairs.csv."""
    second_lines: set[int] = set()
    with coda_pairs_path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["table"] != "dialogues":
                continue
            line_a = int(row["line"])
            line_b = int(row["other_line"])
            ct = row.get("click_twice", "").strip()
            if ct == "first":
                second_lines.add(line_a)
            else:
                second_lines.add(line_b)
    return second_lines


def load_dialogues(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for line_no, raw in enumerate(reader, start=2):
            rec = raw["REC"].strip()
            day_code = rec[:5]
            tag = rec[:6]
            whale = raw["Whale"].strip()
            tsto = float(raw["TsTo"])
            dur = float(raw["Duration"])
            n_clicks = int(float(raw["nClicks"]))
            icis = []
            for k in range(1, 29):
                v = raw.get(f"ICI{k}", "").strip()
                if v:
                    fv = float(v)
                    if fv > 0.0:
                        icis.append(fv)

            if line_no == LINE_3514:
                n_clicks_clean = 5
                dur_clean = dur  # file Duration is sum of first 4 ICIs
            elif line_no in DOUBLE_CLICK_LINES:
                valid_icis = [x for x in icis if x >= 0.001]
                n_clicks_clean = len(valid_icis) + 1
                dur_clean = sum(valid_icis)
            else:
                n_clicks_clean = n_clicks
                dur_clean = dur

            mean_ici = (dur_clean / (n_clicks_clean - 1)) if (n_clicks_clean >= 2 and dur_clean > 0) else 0.0
            rows.append(
                {
                    "line": line_no,
                    "rec": rec,
                    "day": day_code,
                    "tag": tag,
                    "whale": whale,
                    "tsto": tsto,
                    "dur": dur_clean,
                    "end": tsto + dur_clean,
                    "nclicks": n_clicks_clean,
                    "mean_ici": mean_ici,
                }
            )
    return rows


def extract_triplets(
    rows: list[dict[str, Any]],
    second_views: set[int],
    dedup: bool = True,
    exclude_sw106a_tagoff: bool = False,
    exclude_lines: set[int] | None = None,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    exclude_lines = exclude_lines or set()
    by_rec: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        if r["line"] in exclude_lines:
            continue
        if exclude_sw106a_tagoff and r["tag"] == "sw106a" and r["tsto"] > 30625.0:
            continue
        by_rec[r["rec"]].append(r)

    counts = {
        "total_codas_considered": 0,
        "candidate_a_codas": 0,
        "abstain_no_b_after": 0,
        "abstain_overlap_or_too_close": 0,
        "abstain_gap_gt_10s": 0,
        "abstain_missing_b_history": 0,
        "excluded_duplicate_view": 0,
        "qualified_triplets": 0,
        "qualified_quadruplets": 0,
    }
    triplets: list[dict[str, Any]] = []

    for rec, rec_rows in sorted(by_rec.items()):
        rec_rows.sort(key=lambda r: (r["tsto"], r["line"]))
        counts["total_codas_considered"] += len(rec_rows)
        n = len(rec_rows)

        for i, a in enumerate(rec_rows):
            if a["nclicks"] < 3 or a["dur"] <= 0.0 or a["mean_ici"] <= 0.0:
                continue
            counts["candidate_a_codas"] += 1
            t_pred = a["end"]

            # Find first subsequent coda by a different role B != A starting after A begins
            b_next = None
            b_next_idx = -1
            for j in range(i + 1, n):
                cand = rec_rows[j]
                if cand["whale"] == a["whale"]:
                    continue
                if cand["nclicks"] < 3 or cand["dur"] <= 0.0 or cand["mean_ici"] <= 0.0:
                    continue
                # Check if this B started strictly after A finished
                gap = cand["tsto"] - t_pred
                if gap <= 0.05:
                    # Overlap or too close: first different-role coda overlapped A
                    counts["abstain_overlap_or_too_close"] += 1
                    b_next = None
                    b_next_idx = -2
                    break
                if gap > 10.0:
                    counts["abstain_gap_gt_10s"] += 1
                    b_next = None
                    b_next_idx = -2
                    break
                b_next = cand
                b_next_idx = j
                break

            if b_next_idx == -1:
                counts["abstain_no_b_after"] += 1
                continue
            if b_next is None:
                continue

            # Ensure no other coda by B occurred in [a.tsto, b_next.tsto)
            b_role = b_next["whale"]
            intervening_b = any(
                rec_rows[k]["whale"] == b_role and a["tsto"] <= rec_rows[k]["tsto"] < b_next["tsto"]
                for k in range(i, b_next_idx)
            )
            if intervening_b:
                counts["abstain_overlap_or_too_close"] += 1
                continue

            # Find B_prev (< a.tsto, within 30s) and B_prev2 (< B_prev.tsto, within 30s)
            b_prev = None
            b_prev_idx = -1
            for k in range(i - 1, -1, -1):
                if rec_rows[k]["whale"] == b_role and rec_rows[k]["tsto"] < a["tsto"]:
                    if a["tsto"] - rec_rows[k]["tsto"] <= 30.0:
                        b_prev = rec_rows[k]
                        b_prev_idx = k
                    break
            if b_prev is None:
                counts["abstain_missing_b_history"] += 1
                continue

            b_prev2 = None
            for k in range(b_prev_idx - 1, -1, -1):
                if rec_rows[k]["whale"] == b_role and rec_rows[k]["tsto"] < b_prev["tsto"]:
                    p_b = b_prev["tsto"] - rec_rows[k]["tsto"]
                    if 0.1 <= p_b <= 30.0:
                        b_prev2 = rec_rows[k]
                    break
            if b_prev2 is None:
                counts["abstain_missing_b_history"] += 1
                continue

            p_b = b_prev["tsto"] - b_prev2["tsto"]
            e_b = t_pred - b_prev["tsto"]
            if e_b <= 0.0:
                counts["abstain_missing_b_history"] += 1
                continue

            if dedup and (a["line"] in second_views or b_next["line"] in second_views):
                counts["excluded_duplicate_view"] += 1
                continue

            # Look for A_unheard: first coda by A strictly after b_next.tsto, within 30s
            a_unheard = None
            for k in range(b_next_idx + 1, n):
                cand = rec_rows[k]
                if cand["tsto"] - b_next["tsto"] > 30.0:
                    break
                if cand["whale"] == a["whale"] and cand["tsto"] > b_next["tsto"]:
                    if cand["nclicks"] >= 3 and cand["dur"] > 0.0 and cand["mean_ici"] > 0.0:
                        a_unheard = cand
                        break

            gap = b_next["tsto"] - t_pred
            item = {
                "day": a["day"],
                "rec": rec,
                "a_line": a["line"],
                "b_line": b_next["line"],
                "a_role": a["whale"],
                "b_role": b_role,
                "y": math.log10(gap),
                "gap": gap,
                "log_pb": math.log10(p_b),
                "log_eb": math.log10(e_b),
                "log_a_dur": math.log10(a["dur"]),
                "log_a_ici": math.log10(a["mean_ici"]),
                "a_nclicks": float(a["nclicks"]),
                "has_unheard": a_unheard is not None,
                "log_au_dur": math.log10(a_unheard["dur"]) if a_unheard else None,
                "log_au_ici": math.log10(a_unheard["mean_ici"]) if a_unheard else None,
            }
            triplets.append(item)
            counts["qualified_triplets"] += 1
            if a_unheard is not None:
                counts["qualified_quadruplets"] += 1

    return triplets, counts


def ols_fit_predict(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray) -> np.ndarray:
    beta, _, _, _ = np.linalg.lstsq(X_tr, y_tr, rcond=None)
    return X_te @ beta


def lodo_evaluate(
    items: list[dict[str, Any]],
    base_cols: list[str],
    full_cols: list[str],
) -> dict[str, Any]:
    days = sorted({it["day"] for it in items})
    y_all = np.array([it["y"] for it in items], dtype=np.float64)
    Xb_all = np.column_stack([np.ones(len(items))] + [[it[c] for it in items] for c in base_cols])
    Xf_all = np.column_stack([np.ones(len(items))] + [[it[c] for it in items] for c in full_cols])
    day_arr = np.array([it["day"] for it in items])

    per_day = {}
    sq_err_b = np.zeros(len(items), dtype=np.float64)
    sq_err_f = np.zeros(len(items), dtype=np.float64)

    for d in days:
        te = day_arr == d
        tr = ~te
        pb = ols_fit_predict(Xb_all[tr], y_all[tr], Xb_all[te])
        pf = ols_fit_predict(Xf_all[tr], y_all[tr], Xf_all[te])
        eb = (y_all[te] - pb) ** 2
        ef = (y_all[te] - pf) ** 2
        sq_err_b[te] = eb
        sq_err_f[te] = ef
        mse_b = float(np.mean(eb))
        mse_f = float(np.mean(ef))
        per_day[d] = {
            "n": int(np.sum(te)),
            "mse_base": mse_b,
            "mse_full": mse_f,
            "gain": mse_b - mse_f,
        }

    gains = np.array([per_day[d]["gain"] for d in days], dtype=np.float64)
    eq_gain = float(np.mean(gains))
    pooled_mse_b = float(np.mean(sq_err_b))
    pooled_mse_f = float(np.mean(sq_err_f))
    pooled_gain = pooled_mse_b - pooled_mse_f

    # Leave-one-date-out sensitivity of equal-date mean
    lodo_sens = [float(np.mean(np.delete(gains, idx))) for idx in range(len(days))]

    # Date-cluster bootstrap
    rng = np.random.default_rng(SEED)
    idx_mat = rng.integers(0, len(days), size=(N_BOOT, len(days)))
    boot_means = np.mean(gains[idx_mat], axis=1)
    ci_lo, ci_hi = float(np.percentile(boot_means, 2.5)), float(np.percentile(boot_means, 97.5))

    # Full-sample OLS coefficients (descriptive only)
    beta_full, _, _, _ = np.linalg.lstsq(Xf_all, y_all, rcond=None)

    return {
        "n_days": len(days),
        "n_items": len(items),
        "equal_date_gain": eq_gain,
        "boot_ci_95": [ci_lo, ci_hi],
        "lodo_sens_range": [min(lodo_sens), max(lodo_sens)],
        "pos_days": int(np.sum(gains > 0)),
        "pooled_mse_base": pooled_mse_b,
        "pooled_mse_full": pooled_mse_f,
        "pooled_gain": pooled_gain,
        "full_ols_beta": dict(zip(["intercept"] + full_cols, [float(b) for b in beta_full])),
        "per_day": per_day,
    }


def perm_test_within_rec(
    items: list[dict[str, Any]],
    base_cols: list[str],
    cue_cols: list[str],
    observed_gain: float,
) -> dict[str, Any]:
    rng = random.Random(SEED)
    by_rec_idx: dict[str, list[int]] = defaultdict(list)
    for idx, it in enumerate(items):
        by_rec_idx[it["rec"]].append(idx)

    days = sorted({it["day"] for it in items})
    day_to_mask = {}
    day_arr = np.array([it["day"] for it in items])
    for d in days:
        te = day_arr == d
        day_to_mask[d] = (te, ~te)

    y_all = np.array([it["y"] for it in items], dtype=np.float64)
    Xb_all = np.column_stack([np.ones(len(items))] + [[it[c] for it in items] for c in base_cols])

    # Precompute baseline MSE per day (constant across permutations)
    base_mse_day = {}
    for d in days:
        te, tr = day_to_mask[d]
        pb = ols_fit_predict(Xb_all[tr], y_all[tr], Xb_all[te])
        base_mse_day[d] = float(np.mean((y_all[te] - pb) ** 2))

    orig_cue = np.column_stack([[it[c] for it in items] for c in cue_cols])
    perm_gains = np.empty(N_PERM, dtype=np.float64)

    for p in range(N_PERM):
        perm_idx = list(range(len(items)))
        for idxs in by_rec_idx.values():
            if len(idxs) > 1:
                shuffled = idxs[:]
                rng.shuffle(shuffled)
                for orig_i, new_i in zip(idxs, shuffled):
                    perm_idx[orig_i] = new_i
        Xf = np.column_stack([Xb_all, orig_cue[perm_idx]])
        day_gains = []
        for d in days:
            te, tr = day_to_mask[d]
            pf = ols_fit_predict(Xf[tr], y_all[tr], Xf[te])
            day_gains.append(base_mse_day[d] - float(np.mean((y_all[te] - pf) ** 2)))
        perm_gains[p] = float(np.mean(day_gains))

    p_one_sided = float((np.sum(perm_gains >= observed_gain) + 1) / (N_PERM + 1))
    p_two_sided = float((np.sum(np.abs(perm_gains) >= abs(observed_gain)) + 1) / (N_PERM + 1))
    return {
        "n_perm": N_PERM,
        "perm_mean": float(np.mean(perm_gains)),
        "perm_sd": float(np.std(perm_gains, ddof=1)),
        "p_one_sided": p_one_sided,
        "p_two_sided": p_two_sided,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dialogues", type=Path, required=True)
    ap.add_argument("--coda-pairs", type=Path, default=Path("tools/coda-pairs.csv"))
    ap.add_argument("--json-out", type=Path, default=None)
    args = ap.parse_args()

    actual_sha = sha256_file(args.dialogues)
    if actual_sha != EXPECTED_SHA256:
        raise SystemExit(f"SHA-256 mismatch: got {actual_sha}, expected {EXPECTED_SHA256}")

    second_views = load_second_views(args.coda_pairs)
    rows = load_dialogues(args.dialogues)
    triplets, counts = extract_triplets(rows, second_views, dedup=True)

    base_cols = ["log_pb", "log_eb"]
    m1_cols = ["log_pb", "log_eb", "log_a_dur", "log_a_ici"]

    primary = lodo_evaluate(triplets, base_cols, m1_cols)
    perm = perm_test_within_rec(triplets, base_cols, ["log_a_dur", "log_a_ici"], primary["equal_date_gain"])

    # Secondary single-feature & nclicks models
    m1_dur = lodo_evaluate(triplets, base_cols, ["log_pb", "log_eb", "log_a_dur"])
    m1_ici = lodo_evaluate(triplets, base_cols, ["log_pb", "log_eb", "log_a_ici"])
    m1_ncl = lodo_evaluate(triplets, base_cols, ["log_pb", "log_eb", "log_a_dur", "log_a_ici", "a_nclicks"])

    # Matched quadruplets: heard vs unheard future coda
    quads = [it for it in triplets if it["has_unheard"]]
    q_heard = lodo_evaluate(quads, base_cols, m1_cols)
    q_unheard = lodo_evaluate(quads, base_cols, ["log_pb", "log_eb", "log_au_dur", "log_au_ici"])
    q_days = sorted(q_heard["per_day"].keys())
    deltas = np.array([q_heard["per_day"][d]["gain"] - q_unheard["per_day"][d]["gain"] for d in q_days])
    rng = np.random.default_rng(SEED)
    idx_mat = rng.integers(0, len(q_days), size=(N_BOOT, len(q_days)))
    delta_boot = np.mean(deltas[idx_mat], axis=1)
    causal_contrast = {
        "n_days": len(q_days),
        "n_quads": len(quads),
        "heard_equal_date_gain": q_heard["equal_date_gain"],
        "unheard_equal_date_gain": q_unheard["equal_date_gain"],
        "delta_heard_minus_unheard": float(np.mean(deltas)),
        "delta_boot_ci_95": [float(np.percentile(delta_boot, 2.5)), float(np.percentile(delta_boot, 97.5))],
        "pos_delta_days": int(np.sum(deltas > 0)),
        "heard_pooled_gain": q_heard["pooled_gain"],
        "unheard_pooled_gain": q_unheard["pooled_gain"],
    }

    # Dev (7 classic dates) vs Later (6 dates) breakdown
    dev_days = [d for d in primary["per_day"] if d in DEV_DAY_CODES]
    lat_days = [d for d in primary["per_day"] if d not in DEV_DAY_CODES]
    dev_gain = float(np.mean([primary["per_day"][d]["gain"] for d in dev_days])) if dev_days else None
    lat_gain = float(np.mean([primary["per_day"][d]["gain"] for d in lat_days])) if lat_days else None

    # Planned sensitivities
    t_no106, _ = extract_triplets(rows, second_views, dedup=True, exclude_sw106a_tagoff=True)
    t_no52, _ = extract_triplets(rows, second_views, dedup=True, exclude_lines=MISSING_CLICK_LINES | {LINE_3514})
    t_nodedup, _ = extract_triplets(rows, second_views, dedup=False)

    sens = {
        "excl_sw106a_tagoff": {
            "n": len(t_no106),
            "equal_date_gain": lodo_evaluate(t_no106, base_cols, m1_cols)["equal_date_gain"],
        },
        "excl_lines_52_129_3514": {
            "n": len(t_no52),
            "equal_date_gain": lodo_evaluate(t_no52, base_cols, m1_cols)["equal_date_gain"],
        },
        "without_dedup": {
            "n": len(t_nodedup),
            "equal_date_gain": lodo_evaluate(t_nodedup, base_cols, m1_cols)["equal_date_gain"],
        },
    }

    # Evaluate pre-registered verdict
    cov_ok = primary["n_days"] >= 5 and primary["n_items"] >= 100 and causal_contrast["n_quads"] >= 50
    pass_1 = primary["equal_date_gain"] >= 0.005
    pass_2 = primary["boot_ci_95"][0] > 0.0
    pass_3 = perm["p_one_sided"] < 0.025
    pass_4 = causal_contrast["delta_heard_minus_unheard"] > 0.0 and causal_contrast["delta_boot_ci_95"][0] > 0.0

    if not cov_ok:
        verdict = "INCONCLUSIVE_COVERAGE"
    elif pass_1 and pass_2 and pass_3 and pass_4:
        verdict = "EXPLORATORY_SUPPORT"
    else:
        verdict = "FAIL_NOT_SUPPORTED"

    out = {
        "sha256": actual_sha,
        "counts": counts,
        "verdict": verdict,
        "gates": {"coverage": cov_ok, "gain_ge_0.005": pass_1, "ci_gt_0": pass_2, "perm_p_lt_0.025": pass_3, "causal_gt_0": pass_4},
        "primary_M1": primary,
        "permutation_null": perm,
        "secondary_M1_dur": {k: m1_dur[k] for k in ("equal_date_gain", "boot_ci_95", "pooled_gain", "pos_days", "full_ols_beta")},
        "secondary_M1_ici": {k: m1_ici[k] for k in ("equal_date_gain", "boot_ci_95", "pooled_gain", "pos_days", "full_ols_beta")},
        "secondary_M1_nclicks": {k: m1_ncl[k] for k in ("equal_date_gain", "boot_ci_95", "pooled_gain", "pos_days", "full_ols_beta")},
        "causal_heard_vs_unheard": causal_contrast,
        "dev_vs_later": {"dev_days": len(dev_days), "dev_equal_date_gain": dev_gain, "later_days": len(lat_days), "later_equal_date_gain": lat_gain},
        "sensitivities": sens,
    }

    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict}")
    print(f"Counts: {counts}")
    print(f"Primary M1 (Duration + mean_ICI): n={primary['n_items']} across {primary['n_days']} dates")
    print(f"  Equal-date LODO Gain = {primary['equal_date_gain']:+.6f}  95% boot CI [{primary['boot_ci_95'][0]:+.6f}, {primary['boot_ci_95'][1]:+.6f}]")
    print(f"  LODO sensitivity range = [{primary['lodo_sens_range'][0]:+.6f}, {primary['lodo_sens_range'][1]:+.6f}], positive dates = {primary['pos_days']}/{primary['n_days']}")
    print(f"  Pooled MSE: base={primary['pooled_mse_base']:.6f}, full={primary['pooled_mse_full']:.6f}, gain={primary['pooled_gain']:+.6f}")
    print(f"  Within-REC perm ({N_PERM}): mean={perm['perm_mean']:+.6f}, sd={perm['perm_sd']:.6f}, p_one={perm['p_one_sided']:.4f}, p_two={perm['p_two_sided']:.4f}")
    print(f"  Full OLS beta: {primary['full_ols_beta']}")
    print(f"Secondary M1_dur:  eq_gain={m1_dur['equal_date_gain']:+.6f} CI={m1_dur['boot_ci_95']} pooled={m1_dur['pooled_gain']:+.6f}")
    print(f"Secondary M1_ici:  eq_gain={m1_ici['equal_date_gain']:+.6f} CI={m1_ici['boot_ci_95']} pooled={m1_ici['pooled_gain']:+.6f}")
    print(f"Secondary M1_ncl:  eq_gain={m1_ncl['equal_date_gain']:+.6f} CI={m1_ncl['boot_ci_95']} pooled={m1_ncl['pooled_gain']:+.6f}")
    print(f"Causal (n={causal_contrast['n_quads']}, {causal_contrast['n_days']} dates):")
    print(f"  Heard eq_gain={causal_contrast['heard_equal_date_gain']:+.6f} vs Unheard eq_gain={causal_contrast['unheard_equal_date_gain']:+.6f}")
    print(f"  Delta (Heard - Unheard) = {causal_contrast['delta_heard_minus_unheard']:+.6f} 95% CI {causal_contrast['delta_boot_ci_95']} pos_days={causal_contrast['pos_delta_days']}/{causal_contrast['n_days']}")
    print(f"Dev ({len(dev_days)}d)={dev_gain:+.6f} | Later ({len(lat_days)}d)={lat_gain:+.6f}")
    print(f"Sensitivities: {sens}")
    print("Per-day breakdown:")
    for d, info in sorted(primary["per_day"].items()):
        print(f"  {d}: n={info['n']:3d}  mse_base={info['mse_base']:.6f}  mse_full={info['mse_full']:.6f}  gain={info['gain']:+.6f}")


if __name__ == "__main__":
    main()
