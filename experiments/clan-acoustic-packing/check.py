#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/clan-acoustic-packing/results.json.

ZERO imports from score.py. Independently reads pacific_coda_data.csv, verifies SHA-256,
hygiene counts, rarefaction draws, exact permutation p-values, 95% draw intervals,
LOCO ranges, all sensitivities, and the pre-registered verdict.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import os
import random
import sys
from pathlib import Path

EXPECTED_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
DEFAULT_DATA = str(
    Path(os.environ.get("WHALES2HUMAN_INPUTS", str(Path.home() / "whales2human-inputs")))
    / "S02"
    / "pacific_coda_data.csv"
)
DEFAULT_RESULTS = str(Path(__file__).resolve().parent / "results.json")
BAD_TOKENS = {"", "#N/A", "NA", "UNK"}
TOL = 1e-11


def compute_sha256(fpath: str) -> str:
    hasher = hashlib.sha256()
    with open(fpath, "rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            hasher.update(buf)
    return hasher.hexdigest()


def parse_num(text: str):
    t = text.strip()
    if t.upper() in BAD_TOKENS:
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def read_and_clean(fpath: str):
    actual_sha = compute_sha256(fpath)
    if actual_sha != EXPECTED_SHA:
        raise AssertionError(f"SHA mismatch: {actual_sha} != {EXPECTED_SHA}")

    counts = {
        "raw_rows": 0,
        "dropped_missing_meta": 0,
        "dropped_nclicks": 0,
        "dropped_year": 0,
        "dropped_ici": 0,
        "dropped_exact_dup": 0,
        "kept_rows": 0,
    }
    dedup = set()
    clan_rows = {}

    with open(fpath, "r", encoding="utf-8-sig", newline="") as fh:
        for rec in csv.DictReader(fh):
            counts["raw_rows"] += 1
            c = (rec.get("clan_name") or "").strip()
            ct = (rec.get("coda_type") or "").strip()
            gv = (rec.get("grpvar") or "").strip()
            lc = (rec.get("loc") or "").strip()
            dt = (rec.get("date") or "").strip()

            if (
                c.upper() in BAD_TOKENS
                or ct.upper() in BAD_TOKENS
                or gv.upper() in BAD_TOKENS
                or lc.upper() in BAD_TOKENS
            ):
                counts["dropped_missing_meta"] += 1
                continue

            try:
                nk = int((rec.get("nclicks") or "").strip())
            except ValueError:
                counts["dropped_nclicks"] += 1
                continue
            if not (3 <= nk <= 31):
                counts["dropped_nclicks"] += 1
                continue

            try:
                yr = int((rec.get("year") or "").strip())
            except ValueError:
                counts["dropped_year"] += 1
                continue
            if not (1900 <= yr <= 2100):
                counts["dropped_year"] += 1
                continue

            m = nk - 1
            gaps = []
            ok = True
            for idx in range(1, m + 1):
                val = parse_num(rec.get(f"ICI{idx}", ""))
                if val is None or val <= 0.02 or val > 3.0:
                    ok = False
                    break
                gaps.append(val)
            if ok:
                for idx in range(m + 1, 31):
                    raw = (rec.get(f"ICI{idx}") or "").strip()
                    if raw == "":
                        continue
                    val = parse_num(raw)
                    if val is None or val != 0.0:
                        ok = False
                        break
            if not ok:
                counts["dropped_ici"] += 1
                continue

            key = (dt, gv, c, lc, ct, nk, tuple(round(x, 6) for x in gaps))
            if key in dedup:
                counts["dropped_exact_dup"] += 1
                continue
            dedup.add(key)

            total_d = sum(gaps)
            ld = math.log(total_d)
            rel = tuple(x / total_d for x in gaps)
            is_fine = any(abs(round(x * 1000.0) % 10) != 0 for x in gaps)

            clan_rows.setdefault(c, []).append((ct, nk, yr, ld, rel, is_fine, dt))
            counts["kept_rows"] += 1

    return clan_rows, counts


def rank_vec(vals):
    n = len(vals)
    indexed = sorted(enumerate(vals), key=lambda p: p[1])
    out = [0.0] * n
    pos = 0
    while pos < n:
        end = pos
        while end + 1 < n and indexed[end + 1][1] == indexed[pos][1]:
            end += 1
        r = 0.5 * (pos + end) + 1.0
        for t in range(pos, end + 1):
            out[indexed[t][0]] = r
        pos = end + 1
    return out


def corr_pearson(a, b):
    n = len(a)
    ma = sum(a) / n
    mb = sum(b) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    if sa == 0.0 or sb == 0.0:
        return 0.0
    return num / (sa * sb)


def corr_spearman(a, b):
    return corr_pearson(rank_vec(a), rank_vec(b))


def perm_test(a, b, direction):
    ra = rank_vec(a)
    rb = rank_vec(b)
    n = len(ra)
    obs = corr_pearson(ra, rb)
    ma = sum(ra) / n
    mb = sum(rb) / n
    ca = [x - ma for x in ra]
    cb = [y - mb for y in rb]
    denom = math.sqrt(sum(x * x for x in ca)) * math.sqrt(sum(y * y for y in cb))
    tot = 0
    two = 0
    one = 0
    for p in itertools.permutations(cb):
        tot += 1
        r = 0.0 if denom == 0.0 else sum(x * y for x, y in zip(ca, p)) / denom
        if abs(r) >= abs(obs) - 1e-12:
            two += 1
        if direction == "less":
            if r <= obs + 1e-12:
                one += 1
        else:
            if r >= obs - 1e-12:
                one += 1
    return obs, tot, two / tot, one / tot


def lin_quant(arr, q):
    s = sorted(arr)
    idx = q * (len(s) - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return s[lo]
    w = idx - lo
    return s[lo] * (1.0 - w) + s[hi] * w


def l2(u, v):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(u, v)))


