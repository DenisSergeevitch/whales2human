#!/usr/bin/env python3
"""Pre-registered 2-whale physical overlap lock scorer (dt == 0 s vs dt == 1 s).
Implements experiments/pacific-overlap-lock/plan.md (commit ccfa838f60).
Reads external tables from --data-dir (never redistributed) and writes only
derived per-day / aggregate summaries: pacific_days.csv, dominica_benchmark.csv,
and results.txt.
"""
import argparse
import csv
import hashlib
import math
import os
from collections import Counter, defaultdict
from datetime import datetime

import numpy as np

PLAN_COMMIT = "ccfa838f60"
HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

SHA_S02 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
SHA_TIMES = "8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01"
SHA_RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

IC_COLS = [f"ICI{i}" for i in range(1, 31)]
PAUSE = 300
MIN_PAIRS = 5
BOOT_N = 10000
BOOT_SEED = 20261228


def check_sha(path, expected):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    assert h == expected, f"SHA-256 mismatch for {path}: {h} != {expected}"
    return h


def load_pacific(times_path, s02_path):
    """Returns day -> list of (sec, coda_type_or_None, clan, year, nclicks, icis_tuple, dur_s)."""
    check_sha(times_path, SHA_TIMES)
    check_sha(s02_path, SHA_S02)
    with open(s02_path, encoding="utf-8-sig") as f:
        s02_rows = {i: r for i, r in enumerate(csv.DictReader(f), 1)}
    with open(times_path, encoding="utf-8") as f:
        t_rows = list(csv.DictReader(f))

    doubled_days = {r["time"][:10] for r in t_rows if r["gaps"] == "doubled"}
    raw_by_day = defaultdict(list)
    for r in t_rows:
        day = r["time"][:10]
        yr = int(r["time"][:4])
        if day in doubled_days or yr >= 2013 or r["note"] == "year differs":
            continue
        s = s02_rows[int(r["row"])]
        sec = int((datetime.fromisoformat(r["time"]) - datetime(1980, 1, 1)).total_seconds())
        ncl = int(s["nclicks"])
        icis = tuple(float(s[c]) if s[c] not in ("", "NA", "#N/A") else 0.0 for c in IC_COLS)
        dur = float(sum(x for x in icis[: max(0, ncl - 1)] if x > 0))
        ct = s["coda_type"].strip()
        if not ct or ct == "#N/A":
            ct = None
        raw_by_day[day].append((sec, ct, s["clan_name"].strip(), yr, ncl, icis, dur))

    # Exact #4403 thin() deduplication
    out = {}
    n_raw = 0
    n_thinned = 0
    for day, v in raw_by_day.items():
        v_sorted = sorted(v, key=lambda c: c[0])
        n_raw += len(v_sorted)
        keep = []
        for c in v_sorted:
            if c[4] >= 4 and any(
                abs(c[0] - k[0]) <= 2
                and k[4] == c[4]
                and max(abs(a - b) for a, b in zip(c[5], k[5])) <= 0.001
                for k in keep[-30:]
            ):
                continue
            keep.append(c)
        n_thinned += len(keep)
        out[day] = keep
    return out, n_raw, n_thinned, len(doubled_days)


def split_sessions(v):
    sess = [[]]
    for c in v:
        if sess[-1] and c[0] - sess[-1][-1][0] > PAUSE:
            sess.append([])
        sess[-1].append(c)
    return sess


def exact_chance(types):
    n = len(types)
    if n < 2:
        return None
    return sum(k * (k - 1) for k in Counter(types).values()) / (n * (n - 1))


def is_near_dup(a, b, tol_s):
    if a[4] != b[4] or a[4] < 3:
        return False
    return max(abs(x - y) for x, y in zip(a[5], b[5])) <= tol_s


def pearson_r(xs, ys):
    if len(xs) < 10:
        return float("nan")
    ax = np.asarray(xs, float)
    ay = np.asarray(ys, float)
    sx, sy = ax.std(), ay.std()
    if sx == 0 or sy == 0:
        return float("nan")
    return float(np.mean((ax - ax.mean()) * (ay - ay.mean())) / (sx * sy))


