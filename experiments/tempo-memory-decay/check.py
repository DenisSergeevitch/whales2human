#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/tempo-memory-decay.

ZERO imports from score.py. ZERO hardcoded local user paths.
Independently loads raw CSV inputs, verifies SHA-256 hashes, recomputes every
count, r_obs, r_perm_mean, r_null_ratio_approx, r_adj, delta_decay, pacf2,
p_perm, within-draw-shuffle date-cluster bootstrap 95% CI and LODO range,
ratio-approximation comparison, sensitivity splits, and verdict, and asserts
agreement with results.json.

Usage:
    python3 -I experiments/tempo-memory-decay/check.py
    python3 -I experiments/tempo-memory-decay/check.py --data-dir "$D" \
        --score-json experiments/tempo-memory-decay/results.json
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import random
import re
from pathlib import Path
from typing import Any

TOL = 1e-12
LAGS = (1, 2, 3, 4, 5)
T3340_DUPS = frozenset({
    135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148,
    278, 279,
    1029, 1030, 1032, 1033, 1034, 1035, 1036, 1037, 1038,
    2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101,
})
MONTHS = {
    "jan": 1, "january": 1, "ינואר": 1, "ינו": 1,
    "feb": 2, "february": 2, "פברואר": 2, "פבר": 2,
    "mar": 3, "march": 3, "מרץ": 3, "מרס": 3,
    "apr": 4, "april": 4, "אפריל": 4, "אפר": 4,
    "may": 5, "מאי": 5,
    "jun": 6, "june": 6, "יוני": 6,
    "jul": 7, "july": 7, "יולי": 7,
    "aug": 8, "august": 8, "אוגוסט": 8, "אוג": 8,
    "sep": 9, "sept": 9, "september": 9, "ספטמבר": 9, "ספט": 9,
    "oct": 10, "october": 10, "אוקטובר": 10, "אוק": 10,
    "nov": 11, "november": 11, "נובמבר": 11, "נוב": 11,
    "dec": 12, "december": 12, "דצמבר": 12, "דצמ": 12,
}


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def find_file(base: Path, options: list[str]) -> Path:
    for rel in options:
        p = base / rel
        if p.is_file():
            return p
    raise FileNotFoundError(f"Could not find any of {options} in {base}")


def safe_float(s: str | None) -> float | None:
    if s is None:
        return None
    t = s.strip()
    if not t or t.upper() in {"NA", "NAN", "NONE", "NULL"}:
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def ok_label(s: str | None) -> bool:
    t = (s or "").strip()
    return bool(t) and t.upper() not in {"NA", "NAN", "NONE", "NULL"}


def canon_s19a_date(raw: str) -> str:
    toks = re.split(r"[-/\s]+", raw.strip())
    if len(toks) != 3:
        raise ValueError(f"Bad date {raw!r}")
    if len(toks[0]) == 4 and toks[0].isdigit():
        y, m, d = int(toks[0]), int(toks[1]), int(toks[2])
    else:
        d = int(toks[0])
        y = int(toks[2])
        if y < 100:
            y += 2000
        m = int(toks[1]) if toks[1].isdigit() else MONTHS[toks[1].strip(".").lower()]
    return f"{y:04d}-{m:02d}-{d:02d}"


def pair_drop_lines(pairs_csv: Path, table_name: str) -> set[int]:
    out: set[int] = set()
    with pairs_csv.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["table"] != table_name:
                continue
            ct = int(row["click_twice"] or 0)
            out.add(ct if ct else max(int(row["line"]), int(row["other_line"])))
    return out