def eval_draw(sample, min_n):
    buckets = {}
    for ct, nk, _yr, ld, rel, _fg, _dt in sample:
        buckets.setdefault((ct, nk), []).append((ld, rel))

    by_k = {}
    all_ld = []
    for (_ct, nk), items in buckets.items():
        if len(items) < min_n:
            continue
        cnt = len(items)
        mld = sum(x[0] for x in items) / cnt
        m = nk - 1
        mr = tuple(sum(x[1][j] for x in items) / cnt for j in range(m))
        by_k.setdefault(nk, []).append((mld, mr))
        all_ld.append(mld)

    K = len(all_ld)
    if K < 2:
        return None

    K_paired = 0
    s_nnd = s_spr = s_mpd = 0.0
    s_nnd_r = s_spr_r = 0.0
    s_nnd_d = s_spr_d = 0.0

    for nk, pts in by_k.items():
        kk = len(pts)
        if kk < 2:
            continue
        K_paired += kk
        m = nk - 1
        jvecs = [(p[0], *p[1]) for p in pts]
        rvecs = [p[1] for p in pts]
        dvals = [p[0] for p in pts]
        cj = tuple(sum(v[d] for v in jvecs) / kk for d in range(1 + m))
        cr = tuple(sum(v[d] for v in rvecs) / kk for d in range(m))
        cd = sum(dvals) / kk

        for i in range(kk):
            bj = br = bd = math.inf
            psum = 0.0
            for j in range(kk):
                if i == j:
                    continue
                dj = l2(jvecs[i], jvecs[j])
                dr = l2(rvecs[i], rvecs[j])
                dd = abs(dvals[i] - dvals[j])
                psum += dj
                if dj < bj:
                    bj = dj
                if dr < br:
                    br = dr
                if dd < bd:
                    bd = dd
            s_nnd += bj
            s_spr += l2(jvecs[i], cj)
            s_mpd += psum / (kk - 1)
            s_nnd_r += br
            s_spr_r += l2(rvecs[i], cr)
            s_nnd_d += bd
            s_spr_d += abs(dvals[i] - cd)

    if K_paired == 0:
        return None

    sd = sorted(all_ld)
    md = sum(sd) / K
    nnd_all = 0.0
    for i in range(K):
        dl = sd[i] - sd[i - 1] if i > 0 else math.inf
        dr = sd[i + 1] - sd[i] if i + 1 < K else math.inf
        nnd_all += min(dl, dr)
    nnd_all /= K
    spr_all = sum(abs(x - md) for x in sd) / K
    rng_all = sd[-1] - sd[0]

    return {
        "K": float(K),
        "K_paired": float(K_paired),
        "mean_NND": s_nnd / K_paired,
        "mean_Spread": s_spr / K_paired,
        "mean_MPD": s_mpd / K_paired,
        "NND_rhythm_only": s_nnd_r / K_paired,
        "Spread_rhythm_only": s_spr_r / K_paired,
        "NND_dur_within_k": s_nnd_d / K_paired,
        "Spread_dur_within_k": s_spr_d / K_paired,
        "NND_dur_overall": nnd_all,
        "Spread_dur_overall": spr_all,
        "Range_dur_overall": rng_all,
    }


