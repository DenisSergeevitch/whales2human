#!/usr/bin/env python3
"""Independent verifier for experiments/openwhale-coda-audit/summary.txt.

Zero imports from analyze.py. Independently resolves and verifies the pinned
OpenWhale v1 CSVs (byte size and SHA-256), parses them via csv.reader, builds
overlap clusters via sorted sweep-line + Union-Find, recomputes T-5076 LODO R^2
by explicit row-by-row squared prediction errors (verifying the algebraic cell
decomposition independently), recomputes exact W01 and W01_rel2x, independently
regenerates the Module D synthetic filter-null suite from plan.md, and checks
100% of every data line in summary.txt with 0 skips and 0 mismatches.

Usage:
    WHALES_DATA_DIR=/path/to/cache python3 -I -B experiments/openwhale-coda-audit/recount.py
"""

from __future__ import annotations

import argparse
import bisect
import collections
import csv
import datetime
import gzip
import hashlib
import math
import operator
import os
import pathlib
import random
import statistics
import sys
from urllib.request import urlopen

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
SUMMARY_FILE = pathlib.Path(__file__).resolve().parent / "summary.txt"
KF_FILE = REPO_ROOT / "tools" / "known-faults.csv"
WIL_REC_FILE = REPO_ROOT / "experiments" / "whale-minutes" / "recordings" / "WIL2020-371.csv.gz"

REV = "c1c4d3a796f801c2a478df1eff87da6c0a18c134"
HF_URL = f"https://huggingface.co/datasets/crimeacs/OpenWhale/resolve/{REV}/extra/coda-library-v1"
EXPECTED_PINS = {
    "expert": (39731, "f04990179fdc7a223f92126f06fd890723385af310ca9d84881e0d4b80f37143"),
    "candidates": (1750393, "0e4746bcbe43fe72223e57e7db46643cbf7da5f1e4c625e9835d7dde8171afc1"),
}

TOP2_PHR = frozenset(("PHR_A_04_110617_141230", "PHR_A_04_110618_123345"))
T_RANK = {"labelled": 0, "likely": 1, "weak": 2}
L_RANK = {"A": 0, "B": 1, "C": 2, "D": 3}
EPS = 1e-12


def resolve_cache(cli_dir: pathlib.Path | None) -> pathlib.Path:
    if cli_dir is not None:
        return cli_dir.expanduser()
    env_dir = (os.environ.get("WHALES_DATA_DIR") or "").strip()
    if env_dir:
        return pathlib.Path(env_dir).expanduser()
    return pathlib.Path.home() / ".cache" / "whales2human" / "openwhale-v1"


def fetch_and_verify(cache_dir: pathlib.Path, stem: str, allow_fetch: bool) -> pathlib.Path:
    exp_bytes, exp_sha = EXPECTED_PINS[stem]
    fpath = cache_dir / f"{stem}.csv"
    if not fpath.exists():
        if not allow_fetch:
            raise SystemExit(f"Missing {fpath.name}. Pass --data-dir, set WHALES_DATA_DIR, or pass --fetch.")
        cache_dir.mkdir(parents=True, exist_ok=True)
        with urlopen(f"{HF_URL}/{stem}.csv", timeout=30) as resp:
            raw = resp.read(exp_bytes + 1)
        if len(raw) != exp_bytes or hashlib.sha256(raw).hexdigest() != exp_sha:
            raise SystemExit(f"Downloaded {stem}.csv did not match pinned size/SHA-256")
        with fpath.open("xb") as fh:
            fh.write(raw)
    raw = fpath.read_bytes()
    got_sha = hashlib.sha256(raw).hexdigest()
    if len(raw) != exp_bytes or got_sha != exp_sha:
        raise SystemExit(f"SHA-256 or byte size mismatch for {stem}.csv: {len(raw)} bytes, {got_sha}")
    return fpath


def pop_cv(gaps: list[float]) -> float:
    avg = math.fsum(gaps) / len(gaps)
    sd = math.sqrt(math.fsum((x - avg) ** 2 for x in gaps) / len(gaps))
    return sd / avg


def samp_cv(gaps: list[float]) -> float | None:
    if len(gaps) < 2:
        return None
    avg = math.fsum(gaps) / len(gaps)
    sd = math.sqrt(math.fsum((x - avg) ** 2 for x in gaps) / (len(gaps) - 1))
    return sd / avg


def check_uneven_full(gaps: list[float]) -> bool:
    m = len(gaps)
    n = m + 1
    if not (5 <= n <= 12):
        return False
    lo = min(gaps)
    hi = max(gaps)
    if lo < 0.045 or hi > 0.255 or hi >= 2.6 * lo:
        return False
    med = statistics.median(gaps)
    if med < 0.060 or med > 0.220:
        return False
    if pop_cv(gaps) < 0.065:
        return False
    return m >= 3 and max(abs(gaps[i + 2] - gaps[i]) for i in range(m - 2)) >= 0.006


def read_csv_records(path: pathlib.Path, kind: str) -> list[dict]:
    records: list[dict] = []
    id_set: set[str] = set()
    with path.open(encoding="utf-8-sig", newline="") as fh:
        rdr = csv.reader(fh)
        header = next(rdr)
        col = {name: pos for pos, name in enumerate(header)}
        for ridx, vals in enumerate(rdr):
            uid = vals[col["id"]].strip()
            if not uid or uid in id_set:
                raise SystemExit(f"Bad or repeated id: {uid}")
            id_set.add(uid)
            day = vals[col["date"]].strip()
            datetime.date.fromisoformat(day)
            t_list = [float(x) for x in vals[col["click_times_s"]].split()]
            n_clk = int(vals[col["clicks"]].strip())
            if n_clk != len(t_list) or n_clk < 2:
                raise SystemExit(f"Click count mismatch on {uid}")
            gaps = [t_list[k + 1] - t_list[k] for k in range(n_clk - 1)]
            if any((not math.isfinite(g)) or g <= 0.0 for g in gaps):
                raise SystemExit(f"Invalid gap on {uid}")

            rec = vals[col["recording"]].strip()
            recr = vals[col["recorder"]].strip()
            plc = vals[col["place"]].strip()
            snd = vals[col["sound"]].strip()
            url = vals[col["source_url"]].strip()
            src_txt = vals[col["sources"]].strip()
            src_code = "DSWP_S01_S07" if kind == "expert" else src_txt.split()[-1]
            meth = vals[col["method"]].strip()
            dv = vals[col["detector_version"]].strip()
            tr = vals[col["trust"]].strip()
            lv = vals[col["level"]].strip()
            ch = int(vals[col["channel"]].strip())
            hz = int(vals[col["source_hz"]].strip())

            us = [round(t * 1_000_000) for t in t_list]
            dus = [us[k + 1] - us[k] for k in range(n_clk - 1)]
            nfb = len(dus) >= 4 and (max(dus) - min(dus)) <= 1000
            g20 = n_clk >= 5 and all(abs((t - us[0] + 10000) % 20000 - 10000) <= 2200 for t in us)

            mn = min(gaps)
            mx = max(gaps)
            med = statistics.median(gaps)
            cvp = pop_cv(gaps)
            cvs = samp_cv(gaps)
            st2 = max(abs(gaps[k + 2] - gaps[k]) for k in range(len(gaps) - 2)) if len(gaps) >= 3 else 0.0

            c_min45 = mn >= 0.045
            c_rat26 = mx < 2.6 * mn
            c_med = 0.060 <= med <= 0.220
            c_cv = cvp >= 0.065
            c_st2 = len(gaps) >= 3 and st2 >= 0.006
            unv = c_min45 and c_rat26 and c_med and c_cv and c_st2
            fg_full = (5 <= n_clk <= 12) and (mx <= 0.255) and unv

            blob_l = f"{rec} {snd} {url}".lower()
            rl = recr.lower()
            if kind == "candidates":
                f_drop = (hz == 10000) and ("kauai_a_01" in blob_l or "phr_a_05" in blob_l)
                f_onev = "saipan_a_06_150529_004945" in blob_l
                f_dead = (
                    ("wil2020-371" in rl and "2021-01-09" <= day <= "2021-07-21")
                    or ("vac2019-510" in rl and "2019-10-26" <= day <= "2020-07-14")
                    or ("vac2018-506" in rl and day >= "2018-06-26")
                )
                f_s9 = src_code == "BOEM" and ("_s9_" in blob_l or "/s9/" in url.lower()) and day >= "2020-04-02"
                f_any = f_drop or f_onev or f_dead or f_s9
                f_info = {"drop": f_drop, "onev": f_onev, "dead": f_dead, "s9": f_s9, "any": f_any}
            else:
                cnum = int(rec[5:]) if rec.startswith("dswp_") else -1
                f_mis = 363 <= cnum <= 387
                f_flat = 1206 <= cnum <= 1422
                f_info = {"mis": f_mis, "flat": f_flat, "any": f_mis or f_flat}

            records.append(
                {
                    "idx": ridx,
                    "id": uid,
                    "rec": rec,
                    "recr": recr,
                    "place": plc,
                    "date": day,
                    "ch": ch,
                    "t0": t_list[0],
                    "t1": t_list[-1],
                    "times": t_list,
                    "gaps": gaps,
                    "n": n_clk,
                    "mn": mn,
                    "mx": mx,
                    "cvp": cvp,
                    "cvs": cvs,
                    "nfb": nfb,
                    "g20": g20,
                    "clauses": (c_min45, c_rat26, c_med, c_cv, c_st2, unv, fg_full),
                    "fg_full": fg_full,
                    "trust": tr,
                    "level": lv,
                    "src": src_code,
                    "method": meth,
                    "dv": dv,
                    "fault": f_info,
                }
            )
    return records