def build_s19a(path: Path, pairs_csv: Path, gap_s: float) -> tuple[list[tuple[str, list[float]]], dict[str, int]]:
    drops = pair_drop_lines(pairs_csv, "S19A")
    cnt = {
        "total_rows": 0,
        "dropped_coda_pairs": 0,
        "dropped_non_focal_or_invalid": 0,
        "dropped_single_tag_dup": 0,
        "retained_codas": 0,
    }
    grouped: dict[tuple[str, str], list[tuple[float, int, str, float]]] = {}
    seen: set[tuple[str, str, float, float, int]] = set()
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for ln, r in enumerate(csv.DictReader(fh), 2):
            cnt["total_rows"] += 1
            if ln in drops:
                cnt["dropped_coda_pairs"] += 1
                continue
            foc = safe_float(r.get("Focal"))
            dur = safe_float(r.get("Duration"))
            ts = safe_float(r.get("TsTo"))
            nc = safe_float(r.get("nClicks"))
            tag = (r.get("Tag") or "").strip()
            dt = (r.get("Date") or "").strip()
            ct = (r.get("guy_coda_type") or "").strip()
            if foc != 1.0 or dur is None or dur <= 0 or ts is None or nc is None or not tag or not dt or not ok_label(ct):
                cnt["dropped_non_focal_or_invalid"] += 1
                continue
            nd = canon_s19a_date(dt)
            dk = (nd, tag, ts, dur, int(round(nc)))
            if dk in seen:
                cnt["dropped_single_tag_dup"] += 1
                continue
            seen.add(dk)
            cnt["retained_codas"] += 1
            grouped.setdefault((nd, tag), []).append((ts, ln, ct, math.log(dur)))

    runs: list[tuple[str, list[float]]] = []
    for (nd, _tag), seq in sorted(grouped.items()):
        seq.sort(key=lambda x: (x[0], x[1]))
        prev_ts: float | None = None
        cur_ct: str | None = None
        cur: list[float] = []
        for ts, _ln, ct, ld in seq:
            brk = prev_ts is not None and (ts - prev_ts) > gap_s
            if brk or ct != cur_ct:
                if cur:
                    runs.append((nd, cur))
                cur_ct = ct
                cur = [ld]
            else:
                cur.append(ld)
            prev_ts = ts
        if cur:
            runs.append((nd, cur))
    cnt["total_runs"] = len(runs)
    return runs, cnt


def build_s782m(
    path: Path,
    loc_only: str | None = None,
    min_cmax: float | None = None,
    t3340: bool = False,
) -> tuple[list[tuple[str, list[float]]], dict[str, int]]:
    cnt = {
        "total_rows": 0,
        "dropped_contam_or_invalid": 0,
        "dropped_exact_dup": 0,
        "dropped_t3340_dup": 0,
        "dropped_subset_filter": 0,
        "retained_codas": 0,
    }
    grouped: dict[tuple[str, str], list[tuple[int, int, str, float]]] = {}
    seen: set[tuple[Any, ...]] = set()
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for ln, r in enumerate(csv.DictReader(fh), 2):
            cnt["total_rows"] += 1
            contam = (r.get("codacontam") or "").strip().lower()
            dur = safe_float(r.get("duration"))
            cnum = safe_float(r.get("codanum"))
            nc = safe_float(r.get("nclicks"))
            fid = (r.get("file") or "").strip()
            ct = (r.get("codatype") or "").strip()
            loc = (r.get("loc") or "").strip().upper()
            if contam != "clean" or dur is None or dur <= 0 or cnum is None or nc is None or not fid or not ok_label(ct):
                cnt["dropped_contam_or_invalid"] += 1
                continue
            nd = f"{int(float(r['year'])):04d}-{int(float(r['month'])):02d}-{int(float(r['day'])):02d}"
            cnum_i = int(round(cnum))
            nc_i = int(round(nc))
            if t3340:
                if cnum_i in T3340_DUPS:
                    cnt["dropped_t3340_dup"] += 1
                    continue
            else:
                icis = tuple(round(safe_float(r.get(f"ICI{j}")) or 0.0, 6) for j in range(1, 10))
                ek = (loc, nd, fid, nc_i, round(dur, 6), icis)
                if ek in seen:
                    cnt["dropped_exact_dup"] += 1
                    continue
                seen.add(ek)
            if loc_only is not None and loc != loc_only:
                cnt["dropped_subset_filter"] += 1
                continue
            if min_cmax is not None:
                cm = safe_float(r.get("codamax"))
                if cm is None or cm < min_cmax:
                    cnt["dropped_subset_filter"] += 1
                    continue
            cnt["retained_codas"] += 1
            grouped.setdefault((nd, fid), []).append((cnum_i, ln, ct, math.log(dur)))

    runs: list[tuple[str, list[float]]] = []
    for (nd, _fid), seq in sorted(grouped.items()):
        seq.sort(key=lambda x: (x[0], x[1]))
        cur_ct: str | None = None
        cur: list[float] = []
        for _cn, _ln, ct, ld in seq:
            if ct != cur_ct:
                if cur:
                    runs.append((nd, cur))
                cur_ct = ct
                cur = [ld]
            else:
                cur.append(ld)
        if cur:
            runs.append((nd, cur))
    cnt["total_runs"] = len(runs)
    return runs, cnt


