#!/usr/bin/env python3
"""Cross-whale within-coda tempo-slope following (S01 development + S01 spent + S05 transfer).

Implements the frozen protocol in experiments/coda-slope-following/plan.md.
Uses NumPy for linear algebra; independent stdlib-only verification is in check.py.
"""
import argparse
import csv
import hashlib
import json
import math
import random
from collections import defaultdict
from pathlib import Path

import numpy as np

EXPECTED_SHA256 = {
    "s01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "s05": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
}

DEV_DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}

SPENT_DATES = {
    "sw091a": "2015-04-01", "sw091b": "2015-04-01",
    "sw097a": "2015-04-07",
    "sw100a": "2015-04-10", "sw100b": "2015-04-10",
    "sw115b": "2016-04-24",
    "sw133a": "2016-05-12", "sw133b": "2016-05-12",
    "sw134a": "2016-05-13",
}


def verify_sha256(path: Path, expected: str) -> str:
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: got {actual}, expected {expected}")
    return actual


def coda_slope(gaps):
    m = len(gaps)
    if m < 3:
        return None
    u = np.linspace(-1.0, 1.0, m)
    y = np.log(np.asarray(gaps, dtype=np.float64))
    return float(np.dot(u, y) / np.dot(u, u))


def load_s01(path: Path, date_map: dict):
    verify_sha256(path, EXPECTED_SHA256["s01"])
    seen = defaultdict(list)
    by_rec = defaultdict(list)
    counts = {"total_rows": 0, "in_split": 0, "invalid_gaps": 0, "dedup_dropped": 0, "kept": 0}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row_idx, row in enumerate(csv.DictReader(f), start=2):
            counts["total_rows"] += 1
            tag = row["REC"][:6]
            if tag not in date_map:
                continue
            counts["in_split"] += 1
            n = int(row["nClicks"])
            if n < 2:
                counts["invalid_gaps"] += 1
                continue
            gaps = [float(row[f"ICI{i}"]) for i in range(1, n)]
            if any(g <= 0.0 for g in gaps):
                counts["invalid_gaps"] += 1
                continue
            day = date_map[tag]
            prev = seen[(day, len(gaps))]
            if any(tag != other and max(abs(a - b) for a, b in zip(gaps, old)) < 0.002 for other, old in prev):
                counts["dedup_dropped"] += 1
                continue
            prev.append((tag, gaps))
            start = float(row["TsTo"])
            end = start + sum(gaps)
            by_rec[row["REC"]].append({
                "date": day,
                "rec": row["REC"],
                "label": row["Whale"],
                "start": start,
                "end": end,
                "n": n,
                "slope": coda_slope(gaps),
                "row_idx": row_idx,
            })
            counts["kept"] += 1
    return by_rec, counts


def load_s05(path: Path):
    verify_sha256(path, EXPECTED_SHA256["s05"])
    by_rec = defaultdict(list)
    counts = {"total_rows": 0, "invalid_gaps": 0, "kept": 0}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row_idx, row in enumerate(csv.DictReader(f), start=2):
            counts["total_rows"] += 1
            gaps = [float(row[f"ICI{i}"]) for i in range(1, 40)]
            while gaps and gaps[-1] == 0.0:
                gaps.pop()
            if not gaps or any(g <= 0.0 for g in gaps):
                counts["invalid_gaps"] += 1
                continue
            start = float(row["TfS"])
            end = start + sum(gaps)
            n = len(gaps) + 1
            by_rec[row["Recording"]].append({
                "date": "2023-07-08",
                "rec": row["Recording"],
                "label": row["SegmentWhale"],
                "start": start,
                "end": end,
                "n": n,
                "slope": coda_slope(gaps),
                "row_idx": row_idx,
            })
            counts["kept"] += 1
    return by_rec, counts


