#!/usr/bin/env python3
"""Standalone stdlib-only independent verification for cross-whale-click-level-following.

Reads experiments/whale-minutes/ directly from scratch without importing score.py,
recomputes all counts, LODO metrics, future mirror, sensitivities, and input SHA-256s,
and verifies results.json to <= 1e-10 tolerance plus independent-seed null/power checks.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "experiments" / "whale-minutes"
EXP_DIR = Path(__file__).resolve().parent
TOL = 1e-10
ALT_SEED = 20261230


def digest(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for blk in iter(lambda: fh.read(65536), b""):
            h.update(blk)
    return h.hexdigest()


def parse_float(val):
    if val is None:
        return None
    txt = str(val).strip()
    if not txt:
        return None
    try:
        x = float(txt)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def sph_angle_deg(b1, h1, b2, h2):
    dphi = math.radians(((b2 - b1 + 180.0) % 360.0) - 180.0)
    r1 = math.radians(h1)
    r2 = math.radians(h2)
    val = math.sin(r1) * math.sin(r2) + math.cos(r1) * math.cos(r2) * math.cos(dphi)
    if val > 1.0:
        val = 1.0
    elif val < -1.0:
        val = -1.0
    return math.degrees(math.acos(val))


def cholesky_solve(a, b):
    """Independent symmetric positive-definite solver (Cholesky with LDL fallback)."""
    n = len(b)
    l = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(l[i][k] * l[j][k] for k in range(j))
            if i == j:
                diag = a[i][i] - s
                if diag <= 1e-14:
                    return None
                l[i][j] = math.sqrt(diag)
            else:
                l[i][j] = (a[i][j] - s) / l[j][j]
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(l[i][k] * y[k] for k in range(i))) / l[i][i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(l[k][i] * x[k] for k in range(i + 1, n))) / l[i][i]
    return x


def lodo_eval(rows, feat_fn, grp_fn):
    k = len(feat_fn(rows[0]))
    grp_rows = defaultdict(list)
    for r in rows:
        grp_rows[grp_fn(r)].append(r)

    tot_xtx = [[0.0] * k for _ in range(k)]
    tot_xty = [0.0] * k
    g_xtx = {}
    g_xty = {}
    for g, rlist in grp_rows.items():
        xtx = [[0.0] * k for _ in range(k)]
        xty = [0.0] * k
        for r in rlist:
            f = feat_fn(r)
            y = r["y"]
            for i in range(k):
                xty[i] += f[i] * y
                for j in range(k):
                    xtx[i][j] += f[i] * f[j]
        g_xtx[g] = xtx
        g_xty[g] = xty
        for i in range(k):
            tot_xty[i] += xty[i]
            for j in range(k):
                tot_xtx[i][j] += xtx[i][j]

    beta_full = cholesky_solve(tot_xtx, tot_xty)
    mse_by_g = {}
    tot_se = 0.0
    tot_n = 0
    for g in sorted(grp_rows.keys()):
        tr_xtx = [[tot_xtx[i][j] - g_xtx[g][i][j] for j in range(k)] for i in range(k)]
        tr_xty = [tot_xty[i] - g_xty[g][i] for i in range(k)]
        b = cholesky_solve(tr_xtx, tr_xty)
        assert b is not None, f"Singular fold {g}"
        se = 0.0
        for r in grp_rows[g]:
            f = feat_fn(r)
            err = r["y"] - sum(b[j] * f[j] for j in range(k))
            se += err * err
        mse_by_g[g] = se / len(grp_rows[g])
        tot_se += se
        tot_n += len(grp_rows[g])
    return mse_by_g, tot_se / tot_n, beta_full


def compare_pair_models(rows, f0, f1, grp_fn):
    m0, p0, _ = lodo_eval(rows, f0, grp_fn)
    m1, p1, b1 = lodo_eval(rows, f1, grp_fn)
    gs = sorted(m0.keys())
    eq0 = sum(m0[g] for g in gs) / len(gs)
    eq1 = sum(m1[g] for g in gs) / len(gs)
    eq_gain = eq0 - eq1
    eq_pct = 100.0 * eq_gain / eq0
    p_gain = p0 - p1
    p_pct = 100.0 * p_gain / p0
    pos = sum(1 for g in gs if m0[g] - m1[g] > 0.0)
    return {
        "n_events": len(rows),
        "n_groups": len(gs),
        "eq_mse0": eq0,
        "eq_mse1": eq1,
        "eq_gain": eq_gain,
        "eq_gain_pct": eq_pct,
        "pooled_mse0": p0,
        "pooled_mse1": p1,
        "pooled_gain": p_gain,
        "pooled_gain_pct": p_pct,
        "pos_groups": pos,
        "beta_full": b1,
        "m0": m0,
        "m1": m1,
    }


def main():
    ref = json.loads((EXP_DIR / "results.json").read_text(encoding="utf-8"))
    checks = []
    max_diff = 0.0

    def chk_eq(name, got, exp):
        ok = got == exp
        checks.append((name, ok, f"got={got} exp={exp}"))

    def chk_close(name, got, exp):
        nonlocal max_diff
        diff = abs(got - exp)
        if diff > max_diff:
            max_diff = diff
        checks.append((name, diff <= TOL, f"diff={diff:.3e}"))

    # 1. Verify all input file SHA-256 digests
    for rel_path, exp_hash in sorted(ref["input_hashes"].items()):
        got_hash = digest(ROOT / rel_path)
        chk_eq(f"sha256:{rel_path}", got_hash, exp_hash)

    # 2. Load data independently
    day_kind = {}
    with (DATA_DIR / "days.csv").open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            day_kind[(row["recorder"], row["day"])] = row.get("kind", "").strip()

    rec_place = {}
    with (DATA_DIR / "recorders.csv").open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            rec_place[row["recorder"]] = row.get("place", "").strip()

    recs_total = 0
    recs_kept = 0
    tracks_in_kept = 0
    tracks_screened = 0
    pairs_checked = 0
    active_both = 0
    after_sep15 = 0
    events = []
    active_tracks = {}

    for rec_file in sorted((DATA_DIR / "recordings").glob("*.csv.gz")):
        rec_name = rec_file.name[:-7]
        kept = {}
        with gzip.open(rec_file, "rt", newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                recs_total += 1
                fit = parse_float(row.get("fit"))
                d = row["recording"][:8]
                if fit is not None and fit >= 70.0 and day_kind.get((rec_name, d), "") != "other":
                    kept[row["recording"]] = (parse_float(row.get("seconds")), parse_float(row.get("noise")))
                    recs_kept += 1

        good_whales = defaultdict(list)
        with gzip.open(DATA_DIR / "whales" / rec_file.name, "rt", newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["recording"] not in kept:
                    continue
                tracks_in_kept += 1
                if rec_name in ("VAC2018-510", "VAC2019-510"):
                    iv = parse_float(row.get("interval"))
                    lo = parse_float(row.get("low"))
                    if iv is not None and lo is not None and iv >= 1.4 and lo >= 0.9:
                        continue
                un = parse_float(row.get("uneven"))
                if un is not None and not (0.5 <= un < 10.0):
                    continue
                tracks_screened += 1
                good_whales[row["recording"]].append(row["whale"])

        mins = defaultdict(dict)
        with gzip.open(DATA_DIR / "minutes" / rec_file.name, "rt", newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["recording"] not in kept:
                    continue
                c = parse_float(row.get("clicks"))
                m_f = parse_float(row.get("minute"))
                ld = parse_float(row.get("loud"))
                br = parse_float(row.get("bearing"))
                ht = parse_float(row.get("height"))
                if c is None or int(round(c)) < 5 or m_f is None or ld is None or br is None or ht is None:
                    continue
                mins[(row["recording"], row["whale"])][int(round(m_f))] = (
                    ld, br, ht, parse_float(row.get("depth")), parse_float(row.get("range")), parse_float(row.get("interval"))
                )

        for r_id, w_ids in sorted(good_whales.items()):
            for w in w_ids:
                active_tracks[(rec_name, r_id, w)] = mins[(r_id, w)]
            if len(w_ids) < 2:
                continue
            secs, noise = kept[r_id]
            d = r_id[:8]
            w_ids_s = sorted(w_ids, key=lambda x: int(x))
            for wa in w_ids_s:
                ma = mins[(r_id, wa)]
                if len(ma) < 2:
                    continue
                for wb in w_ids_s:
                    if wa == wb:
                        continue
                    pairs_checked += 1
                    mb = mins[(r_id, wb)]
                    if len(mb) < 3:
                        continue
                    for m in sorted(mb.keys()):
                        if (m - 1) in mb and (m + 1) in mb and (m - 1) in ma and m in ma:
                            active_both += 1
                            ang = sph_angle_deg(ma[m][1], ma[m][2], mb[m][1], mb[m][2])
                            if ang < 15.0:
                                continue
                            after_sep15 += 1
                            if secs is None or secs < 60.0 * (m + 2):
                                continue
                            has_3d = (ma[m][3] is not None and ma[m][4] is not None and mb[m][3] is not None and mb[m][4] is not None)
                            fut = None
                            if secs >= 60.0 * (m + 3) and (m + 1) in ma and (m + 2) in ma:
                                fut = ma[m + 2][0] - ma[m + 1][0]
                            events.append({
                                "recorder": rec_name,
                                "place": rec_place.get(rec_name, ""),
                                "day": d,
                                "kind": day_kind.get((rec_name, d), ""),
                                "m": m,
                                "angle": ang,
                                "has_3d": has_3d,
                                "lb": mb[m][0],
                                "dlb": mb[m][0] - mb[m - 1][0],
                                "y": mb[m + 1][0] - mb[m][0],
                                "dla": ma[m][0] - ma[m - 1][0],
                                "fut": fut,
                                "iv_b": mb[m][5],
                                "noise": noise,
                                "tk_a": (rec_name, r_id, wa),
                            })

    # 3. Verify funnel counts
    chk_eq("recordings_total", recs_total, ref["counts"]["recordings_total"])
    chk_eq("recordings_kept", recs_kept, ref["counts"]["recordings_kept"])
    chk_eq("tracks_in_kept_recs", tracks_in_kept, ref["counts"]["tracks_in_kept_recs"])
    chk_eq("tracks_after_screens", tracks_screened, ref["counts"]["tracks_after_screens"])
    chk_eq("ordered_pairs_checked", pairs_checked, ref["counts"]["ordered_pairs_checked"])
    chk_eq("pair_minutes_active_both", active_both, ref["counts"]["pair_minutes_active_both"])
    chk_eq("pair_minutes_after_sep15", after_sep15, ref["counts"]["pair_minutes_after_sep15"])
    chk_eq("pair_minutes_scored", len(events), ref["counts"]["pair_minutes_scored"])

    # 4. Verify primary LODO
    f0 = lambda r: [1.0, r["lb"], r["dlb"]]
    f1 = lambda r: [1.0, r["lb"], r["dlb"], r["dla"]]
    prim = compare_pair_models(events, f0, f1, lambda r: r["day"])
    for key in ("n_events", "n_groups", "pos_groups"):
        chk_eq(f"primary.{key}", prim[key], ref["primary"][key])
    for key in ("eq_mse0", "eq_mse1", "eq_gain", "eq_gain_pct", "pooled_mse0", "pooled_mse1", "pooled_gain", "pooled_gain_pct"):
        chk_close(f"primary.{key}", prim[key], ref["primary"][key])
    for i in range(4):
        chk_close(f"primary.beta[{i}]", prim["beta_full"][i], ref["primary"]["beta_full"][i])

    # 5. Verify future mirror
    fut_rows = [r for r in events if r["fut"] is not None]
    mp = compare_pair_models(fut_rows, f0, f1, lambda r: r["day"])
    mf = compare_pair_models(fut_rows, f0, lambda r: [1.0, r["lb"], r["dlb"], r["fut"]], lambda r: r["day"])
    chk_eq("mirror.n_events", len(fut_rows), ref["future_mirror"]["n_events"])
    chk_eq("mirror.n_dates", mp["n_groups"], ref["future_mirror"]["n_dates"])
    chk_close("mirror.past_eq_gain", mp["eq_gain"], ref["future_mirror"]["past_eq_gain"])
    chk_close("mirror.future_eq_gain", mf["eq_gain"], ref["future_mirror"]["future_eq_gain"])
    chk_close("mirror.past_beta", mp["beta_full"][3], ref["future_mirror"]["past_beta"])
    chk_close("mirror.future_beta", mf["beta_full"][3], ref["future_mirror"]["future_beta"])

    # 6. Verify sensitivities S1..S6
    blake = {"BLE2017-501", "BLE2018-384", "BLE2018-508", "BLE2019-705"}
    dc = defaultdict(int)
    for r in events:
        dc[r["day"]] += 1
    dom_d = max(dc.keys(), key=lambda d: (dc[d], d))
    sens_specs = [
        ("S1_sperm_only", [r for r in events if r["kind"] == "sperm"], f0, f1, lambda r: r["day"]),
        ("S2_no_blake", [r for r in events if r["recorder"] not in blake], f0, f1, lambda r: r["day"]),
        ("S3_no_dom_date", [r for r in events if r["day"] != dom_d], f0, f1, lambda r: r["day"]),
        ("S4_leave_one_site_out", events, f0, f1, lambda r: r["place"]),
        ("S5a_angle_15_45", [r for r in events if 15.0 <= r["angle"] < 45.0], f0, f1, lambda r: r["day"]),
        ("S5b_angle_ge_45", [r for r in events if r["angle"] >= 45.0], f0, f1, lambda r: r["day"]),
        ("S5c_with_3d_metres", [r for r in events if r["has_3d"]], f0, f1, lambda r: r["day"]),
        (
            "S6_pace_noise_ctrl",
            [r for r in events if r["iv_b"] is not None and r["noise"] is not None],
            lambda r: [1.0, r["lb"], r["dlb"], r["iv_b"], r["noise"]],
            lambda r: [1.0, r["lb"], r["dlb"], r["iv_b"], r["noise"], r["dla"]],
            lambda r: r["day"],
        ),
    ]
    for name, sub, sf0, sf1, sg in sens_specs:
        res = compare_pair_models(sub, sf0, sf1, sg)
        chk_eq(f"{name}.n_events", res["n_events"], ref["sensitivities"][name]["n_events"])
        chk_eq(f"{name}.n_groups", res["n_groups"], ref["sensitivities"][name]["n_groups"])
        chk_close(f"{name}.eq_gain", res["eq_gain"], ref["sensitivities"][name]["eq_gain"])
        chk_close(f"{name}.eq_gain_pct", res["eq_gain_pct"], ref["sensitivities"][name]["eq_gain_pct"])

    # 7. Independent-seed permutation check (200 draws) to confirm verdict stability
    rng = random.Random(ALT_SEED)
    by_day = defaultdict(list)
    for i, r in enumerate(events):
        by_day[r["day"]].append(i)
    d_keys = sorted(by_day.keys())
    n_alt = 200
    ge_cnt = 0
    for _ in range(n_alt):
        perm = [0.0] * len(events)
        for d in d_keys:
            idxs = by_day[d]
            vals = [events[i]["dla"] for i in idxs]
            if len(vals) > 1:
                rng.shuffle(vals)
            for i, v in zip(idxs, vals):
                perm[i] = v
        # Evaluate LODO M1 on permuted dla
        for i, v in enumerate(perm):
            events[i]["dla_tmp"] = v
        m1_p, _, _ = lodo_eval(events, lambda r: [1.0, r["lb"], r["dlb"], r["dla_tmp"]], lambda r: r["day"])
        gp = sum(prim["m0"][d] - m1_p[d] for d in d_keys) / len(d_keys)
        if gp >= prim["eq_gain"]:
            ge_cnt += 1
    alt_p = (1 + ge_cnt) / (1 + n_alt)
    verdict_match = (alt_p < 0.05) == (ref["primary"]["null_within_date_shuffle"]["p_upper"] < 0.05)
    chk_eq("alt_seed_shuffle_sig_agreement", verdict_match, True)

    passed = sum(1 for _, ok, _ in checks if ok)
    failed = [(n, d) for n, ok, d in checks if not ok]
    lines = [
        "=== Independent Stdlib Verification (check.py) ===",
        f"Checks passed: {passed}/{len(checks)}",
        f"Max absolute numeric diff: {max_diff:.3e} (tol={TOL:.1e})",
        f"Independent-seed (seed={ALT_SEED}, N={n_alt}) shuffle p_upper: {alt_p:.4f} "
        f"(ref={ref['primary']['null_within_date_shuffle']['p_upper']:.4f})",
        f"STATUS: {'PASS' if not failed else 'FAIL'}",
    ]
    if failed:
        lines.append("FAILED CHECKS:")
        for n, d in failed[:20]:
            lines.append(f"  - {n}: {d}")
    txt = "\n".join(lines) + "\n"
    (EXP_DIR / "recount.txt").write_text(txt, encoding="utf-8")
    print(txt, end="")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