def boot_ci(vals, seed=BOOT_SEED):
    arr = np.asarray(vals, float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(BOOT_N, len(arr)))
    means = arr[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(arr.mean()), float(lo), float(hi)


def score_pacific(data):
    day_rows = []
    # For global duration correlation checks (within-session demeaned)
    dur_pairs = defaultdict(lambda: ([], []))
    drop_counts = {"tot_s0_pairs": 0, "drop_10ms": 0, "drop_20ms": 0, "keep_diff_ncl_or_dur50": 0}

    for day in sorted(data.keys()):
        v = data[day]
        yr = v[0][3]
        clan = Counter(c[2] for c in v).most_common(1)[0][0]
        sess_list = split_sessions(v)

        s0_all = []       # (same, c0)
        s0_10 = []
        s0_20 = []
        s0_diff = []      # diff nclicks or abs(dur diff) > 0.050 s
        steps = defaultdict(list)  # bin -> list of (same_frac, c0)
        day_dur = defaultdict(lambda: ([], []))
        far_all = []      # (same, c0) for 61-300 s

        for s in sess_list:
            s_typed = [c for c in s if c[1] is not None]
            c0 = exact_chance([c[1] for c in s_typed])
            if c0 is None:
                continue
            durs = [c[6] for c in s_typed if c[6] > 0]
            dur_mu = float(np.mean(durs)) if len(durs) >= 3 else None

            # Group typed codas by whole second
            by_sec = defaultdict(list)
            for c in s_typed:
                by_sec[c[0]].append(c)

            # 1. Unordered pairs inside the same whole second (dt == 0 s)
            for sec, grp in by_sec.items():
                m = len(grp)
                for i in range(m):
                    for j in range(i + 1, m):
                        a, b = grp[i], grp[j]
                        same = 1.0 if a[1] == b[1] else 0.0
                        s0_all.append((same, c0))
                        drop_counts["tot_s0_pairs"] += 1
                        if is_near_dup(a, b, 0.010):
                            drop_counts["drop_10ms"] += 1
                        else:
                            s0_10.append((same, c0))
                        if is_near_dup(a, b, 0.020):
                            drop_counts["drop_20ms"] += 1
                        else:
                            s0_20.append((same, c0))
                        if (a[4] != b[4]) or (abs(a[6] - b[6]) > 0.050):
                            s0_diff.append((same, c0))
                            drop_counts["keep_diff_ncl_or_dur50"] += 1
                        if dur_mu is not None and a[6] > 0 and b[6] > 0:
                            da, db = a[6] - dur_mu, b[6] - dur_mu
                            day_dur["s0"][0].append(da); day_dur["s0"][1].append(db)
                            dur_pairs["s0"][0].append(da); dur_pairs["s0"][1].append(db)
                            day_dur["s0"][0].append(db); day_dur["s0"][1].append(da)
                            dur_pairs["s0"][0].append(db); dur_pairs["s0"][1].append(da)

            # 2. Consecutive timestamp steps (exact #4403 definition)
            st = sorted(by_sec.keys())
            for ta, tb in zip(st, st[1:]):
                dt = tb - ta
                A, B = by_sec[ta], by_sec[tb]
                sf = sum(1.0 for x in A for y in B if x[1] == y[1]) / (len(A) * len(B))
                if dt == 1:
                    steps["s1"].append((sf, c0))
                    steps["s1_10"].append((sf, c0))
                elif dt == 2:
                    steps["s2"].append((sf, c0))
                    steps["s1_10"].append((sf, c0))
                elif 3 <= dt <= 5:
                    steps["s3_5"].append((sf, c0))
                    steps["s3_10"].append((sf, c0))
                    steps["s1_10"].append((sf, c0))
                elif 6 <= dt <= 10:
                    steps["s6_10"].append((sf, c0))
                    steps["s3_10"].append((sf, c0))
                    steps["s1_10"].append((sf, c0))
                if dur_mu is not None and dt in (1, 2) or (dur_mu is not None and 3 <= dt <= 10):
                    dkey = "s1" if dt == 1 else ("s2" if dt == 2 else "s3_10")
                    for x in A:
                        for y in B:
                            if x[6] > 0 and y[6] > 0:
                                dx, dy = x[6] - dur_mu, y[6] - dur_mu
                                day_dur[dkey][0].append(dx); day_dur[dkey][1].append(dy)
                                dur_pairs[dkey][0].append(dx); dur_pairs[dkey][1].append(dy)

            # 3. All-pair far baseline (61-300 s)
            n_s = len(s_typed)
            for i in range(n_s):
                ti = s_typed[i][0]
                for j in range(i + 1, n_s):
                    dt = s_typed[j][0] - ti
                    if dt > 300:
                        break
                    if dt >= 61:
                        same = 1.0 if s_typed[i][1] == s_typed[j][1] else 0.0
                        far_all.append((same, c0))
                        if dur_mu is not None and s_typed[i][6] > 0 and s_typed[j][6] > 0:
                            dx, dy = s_typed[i][6] - dur_mu, s_typed[j][6] - dur_mu
                            day_dur["far"][0].append(dx); day_dur["far"][1].append(dy)
                            dur_pairs["far"][0].append(dx); dur_pairs["far"][1].append(dy)

        def agg(lst):
            if not lst:
                return 0, "", ""
            return len(lst), round(float(np.mean([x[0] for x in lst])), 6), round(float(np.mean([x[1] for x in lst])), 6)

        n0, sm0, c0_0 = agg(s0_all)
        n0_10, sm0_10, c0_10 = agg(s0_10)
        n0_20, sm0_20, c0_20 = agg(s0_20)
        n0_df, sm0_df, c0_df = agg(s0_diff)
        n1, sm1, c0_1 = agg(steps["s1"])
        n2, sm2, c0_2 = agg(steps["s2"])
        n35, sm35, c0_35 = agg(steps["s3_5"])
        n610, sm610, c0_610 = agg(steps["s6_10"])
        n310, sm310, c0_310 = agg(steps["s3_10"])
        n110, sm110, c0_110 = agg(steps["s1_10"])
        nfar, smfar, c0_far = agg(far_all)

        def dr(k):
            r = pearson_r(day_dur[k][0], day_dur[k][1])
            return "" if math.isnan(r) else round(r, 5)

        day_rows.append({
            "day": day, "year": yr, "clan": clan,
            "n_s0": n0, "same_s0": sm0, "c0_s0": c0_0,
            "n_s0_10ms": n0_10, "same_s0_10ms": sm0_10, "c0_s0_10ms": c0_10,
            "n_s0_20ms": n0_20, "same_s0_20ms": sm0_20, "c0_s0_20ms": c0_20,
            "n_s0_diff": n0_df, "same_s0_diff": sm0_df, "c0_s0_diff": c0_df,
            "n_s1": n1, "same_s1": sm1, "c0_s1": c0_1,
            "n_s2": n2, "same_s2": sm2, "c0_s2": c0_2,
            "n_s3_5": n35, "same_s3_5": sm35, "c0_s3_5": c0_35,
            "n_s6_10": n610, "same_s6_10": sm610, "c0_s6_10": c0_610,
            "n_s3_10": n310, "same_s3_10": sm310, "c0_s3_10": c0_310,
            "n_s1_10": n110, "same_s1_10": sm110, "c0_s1_10": c0_110,
            "n_far": nfar, "same_far": smfar, "c0_far": c0_far,
            "dur_r_s0": dr("s0"), "dur_r_s1": dr("s1"), "dur_r_s2": dr("s2"),
            "dur_r_s3_10": dr("s3_10"), "dur_r_far": dr("far"),
        })

    global_dur = {k: pearson_r(dur_pairs[k][0], dur_pairs[k][1]) for k in ("s0", "s1", "s2", "s3_10", "far")}
    return day_rows, drop_counts, global_dur


def load_cross_tag_dups():
    p = os.path.join(REPO_ROOT, "tools", "coda-pairs.csv")
    dups = set()
    if not os.path.exists(p):
        return dups
    with open(p, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            # Mark second row of each cross-tag pair by codaNUM2018 if present
            for k in ("coda_b", "codaNUM2018_b", "b"):
                if k in r and r[k]:
                    dups.add(r[k])
    return dups


def eval_dominica(retag_path, drop_nums=None):
    by_tag = defaultdict(list)
    with open(retag_path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if drop_nums and r.get("codaNUM2018") in drop_nums:
                continue
            ct = r.get("guy_coda_type", "").strip()
            if not ct or ct in ("#N/A", "NA", "nan"):
                ct = None
            by_tag[r["Tag"]].append((float(r["TsTo"]), float(r["Duration"]), ct, r["Whale"].strip(), r["REC"]))
    for k in by_tag:
        by_tag[k].sort(key=lambda x: x[0])

    bins = ["all_s0", "all_s1", "all_s2", "all_s3_10", "x_s0", "x_s1", "x_s2", "same_1_10", "x_0_1_xcross", "x_1_2_xcross", "x_3_10_xcross"]
    tvals = {b: [] for b in bins}
    cnts = Counter()
    for tag, arr in by_tag.items():
        sess = [[]]
        for x in arr:
            if sess[-1] and (x[4] != sess[-1][-1][4] or x[0] - sess[-1][-1][0] > 300.0):
                sess.append([])
            sess[-1].append(x)
        per = defaultdict(list)
        for s in sess:
            s_ok = [x for x in s if x[2] is not None]
            c0 = exact_chance([x[2] for x in s_ok])
            if c0 is None or len(s_ok) < 5:
                continue
            # cross-whale exact baseline
            wt = defaultdict(Counter)
            for x in s_ok:
                wt[x[3]][x[2]] += 1
            ws = list(wt.keys())
            tx = sx = 0
            for i in range(len(ws)):
                for j in range(i + 1, len(ws)):
                    ci, cj = wt[ws[i]], wt[ws[j]]
                    tx += sum(ci.values()) * sum(cj.values())
                    sx += sum(ci[t] * cj[t] for t in ci if t in cj)
            c_cross = sx / tx if tx > 0 else None

            for a, b in zip(s_ok, s_ok[1:]):
                dt = b[0] - a[0]
                ds = int(math.floor(b[0])) - int(math.floor(a[0]))
                exc = (1.0 if a[2] == b[2] else 0.0) - c0
                is_x = a[3] != b[3]
                if ds == 0:
                    per["all_s0"].append(exc)
                    if is_x:
                        per["x_s0"].append(exc)
                elif ds == 1:
                    per["all_s1"].append(exc)
                    if is_x:
                        per["x_s1"].append(exc)
                elif ds == 2:
                    per["all_s2"].append(exc)
                    if is_x:
                        per["x_s2"].append(exc)
                elif 3 <= ds <= 10:
                    per["all_s3_10"].append(exc)
                if not is_x and 1.0 <= dt <= 10.0:
                    per["same_1_10"].append(exc)
                if is_x and c_cross is not None:
                    excx = (1.0 if a[2] == b[2] else 0.0) - c_cross
                    if 0 <= dt < 1.0:
                        per["x_0_1_xcross"].append(excx)
                    elif 1.0 <= dt < 2.0:
                        per["x_1_2_xcross"].append(excx)
                    elif 3.0 <= dt <= 10.0:
                        per["x_3_10_xcross"].append(excx)
        for b in bins:
            if len(per[b]) >= 3:
                tvals[b].append(float(np.mean(per[b])))
                cnts[b] += len(per[b])
    return {b: (float(np.mean(v)) if v else float("nan"), len(v), cnts[b]) for b, v in tvals.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--dom-dir", default="/tmp/w2h_overlap_dev")
    args = ap.parse_args()

    times_p = os.path.join(args.data_dir, "times.csv")
    s02_p = os.path.join(args.data_dir, "pacific_coda_data.csv")
    retag_p = os.path.join(args.dom_dir, "retag.csv")
    check_sha(retag_p, SHA_RETAG)

    data, n_raw, n_thin, n_dbl_days = load_pacific(times_p, s02_p)
    day_rows, drop_counts, global_dur = score_pacific(data)

    # Write pacific_days.csv
    pac_csv = os.path.join(HERE, "pacific_days.csv")
    with open(pac_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(day_rows[0].keys()))
        w.writeheader()
        w.writerows(day_rows)

    def bin_summary(label, nk, sk, ck, min_n=MIN_PAIRS):
        sub = [r for r in day_rows if r[nk] >= min_n]
        if len(sub) < 3:
            return {"label": label, "days": len(sub), "pairs": sum(r[nk] for r in sub), "mean": float("nan"), "lo": float("nan"), "hi": float("nan"), "loyo_lo": float("nan"), "loyo_hi": float("nan"), "pos": 0}
        exs = [r[sk] - r[ck] for r in sub]
        yrs = [r["year"] for r in sub]
        mu, lo, hi = boot_ci(exs)
        loyos = [float(np.mean([e for e, y in zip(exs, yrs) if y != yr])) for yr in sorted(set(yrs))]
        return {
            "label": label, "days": len(sub), "pairs": sum(r[nk] for r in sub),
            "same": float(np.mean([r[sk] for r in sub])),
            "c0": float(np.mean([r[ck] for r in sub])),
            "mean": mu, "lo": lo, "hi": hi,
            "loyo_lo": min(loyos), "loyo_hi": max(loyos),
            "lodo_lo": min(float(np.mean(exs[:i] + exs[i + 1:])) for i in range(len(exs))),
            "lodo_hi": max(float(np.mean(exs[:i] + exs[i + 1:])) for i in range(len(exs))),
            "pos": sum(e > 0 for e in exs),
            "rows": sub,
        }

    def paired_diff(label, n1k, s1k, c1k, n0k, s0k, c0k, min_n=MIN_PAIRS):
        sub = [r for r in day_rows if r[n1k] >= min_n and r[n0k] >= min_n]
        if len(sub) < 3:
            return {"label": label, "days": len(sub), "mean": float("nan"), "lo": float("nan"), "hi": float("nan"), "loyo_lo": float("nan"), "pos": 0}
        ds = [(r[s1k] - r[c1k]) - (r[s0k] - r[c0k]) for r in sub]
        yrs = [r["year"] for r in sub]
        mu, lo, hi = boot_ci(ds)
        loyos = [float(np.mean([e for e, y in zip(ds, yrs) if y != yr])) for yr in sorted(set(yrs))]
        return {"label": label, "days": len(sub), "mean": mu, "lo": lo, "hi": hi, "loyo_lo": min(loyos), "loyo_hi": max(loyos), "pos": sum(e > 0 for e in ds)}

    s0 = bin_summary("dt == 0 s (all, min5)", "n_s0", "same_s0", "c0_s0", 5)
    s0_m10 = bin_summary("dt == 0 s (all, min10)", "n_s0", "same_s0", "c0_s0", 10)
    s0_10ms = bin_summary("dt == 0 s (drop <=10ms dup)", "n_s0_10ms", "same_s0_10ms", "c0_s0_10ms", 5)
    s0_20ms = bin_summary("dt == 0 s (drop <=20ms dup)", "n_s0_20ms", "same_s0_20ms", "c0_s0_20ms", 5)
    s0_diff = bin_summary("dt == 0 s (diff ncl or >50ms)", "n_s0_diff", "same_s0_diff", "c0_s0_diff", 5)
    s1 = bin_summary("dt == 1 s (min5)", "n_s1", "same_s1", "c0_s1", 5)
    s2 = bin_summary("dt == 2 s (min5)", "n_s2", "same_s2", "c0_s2", 5)
    s35 = bin_summary("dt = 3-5 s (min5)", "n_s3_5", "same_s3_5", "c0_s3_5", 5)
    s610 = bin_summary("dt = 6-10 s (min5)", "n_s6_10", "same_s6_10", "c0_s6_10", 5)
    s310 = bin_summary("dt = 3-10 s (min5)", "n_s3_10", "same_s3_10", "c0_s3_10", 5)
    s110 = bin_summary("dt = 1-10 s (#4403 check, min20)", "n_s1_10", "same_s1_10", "c0_s1_10", 20)
    sfar = bin_summary("all pairs 61-300 s (min20)", "n_far", "same_far", "c0_far", 20)
    d10 = paired_diff("paired dt1 - dt0 (min5 both)", "n_s1", "same_s1", "c0_s1", "n_s0", "same_s0", "c0_s0", 5)
    d20 = paired_diff("paired dt2 - dt0 (min5 both)", "n_s2", "same_s2", "c0_s2", "n_s0", "same_s0", "c0_s0", 5)
    d10_10ms = paired_diff("paired dt1 - dt0_10ms (min5)", "n_s1", "same_s1", "c0_s1", "n_s0_10ms", "same_s0_10ms", "c0_s0_10ms", 5)

    # Pre-registered verdict rules
    listener_pass = (
        s1["mean"] >= 0.030 and s1["lo"] > 0 and s1["loyo_lo"] > 0
        and d10["mean"] >= 0.025 and d10["lo"] > 0 and d10["loyo_lo"] > 0
    )
    chorus_match = (
        (not listener_pass)
        and s0["mean"] >= 0.030 and s0["lo"] > 0 and s0["loyo_lo"] > 0
        and s0_10ms["mean"] >= 0.025 and s0_10ms["lo"] > 0
    )
    verdict = "LISTENER_PASS" if listener_pass else ("CHORUS_MATCH" if chorus_match else "FAIL")

    # Dominica benchmark (raw and cross-tag deduplicated)
    dom_real = eval_dominica(retag_p)
    dom_dups = load_cross_tag_dups()
    dom_real_dedup = eval_dominica(retag_p, drop_nums=dom_dups)
    turned = [eval_dominica(os.path.join(args.dom_dir, "worlds_turned", f"turned{i:02d}", "retag.csv")) for i in range(1, 21)]
    family = [eval_dominica(os.path.join(args.dom_dir, "worlds_family", f"family{i:02d}", "retag.csv")) for i in range(1, 21)]

    dom_csv = os.path.join(HERE, "dominica_benchmark.csv")
    dom_rows = []
    for b in dom_real:
        rv, rt, rn = dom_real[b]
        dv, dt_, dn = dom_real_dedup[b]
        tvs = [w[b][0] for w in turned if not math.isnan(w[b][0])]
        fvs = [w[b][0] for w in family if not math.isnan(w[b][0])]
        dom_rows.append({
            "bin": b, "real_mean": round(rv, 5), "real_tags": rt, "real_pairs": rn,
            "dedup_mean": round(dv, 5), "dedup_tags": dt_, "dedup_pairs": dn,
            "turned20_mean": round(float(np.mean(tvs)), 5), "turned20_max": round(float(np.max(tvs)), 5),
            "family20_mean": round(float(np.mean(fvs)), 5), "family20_max": round(float(np.max(fvs)), 5),
            "beat_turned": sum(rv > x for x in tvs), "beat_family": sum(rv > x for x in fvs),
        })
    with open(dom_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dom_rows[0].keys()))
        w.writeheader()
        w.writerows(dom_rows)

    def fmt(x):
        if math.isnan(x["mean"]):
            return f"  {x['label']:34s}  days={x['days']:2d} (insufficient)"
        return (
            f"  {x['label']:34s}  days={x['days']:2d} pairs={x['pairs']:5d}  "
            f"same={x['same']:.3f} c0={x['c0']:.3f}  exc={x['mean']:+.4f} [{x['lo']:+.4f}, {x['hi']:+.4f}]  "
            f"LOYO=[{x['loyo_lo']:+.4f}, {x['loyo_hi']:+.4f}]  pos={x['pos']}/{x['days']}"
        )

    lines = [
        "Pacific Two-Whale Physical Overlap Lock (dt == 0 s vs dt == 1 s) Results",
        f"Plan commit: {PLAN_COMMIT}  |  S02 raw rows joined: {n_raw}  |  After #4403 thin(): {n_thin}  |  Doubled days dropped: {n_dbl_days}",
        f"dt==0 s duplicate guard counts: total={drop_counts['tot_s0_pairs']}  dropped_10ms={drop_counts['drop_10ms']} ({100*drop_counts['drop_10ms']/max(1,drop_counts['tot_s0_pairs']):.1f}%)  dropped_20ms={drop_counts['drop_20ms']} ({100*drop_counts['drop_20ms']/max(1,drop_counts['tot_s0_pairs']):.1f}%)  diff_ncl_or_dur50={drop_counts['keep_diff_ncl_or_dur50']}",
        f"PRE-REGISTERED VERDICT: {verdict}",
        "",
        "--- PACIFIC S02 + #4403 CLOCK (equal weight per day, 10,000 day-boot seed=20261228) ---",
        fmt(s0),
        fmt(s0_m10),
        fmt(s0_10ms),
        fmt(s0_20ms),
        fmt(s0_diff),
        fmt(s1),
        fmt(s2),
        fmt(s35),
        fmt(s610),
        fmt(s310),
        fmt(s110),
        fmt(sfar),
        "",
        "--- PAIRED SAME-DAY CAUSAL JUMP TESTS ---",
        f"  {d10['label']:34s}  days={d10['days']:2d}  diff={d10['mean']:+.4f} [{d10['lo']:+.4f}, {d10['hi']:+.4f}]  LOYO_min={d10['loyo_lo']:+.4f}  pos={d10['pos']}/{d10['days']}",
        f"  {d20['label']:34s}  days={d20['days']:2d}  diff={d20['mean']:+.4f} [{d20['lo']:+.4f}, {d20['hi']:+.4f}]  LOYO_min={d20['loyo_lo']:+.4f}  pos={d20['pos']}/{d20['days']}",
        f"  {d10_10ms['label']:34s}  days={d10_10ms['days']:2d}  diff={d10_10ms['mean']:+.4f} [{d10_10ms['lo']:+.4f}, {d10_10ms['hi']:+.4f}]  LOYO_min={d10_10ms['loyo_lo']:+.4f}  pos={d10_10ms['pos']}/{d10_10ms['days']}",
        "",
        "--- CLAN SPLITS (dt == 0 s, dt == 1 s, dt = 3-10 s; days with >=5 pairs) ---",
    ]
    for clan in sorted({r["clan"] for r in day_rows if r["clan"]}):
        c_s0 = [r["same_s0"] - r["c0_s0"] for r in day_rows if r["clan"] == clan and r["n_s0"] >= 5]
        c_s1 = [r["same_s1"] - r["c0_s1"] for r in day_rows if r["clan"] == clan and r["n_s1"] >= 5]
        c_s310 = [r["same_s3_10"] - r["c0_s3_10"] for r in day_rows if r["clan"] == clan and r["n_s3_10"] >= 5]
        if c_s0 or c_s1:
            t0 = f"{np.mean(c_s0):+.4f} ({len(c_s0)}d)" if c_s0 else "n/a"
            t1 = f"{np.mean(c_s1):+.4f} ({len(c_s1)}d)" if c_s1 else "n/a"
            t3 = f"{np.mean(c_s310):+.4f} ({len(c_s310)}d)" if c_s310 else "n/a"
            lines.append(f"  clan {clan:6s}: s0={t0:16s}  s1={t1:16s}  s3_10={t3}")

    lines.append("")
    lines.append("--- CONTINUOUS DURATION TEMPO CORRELATION (within-session demeaned) ---")
    for k in ("s0", "s1", "s2", "s3_10", "far"):
        d_vals = [float(r[f"dur_r_{k}"]) for r in day_rows if r[f"dur_r_{k}"] != ""]
        d_mu = f"{np.mean(d_vals):+.4f} ({len(d_vals)}d)" if d_vals else "n/a"
        lines.append(f"  {k:6s}: pooled_r={global_dur[k]:+.4f}  |  day_mean_r={d_mu}")

    lines.append("")
    lines.append("--- DOMINICA S19A BENCHMARK vs 20 turned + 20 family no_answer.py worlds ---")
    for r in dom_rows:
        lines.append(
            f"  {r['bin']:14s}: real={r['real_mean']:+.4f} ({r['real_tags']:2d}t,{r['real_pairs']:4d}p) "
            f"dedup={r['dedup_mean']:+.4f} | T20={r['turned20_mean']:+.4f} [max {r['turned20_max']:+.4f}] "
            f"| F20={r['family20_mean']:+.4f} [max {r['family20_max']:+.4f}] | beat {r['beat_turned']:2d}/20 T, {r['beat_family']:2d}/20 F"
        )

    res_txt = "\n".join(lines) + "\n"
    with open(os.path.join(HERE, "results.txt"), "w") as f:
        f.write(res_txt)
    print(res_txt)


if __name__ == "__main__":
    main()