def build_s01(path: Path, pairs_csv: Path, gap_s: float) -> tuple[list[tuple[str, list[float]]], dict[str, int]]:
    drops = pair_drop_lines(pairs_csv, "dialogues")
    cnt = {
        "total_rows": 0,
        "dropped_coda_pairs": 0,
        "dropped_non_whale1_or_invalid": 0,
        "dropped_single_tag_dup": 0,
        "retained_codas": 0,
    }
    grouped: dict[str, list[tuple[float, int, str, float]]] = {}
    seen: set[tuple[str, float, float, int]] = set()
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for ln, r in enumerate(csv.DictReader(fh), 2):
            cnt["total_rows"] += 1
            if ln in drops:
                cnt["dropped_coda_pairs"] += 1
                continue
            wh = safe_float(r.get("Whale"))
            dur = safe_float(r.get("Duration"))
            ts = safe_float(r.get("TsTo"))
            nc = safe_float(r.get("nClicks"))
            rec = (r.get("REC") or "").strip()
            if wh != 1.0 or dur is None or dur <= 0 or ts is None or nc is None or nc <= 0 or len(rec) < 6:
                cnt["dropped_non_whale1_or_invalid"] += 1
                continue
            tag = rec[:6]
            nc_i = int(round(nc))
            dk = (tag, ts, dur, nc_i)
            if dk in seen:
                cnt["dropped_single_tag_dup"] += 1
                continue
            seen.add(dk)
            cnt["retained_codas"] += 1
            grouped.setdefault(tag, []).append((ts, ln, str(nc_i), math.log(dur)))

    runs: list[tuple[str, list[float]]] = []
    for tag, seq in sorted(grouped.items()):
        seq.sort(key=lambda x: (x[0], x[1]))
        day_cl = tag[:5]
        prev_ts: float | None = None
        cur_ct: str | None = None
        cur: list[float] = []
        for ts, _ln, ct, ld in seq:
            brk = prev_ts is not None and (ts - prev_ts) > gap_s
            if brk or ct != cur_ct:
                if cur:
                    runs.append((day_cl, cur))
                cur_ct = ct
                cur = [ld]
            else:
                cur.append(ld)
            prev_ts = ts
        if cur:
            runs.append((day_cl, cur))
    cnt["total_runs"] = len(runs)
    return runs, cnt


def pacf2_yw(r1: float, r2: float) -> float:
    den = max(1.0 - r1 * r1, 1.0 - 0.9999 * 0.9999)
    return (r2 - r1 * r1) / den


def quant(sorted_x: list[float], q: float) -> float:
    idx = (len(sorted_x) - 1) * q
    lo = math.floor(idx)
    hi = math.ceil(idx)
    if lo == hi:
        return sorted_x[lo]
    return sorted_x[lo] + (idx - lo) * (sorted_x[hi] - sorted_x[lo])