def extract_events(by_rec):
    events = []
    stats = {"candidates_n4": 0, "no_prior_p": 0, "no_cue_a": 0, "eligible": 0, "with_future": 0}
    for rec in sorted(by_rec.keys()):
        codas = sorted(by_rec[rec], key=lambda c: (c["start"], c["row_idx"]))
        for idx, t in enumerate(codas):
            if t["n"] < 4 or t["slope"] is None:
                continue
            stats["candidates_n4"] += 1
            p = None
            for j in range(idx - 1, -1, -1):
                c = codas[j]
                if c["label"] == t["label"] and c["end"] < t["start"] and c["n"] >= 4:
                    if t["start"] - c["end"] <= 30.0:
                        p = c
                    break
            if p is None:
                stats["no_prior_p"] += 1
                continue
            a = None
            for j in range(idx - 1, -1, -1):
                c = codas[j]
                if c["start"] <= p["start"]:
                    break
                if c["label"] != t["label"] and c["end"] < t["start"] and c["n"] >= 4:
                    if t["start"] - c["end"] <= 10.0:
                        a = c
                    break
            if a is None:
                stats["no_cue_a"] += 1
                continue
            a_next = None
            for j in range(idx + 1, len(codas)):
                c = codas[j]
                if c["start"] - t["end"] > 10.0:
                    break
                if c["label"] != t["label"] and c["start"] > t["end"] and c["n"] >= 4:
                    a_next = c
                    break
            if a_next is not None:
                stats["with_future"] += 1
            stats["eligible"] += 1
            events.append({
                "date": t["date"],
                "rec": rec,
                "label": t["label"],
                "n_t": t["n"],
                "n_p": p["n"],
                "n_a": a["n"],
                "s_t": t["slope"],
                "s_p": p["slope"],
                "s_a": a["slope"],
                "y": t["slope"] - p["slope"],
                "d": a["slope"] - p["slope"],
                "s_a_next": a_next["slope"] if a_next is not None else None,
                "d_next": (a_next["slope"] - p["slope"]) if a_next is not None else None,
            })
    return events, stats