def union_find_overlaps(records: list[dict]) -> dict:
    """Sweep-line interval overlap detection + Union-Find clustering."""
    n = len(records)
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    buckets = collections.defaultdict(list)
    for rec in records:
        buckets[(rec["rec"], rec["ch"])].append(rec["idx"])

    pairs = shared5 = nested5 = same_dv = cross_dv = 0
    for idxs in buckets.values():
        if len(idxs) < 2:
            continue
        ordered = sorted(idxs, key=lambda u: (records[u]["t0"], records[u]["t1"], u))
        active: list[int] = []
        for cur in ordered:
            rc = records[cur]
            still_active = []
            for prev in active:
                rp = records[prev]
                if rp["t1"] >= rc["t0"]:
                    still_active.append(prev)
                    pairs += 1
                    union(prev, cur)
                    if rp["dv"] == rc["dv"]:
                        same_dv += 1
                    else:
                        cross_dv += 1
                    tp, tc = rp["times"], rc["times"]
                    if any(abs(a - b) <= 0.005 for a in tp for b in tc):
                        shared5 += 1
                    sh, lg = (tp, tc) if len(tp) <= len(tc) else (tc, tp)
                    if all(min(abs(a - b) for b in lg) <= 0.005 for a in sh):
                        nested5 += 1
            still_active.append(cur)
            active = still_active

    groups = collections.defaultdict(list)
    for i in range(n):
        groups[find(i)].append(i)

    dedup_keep = set()
    drop_all_keep = set()
    ovl_comps = 0
    rows_ovl = 0
    max_sz = 0
    for comp in groups.values():
        sz = len(comp)
        if sz > max_sz:
            max_sz = sz
        if sz == 1:
            dedup_keep.add(comp[0])
            drop_all_keep.add(comp[0])
        else:
            ovl_comps += 1
            rows_ovl += sz
            best = min(
                comp,
                key=lambda u: (
                    T_RANK[records[u]["trust"]],
                    L_RANK[records[u]["level"]],
                    -records[u]["n"],
                    records[u]["t0"],
                    records[u]["id"],
                ),
            )
            dedup_keep.add(best)

    exact_sigs = set()
    exact_dups = 0
    for rec in records:
        sig = (rec["date"], rec["n"], tuple(round(g, 4) for g in rec["gaps"]))
        if sig in exact_sigs:
            exact_dups += 1
        else:
            exact_sigs.add(sig)

    return {
        "pairs": pairs,
        "shared5": shared5,
        "nested5": nested5,
        "same_dv": same_dv,
        "cross_dv": cross_dv,
        "comps": ovl_comps,
        "rows_ovl": rows_ovl,
        "removed": n - len(dedup_keep),
        "max_sz": max_sz,
        "dedup_keep": dedup_keep,
        "drop_all_keep": drop_all_keep,
        "exact_dups": exact_dups,
    }


def lin_pct(arr: list[float], q: float) -> float:
    sa = sorted(arr)
    pos = q * (len(sa) - 1)
    i = int(pos)
    j = min(i + 1, len(sa) - 1)
    return sa[i] + (sa[j] - sa[i]) * (pos - i)


def fmt_v(val: float | None, fmt: str = "+.6f") -> str:
    if val is None or not math.isfinite(val):
        return "NA"
    return format(val, fmt)