def eval_spec(
    runs: list[tuple[str, list[float]]],
    spec: str,
    fixed_min: int | None,
    seed: int,
    b_perm: int,
    b_boot: int,
    b_boot_perm: int,
) -> dict[str, Any]:
    min_all = fixed_min if fixed_min is not None else 3
    prep: list[tuple[str, list[float]]] = []
    for cl, vals in runs:
        if len(vals) < min_all:
            continue
        mu = sum(vals) / len(vals)
        res = [v - mu for v in vals]
        if sum(e * e for e in res) <= 0.0:
            continue
        prep.append((cl, res))

    clusters = sorted({cl for cl, _ in prep})
    c_to_i = {cl: i for i, cl in enumerate(clusters)}
    nc = len(clusters)
    cl_list: list[dict[int, list[float]]] = [
        {k: [0.0, 0.0, 0.0, 0.0, 0.0, 0.0] for k in LAGS} for _ in range(nc)
    ]
    for cl, res in prep:
        ci = c_to_i[cl]
        n = len(res)
        ss = sum(e * e for e in res)
        for k in LAGS:
            req = fixed_min if fixed_min is not None else (k + 2)
            if n < req:
                continue
            m = n - k
            xy = sum(res[i] * res[i + k] for i in range(m))
            x2 = sum(res[i] * res[i] for i in range(m))
            y2 = sum(res[i + k] * res[i + k] for i in range(m))
            arr = cl_list[ci][k]
            arr[0] += m
            arr[1] += xy
            arr[2] += x2
            arr[3] += y2
            arr[4] += -m * (ss / (n * (n - 1)))
            arr[5] += m * (ss / n)

    def agg(sub: list[dict[int, list[float]]]) -> tuple[dict[int, float], dict[int, float], dict[int, float], dict[int, int]]:
        ro, rn, ra, np = {}, {}, {}, {}
        for k in LAGS:
            m = sum(x[k][0] for x in sub)
            xy = sum(x[k][1] for x in sub)
            x2 = sum(x[k][2] for x in sub)
            y2 = sum(x[k][3] for x in sub)
            nn = sum(x[k][4] for x in sub)
            nd = sum(x[k][5] for x in sub)
            np[k] = int(round(m))
            ro[k] = xy / math.sqrt(x2 * y2)
            rn[k] = nn / nd
            ra[k] = ro[k] - rn[k]
        return ro, rn, ra, np

    r_obs, r_null_rat, r_adj_rat, n_pairs = agg(cl_list)

    rng_p = random.Random(f"{seed}:perm:{spec}")
    c_xy = {k: [[0.0] * b_perm for _ in range(nc)] for k in LAGS}
    c_x2 = {k: [[0.0] * b_perm for _ in range(nc)] for k in LAGS}
    c_y2 = {k: [[0.0] * b_perm for _ in range(nc)] for k in LAGS}
    t_xy = {k: [0.0] * b_perm for k in LAGS}
    t_x2 = {k: [0.0] * b_perm for k in LAGS}
    t_y2 = {k: [0.0] * b_perm for k in LAGS}
    perm_vals: dict[int, list[float]] = {k: [] for k in LAGS}
    sqrt = math.sqrt

    for b in range(b_perm):
        for cl, res in prep:
            ci = c_to_i[cl]
            buf = list(res)
            rng_p.shuffle(buf)
            n = len(buf)
            for k in LAGS:
                req = fixed_min if fixed_min is not None else (k + 2)
                if n < req:
                    continue
                m = n - k
                xy = x2 = y2 = 0.0
                for i in range(m):
                    a = buf[i]
                    bb = buf[i + k]
                    xy += a * bb
                    x2 += a * a
                    y2 += bb * bb
                c_xy[k][ci][b] += xy
                c_x2[k][ci][b] += x2
                c_y2[k][ci][b] += y2
                t_xy[k][b] += xy
                t_x2[k][b] += x2
                t_y2[k][b] += y2
        for k in LAGS:
            perm_vals[k].append(t_xy[k][b] / sqrt(t_x2[k][b] * t_y2[k][b]))

    r_pm = {k: sum(perm_vals[k]) / len(perm_vals[k]) for k in LAGS}
    r_adj = {k: r_obs[k] - r_pm[k] for k in LAGS}
    decay = r_adj[1] - r_adj[5]
    p2 = pacf2_yw(r_adj[1], r_adj[2])

    p_perm = {
        f"lag_{k}": (1 + sum(1 for v in perm_vals[k] if abs(v - r_pm[k]) >= abs(r_adj[k]) - 1e-15)) / (1 + b_perm)
        for k in LAGS
    }
    p_perm["delta_decay"] = (
        1 + sum(
            1 for i in range(b_perm)
            if abs((perm_vals[1][i] - r_pm[1]) - (perm_vals[5][i] - r_pm[5])) >= abs(decay) - 1e-15
        )
    ) / (1 + b_perm)
    p_perm["pacf2"] = (
        1 + sum(
            1 for i in range(b_perm)
            if abs(pacf2_yw(perm_vals[1][i] - r_pm[1], perm_vals[2][i] - r_pm[2])) >= abs(p2) - 1e-15
        )
    ) / (1 + b_perm)

    n_blk = max(1, b_perm // b_boot_perm)
    m_in = min(b_boot_perm, b_perm)
    bxy = {k: [[c_xy[k][ci][j * m_in : (j + 1) * m_in] for j in range(n_blk)] for ci in range(nc)] for k in LAGS}
    bx2 = {k: [[c_x2[k][ci][j * m_in : (j + 1) * m_in] for j in range(n_blk)] for ci in range(nc)] for k in LAGS}
    by2 = {k: [[c_y2[k][ci][j * m_in : (j + 1) * m_in] for j in range(n_blk)] for ci in range(nc)] for k in LAGS}

    rng_b = random.Random(f"{seed}:boot:{spec}")
    blags: dict[int, list[float]] = {k: [] for k in LAGS}
    bdec: list[float] = []
    bp2: list[float] = []
    blags_rat: dict[int, list[float]] = {k: [] for k in LAGS}
    bdec_rat: list[float] = []
    bp2_rat: list[float] = []

    for _ in range(b_boot):
        idxs = [rng_b.randrange(nc) for _ in range(nc)]
        draw = [cl_list[i] for i in idxs]
        ro_b, _, ra_b_rat, _ = agg(draw)
        occ_map: dict[int, int] = {}
        pairs: list[tuple[int, int]] = []
        for ci in idxs:
            occ = occ_map.get(ci, 0)
            occ_map[ci] = occ + 1
            pairs.append((ci, occ % n_blk))
        ra_b: dict[int, float] = {}
        for k in LAGS:
            s_xy = map(sum, zip(*(bxy[k][ci][bl] for ci, bl in pairs)))
            s_x2 = map(sum, zip(*(bx2[k][ci][bl] for ci, bl in pairs)))
            s_y2 = map(sum, zip(*(by2[k][ci][bl] for ci, bl in pairs)))
            acc = 0.0
            cnt = 0
            for xv, x2v, y2v in zip(s_xy, s_x2, s_y2):
                if x2v > 0.0 and y2v > 0.0:
                    acc += xv / sqrt(x2v * y2v)
                    cnt += 1
            ra_b[k] = ro_b[k] - (acc / cnt)
            blags[k].append(ra_b[k])
            blags_rat[k].append(ra_b_rat[k])
        bdec.append(ra_b[1] - ra_b[5])
        bp2.append(pacf2_yw(ra_b[1], ra_b[2]))
        bdec_rat.append(ra_b_rat[1] - ra_b_rat[5])
        bp2_rat.append(pacf2_yw(ra_b_rat[1], ra_b_rat[2]))

    def mk_ci(bl: dict[int, list[float]], bd: list[float], bp: list[float]) -> dict[str, list[float]]:
        out = {f"lag_{k}": [quant(sorted(bl[k]), 0.025), quant(sorted(bl[k]), 0.975)] for k in LAGS}
        out["delta_decay"] = [quant(sorted(bd), 0.025), quant(sorted(bd), 0.975)]
        out["pacf2"] = [quant(sorted(bp), 0.025), quant(sorted(bp), 0.975)]
        return out

    ci95 = mk_ci(blags, bdec, bp2)
    ci95_rat = mk_ci(blags_rat, bdec_rat, bp2_rat)

    lr1, lr5, ldec, lp2 = [], [], [], []
    lr1_r, lr5_r, ldec_r, lp2_r = [], [], [], []
    max_fold_d = 0.0
    for drop_i in range(nc):
        sub = [cl_list[j] for j in range(nc) if j != drop_i]
        ro_l, _, ra_l_rat, _ = agg(sub)
        ra_l: dict[int, float] = {}
        for k in LAGS:
            acc = 0.0
            cnt = 0
            txy, tx2, ty2 = t_xy[k], t_x2[k], t_y2[k]
            dxy, dx2, dy2 = c_xy[k][drop_i], c_x2[k][drop_i], c_y2[k][drop_i]
            for b in range(b_perm):
                x2v = tx2[b] - dx2[b]
                y2v = ty2[b] - dy2[b]
                if x2v > 0.0 and y2v > 0.0:
                    acc += (txy[b] - dxy[b]) / sqrt(x2v * y2v)
                    cnt += 1
            ra_l[k] = ro_l[k] - (acc / cnt)
            max_fold_d = max(max_fold_d, abs(ra_l[k] - ra_l_rat[k]))
        lr1.append(ra_l[1])
        lr5.append(ra_l[5])
        ldec.append(ra_l[1] - ra_l[5])
        lp2.append(pacf2_yw(ra_l[1], ra_l[2]))
        lr1_r.append(ra_l_rat[1])
        lr5_r.append(ra_l_rat[5])
        ldec_r.append(ra_l_rat[1] - ra_l_rat[5])
        lp2_r.append(pacf2_yw(ra_l_rat[1], ra_l_rat[2]))

    lodo = {
        "lag_1": [min(lr1), max(lr1)],
        "lag_5": [min(lr5), max(lr5)],
        "delta_decay": [min(ldec), max(ldec)],
        "pacf2": [min(lp2), max(lp2)],
    }
    lodo_rat = {
        "lag_1": [min(lr1_r), max(lr1_r)],
        "lag_5": [min(lr5_r), max(lr5_r)],
        "delta_decay": [min(ldec_r), max(ldec_r)],
        "pacf2": [min(lp2_r), max(lp2_r)],
    }

    def cls(ci_d: dict[str, list[float]], ld_d: dict[str, list[float]]) -> str:
        ar1_ok = (
            r_adj[1] > 0.0 and ci_d["lag_1"][0] > 0.0 and ld_d["lag_1"][0] > 0.0
            and r_adj[1] > r_adj[3] > r_adj[5]
            and decay > 0.0 and ci_d["delta_decay"][0] > 0.0
            and (abs(p2) < 0.5 * r_adj[1] or (ci_d["pacf2"][0] <= 0.0 <= ci_d["pacf2"][1]))
        )
        drift_ok = (
            r_adj[1] > 0.0 and r_adj[5] > 0.0
            and ci_d["lag_1"][0] > 0.0 and ci_d["lag_5"][0] > 0.0
            and (decay <= 0.0 or ci_d["delta_decay"][0] <= 0.0)
            and ci_d["pacf2"][0] > 0.0
        )
        return "AR1_SHORT_MEMORY" if ar1_ok else ("PERSISTENT_DRIFT" if drift_ok else "HETEROGENEOUS_OR_NULL")

    regime = cls(ci95, lodo)
    regime_rat = cls(ci95_rat, lodo_rat)
    hl = (-math.log(2.0) / math.log(r_adj[1])) if (0.0 < r_adj[1] < 1.0) else None

    approx_cmp = {
        "max_abs_headline_null_diff": max(abs(r_pm[k] - r_null_rat[k]) for k in LAGS),
        "max_abs_lodo_fold_diff": max_fold_d,
        "max_abs_lodo_range_diff": max(
            max(abs(lodo[k][0] - lodo_rat[k][0]), abs(lodo[k][1] - lodo_rat[k][1]))
            for k in lodo
        ),
        "max_abs_ci95_bound_diff": max(
            max(abs(ci95[k][0] - ci95_rat[k][0]), abs(ci95[k][1] - ci95_rat[k][1]))
            for k in ci95
        ),
        "regime_changed": (regime != regime_rat),
    }

    return {
        "n_clusters": nc,
        "n_runs": len(prep),
        "n_codas": sum(len(res) for _, res in prep),
        "n_pairs": {f"lag_{k}": n_pairs[k] for k in LAGS},
        "r_obs": {f"lag_{k}": r_obs[k] for k in LAGS},
        "r_perm_mean": {f"lag_{k}": r_pm[k] for k in LAGS},
        "r_null_ratio_approx": {f"lag_{k}": r_null_rat[k] for k in LAGS},
        "r_adj": {f"lag_{k}": r_adj[k] for k in LAGS},
        "r_adj_ratio_approx": {f"lag_{k}": r_adj_rat[k] for k in LAGS},
        "delta_decay": decay,
        "pacf2": p2,
        "implied_ar1_half_life_codas": hl,
        "p_perm": p_perm,
        "ci95": ci95,
        "ci95_ratio_approx": ci95_rat,
        "lodo": lodo,
        "lodo_ratio_approx": lodo_rat,
        "regime": regime,
        "regime_ratio_approx": regime_rat,
        "approx_comparison": approx_cmp,
    }


def compare_tree(label: str, got: Any, exp: Any, diffs: list[float]) -> None:
    if isinstance(exp, bool) or isinstance(got, bool):
        if got != exp:
            raise AssertionError(f"Mismatch at {label}: got={got!r} exp={exp!r}")
    elif isinstance(exp, int) and isinstance(got, int):
        if got != exp:
            raise AssertionError(f"Mismatch at {label}: got={got!r} exp={exp!r}")
    elif isinstance(exp, (int, float)) and isinstance(got, (int, float)):
        d = abs(float(got) - float(exp))
        diffs.append(d)
        if d > TOL:
            raise AssertionError(f"Numeric mismatch at {label}: got={got} exp={exp} diff={d}")
    elif isinstance(exp, dict):
        for k, v in exp.items():
            compare_tree(f"{label}.{k}", got[k], v, diffs)
    elif isinstance(exp, list):
        if len(got) != len(exp):
            raise AssertionError(f"Length mismatch at {label}")
        for idx, (gv, ev) in enumerate(zip(got, exp)):
            compare_tree(f"{label}[{idx}]", gv, ev, diffs)
    else:
        if got != exp:
            raise AssertionError(f"Mismatch at {label}: got={got!r} exp={exp!r}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent verifier for tempo-memory-decay.")
    ap.add_argument("--data-dir", type=Path, default=None)
    ap.add_argument(
        "--coda-pairs",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv",
    )
    ap.add_argument(
        "--score-json",
        type=Path,
        default=Path(__file__).resolve().with_name("results.json"),
    )
    args = ap.parse_args()

    data_dir = args.data_dir
    if data_dir is None:
        env_d = os.environ.get("WHALES_DATA_DIR")
        if env_d:
            data_dir = Path(env_d)
        else:
            repo_root = Path(__file__).resolve().parents[2]
            for cand in [repo_root.parent / "whales2human-inputs", repo_root.parent.parent / "whales2human-inputs"]:
                if cand.is_dir():
                    data_dir = cand
                    break
    if data_dir is None or not data_dir.is_dir():
        raise SystemExit("ERROR: --data-dir required (or set WHALES_DATA_DIR).")

    res = json.loads(args.score_json.read_text(encoding="utf-8"))
    seed = int(res["seed"])
    b_perm = int(res["b_perm"])
    b_boot = int(res["b_boot"])
    b_boot_perm = int(res["b_boot_perm"])
    gap_s = float(res["bout_gap_s"])

    s19a_p = find_file(data_dir, ["S19A/dswp-2014-2016-retagged-maor-2025.csv", "dswp-2014-2016-retagged-maor-2025.csv", "S19A.csv"])
    s782m_p = find_file(data_dir, ["S782M/data_MedSpermWhales_AnalysedCodas.csv", "data_MedSpermWhales_AnalysedCodas.csv", "S782M.csv", "med.csv"])
    s01_p = find_file(data_dir, ["S01/sperm-whale-dialogues.csv", "sperm-whale-dialogues.csv", "S01.csv"])

    hashes = {
        "S19A": file_sha256(s19a_p),
        "S782M": file_sha256(s782m_p),
        "S01": file_sha256(s01_p),
        "coda_pairs": file_sha256(args.coda_pairs),
    }
    diffs: list[float] = []
    compare_tree("sha256", res["sha256"], hashes, diffs)

    s19a_r, s19a_c = build_s19a(s19a_p, args.coda_pairs, gap_s)
    s782m_r, s782m_c = build_s782m(s782m_p)
    s782m_bal_r, s782m_bal_c = build_s782m(s782m_p, loc_only="BAL")
    s782m_hel_r, s782m_hel_c = build_s782m(s782m_p, loc_only="HEL")
    s782m_cm_r, s782m_cm_c = build_s782m(s782m_p, min_cmax=0.80)
    s782m_t33_r, s782m_t33_c = build_s782m(s782m_p, t3340=True)
    s01_r, s01_c = build_s01(s01_p, args.coda_pairs, gap_s)

    exp_counts = {
        "S19A": s19a_c,
        "S782M": s782m_c,
        "S782M_BAL": s782m_bal_c,
        "S782M_HEL": s782m_hel_c,
        "S782M_codamax80": s782m_cm_c,
        "S782M_T3340_dedup": s782m_t33_c,
        "S01_overlap_check": s01_c,
    }
    compare_tree("counts", res["counts"], exp_counts, diffs)

    spec_inputs = [
        ("S19A_primary", s19a_r, 6),
        ("S19A_all_eligible", s19a_r, None),
        ("S782M_primary", s782m_r, 6),
        ("S782M_all_eligible", s782m_r, None),
        ("S782M_BAL", s782m_bal_r, 6),
        ("S782M_HEL", s782m_hel_r, 6),
        ("S782M_codamax80", s782m_cm_r, 6),
        ("S782M_T3340_dedup", s782m_t33_r, 6),
        ("S01_overlap_check", s01_r, 6),
    ]
    recomputed: dict[str, dict[str, Any]] = {}
    for name, runs, fmin in spec_inputs:
        ev = eval_spec(runs, name, fmin, seed, b_perm, b_boot, b_boot_perm)
        recomputed[name] = ev
        compare_tree(f"specs.{name}", res["specs"][name], ev, diffs)

    exp_summary = {
        "max_abs_headline_null_diff": max(
            sp["approx_comparison"]["max_abs_headline_null_diff"] for sp in recomputed.values()
        ),
        "max_abs_lodo_fold_diff": max(
            sp["approx_comparison"]["max_abs_lodo_fold_diff"] for sp in recomputed.values()
        ),
        "max_abs_lodo_range_diff": max(
            sp["approx_comparison"]["max_abs_lodo_range_diff"] for sp in recomputed.values()
        ),
        "max_abs_ci95_bound_diff": max(
            sp["approx_comparison"]["max_abs_ci95_bound_diff"] for sp in recomputed.values()
        ),
        "any_regime_changed": any(
            sp["approx_comparison"]["regime_changed"] for sp in recomputed.values()
        ),
        "n_specs_regime_changed": sum(
            1 for sp in recomputed.values() if sp["approx_comparison"]["regime_changed"]
        ),
    }
    compare_tree("ratio_approx_summary", res["ratio_approx_summary"], exp_summary, diffs)

    r_s19 = recomputed["S19A_primary"]["regime"]
    r_s78 = recomputed["S782M_primary"]["regime"]
    if r_s19 == "AR1_SHORT_MEMORY" and r_s78 == "AR1_SHORT_MEMORY":
        exp_verdict = "AR1_SHORT_MEMORY"
    elif r_s19 == "PERSISTENT_DRIFT" and r_s78 == "PERSISTENT_DRIFT":
        exp_verdict = "PERSISTENT_DRIFT"
    else:
        exp_verdict = "HETEROGENEOUS_OR_NULL"
    compare_tree("verdict", res["verdict"], exp_verdict, diffs)

    max_diff = max(diffs) if diffs else 0.0
    print(f"CHECK_PASS max_diff={max_diff:.3e} verdict={exp_verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