def ols_fit(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return coef


def build_design(events, mode="primary", cue_vals=None):
    n = len(events)
    s_p = np.array([e["s_p"] for e in events], dtype=np.float64)
    y = np.array([e["y"] for e in events], dtype=np.float64)
    if cue_vals is None:
        s_a = np.array([e["s_a"] for e in events], dtype=np.float64)
    else:
        s_a = np.asarray(cue_vals, dtype=np.float64)
    d = s_a - s_p
    ones = np.ones(n, dtype=np.float64)
    if mode == "primary":
        X0 = np.column_stack([ones, s_p])
        X1 = np.column_stack([ones, s_p, d])
    elif mode == "count_ctrl":
        ln_np = np.log(np.array([e["n_p"] for e in events], dtype=np.float64))
        ln_na = np.log(np.array([e["n_a"] for e in events], dtype=np.float64))
        X0 = np.column_stack([ones, s_p, ln_np, ln_na])
        X1 = np.column_stack([ones, s_p, ln_np, ln_na, d])
    else:
        raise ValueError(mode)
    return X0, X1, y


def lodo_score(events, mode="primary", cue_vals=None):
    dates = sorted({e["date"] for e in events})
    X0, X1, y = build_design(events, mode=mode, cue_vals=cue_vals)
    date_arr = np.array([e["date"] for e in events])
    err0 = np.zeros(len(events), dtype=np.float64)
    err1 = np.zeros(len(events), dtype=np.float64)
    gammas = []
    per_date = {}
    for dt in dates:
        test_m = date_arr == dt
        train_m = ~test_m
        b0 = ols_fit(X0[train_m], y[train_m])
        b1 = ols_fit(X1[train_m], y[train_m])
        e0 = (y[test_m] - X0[test_m] @ b0) ** 2
        e1 = (y[test_m] - X1[test_m] @ b1) ** 2
        err0[test_m] = e0
        err1[test_m] = e1
        gammas.append(float(b1[-1]))
        m0 = float(np.mean(e0))
        m1 = float(np.mean(e1))
        per_date[dt] = {
            "n": int(np.sum(test_m)),
            "mse_base": m0,
            "mse_full": m1,
            "delta_mse": m0 - m1,
            "rel_gain_pct": 100.0 * (m0 - m1) / m0 if m0 > 0 else 0.0,
            "gamma_train": float(b1[-1]),
        }
    mse0 = float(np.mean(err0))
    mse1 = float(np.mean(err1))
    delta = mse0 - mse1
    rel = 100.0 * delta / mse0 if mse0 > 0 else 0.0
    pos_dates = sum(1 for v in per_date.values() if v["delta_mse"] > 0.0)
    return {
        "n": len(events),
        "n_dates": len(dates),
        "mse_base": mse0,
        "mse_full": mse1,
        "delta_mse": delta,
        "rel_gain_pct": rel,
        "mean_gamma": float(np.mean(gammas)),
        "pos_dates": pos_dates,
        "per_date": per_date,
    }


def run_nulls(events, n_perm=2000):
    rec_groups = defaultdict(list)
    for i, e in enumerate(events):
        rec_groups[e["rec"]].append(i)
    rec_keys = sorted(rec_groups.keys())
    orig_sa = [e["s_a"] for e in events]

    # Within-recording shuffle
    rng_shuf = random.Random(20261229)
    shuf_deltas = []
    for _ in range(n_perm):
        perm = list(orig_sa)
        for rk in rec_keys:
            idxs = rec_groups[rk]
            vals = [orig_sa[i] for i in idxs]
            rng_shuf.shuffle(vals)
            for i, v in zip(idxs, vals):
                perm[i] = v
        shuf_deltas.append(lodo_score(events, cue_vals=perm)["delta_mse"])

    # Within-recording circular rotation
    rng_rot = random.Random(20261230)
    rot_deltas = []
    for _ in range(n_perm):
        perm = list(orig_sa)
        for rk in rec_keys:
            idxs = rec_groups[rk]
            m = len(idxs)
            if m >= 2:
                shift = rng_rot.randint(1, m - 1)
                vals = [orig_sa[i] for i in idxs]
                rot = vals[shift:] + vals[:shift]
                for i, v in zip(idxs, rot):
                    perm[i] = v
        rot_deltas.append(lodo_score(events, cue_vals=perm)["delta_mse"])

    return shuf_deltas, rot_deltas


def run_power_calibration(events, n_sim=500):
    X0, _, y = build_design(events, mode="primary")
    b0_full = ols_fit(X0, y)
    yhat0 = X0 @ b0_full
    resid0 = y - yhat0

    rec_groups = defaultdict(list)
    date_groups = defaultdict(list)
    for i, e in enumerate(events):
        rec_groups[e["rec"]].append(i)
        date_groups[e["date"]].append(i)
    rec_keys = sorted(rec_groups.keys())
    date_keys = sorted(date_groups.keys())
    orig_sa = [e["s_a"] for e in events]
    s_p = np.array([e["s_p"] for e in events], dtype=np.float64)
    dom_date = max(date_keys, key=lambda d: len(date_groups[d]))
    non_dom_idx = [i for i, e in enumerate(events) if e["date"] != dom_date]

    rng = random.Random(20261231)
    ks = [0.0, 0.1, 0.2, 0.3, 0.4]
    out = {}
    for k in ks:
        pass_all = 0
        pass_nodom = 0
        rel_gains = []
        for _ in range(n_sim):
            perm_sa = list(orig_sa)
            for rk in rec_keys:
                idxs = rec_groups[rk]
                vals = [orig_sa[i] for i in idxs]
                rng.shuffle(vals)
                for i, v in zip(idxs, vals):
                    perm_sa[i] = v
            res_syn = np.zeros(len(events), dtype=np.float64)
            for dk in date_keys:
                idxs = date_groups[dk]
                for i in idxs:
                    res_syn[i] = resid0[rng.choice(idxs)]
            sa_arr = np.asarray(perm_sa, dtype=np.float64)
            y_syn = yhat0 + res_syn + k * (sa_arr - s_p)
            syn_events = []
            for i, e in enumerate(events):
                syn_events.append({
                    "date": e["date"],
                    "rec": e["rec"],
                    "n_p": e["n_p"],
                    "n_a": e["n_a"],
                    "s_p": e["s_p"],
                    "s_a": perm_sa[i],
                    "y": float(y_syn[i]),
                })
            res = lodo_score(syn_events)
            res_nd = lodo_score([syn_events[i] for i in non_dom_idx])
            rel_gains.append(res["rel_gain_pct"])
            ok_main = (
                res["rel_gain_pct"] >= 2.0
                and res["mean_gamma"] > 0.0
                and res["pos_dates"] >= 5
                and res_nd["rel_gain_pct"] > 0.0
            )
            if ok_main:
                pass_all += 1
            if res_nd["rel_gain_pct"] >= 2.0 and res_nd["mean_gamma"] > 0.0:
                pass_nodom += 1
        out[f"{k:.2f}"] = {
            "k": k,
            "n_sim": n_sim,
            "pass_count": pass_all,
            "power": pass_all / n_sim,
            "nodom_pass_count": pass_nodom,
            "nodom_power": pass_nodom / n_sim,
            "mean_rel_gain_pct": float(np.mean(rel_gains)),
        }
    return out


def score_frozen_transfer(train_events, test_events):
    X0_tr, X1_tr, y_tr = build_design(train_events, mode="primary")
    b0 = ols_fit(X0_tr, y_tr)
    b1 = ols_fit(X1_tr, y_tr)
    X0_te, X1_te, y_te = build_design(test_events, mode="primary")
    e0 = (y_te - X0_te @ b0) ** 2
    e1 = (y_te - X1_te @ b1) ** 2
    mse0 = float(np.mean(e0))
    mse1 = float(np.mean(e1))
    delta = mse0 - mse1
    rel = 100.0 * delta / mse0 if mse0 > 0 else 0.0
    by_group = defaultdict(list)
    for idx, ev in enumerate(test_events):
        grp = ev["date"] if ev["date"] != "2023-07-08" else ev["rec"]
        by_group[grp].append((float(e0[idx]), float(e1[idx])))
    pos_groups = sum(1 for v in by_group.values() if np.mean([a - b for a, b in v]) > 0.0)
    return {
        "n": len(test_events),
        "n_groups": len(by_group),
        "pos_groups": pos_groups,
        "mse_base": mse0,
        "mse_full": mse1,
        "delta_mse": delta,
        "rel_gain_pct": rel,
        "b0": [float(x) for x in b0],
        "b1": [float(x) for x in b1],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s01", type=Path, required=True)
    ap.add_argument("--s05", type=Path, required=True)
    ap.add_argument("--out-json", type=Path, default=Path("experiments/coda-slope-following/results.json"))
    args = ap.parse_args()

    s01_dev_rec, s01_dev_load = load_s01(args.s01, DEV_DATES)
    s01_spent_rec, s01_spent_load = load_s01(args.s01, SPENT_DATES)
    s05_rec, s05_load = load_s05(args.s05)

    dev_events, dev_stats = extract_events(s01_dev_rec)
    spent_events, spent_stats = extract_events(s01_spent_rec)
    s05_events, s05_stats = extract_events(s05_rec)

    primary = lodo_score(dev_events, mode="primary")
    dom_date = max(primary["per_date"].keys(), key=lambda d: primary["per_date"][d]["n"])
    no_dom = lodo_score([e for e in dev_events if e["date"] != dom_date], mode="primary")

    count_ctrl = lodo_score(dev_events, mode="count_ctrl")
    same_count_events = [e for e in dev_events if e["n_t"] == e["n_p"]]
    same_count = lodo_score(same_count_events, mode="primary")

    mirror_events = [e for e in dev_events if e["s_a_next"] is not None]
    mirror_past = lodo_score(mirror_events, mode="primary")
    mirror_future = lodo_score(mirror_events, mode="primary", cue_vals=[e["s_a_next"] for e in mirror_events])

    shuf_deltas, rot_deltas = run_nulls(dev_events, n_perm=2000)
    shuf_p = (1 + sum(1 for v in shuf_deltas if v >= primary["delta_mse"])) / (len(shuf_deltas) + 1)
    rot_p = (1 + sum(1 for v in rot_deltas if v >= primary["delta_mse"])) / (len(rot_deltas) + 1)

    transfer_spent = score_frozen_transfer(dev_events, spent_events)
    transfer_s05 = score_frozen_transfer(dev_events, s05_events)

    power = run_power_calibration(dev_events, n_sim=500)

    gates = {
        "g1_rel_gain_ge_2pct_and_gamma_pos": primary["rel_gain_pct"] >= 2.0 and primary["mean_gamma"] > 0.0,
        "g2_dates_ge_5_of_7_and_nodom_pos": primary["pos_dates"] >= 5 and no_dom["rel_gain_pct"] > 0.0,
        "g3_nulls_p_lt_005": shuf_p < 0.05 and rot_p < 0.05,
        "g4_past_beats_future": mirror_past["delta_mse"] > mirror_future["delta_mse"],
        "g5_transfer_both_pos": transfer_spent["rel_gain_pct"] > 0.0 and transfer_s05["rel_gain_pct"] > 0.0,
    }
    if all(gates.values()):
        verdict = "SUPPORTED_DEV_TRANSFER"
    elif power["0.30"]["power"] >= 0.80 or power["0.40"]["power"] >= 0.80:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    results = {
        "experiment": "coda-slope-following",
        "sha256": EXPECTED_SHA256,
        "load_counts": {
            "s01_dev": s01_dev_load,
            "s01_spent": s01_spent_load,
            "s05": s05_load,
        },
        "event_stats": {
            "s01_dev": dev_stats,
            "s01_spent": spent_stats,
            "s05": s05_stats,
        },
        "primary_lodo": primary,
        "dominant_date": dom_date,
        "no_dominant_date_lodo": no_dom,
        "count_controlled_lodo": count_ctrl,
        "same_count_lodo": same_count,
        "mirror_past_lodo": mirror_past,
        "mirror_future_lodo": mirror_future,
        "nulls": {
            "n_perm": 2000,
            "shuffle_p": shuf_p,
            "shuffle_mean_delta": float(np.mean(shuf_deltas)),
            "rotation_p": rot_p,
            "rotation_mean_delta": float(np.mean(rot_deltas)),
        },
        "transfer_s01_spent": transfer_spent,
        "transfer_s05": transfer_s05,
        "power_calibration": power,
        "gates": gates,
        "verdict": verdict,
    }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict}")
    print(f"S01 dev: {dev_stats['eligible']} eligible events across {primary['n_dates']} dates (dom={dom_date}, n={primary['per_date'][dom_date]['n']})")
    print(f"Primary LODO: MSE_base={primary['mse_base']:.8f}, MSE_full={primary['mse_full']:.8f}, delta={primary['delta_mse']:+.8f} ({primary['rel_gain_pct']:+.3f}%), mean_gamma={primary['mean_gamma']:+.6f}, pos_dates={primary['pos_dates']}/{primary['n_dates']}")
    print(f"No dominant date ({dom_date}): n={no_dom['n']}, delta={no_dom['delta_mse']:+.8f} ({no_dom['rel_gain_pct']:+.3f}%), mean_gamma={no_dom['mean_gamma']:+.6f}")
    print(f"Nulls (2000): shuffle_p={shuf_p:.4f} (mean={results['nulls']['shuffle_mean_delta']:+.8f}), rotation_p={rot_p:.4f} (mean={results['nulls']['rotation_mean_delta']:+.8f})")
    print(f"Mirror subset (n={mirror_past['n']}): heard_past={mirror_past['delta_mse']:+.8f} ({mirror_past['rel_gain_pct']:+.3f}%) vs unheard_future={mirror_future['delta_mse']:+.8f} ({mirror_future['rel_gain_pct']:+.3f}%)")
    print(f"Count-controlled LODO: delta={count_ctrl['delta_mse']:+.8f} ({count_ctrl['rel_gain_pct']:+.3f}%), mean_gamma={count_ctrl['mean_gamma']:+.6f}")
    print(f"Same-count subset (n={same_count['n']}): delta={same_count['delta_mse']:+.8f} ({same_count['rel_gain_pct']:+.3f}%), mean_gamma={same_count['mean_gamma']:+.6f}")
    print(f"Frozen transfer S01 spent (n={transfer_spent['n']}, {transfer_spent['n_groups']} dates): delta={transfer_spent['delta_mse']:+.8f} ({transfer_spent['rel_gain_pct']:+.3f}%), pos_dates={transfer_spent['pos_groups']}/{transfer_spent['n_groups']}")
    print(f"Frozen transfer S05 birth (n={transfer_s05['n']}, {transfer_s05['n_groups']} recs): delta={transfer_s05['delta_mse']:+.8f} ({transfer_s05['rel_gain_pct']:+.3f}%), pos_recs={transfer_s05['pos_groups']}/{transfer_s05['n_groups']}")
    print("Power calibration (500 sims):")
    for k_str, pv in power.items():
        print(f"  k={k_str}: power={pv['power']:.3f} ({pv['pass_count']}/{pv['n_sim']}), nodom_power={pv['nodom_power']:.3f}, mean_rel_gain={pv['mean_rel_gain_pct']:+.2f}%")
    print("Per-date breakdown (S01 dev):")
    for dt, dv in sorted(primary["per_date"].items()):
        print(f"  {dt}: n={dv['n']:3d}, mse_base={dv['mse_base']:.6f}, mse_full={dv['mse_full']:.6f}, delta={dv['delta_mse']:+.6f} ({dv['rel_gain_pct']:+.2f}%), gamma={dv['gamma_train']:+.5f}")
    print("Gates:", json.dumps(gates))


if __name__ == "__main__":
    main()