def independent_t5076(triples: list[tuple[str, int, list[float]]]) -> dict:
    """Recompute T-5076 with explicit row-by-row LODO residuals."""
    elig = []
    for d, n, g in triples:
        if 4 <= n <= 10 and min(g) >= 0.015:
            elig.append((d, n, math.log(g[0]), math.log(sum(g[1:])), math.log(n - 1)))

    all_dates = sorted({e[0] for e in elig})
    by_cell = collections.defaultdict(list)
    by_day = collections.defaultdict(list)
    for d, n, x, y, lm in elig:
        by_cell[(d, n)].append((x, y))
        by_day[d].append((n, x, y, lm))

    # Within-(date, clicks) moments per date
    day_moms = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0])
    for (d, _n), pts in by_cell.items():
        if len(pts) < 2:
            continue
        mx = sum(p[0] for p in pts) / len(pts)
        my = sum(p[1] for p in pts) / len(pts)
        dx = [p[0] - mx for p in pts]
        dy = [p[1] - my for p in pts]
        dm = day_moms[d]
        dm[0] += sum(v * v for v in dx)
        dm[1] += sum(v * v for v in dy)
        dm[2] += sum(a * b for a, b in zip(dx, dy))
        dm[3] += len(pts)

    cell_days = sorted(day_moms)
    contrib_days = [d for d in cell_days if day_moms[d][0] > EPS]
    codas_cells = sum(day_moms[d][3] for d in cell_days)

    sxx = sum(day_moms[d][0] for d in cell_days)
    syy = sum(day_moms[d][1] for d in cell_days)
    sxy = sum(day_moms[d][2] for d in cell_days)
    r_val = sxy / math.sqrt(sxx * syy) if (sxx > EPS and syy > EPS) else None
    beta = sxy / sxx if sxx > EPS else None

    r_ci = None
    if r_val is not None and len(cell_days) >= 2:
        rng = random.Random(20270102)
        arr = [day_moms[d] for d in cell_days]
        nd = len(arr)
        bs = []
        for _ in range(2000):
            ax = ay = axy = 0.0
            for _ in range(nd):
                v = arr[rng.randrange(nd)]
                ax += v[0]
                ay += v[1]
                axy += v[2]
            if ax > EPS and ay > EPS:
                bs.append(axy / math.sqrt(ax * ay))
        if bs:
            r_ci = (lin_pct(bs, 0.025), lin_pct(bs, 0.975))

    p_perm = None
    if r_val is not None:
        rng_p = random.Random(20270103)
        centered = []
        for key in sorted(by_cell):
            pts = by_cell[key]
            if len(pts) >= 2:
                mx = sum(p[0] for p in pts) / len(pts)
                my = sum(p[1] for p in pts) / len(pts)
                centered.append(([p[0] - mx for p in pts], [p[1] - my for p in pts]))
        den = math.sqrt(sxx * syy)
        thr = abs(r_val) - EPS
        mul = operator.mul
        ge_cnt = 0
        for _ in range(1999):
            cxy = 0.0
            for xs, ys in centered:
                yy = list(ys)
                rng_p.shuffle(yy)
                cxy += sum(map(mul, xs, yy))
            if abs(cxy / den) >= thr:
                ge_cnt += 1
        p_perm = (1 + ge_cnt) / 2000.0

    # Explicit row-by-row LODO R^2 (both overall and within-date)
    r2_lodo = None
    r2_within = None
    scored_lodo = 0
    if len(all_dates) >= 2:
        # Precompute total per-n sums and total within-cell sxx/sxy to subtract held date cleanly
        tot_n = collections.defaultdict(lambda: [0, 0.0, 0.0])
        for _d, n, x, y, _lm in elig:
            t = tot_n[n]
            t[0] += 1
            t[1] += x
            t[2] += y

        sse0 = sse1 = 0.0
        sse0_w = sse1_w = 0.0
        for held in all_dates:
            tr_sxx = sxx - (day_moms[held][0] if held in day_moms else 0.0)
            tr_sxy = sxy - (day_moms[held][2] if held in day_moms else 0.0)
            if tr_sxx <= EPS:
                continue
            b_tr = tr_sxy / tr_sxx
            h_rows = by_day[held]
            h_n = collections.defaultdict(lambda: [0, 0.0, 0.0])
            for n, x, y, _lm in h_rows:
                t = h_n[n]
                t[0] += 1
                t[1] += x
                t[2] += y
            for n, x, y, _lm in h_rows:
                tr_cnt = tot_n[n][0] - h_n[n][0]
                if tr_cnt < 2:
                    continue
                ax = (tot_n[n][1] - h_n[n][1]) / tr_cnt
                ay = (tot_n[n][2] - h_n[n][2]) / tr_cnt
                sse0 += (y - ay) ** 2
                sse1 += (y - (ay + b_tr * (x - ax))) ** 2
                scored_lodo += 1
            for n, hc in h_n.items():
                if hc[0] < 2:
                    continue
                hmx = hc[1] / hc[0]
                hmy = hc[2] / hc[0]
                for x, y in by_cell[(held, n)]:
                    sse0_w += (y - hmy) ** 2
                    sse1_w += ((y - hmy) - b_tr * (x - hmx)) ** 2
        if sse0 > EPS:
            r2_lodo = 1.0 - sse1 / sse0
        if sse0_w > EPS:
            r2_within = 1.0 - sse1_w / sse0_w

    # Unconditioned within-date
    u_moms = {}
    for d in all_dates:
        pts = by_day[d]
        k = len(pts)
        mx = sum(p[1] for p in pts) / k
        my = sum(p[2] for p in pts) / k
        mm = sum(p[3] for p in pts) / k
        uxx = sum((p[1] - mx) ** 2 for p in pts)
        uyy = sum((p[2] - my) ** 2 for p in pts)
        uxy = sum((p[1] - mx) * (p[2] - my) for p in pts)
        umm = sum((p[3] - mm) ** 2 for p in pts)
        uxm = sum((p[1] - mx) * (p[3] - mm) for p in pts)
        u_moms[d] = (k, sum(p[1] for p in pts), sum(p[2] for p in pts), uxx, uyy, uxy, umm, uxm)

    udays = [d for d in all_dates if u_moms[d][0] >= 2]
    usxx = sum(u_moms[d][3] for d in udays)
    usyy = sum(u_moms[d][4] for d in udays)
    usxy = sum(u_moms[d][5] for d in udays)
    usmm = sum(u_moms[d][6] for d in udays)
    usxm = sum(u_moms[d][7] for d in udays)
    r_unc = usxy / math.sqrt(usxx * usyy) if (usxx > EPS and usyy > EPS) else None
    r_xlm = usxm / math.sqrt(usxx * usmm) if (usxx > EPS and usmm > EPS) else None

    u_ci = None
    if r_unc is not None and len(udays) >= 2:
        rng_u = random.Random(20270102)
        uarr = [(u_moms[d][3], u_moms[d][4], u_moms[d][5]) for d in udays]
        nu = len(uarr)
        ubs = []
        for _ in range(2000):
            ax = ay = axy = 0.0
            for _ in range(nu):
                vx, vy, vxy = uarr[rng_u.randrange(nu)]
                ax += vx
                ay += vy
                axy += vxy
            if ax > EPS and ay > EPS:
                ubs.append(axy / math.sqrt(ax * ay))
        if ubs:
            u_ci = (lin_pct(ubs, 0.025), lin_pct(ubs, 0.975))

    r2_unc = None
    if len(all_dates) >= 2:
        tot_k = len(elig)
        tot_sx = sum(e[2] for e in elig)
        tot_sy = sum(e[3] for e in elig)
        usse0 = usse1 = 0.0
        for held in all_dates:
            hk, hsx, hsy, hxx, _hyy, hxy, _hmm, _hxm = u_moms[held]
            tk = tot_k - hk
            tsxx = usxx - (hxx if hk >= 2 else 0.0)
            tsxy = usxy - (hxy if hk >= 2 else 0.0)
            if tk < 2 or tsxx <= EPS:
                continue
            ax = (tot_sx - hsx) / tk
            ay = (tot_sy - hsy) / tk
            bu = tsxy / tsxx
            for _n, x, y, _lm in by_day[held]:
                usse0 += (y - ay) ** 2
                usse1 += (y - (ay + bu * (x - ax))) ** 2
        if usse0 > EPS:
            r2_unc = 1.0 - usse1 / usse0

    return {
        "n_elig": len(elig),
        "dates_elig": len(all_dates),
        "dates_contrib": len(contrib_days),
        "codas_cells": codas_cells,
        "r": r_val,
        "r_ci": r_ci,
        "beta": beta,
        "p_perm": p_perm,
        "r2_lodo": r2_lodo,
        "r2_within": r2_within,
        "scored_lodo": scored_lodo,
        "r_uncond": r_unc,
        "u_ci": u_ci,
        "r2_uncond": r2_unc,
        "r_x_lnm": r_xlm,
    }


def independent_w01(triples: list[tuple[str, int, list[float]]]) -> dict:
    att = collections.Counter()
    days = collections.defaultdict(list)
    for d, _n, g in triples:
        if len(g) < 8:
            att["lt9"] += 1
            continue
        q = g[:8]
        if min(q) < 0.015 - 1e-8:
            att["m15"] += 1
            continue
        if max(q[0], q[1]) > 0.23 + 1e-7:
            att["f2"] += 1
            continue
        k0 = 1 if q[1] > q[0] else 0
        pace = statistics.median(q[k0 + 1 : k0 + 7] if q[k0] >= 0.1 - 1e-10 else q[:6])
        if pace < 0.030:
            att["p_lo"] += 1
            continue
        if pace > 0.060:
            att["p_hi"] += 1
            continue
        att["elig"] += 1
        days[d].append((g, pace))

    iss = hits = matched = m_hits = 0
    m_exp = 0.0
    rem = [0, 0, 0, 0]
    u11 = g12_i = g12_h = t12_i = t12_h = g12_m = g12_mh = 0
    g12_me = 0.0
    d_iss_v = []
    d_mat_v = []

    for d in sorted(days):
        grp = days[d]
        prep = []
        for idx, (g, p) in enumerate(grp):
            pf = [0.0]
            acc = 0.0
            for v in g:
                acc += v
                pf.append(acc)
            ft = len(g) + 1
            for i in range(7, len(g)):
                if g[i] >= 0.100:
                    ft = i + 1
                    break
            prep.append((p, idx, len(g), ft, pf))
        srt = sorted(prep, key=lambda x: (x[0], x[1]))
        p_keys = [x[0] for x in srt]

        di = dh = 0
        dm = dmh = 0
        dme = 0.0
        for p, _idx, gl, ft, pf in prep:
            if ft > gl:
                continue
            k = ft
            clk = gl + 1
            lf = gl - k
            hflag = 1 if lf <= 2 else 0
            iss += 1
            hits += hflag
            di += 1
            dh += hflag
            rem[min(3, lf)] += 1
            if clk <= 11:
                u11 += 1
            else:
                g12_i += 1
                g12_h += hflag
            if k >= 11:
                t12_i += 1
                t12_h += hflag

            el = pf[k]
            lo = bisect.bisect_left(p_keys, p - 0.010 - 1e-12)
            hi = bisect.bisect_right(p_keys, p + 0.010 + 1e-12)
            cand = []
            for j in range(lo, hi):
                op, oidx, hl, hft, hpf = srt[j]
                if hl < k or hft <= k:
                    continue
                dp = abs(op - p)
                if dp > 0.010:
                    continue
                dt = abs(hpf[k] - el)
                if dt <= 0.100:
                    cand.append((dt + 4.0 * dp, oidx, hl - k))
            if cand:
                cand.sort(key=lambda x: (x[0], x[1]))
                top3 = cand[:3]
                eh = sum(1 for _, _, plf in top3 if plf <= 2) / len(top3)
                dm += 1
                dmh += hflag
                dme += eh
                if clk >= 12:
                    g12_m += 1
                    g12_mh += hflag
                    g12_me += eh
        if di:
            d_iss_v.append((di, dh))
        if dm:
            matched += dm
            m_hits += dmh
            m_exp += dme
            d_mat_v.append((dm, dmh, dme))

    rng = random.Random(20270104)
    hci = None
    if len(d_iss_v) >= 2:
        nd = len(d_iss_v)
        bs = []
        for _ in range(2000):
            si = sh = 0
            for _ in range(nd):
                a, b = d_iss_v[rng.randrange(nd)]
                si += a
                sh += b
            if si:
                bs.append(sh / si)
        if bs:
            hci = (lin_pct(bs, 0.025), lin_pct(bs, 0.975))
    dci = None
    if len(d_mat_v) >= 2:
        nd = len(d_mat_v)
        bs = []
        for _ in range(2000):
            sm = sh = 0
            se = 0.0
            for _ in range(nd):
                a, b, c = d_mat_v[rng.randrange(nd)]
                sm += a
                sh += b
                se += c
            if sm:
                bs.append((sh - se) / sm)
        if bs:
            dci = (lin_pct(bs, 0.025), lin_pct(bs, 0.975))

    return {
        "total": len(triples),
        "lt9": att["lt9"],
        "m15": att["m15"],
        "f2": att["f2"],
        "p_lo": att["p_lo"],
        "p_hi": att["p_hi"],
        "elig": att["elig"],
        "no_fc": att["elig"] - iss,
        "iss": iss,
        "hits": hits,
        "hr": hits / iss if iss else None,
        "hci": hci,
        "iss_d": len(d_iss_v),
        "rem": rem,
        "u11": u11,
        "g12_i": g12_i,
        "g12_h": g12_h,
        "t12_i": t12_i,
        "t12_h": t12_h,
        "m": matched,
        "md": len(d_mat_v),
        "mh": m_hits,
        "me": m_exp,
        "mdiff": (m_hits - m_exp) / matched if matched else None,
        "dci": dci,
        "g12_m": g12_m,
        "g12_mh": g12_mh,
        "g12_me": g12_me,
        "g12_diff": (g12_mh - g12_me) / g12_m if g12_m else None,
    }