def check_close(label, actual, expected, tracker):
    diff = abs(actual - expected)
    if diff > tracker[0]:
        tracker[0] = diff
    if diff > TOL:
        raise AssertionError(f"Mismatch at {label}: actual={actual} expected={expected} diff={diff}")


def verify_block(name, clan_rows, block, tracker):
    min_gate = 100
    clans = sorted(c for c, rows in clan_rows.items() if len(rows) >= min_gate)
    assert clans == block["clans"], f"{name}: clans mismatch {clans} vs {block['clans']}"
    for c in clans:
        assert len(clan_rows[c]) == block["clan_counts"][c], f"{name}: count mismatch for {c}"

    target_n = block["target_n"]
    n_draws = block["n_draws"]
    min_type_n = block["min_type_n"]
    seed = block["seed"]

    mkeys = [
        "K",
        "K_paired",
        "mean_NND",
        "mean_Spread",
        "mean_MPD",
        "NND_rhythm_only",
        "Spread_rhythm_only",
        "NND_dur_within_k",
        "Spread_dur_within_k",
        "NND_dur_overall",
        "Spread_dur_overall",
        "Range_dur_overall",
    ]
    corr_spec = [
        ("mean_NND", "less"),
        ("mean_Spread", "greater"),
        ("mean_MPD", "greater"),
        ("NND_rhythm_only", "less"),
        ("Spread_rhythm_only", "greater"),
        ("NND_dur_within_k", "less"),
        ("Spread_dur_within_k", "greater"),
        ("NND_dur_overall", "less"),
        ("Spread_dur_overall", "greater"),
        ("Range_dur_overall", "greater"),
    ]

    if target_n is None:
        assert block["n_eff"] is None
        means = {}
        for c in clans:
            means[c] = eval_draw(clan_rows[c], min_type_n)
            for mk in mkeys:
                check_close(f"{name}.per_clan.{c}.{mk}", means[c][mk], block["per_clan"][c][mk], tracker)
        draw_rhos = {}
    else:
        n_eff = min(target_n, min(len(clan_rows[c]) for c in clans))
        assert n_eff == block["n_eff"], f"{name}: n_eff mismatch"
        rng = random.Random(seed)
        acc = {c: {mk: [] for mk in mkeys} for c in clans}
        draw_rhos = {mk: [] for mk, _ in corr_spec}
        for _ in range(n_draws):
            dres = {}
            ok_all = True
            for c in clans:
                samp = rng.sample(clan_rows[c], n_eff)
                ev = eval_draw(samp, min_type_n)
                dres[c] = ev
                if ev is None:
                    ok_all = False
                else:
                    for mk in mkeys:
                        acc[c][mk].append(ev[mk])
            if ok_all:
                ks = [dres[c]["K"] for c in clans]
                for mk, _ in corr_spec:
                    ys = [dres[c][mk] for c in clans]
                    draw_rhos[mk].append(corr_spearman(ks, ys))
        means = {}
        for c in clans:
            assert len(acc[c]["K"]) == block["per_clan"][c]["valid_draws"]
            means[c] = {mk: sum(acc[c][mk]) / len(acc[c][mk]) for mk in mkeys}
            for mk in mkeys:
                check_close(f"{name}.per_clan.{c}.{mk}", means[c][mk], block["per_clan"][c][mk], tracker)

    ks_mean = [means[c]["K"] for c in clans]
    for mk, direction in corr_spec:
        ys_mean = [means[c][mk] for c in clans]
        obs, n_perms, p2, p1 = perm_test(ks_mean, ys_mean, direction)
        rec = block["correlations"][mk]
        assert n_perms == rec["n_perms"], f"{name}.{mk}: n_perms mismatch"
        check_close(f"{name}.{mk}.rho", obs, rec["rho"], tracker)
        check_close(f"{name}.{mk}.p2", p2, rec["p_two_sided"], tracker)
        check_close(f"{name}.{mk}.p1", p1, rec["p_one_sided"], tracker)
        if mk in draw_rhos and draw_rhos[mk]:
            dm = sum(draw_rhos[mk]) / len(draw_rhos[mk])
            lo = lin_quant(draw_rhos[mk], 0.025)
            hi = lin_quant(draw_rhos[mk], 0.975)
            check_close(f"{name}.{mk}.draw_mean", dm, rec["draw_rho_mean"], tracker)
            check_close(f"{name}.{mk}.ci_lo", lo, rec["draw_rho_ci95"][0], tracker)
            check_close(f"{name}.{mk}.ci_hi", hi, rec["draw_rho_ci95"][1], tracker)

    for mk, sgn in [("mean_NND", -1), ("mean_Spread", 1)]:
        rhos = []
        for i, dc in enumerate(clans):
            sk = [means[c]["K"] for j, c in enumerate(clans) if j != i]
            sy = [means[c][mk] for j, c in enumerate(clans) if j != i]
            r = corr_spearman(sk, sy)
            rhos.append(r)
            sub_rec = block["loco"][mk]["subsets"][i]
            assert sub_rec["dropped_clan"] == dc
            check_close(f"{name}.loco.{mk}.{dc}", r, sub_rec["rho"], tracker)
        check_close(f"{name}.loco.{mk}.min", min(rhos), block["loco"][mk]["min_rho"], tracker)
        check_close(f"{name}.loco.{mk}.max", max(rhos), block["loco"][mk]["max_rho"], tracker)
        ns = sum(1 for r in rhos if (r < 0 if sgn < 0 else r > 0))
        assert ns == block["loco"][mk]["n_predicted_sign"], f"{name}.loco.{mk}: sign count mismatch"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-path", default=DEFAULT_DATA)
    ap.add_argument("--results", default=DEFAULT_RESULTS)
    args = ap.parse_args()

    with open(args.results, "r", encoding="utf-8") as fh:
        res = json.load(fh)

    assert res["input"]["sha256"] == EXPECTED_SHA
    clan_rows, counts = read_and_clean(args.data_path)
    assert counts == res["hygiene"], f"Hygiene mismatch: {counts} vs {res['hygiene']}"

    tracker = [0.0]
    verify_block("primary_n500_min5", clan_rows, res["primary_n500_min5"], tracker)
    verify_block("rarefaction_n300_min5", clan_rows, res["sensitivities"]["rarefaction_n300_min5"], tracker)
    verify_block("rarefaction_n500_min10", clan_rows, res["sensitivities"]["rarefaction_n500_min10"], tracker)
    verify_block("full_sample_min5", clan_rows, res["sensitivities"]["full_sample_min5"], tracker)

    post93 = {c: [r for r in rows if r[2] >= 1994] for c, rows in clan_rows.items()}
    verify_block("post_1993_min5", post93, res["sensitivities"]["post_1993_min5"], tracker)

    fine = {c: [r for r in rows if r[5]] for c, rows in clan_rows.items()}
    verify_block("fine_grid_min5", fine, res["sensitivities"]["fine_grid_min5"], tracker)

    # Independently verify post-hoc date-coverage and REG dominant-date omission
    ph = res["post_hoc"]
    dc_res = ph["date_coverage"]
    assert sorted(dc_res.keys()) == sorted(clan_rows.keys()), "post_hoc.date_coverage clan keys mismatch"
    for c, rows in sorted(clan_rows.items()):
        by_dt = {}
        yrs = []
        for r in rows:
            by_dt[r[6]] = by_dt.get(r[6], 0) + 1
            yrs.append(r[2])
        top_dt, top_cnt = min(by_dt.items(), key=lambda kv: (-kv[1], kv[0]))
        rec = dc_res[c]
        assert rec["eligible_codas"] == len(rows), f"date_coverage.{c}.eligible_codas mismatch"
        assert rec["unique_dates"] == len(by_dt), f"date_coverage.{c}.unique_dates mismatch"
        assert rec["year_min"] == min(yrs), f"date_coverage.{c}.year_min mismatch"
        assert rec["year_max"] == max(yrs), f"date_coverage.{c}.year_max mismatch"
        assert rec["dominant_date"] == top_dt, f"date_coverage.{c}.dominant_date mismatch"
        assert rec["dominant_date_codas"] == top_cnt, f"date_coverage.{c}.dominant_date_codas mismatch"
        check_close(f"date_coverage.{c}.dominant_date_share", top_cnt / len(rows), rec["dominant_date_share"], tracker)

    ph_omit = ph["omit_reg_dominant_date_n500_min5"]
    assert ph_omit["omitted_clan"] == "REG"
    assert ph_omit["omitted_date"] == "2000-04-09"
    no_reg_dom = {
        c: [r for r in rows if not (c == "REG" and r[6] == "2000-04-09")]
        for c, rows in clan_rows.items()
    }
    assert ph_omit["omitted_codas"] == len(clan_rows["REG"]) - len(no_reg_dom["REG"])
    verify_block("post_hoc.omit_reg_dominant_date_n500_min5", no_reg_dom, ph_omit, tracker)

    # Independently verify decision rules
    p_nnd = res["primary_n500_min5"]["correlations"]["mean_NND"]
    p_spr = res["primary_n500_min5"]["correlations"]["mean_Spread"]
    n300 = res["sensitivities"]["rarefaction_n300_min5"]["correlations"]
    full = res["sensitivities"]["full_sample_min5"]["correlations"]
    loco = res["primary_n500_min5"]["loco"]

    crowd_ok = (
        p_nnd["rho"] <= -0.75
        and p_nnd["p_two_sided"] <= 0.05
        and n300["mean_NND"]["rho"] < 0.0
        and full["mean_NND"]["rho"] < 0.0
        and loco["mean_NND"]["n_predicted_sign"] >= 6
    )
    exp_ok = (
        p_spr["rho"] >= 0.75
        and p_spr["p_two_sided"] <= 0.05
        and n300["mean_Spread"]["rho"] > 0.0
        and full["mean_Spread"]["rho"] > 0.0
        and loco["mean_Spread"]["n_predicted_sign"] >= 6
    )
    if crowd_ok and not exp_ok:
        exp_v, exp_dest = "CROWDING", "theories/current/clan-acoustic-packing.md"
    elif exp_ok and not crowd_ok:
        exp_v, exp_dest = "EXPANSION", "theories/current/clan-acoustic-packing.md"
    elif crowd_ok and exp_ok:
        exp_v, exp_dest = "BOTH_OR_MIXED", "theories/current/clan-acoustic-packing.md"
    else:
        exp_v, exp_dest = "NULL_OR_UNDERPOWERED", "theories/failed/clan-acoustic-packing.md"

    assert res["decision"]["verdict"] == exp_v, f"Verdict mismatch: {res['decision']['verdict']} vs {exp_v}"
    assert res["decision"]["destination"] == exp_dest, f"Destination mismatch"

    print(f"CHECK_PASS verdict={exp_v} max_diff={tracker[0]:.3e}")


if __name__ == "__main__":
    main()