def independent_w01_rel2x(triples: list[tuple[str, int, list[float]]]) -> dict:
    days = collections.defaultdict(list)
    elig = 0
    for d, _n, g in triples:
        if len(g) < 8 or min(g[:8]) < 0.015:
            continue
        elig += 1
        days[d].append((g, statistics.median(g[:6])))

    iss = hits = matched = m_hits = 0
    m_exp = 0.0
    u11 = g12_m = g12_mh = 0
    g12_me = 0.0
    iss_days = 0
    d_mat_v = []

    for d in sorted(days):
        grp = days[d]
        prep = []
        for idx, (g, p) in enumerate(grp):
            pf = [0.0]
            acc = 0.0
            for v in g:
                acc += v
                pf.append(acc)
            thr = 2.0 * p
            ft = len(g) + 1
            for i in range(7, len(g)):
                if g[i] >= thr:
                    ft = i + 1
                    break
            prep.append((math.log(p), p, idx, len(g), ft, pf))
        srt = sorted(prep, key=lambda x: (x[0], x[2]))
        lp_keys = [x[0] for x in srt]

        di = dm = dmh = 0
        dme = 0.0
        for lp, p, _idx, gl, ft, pf in prep:
            if ft > gl:
                continue
            k = ft
            di += 1
            iss += 1
            clk = gl + 1
            lf = gl - k
            hflag = 1 if lf <= 2 else 0
            hits += hflag
            if clk <= 11:
                u11 += 1
            el = pf[k]
            lo = bisect.bisect_left(lp_keys, lp - 0.20 - 1e-12)
            hi = bisect.bisect_right(lp_keys, lp + 0.20 + 1e-12)
            cand = []
            for j in range(lo, hi):
                _olp, op, oidx, hl, hft, hpf = srt[j]
                if hl < k or hft <= k:
                    continue
                dlp = abs(math.log(op / p))
                if dlp > 0.20:
                    continue
                dt = abs(hpf[k] - el)
                if dt <= 2.0 * p:
                    cand.append((dt / p + 4.0 * dlp, oidx, hl - k))
            if cand:
                cand.sort(key=lambda x: (x[0], x[1]))
                top3 = cand[:3]
                eh = sum(1 for _, _, plf in top3 if plf <= 2) / len(top3)
                dm += 1
                dmh += hflag
                dme += eh
                if clk >= 12:
                    g12_m += 1
                    g12_mh += hflag
                    g12_me += eh
        if di:
            iss_days += 1
        if dm:
            matched += dm
            m_hits += dmh
            m_exp += dme
            d_mat_v.append((dm, dmh, dme))

    dci = None
    if len(d_mat_v) >= 2:
        rng = random.Random(20270104)
        nd = len(d_mat_v)
        bs = []
        for _ in range(2000):
            sm = sh = 0
            se = 0.0
            for _ in range(nd):
                a, b, c = d_mat_v[rng.randrange(nd)]
                sm += a
                sh += b
                se += c
            if sm:
                bs.append((sh - se) / sm)
        if bs:
            dci = (lin_pct(bs, 0.025), lin_pct(bs, 0.975))

    return {
        "elig": elig,
        "iss": iss,
        "iss_d": iss_days,
        "hits": hits,
        "hr": hits / iss if iss else None,
        "u11": u11,
        "m": matched,
        "md": len(d_mat_v),
        "mh": m_hits,
        "me": m_exp,
        "mdiff": (m_hits - m_exp) / matched if matched else None,
        "dci": dci,
        "g12_m": g12_m,
        "g12_mh": g12_mh,
        "g12_me": g12_me,
    }


def t5076_line(tag: str, label: str, s: dict, extra: str = "") -> str:
    clo = fmt_v(s["r_ci"][0] if s["r_ci"] else None)
    chi = fmt_v(s["r_ci"][1] if s["r_ci"] else None)
    ulo = fmt_v(s["u_ci"][0] if s["u_ci"] else None)
    uhi = fmt_v(s["u_ci"][1] if s["u_ci"] else None)
    sfx = f" {extra}" if extra else ""
    return (
        f"{tag} subset={label} n_elig={s['n_elig']} dates_elig={s['dates_elig']} "
        f"dates_contrib={s['dates_contrib']} codas_cells={s['codas_cells']} "
        f"r={fmt_v(s['r'])} ci95=[{clo},{chi}] beta={fmt_v(s['beta'])} "
        f"p_perm={fmt_v(s['p_perm'], '.4f')} r2_lodo={fmt_v(s['r2_lodo'])} "
        f"r2_within={fmt_v(s['r2_within'])} scored_lodo={s['scored_lodo']} "
        f"r_uncond={fmt_v(s['r_uncond'])} uci95=[{ulo},{uhi}] "
        f"r2_uncond={fmt_v(s['r2_uncond'])} r_x_lnm={fmt_v(s['r_x_lnm'])}{sfx}"
    )


def w01_line(tag: str, label: str, s: dict, extra: str = "") -> str:
    hlo = fmt_v(s["hci"][0] if s["hci"] else None, ".4f")
    hhi = fmt_v(s["hci"][1] if s["hci"] else None, ".4f")
    dlo = fmt_v(s["dci"][0] if s["dci"] else None, "+.4f")
    dhi = fmt_v(s["dci"][1] if s["dci"] else None, "+.4f")
    sfx = f" {extra}" if extra else ""
    return (
        f"{tag} subset={label} total={s['total']} elig={s['elig']} no_fc={s['no_fc']} "
        f"issued={s['iss']} hits={s['hits']} hit_rate={fmt_v(s['hr'], '.4f')} "
        f"hit_ci95=[{hlo},{hhi}] iss_dates={s['iss_d']} "
        f"rem={s['rem'][0]},{s['rem'][1]},{s['rem'][2]},{s['rem'][3]} unmiss_le11={s['u11']} "
        f"ge12_iss={s['g12_i']} ge12_hits={s['g12_h']} trig12_iss={s['t12_i']} trig12_hits={s['t12_h']} "
        f"matched={s['m']} m_dates={s['md']} m_hits={s['mh']} "
        f"m_exp={s['me']:.2f} m_diff={fmt_v(s['mdiff'], '+.4f')} "
        f"m_diff_ci95=[{dlo},{dhi}] ge12_m={s['g12_m']} ge12_m_hits={s['g12_mh']} "
        f"ge12_m_exp={s['g12_me']:.2f} ge12_m_diff={fmt_v(s['g12_diff'], '+.4f')}{sfx}"
    )


def build_expected_lines(cache_dir: pathlib.Path, allow_fetch: bool) -> list[str]:
    epath = fetch_and_verify(cache_dir, "expert", allow_fetch)
    cpath = fetch_and_verify(cache_dir, "candidates", allow_fetch)
    kf_sha = hashlib.sha256(KF_FILE.read_bytes()).hexdigest()

    erows = read_csv_records(epath, "expert")
    crows = read_csv_records(cpath, "candidates")
    if len(erows) != 85 or len(crows) != 2906:
        raise SystemExit("Unexpected row counts")

    eovl = union_find_overlaps(erows)
    covl = union_find_overlaps(crows)

    ededup = [r for r in erows if r["idx"] in eovl["dedup_keep"]]
    cdedup = [r for r in crows if r["idx"] in covl["dedup_keep"]]
    cdrop = [r for r in crows if r["idx"] in covl["drop_all_keep"]]
    c_nocv5 = [r for r in cdedup if r["cvp"] >= 0.05]
    c_nophr = [r for r in cdedup if r["rec"] not in TOP2_PHR]
    cclean = [r for r in cdedup if r["cvp"] >= 0.05 and r["rec"] not in TOP2_PHR and not r["fault"]["any"]]
    cclean_keep_wil = [
        r
        for r in cdedup
        if r["cvp"] >= 0.05
        and r["rec"] not in TOP2_PHR
        and not (r["fault"]["drop"] or r["fault"]["onev"] or r["fault"]["s9"])
    ]
    cdrop_clean = [r for r in cdrop if r["cvp"] >= 0.05 and r["rec"] not in TOP2_PHR and not r["fault"]["any"]]

    out: list[str] = [
        f"A_PIN table=expert bytes={EXPECTED_PINS['expert'][0]} sha256={EXPECTED_PINS['expert'][1]} rows={len(erows)}",
        f"A_PIN table=candidates bytes={EXPECTED_PINS['candidates'][0]} sha256={EXPECTED_PINS['candidates'][1]} rows={len(crows)}",
        f"A_KNOWN_FAULTS_FILE path=tools/known-faults.csv sha256={kf_sha}",
    ]

    for tname, rows, ovl in (("expert", erows, eovl), ("candidates", crows, covl)):
        ntot = len(rows)
        out.append(
            f"A_VOLUME table={tname} rows={ntot} recordings={len({r['rec'] for r in rows})} "
            f"dates={len({r['date'] for r in rows})} places={len({r['place'] for r in rows})} "
            f"recorders={len({r['recr'] for r in rows})} sources={len({r['src'] for r in rows})} "
            f"methods={len({r['method'] for r in rows})} detector_versions={len({r['dv'] for r in rows})} "
            f"min_gap_lt15ms={sum(r['mn'] < 0.015 for r in rows)} "
            f"t5076_elig={sum(4 <= r['n'] <= 10 and r['mn'] >= 0.015 for r in rows)} "
            f"clicks_ge9={sum(r['n'] >= 9 for r in rows)} clicks_ge12={sum(r['n'] >= 12 for r in rows)}"
        )
        out.append(
            f"A_OVERLAP table={tname} pairs={ovl['pairs']} shared_5ms_pairs={ovl['shared5']} "
            f"nested_5ms_pairs={ovl['nested5']} same_det_pairs={ovl['same_dv']} "
            f"cross_det_pairs={ovl['cross_dv']} components={ovl['comps']} "
            f"rows_in_overlap={ovl['rows_ovl']} rows_in_overlap_share={ovl['rows_ovl']/ntot:.6f} "
            f"rows_removed_dedup={ovl['removed']} max_comp_size={ovl['max_sz']} "
            f"exact_timing_copies={ovl['exact_dups']}"
        )
        cv5 = sum(r["cvp"] < 0.05 for r in rows)
        out.append(
            f"A_REGULARITY table={tname} cv_pop_lt05={cv5} cv_pop_lt05_share={cv5/ntot:.6f} "
            f"cv_sample_lt05={sum(r['cvs'] is not None and r['cvs'] < 0.05 for r in rows)} "
            f"cv_pop_lt065={sum(r['cvp'] < 0.065 for r in rows)} "
            f"nearly_fixed_beat={sum(r['nfb'] for r in rows)} grid_20ms_fit={sum(r['g20'] for r in rows)}"
        )
        cs = [sum(r["clauses"][k] for r in rows) for k in range(7)]
        out.append(
            f"A_UNEVEN_SCREEN table={tname} c_min45={cs[0]} c_ratio26={cs[1]} c_med60_220={cs[2]} "
            f"c_cv065={cs[3]} c_step2_6ms={cs[4]} uneven_timing={cs[5]} find_groups_full={cs[6]} "
            f"find_groups_full_share={cs[6]/ntot:.6f}"
        )

    out.append(
        f"A_FAULTS table=expert s07_mismatch_clips={sum(r['fault']['mis'] for r in erows)} "
        f"s07_flat_tops={sum(r['fault']['flat'] for r in erows)} any={sum(r['fault']['any'] for r in erows)}"
    )
    cf_any = sum(r["fault"]["any"] for r in crows)
    out.append(
        f"A_FAULTS table=candidates islands_dropouts={sum(r['fault']['drop'] for r in crows)} "
        f"islands_one_value={sum(r['fault']['onev'] for r in crows)} "
        f"lander_dead_stretch={sum(r['fault']['dead'] for r in crows)} "
        f"gulf_s9={sum(r['fault']['s9'] for r in crows)} any={cf_any}"
    )

    with gzip.open(WIL_REC_FILE, "rt", encoding="utf-8") as wfh:
        wrdr = csv.reader(wfh)
        whdr = next(wrdr)
        wi_rec = whdr.index("recording")
        wi_noi = whdr.index("noise")
        w_map = {}
        w_span = 0
        w_gt40 = 0
        for wv in wrdr:
            rk = wv[wi_rec]
            nv = float(wv[wi_noi])
            w_map[rk] = nv
            if "20210109" <= rk[:8] <= "20210721":
                w_span += 1
                if nv > -40.0:
                    w_gt40 += 1
    w_files = sorted({r["rec"] for r in crows if r["fault"]["dead"]})
    w_hits = []
    for rec in w_files:
        p = rec.split("_")
        k = f"20{p[1]}T{p[2]}Z"
        if k in w_map:
            w_hits.append((k, w_map[k]))
    out.append(
        f"A_WIL2020_CROSSCHECK span_recs={w_span} span_gt_neg40db={w_gt40} "
        f"flagged_files={len(w_files)} matched_in_table={len(w_hits)} "
        f"confirmed_gt_neg40db={sum(1 for _, db in w_hits if db > -40.0)} "
        f"matched_noise_db={','.join(f'{k}:{db:.1f}' for k, db in w_hits) if w_hits else 'none'}"
    )

    i_m450 = i_s60 = i_fg = 0
    diff_ids = []
    for r in crows:
        smp = [round(t * 10000) for t in r["times"]]
        ig = [smp[k + 1] - smp[k] for k in range(len(smp) - 1)]
        mn_i, mx_i = min(ig), max(ig)
        med_i = statistics.median(ig)
        avg_i = math.fsum(ig) / len(ig)
        sd_i = math.sqrt(math.fsum((x - avg_i) ** 2 for x in ig) / len(ig))
        st2_i = max(abs(ig[k + 2] - ig[k]) for k in range(len(ig) - 2)) if len(ig) >= 3 else 0
        if mn_i >= 450:
            i_m450 += 1
        if len(ig) >= 3 and st2_i >= 60:
            i_s60 += 1
        fg_i = (
            5 <= r["n"] <= 12
            and mx_i <= 2550
            and mn_i >= 450
            and mx_i < 2.6 * mn_i
            and 600 <= med_i <= 2200
            and sd_i >= 0.065 * avg_i
            and len(ig) >= 3
            and st2_i >= 60
        )
        if fg_i:
            i_fg += 1
        if fg_i != r["fg_full"]:
            diff_ids.append(r["id"])
    out.append(
        f"A_UNEVEN_INT10K table=candidates c_min450={i_m450} c_step2_60={i_s60} "
        f"find_groups_full={i_fg} diff_count={len(diff_ids)} diff_ids={','.join(diff_ids) or 'none'}"
    )

    ce_rows = [r for r in cclean if 4 <= r["n"] <= 10 and r["mn"] >= 0.015]
    ce_rd = collections.defaultdict(set)
    for r in ce_rows:
        ce_rd[r["rec"]].add(r["date"])
    me_recs = {k for k, v in ce_rd.items() if len(v) >= 2}
    ca_rd = collections.defaultdict(set)
    for r in cclean:
        ca_rd[r["rec"]].add(r["date"])
    ma_recs = {k for k, v in ca_rd.items() if len(v) >= 2}
    out.append(
        f"A_MULTIDATE_RECORDINGS scope=cand_clean elig_multi_recs={len(me_recs)} "
        f"elig_multi_rows={sum(r['rec'] in me_recs for r in ce_rows)} elig_total={len(ce_rows)} "
        f"all_multi_recs={len(ma_recs)} all_multi_rows={sum(r['rec'] in ma_recs for r in cclean)} all_total={len(cclean)}"
    )

    for tr, cnt in sorted(collections.Counter(r["trust"] for r in crows).items(), key=lambda x: (-x[1], x[0])):
        sub = [r for r in crows if r["trust"] == tr]
        out.append(
            f"A_TRUST trust={tr} rows={cnt} dates={len({r['date'] for r in sub})} "
            f"cv_pop_lt05={sum(r['cvp'] < 0.05 for r in sub)} find_groups_full={sum(r['fg_full'] for r in sub)}"
        )

    for lv, cnt in sorted(collections.Counter(r["level"] for r in crows).items()):
        sub = [r for r in crows if r["level"] == lv]
        out.append(
            f"A_LEVEL level={lv} rows={cnt} likely={sum(r['trust'] == 'likely' for r in sub)} "
            f"dates={len({r['date'] for r in sub})} cv_pop_lt05={sum(r['cvp'] < 0.05 for r in sub)} "
            f"find_groups_full={sum(r['fg_full'] for r in sub)}"
        )

    for (tr, lv), cnt in sorted(collections.Counter((r["trust"], r["level"]) for r in crows).items()):
        out.append(
            f"A_TRUST_LEVEL trust={tr} level={lv} rows={cnt} "
            f"cv_pop_lt05={sum(r['trust']==tr and r['level']==lv and r['cvp']<0.05 for r in crows)} "
            f"find_groups_full={sum(r['trust']==tr and r['level']==lv and r['fg_full'] for r in crows)}"
        )

    for src, cnt in sorted(collections.Counter(r["src"] for r in crows).items(), key=lambda x: (-x[1], x[0])):
        sub = [r for r in crows if r["src"] == src]
        out.append(
            f"A_SOURCE source={src} rows={cnt} likely={sum(r['trust']=='likely' for r in sub)} "
            f"dates={len({r['date'] for r in sub})} cv_pop_lt05={sum(r['cvp']<0.05 for r in sub)}"
        )

    for meth, cnt in sorted(collections.Counter(r["method"] for r in crows).items(), key=lambda x: (-x[1], x[0])):
        sub = [r for r in crows if r["method"] == meth]
        out.append(
            f'A_METHOD rows={cnt} likely={sum(r["trust"]=="likely" for r in sub)} '
            f'dates={len({r["date"] for r in sub})} cv_pop_lt05={sum(r["cvp"]<0.05 for r in sub)} '
            f'find_groups_full={sum(r["fg_full"] for r in sub)} method="{meth}"'
        )

    for rk, (pl, cnt) in enumerate(
        sorted(collections.Counter(r["place"] for r in crows).items(), key=lambda x: (-x[1], x[0]))[:10], 1
    ):
        sub = [r for r in crows if r["place"] == pl]
        out.append(
            f'A_TOP_PLACE rank={rk} place="{pl}" rows={cnt} '
            f'likely={sum(r["trust"]=="likely" for r in sub)} dates={len({r["date"] for r in sub})} '
            f'cv_pop_lt05={sum(r["cvp"]<0.05 for r in sub)}'
        )

    lk_rows = [r for r in crows if r["trust"] == "likely"]
    for pl, cnt in sorted(collections.Counter(r["place"] for r in lk_rows).items(), key=lambda x: (-x[1], x[0])):
        out.append(f'A_LIKELY_PLACE place="{pl}" rows={cnt} share_of_likely={cnt/len(lk_rows):.6f}')

    t2_all = sum(r["rec"] in TOP2_PHR for r in crows)
    t2_lk = sum(r["rec"] in TOP2_PHR for r in lk_rows)
    phr_all = sum(r["place"] == "Pearl and Hermes Reef" for r in crows)
    phr_lk = sum(r["place"] == "Pearl and Hermes Reef" for r in lk_rows)
    dcnt = collections.Counter(r["date"] for r in crows)
    top_d, top_dn = min(dcnt.items(), key=lambda x: (-x[1], x[0]))
    out.append(
        f"A_CONCENTRATION top2_phr_all={t2_all} top2_phr_all_share={t2_all/len(crows):.6f} "
        f"top2_phr_likely={t2_lk} top2_phr_likely_share={t2_lk/len(lk_rows):.6f} "
        f"phr_all={phr_all} phr_likely={phr_lk} top_date={top_d} top_date_rows={top_dn} "
        f"top_date_share={top_dn/len(crows):.6f}"
    )

    for rk, (rec, cnt) in enumerate(
        sorted(collections.Counter(r["rec"] for r in crows).items(), key=lambda x: (-x[1], x[0]))[:10], 1
    ):
        sub = [r for r in crows if r["rec"] == rec]
        out.append(
            f'A_TOP_RECORDING rank={rk} recording="{rec}" rows={cnt} '
            f'likely={sum(r["trust"]=="likely" for r in sub)} cv_pop_lt05={sum(r["cvp"]<0.05 for r in sub)}'
        )

    for rk, (dt, cnt) in enumerate(sorted(dcnt.items(), key=lambda x: (-x[1], x[0]))[:10], 1):
        sub = [r for r in crows if r["date"] == dt]
        out.append(
            f"A_TOP_DATE rank={rk} date={dt} rows={cnt} likely={sum(r['trust']=='likely' for r in sub)} "
            f"recordings={len({r['rec'] for r in sub})} cv_pop_lt05={sum(r['cvp']<0.05 for r in sub)}"
        )

    for rk, (dv, cnt) in enumerate(
        sorted(collections.Counter(r["dv"] for r in crows).items(), key=lambda x: (-x[1], x[0]))[:10], 1
    ):
        sub = [r for r in crows if r["dv"] == dv]
        out.append(
            f'A_TOP_DETECTOR rank={rk} rows={cnt} likely={sum(r["trust"]=="likely" for r in sub)} '
            f'cv_pop_lt05={sum(r["cvp"]<0.05 for r in sub)} find_groups_full={sum(r["fg_full"] for r in sub)} '
            f'detector_version="{dv}"'
        )

    # Module B
    def pack(rlist: list[dict]) -> list[tuple[str, int, list[float]]]:
        return [(r["date"], r["n"], r["gaps"]) for r in rlist]

    b_specs = (
        ("expert_raw", erows),
        ("expert_dedup", ededup),
        ("cand_raw", crows),
        ("cand_dedup", cdedup),
        ("cand_dedup_no_cv5", c_nocv5),
        ("cand_dedup_no_top2phr", c_nophr),
        ("cand_clean", cclean),
        ("cand_clean_keep_wil2020", cclean_keep_wil),
        ("cand_drop_all_ovl_clean", cdrop_clean),
        ("trust_likely_raw", [r for r in crows if r["trust"] == "likely"]),
        ("trust_likely_dedup", [r for r in cdedup if r["trust"] == "likely"]),
        ("trust_likely_clean", [r for r in cclean if r["trust"] == "likely"]),
        ("trust_weak_raw", [r for r in crows if r["trust"] == "weak"]),
        ("trust_weak_dedup", [r for r in cdedup if r["trust"] == "weak"]),
        ("trust_weak_clean", [r for r in cclean if r["trust"] == "weak"]),
        ("level_B_dedup", [r for r in cdedup if r["level"] == "B"]),
        ("level_C_dedup", [r for r in cdedup if r["level"] == "C"]),
        ("level_D_dedup", [r for r in cdedup if r["level"] == "D"]),
        ("src_PIFSC_dedup", [r for r in cdedup if r["src"] == "PIFSC"]),
        ("src_PIFSC_clean", [r for r in cclean if r["src"] == "PIFSC"]),
        ("src_BOEM_clean", [r for r in cclean if r["src"] == "BOEM"]),
        ("src_ADEON_clean", [r for r in cclean if r["src"] == "ADEON"]),
        ("src_SANCTSOUND_clean", [r for r in cclean if r["src"] == "SANCTSOUND"]),
        ("src_SWFSC_clean", [r for r in cclean if r["src"] == "SWFSC"]),
        ("src_AEON_clean", [r for r in cclean if r["src"] == "AEON"]),
        ("cand_clean_uneven_pass", [r for r in cclean if r["fg_full"]]),
        ("cand_clean_uneven_fail", [r for r in cclean if not r["fg_full"]]),
    )
    b_res = {}
    for lbl, rlist in b_specs:
        res = independent_t5076(pack(rlist))
        b_res[lbl] = res
        out.append(t5076_line("B_T5076", lbl, res))

    no_top_res = {}
    for lbl, rlist in (("cand_raw", crows), ("cand_dedup", cdedup), ("cand_clean", cclean)):
        el = [r for r in rlist if 4 <= r["n"] <= 10 and r["mn"] >= 0.015]
        dc = collections.Counter(r["date"] for r in el)
        big = min(dc, key=lambda d: (-dc[d], d))
        res = independent_t5076(pack([r for r in rlist if r["date"] != big]))
        no_top_res[lbl] = res
        out.append(t5076_line("B_T5076_NO_TOP_DATE", lbl, res, extra=f"dropped_date={big} dropped_elig={dc[big]}"))

    for scope, rlist in (("dedup", cdedup), ("clean", cclean)):
        grp = collections.defaultdict(list)
        for r in rlist:
            grp[r["dv"]].append(r)
        kept = []
        for dv, lst in grp.items():
            res = independent_t5076(pack(lst))
            if res["codas_cells"] >= 20:
                kept.append((dv, res))
        kept.sort(key=lambda x: (-x[1]["codas_cells"], x[0]))
        for dv, res in kept:
            out.append(t5076_line("B_T5076_DETECTOR", scope, res, extra=f'detector_version="{dv}"'))

    ph_top2 = [r for r in cdedup if r["dv"] == "lone groups on 10 kHz sound (pacific-history)" and r["rec"] in TOP2_PHR]
    out.append(t5076_line("B_T5076_DIAG", "pacific_history_top2phr_dedup", independent_t5076(pack(ph_top2))))

    # Module C
    c_specs = (
        ("expert_raw", erows),
        ("cand_raw", crows),
        ("cand_dedup", cdedup),
        ("cand_dedup_no_cv5", c_nocv5),
        ("cand_dedup_no_top2phr", c_nophr),
        ("cand_clean", cclean),
        ("cand_clean_keep_wil2020", cclean_keep_wil),
        ("trust_likely_dedup", [r for r in cdedup if r["trust"] == "likely"]),
        ("trust_weak_dedup", [r for r in cdedup if r["trust"] == "weak"]),
    )
    c_res = {}
    for lbl, rlist in c_specs:
        res = independent_w01(pack(rlist))
        c_res[lbl] = res
        out.append(
            f"C_W01_ATTRITION subset={lbl} total={res['total']} fail_lt9={res['lt9']} "
            f"fail_min15={res['m15']} fail_first2_230={res['f2']} "
            f"fail_pace_lt30={res['p_lo']} fail_pace_gt60={res['p_hi']} elig={res['elig']}"
        )
        out.append(w01_line("C_W01", lbl, res))

    grp_d = collections.defaultdict(list)
    for r in cdedup:
        grp_d[r["dv"]].append(r)
    w_dvs = []
    for dv, lst in grp_d.items():
        res = independent_w01(pack(lst))
        if res["elig"] >= 10:
            w_dvs.append((dv, res))
    w_dvs.sort(key=lambda x: (-x[1]["elig"], x[0]))
    for dv, res in w_dvs:
        out.append(w01_line("C_W01_DETECTOR", "dedup", res, extra=f'detector_version="{dv}"'))

    for lbl, rlist in (
        ("cand_raw", crows),
        ("cand_dedup", cdedup),
        ("cand_clean", cclean),
        ("cand_clean_keep_wil2020", cclean_keep_wil),
        ("trust_likely_dedup", [r for r in cdedup if r["trust"] == "likely"]),
        ("trust_weak_dedup", [r for r in cdedup if r["trust"] == "weak"]),
    ):
        r2x = independent_w01_rel2x(pack(rlist))
        dlo = fmt_v(r2x["dci"][0] if r2x["dci"] else None, "+.4f")
        dhi = fmt_v(r2x["dci"][1] if r2x["dci"] else None, "+.4f")
        out.append(
            f"C_W01_REL2X_DIAG subset={lbl} elig={r2x['elig']} issued={r2x['iss']} "
            f"iss_dates={r2x['iss_d']} hits={r2x['hits']} hit_rate={fmt_v(r2x['hr'], '.4f')} "
            f"unmiss_le11={r2x['u11']} matched={r2x['m']} m_dates={r2x['md']} "
            f"m_hits={r2x['mh']} m_exp={r2x['me']:.2f} "
            f"m_diff={fmt_v(r2x['mdiff'], '+.4f')} m_diff_ci95=[{dlo},{dhi}] "
            f"ge12_m={r2x['g12_m']} ge12_m_hits={r2x['g12_mh']} ge12_m_exp={r2x['g12_me']:.2f}"
        )

    # Module D
    base_d = datetime.date(2099, 1, 1)
    sdates = [(base_d + datetime.timedelta(days=k)).isoformat() for k in range(40)]
    d_t5076 = {}

    def run_fixed(name: str, seed: int, mk_gaps, flt) -> None:
        rng = random.Random(seed)
        arr = []
        att = 0
        for d in sdates:
            cnt = 0
            while cnt < 100:
                att += 1
                g = mk_gaps(rng)
                if flt(g):
                    arr.append((d, len(g) + 1, g))
                    cnt += 1
        res = independent_t5076(arr)
        d_t5076[name] = res
        out.append(
            t5076_line(
                "D_SYNTH_T5076",
                name,
                res,
                extra=f"accepted={len(arr)} attempted={att} accept_rate={len(arr)/att:.6f} skipped_cap=0",
            )
        )

    def run_stream(name: str, seed: int, sig: float, flt) -> None:
        rng = random.Random(seed)
        arr = []
        att = 0
        for d in sdates:
            cnt = 0
            buf = []
            while cnt < 100:
                g = max(0.005, 0.140 * math.exp(rng.gauss(0.0, sig)))
                if g > 0.255:
                    if buf:
                        clk = len(buf) + 1
                        if 5 <= clk <= 10:
                            att += 1
                            if flt(buf):
                                arr.append((d, clk, buf))
                                cnt += 1
                        buf = []
                else:
                    buf.append(g)
        res = independent_t5076(arr)
        d_t5076[name] = res
        out.append(
            t5076_line(
                "D_SYNTH_T5076",
                name,
                res,
                extra=f"accepted={len(arr)} attempted={att} accept_rate={len(arr)/att:.6f} skipped_cap=0",
            )
        )

    def mk_d0(rng):
        n = rng.randint(5, 10)
        tp = rng.gauss(0.0, 0.28)
        return [max(0.015, 0.110 * math.exp(tp + rng.gauss(0.0, 0.16))) for _ in range(n - 1)]

    run_fixed("D0_unfiltered", 20270200, mk_d0, lambda _g: True)
    run_fixed("D0_uneven", 20270201, mk_d0, check_uneven_full)

    ln_a, ln_b = math.log(0.045), math.log(0.255)
    run_fixed("D1_unfiltered", 20270202, lambda r: [math.exp(r.uniform(ln_a, ln_b)) for _ in range(r.randint(5, 10) - 1)], lambda _g: True)
    run_fixed("D1_uneven", 20270203, lambda r: [math.exp(r.uniform(ln_a, ln_b)) for _ in range(r.randint(5, 10) - 1)], check_uneven_full)

    run_stream("D2_seg_only", 20270204, 0.45, lambda g: min(g) >= 0.015)
    run_stream("D2_uneven", 20270205, 0.45, check_uneven_full)
    run_stream("D3_seg_only", 20270206, 0.70, lambda g: min(g) >= 0.015)
    run_stream("D3_uneven", 20270207, 0.70, check_uneven_full)

    run_fixed("D4_unfiltered", 20270208, lambda r: [max(0.015, 0.120 + r.gauss(0.0, 0.020)) for _ in range(r.randint(5, 10) - 1)], lambda _g: True)
    run_fixed("D4_uneven", 20270209, lambda r: [max(0.015, 0.120 + r.gauss(0.0, 0.020)) for _ in range(r.randint(5, 10) - 1)], check_uneven_full)

    el_ded = [r for r in cdedup if 4 <= r["n"] <= 10 and r["mn"] >= 0.015]
    pool = [g for r in el_ded for g in r["gaps"]]
    plen = len(pool)
    for name, seed, mn_n, flt in (
        ("D5_unfiltered", 20270210, 4, lambda _g: True),
        ("D5_uneven", 20270211, 5, check_uneven_full),
        ("D5_ratio_26_only", 20270212, 4, lambda g: max(g) < 2.6 * min(g)),
        ("D5_cv_065_only", 20270213, 4, lambda g: pop_cv(g) >= 0.065),
        ("D5_ratio_145_weber", 20270214, 5, lambda g: max(g) <= 1.45 * min(g)),
    ):
        rng = random.Random(seed)
        arr = []
        att = 0
        sk = 0
        for r in el_ded:
            if r["n"] < mn_n:
                continue
            m = r["n"] - 1
            got = None
            for _ in range(50000):
                att += 1
                cg = [pool[rng.randrange(plen)] for _ in range(m)]
                if flt(cg):
                    got = cg
                    break
            if got is not None:
                arr.append((r["date"], r["n"], got))
            else:
                sk += 1
        res = independent_t5076(arr)
        d_t5076[name] = res
        out.append(
            t5076_line(
                "D_SYNTH_T5076",
                name,
                res,
                extra=f"accepted={len(arr)} attempted={att} accept_rate={len(arr)/att:.6f} skipped_cap={sk}",
            )
        )

    # D6
    w01_base = datetime.date(2099, 3, 1)
    wdates = [(w01_base + datetime.timedelta(days=k)).isoformat() for k in range(30)]
    rng6 = random.Random(20270215)
    sg = []
    for d in wdates:
        em = 0
        buf = []
        while em < 5000:
            u = rng6.random()
            if u < 0.08:
                if buf:
                    sg.append((d, len(buf) + 1, buf))
                    em += 1
                    buf = []
            elif u < 0.16:
                buf.append(rng6.uniform(0.100, 0.255))
            else:
                buf.append(max(0.015, min(0.255, 0.056 * math.exp(rng6.gauss(0.0, 0.15)))))

    d6_w01 = {}
    for sname, subset in (
        ("D6a_stream_uncapped", [x for x in sg if x[1] <= 100]),
        ("D6b_stream_cap12", [x for x in sg if 5 <= x[1] <= 12]),
        ("D6c_stream_uneven", [x for x in sg if check_uneven_full(x[2])]),
        ("D6d_stream_ratio26_cv065_cap12", [x for x in sg if 5 <= x[1] <= 12 and max(x[2]) < 2.6 * min(x[2]) and pop_cv(x[2]) >= 0.065]),
    ):
        w = independent_w01(subset)
        r2x = independent_w01_rel2x(subset)
        d6_w01[sname] = w
        out.append(w01_line("D_SYNTH_W01", sname, w, extra=f"groups={len(subset)}"))
        dlo = fmt_v(r2x["dci"][0] if r2x["dci"] else None, "+.4f")
        dhi = fmt_v(r2x["dci"][1] if r2x["dci"] else None, "+.4f")
        out.append(
            f"D_SYNTH_W01_REL2X subset={sname} groups={len(subset)} elig={r2x['elig']} "
            f"issued={r2x['iss']} hits={r2x['hits']} hit_rate={fmt_v(r2x['hr'], '.4f')} "
            f"unmiss_le11={r2x['u11']} matched={r2x['m']} m_dates={r2x['md']} "
            f"m_hits={r2x['mh']} m_exp={r2x['me']:.2f} "
            f"m_diff={fmt_v(r2x['mdiff'], '+.4f')} m_diff_ci95=[{dlo},{dhi}] "
            f"ge12_m={r2x['g12_m']} ge12_m_hits={r2x['g12_mh']} ge12_m_exp={r2x['g12_me']:.2f}"
        )

    # Verdict
    hyg = (
        "MATERIAL_CONCENTRATION_AND_ARTIFACTS"
        if (
            covl["rows_ovl"] / len(crows) >= 0.01
            or sum(r["cvp"] < 0.05 for r in crows) / len(crows) >= 0.05
            or t2_all / len(crows) >= 0.20
            or t2_lk / len(lk_rows) >= 0.40
            or cf_any > 0
        )
        else "CLEAN_STRUCTURE"
    )

    r_null_max = max(
        [0.0]
        + [d_t5076[nm]["r"] for nm in ("D1_uneven", "D2_uneven", "D3_uneven", "D4_uneven", "D5_uneven") if d_t5076[nm]["r"] is not None]
    )
    cb = b_res["cand_clean"]
    rc = cb["r"]
    r2c = cb["r2_lodo"]
    cilo = cb["r_ci"][0] if cb["r_ci"] else None
    pc = cb["p_perm"]
    m_clean = (r_null_max / rc) if (rc is not None and rc > 0.0) else None
    rc_u = b_res["cand_clean_uneven_pass"]["r"]
    m_unv = (r_null_max / rc_u) if (rc_u is not None and rc_u > 0.0) else None

    nt = no_top_res["cand_clean"]
    nt_ok = nt["r"] is not None and nt["r"] >= 0.3302 and nt["r2_lodo"] is not None and nt["r2_lodo"] >= 0.0493
    tl = b_res["trust_likely_clean"]
    tw = b_res["trust_weak_clean"]
    tl_bar = tl["r"] is not None and tl["r"] >= 0.3302 and tl["r_ci"] is not None and tl["r_ci"][0] > 0.0
    tw_bar = tw["r"] is not None and tw["r"] >= 0.3302 and tw["r_ci"] is not None and tw["r_ci"][0] > 0.0
    tl_req = tl["dates_contrib"] < 8 or (tl["r_ci"] is not None and tl["r_ci"][0] > 0.0)
    tw_req = tw["dates_contrib"] < 8 or (tw["r_ci"] is not None and tw["r_ci"][0] > 0.0)
    tr_ok = (tl_bar or tw_bar) and tl_req and tw_req

    if cb["dates_contrib"] < 8 or cb["codas_cells"] < 300:
        t_verd = "UNDERPOWERED"
    elif rc is None or r2c is None or cilo is None or pc is None or rc < 0.3302 or r2c < 0.0493 or cilo <= 0.0 or pc >= 0.05:
        t_verd = "NOT_TRANSFERRED"
    elif r_null_max >= 0.50 * rc or not nt_ok or not tr_ok:
        t_verd = "FILTER_CONFOUNDED"
    else:
        t_verd = "TRANSFERRED_EXCEEDS_FILTER_NULL"

    d_null = max(
        [0.0]
        + [
            d6_w01[nm]["mdiff"]
            for nm in ("D6b_stream_cap12", "D6c_stream_uneven", "D6d_stream_ratio26_cv065_cap12")
            if d6_w01[nm]["m"] >= 20 and d6_w01[nm]["mdiff"] is not None
        ]
    )
    cc = c_res["cand_clean"]
    if cc["m"] < 20 or cc["md"] < 4:
        w_verd = "UNDERPOWERED"
    elif cc["mdiff"] is None or cc["dci"] is None or cc["mdiff"] <= 0.0 or cc["dci"][0] <= 0.0:
        w_verd = "NOT_TRANSFERRED"
    elif d_null >= 0.50 * cc["mdiff"] or cc["g12_m"] < 10 or cc["g12_diff"] is None or cc["g12_diff"] <= 0.0:
        w_verd = "FILTER_OR_CEILING_CONFOUNDED"
    else:
        w_verd = "TRANSFERRED_EXCEEDS_FILTER_NULL"

    if t_verd == "TRANSFERRED_EXCEEDS_FILTER_NULL" and w_verd == "TRANSFERRED_EXCEEDS_FILTER_NULL":
        o_verd = "BOTH_EXCEED_FILTER_NULL"
    elif t_verd == "TRANSFERRED_EXCEEDS_FILTER_NULL":
        o_verd = f"T5076_EXCEEDS_FILTER_NULL_W01_{w_verd}"
    elif w_verd == "TRANSFERRED_EXCEEDS_FILTER_NULL":
        o_verd = f"W01_EXCEEDS_FILTER_NULL_T5076_{t_verd}"
    elif t_verd == "FILTER_CONFOUNDED" or w_verd == "FILTER_OR_CEILING_CONFOUNDED":
        o_verd = "FILTER_CONFOUNDED"
    else:
        o_verd = "NEITHER_TRANSFERRED"

    out.append(
        f"V_T5076_SUMMARY r_clean={fmt_v(rc)} r2_clean={fmt_v(r2c)} r_null_max={r_null_max:+.6f} "
        f"mech_share_clean={fmt_v(m_clean, '.4f')} mech_share_uneven={fmt_v(m_unv, '.4f')} "
        f"no_top_date_pass={int(nt_ok)} trust_ok={int(tr_ok)}"
    )
    out.append(
        f"V_W01_SUMMARY matched_clean={cc['m']} m_dates_clean={cc['md']} "
        f"m_diff_clean={fmt_v(cc['mdiff'], '+.4f')} diff_null_max={d_null:+.4f} "
        f"ge12_matched_clean={cc['g12_m']} ge12_diff_clean={fmt_v(cc['g12_diff'], '+.4f')}"
    )
    out.append(f"HYGIENE_VERDICT={hyg}")
    out.append(f"T5076_VERDICT={t_verd}")
    out.append(f"W01_VERDICT={w_verd}")
    out.append(f"OVERALL_VERDICT={o_verd}")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Independent verifier for OpenWhale v1 audit summary.txt.")
    parser.add_argument("--data-dir", type=pathlib.Path, default=None)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()

    cache_dir = resolve_cache(args.data_dir)
    expected = build_expected_lines(cache_dir, args.fetch)
    actual = [
        ln.strip()
        for ln in SUMMARY_FILE.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#") and not (ln.strip().startswith("[") and ln.strip().endswith("]"))
    ]

    if len(actual) != len(expected):
        raise SystemExit(f"RECOUNT FAIL: data line count mismatch (summary={len(actual)}, recount={len(expected)})")

    mismatches = 0
    for idx, (a, e) in enumerate(zip(actual, expected), 1):
        if a != e:
            mismatches += 1
            print(f"MISMATCH on data line {idx}:\n  summary: {a}\n  recount: {e}", file=sys.stderr)
            if mismatches >= 10:
                break
    if mismatches:
        raise SystemExit(f"RECOUNT FAIL: {mismatches} mismatched data lines out of {len(actual)}")

    print(f"RECOUNT PASS: verified {len(actual)}/{len(actual)} data lines (100.0%, 0 skipped, 0 mismatches)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
