#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/coda-gap-variance-profile.

ZERO imports from score.py. Independently verifies SHA-256 checksums,
eligibility/dedup counts, strata, date means, bootstrap 95% CIs, permutation
p-values, LODO, DL/HKSJ meta-analyses, 6/4-group rollups, LOCO folds,
sensitivities, and final verdict directly from raw CSV files.

Usage:
    python3 -I experiments/coda-gap-variance-profile/check.py --data-dir "$D"
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import datetime
import hashlib
import json
import math
import multiprocessing
import os
import pathlib
import random
import sys
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Sequence, Tuple

TOL = 1e-9
BASE_SEED = 20270102
BOOT_N = 1000
PERM_N = 2000
MIN_ICI = 0.015
EPS_VAR = 1e-6
MAD_CONST = 1.4826
Z_95 = 1.959963984540054
BONF_ALPHA = 0.05 / 3.0
SW106A_LIMIT = 30625.0

PINNED_HASHES = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}

DATASET_PATHS = {
    "S02": ("S02", "pacific_coda_data.csv"),
    "S782M": ("S782M", "data_MedSpermWhales_AnalysedCodas.csv"),
    "S01": ("S01", "DominicaCodas.csv"),
    "S03": ("S03", "codasp.galapagos.20260423.csv"),
    "S19A": ("S19A", "dswp-2014-2016-retagged-maor-2025.csv"),
}

COHORTS_13 = [
    "S02_REG",
    "S02_SH",
    "S02_FP",
    "S02_PALI",
    "S02_PO",
    "S02_RI",
    "S02_SI",
    "S782M_BAL",
    "S782M_HEL",
    "S01_EC1",
    "S01_EC2",
    "S03_GAL",
    "S19A_FOCAL",
]
COHORTS_12 = COHORTS_13[:12]
METRICS = ("delta_term", "delta_open", "slope_pos", "delta_term_open")
PRIMARY_3 = ("delta_term", "delta_open", "slope_pos")

T3340_IDS = frozenset(
    list(range(135, 149))
    + [278, 279, 1029, 1030]
    + list(range(1032, 1039))
    + [2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101]
)

HEBREW = {
    "ינואר": 1,
    "פברואר": 2,
    "מרץ": 3,
    "אפריל": 4,
    "מאי": 5,
    "יוני": 6,
    "יולי": 7,
    "אוגוסט": 8,
    "ספטמבר": 9,
    "אוקטובר": 10,
    "נובמבר": 11,
    "דצמבר": 12,
}
BAD_TYPES = {"", "na", "#n/a", "unk", "noise", "-noise", "i"}


def file_sha256(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            blk = fh.read(1048576)
            if not blk:
                break
            h.update(blk)
    return h.hexdigest()


def to_int(s: str) -> Optional[int]:
    t = s.strip()
    if not t:
        return None
    try:
        return int(t)
    except ValueError:
        return None


def to_float(s: str) -> Optional[float]:
    t = s.strip()
    if not t:
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def med(xs: Sequence[float]) -> float:
    s = sorted(xs)
    k = len(s)
    h = k // 2
    return s[h] if k % 2 == 1 else 0.5 * (s[h - 1] + s[h])


def quant(sorted_xs: Sequence[float], q: float) -> float:
    pos = q * (len(sorted_xs) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_xs[lo]
    w = pos - lo
    return sorted_xs[lo] * (1.0 - w) + sorted_xs[hi] * w


def ibeta(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x))

    def cf(aa: float, bb: float, xx: float) -> float:
        c = 1.0
        d = 1.0 - (aa + bb) * xx / (aa + 1.0)
        d = 1.0 / (d if abs(d) >= 1e-300 else 1e-300)
        h = d
        for m in range(1, 201):
            m2 = 2 * m
            num1 = m * (bb - m) * xx / ((aa - 1.0 + m2) * (aa + m2))
            d = 1.0 + num1 * d
            d = 1.0 / (d if abs(d) >= 1e-300 else 1e-300)
            c = 1.0 + num1 / (c if abs(c) >= 1e-300 else 1e-300)
            h *= d * c
            num2 = -(aa + m) * (aa + bb + m) * xx / ((aa + m2) * (aa + 1.0 + m2))
            d = 1.0 + num2 * d
            d = 1.0 / (d if abs(d) >= 1e-300 else 1e-300)
            c = 1.0 + num2 / (c if abs(c) >= 1e-300 else 1e-300)
            delta = d * c
            h *= delta
            if abs(delta - 1.0) < 3e-14:
                break
        return h

    if x < (a + 1.0) / (a + b + 2.0):
        return front * cf(a, b, x) / a
    return 1.0 - front * cf(b, a, 1.0 - x) / b


def t_p_two(t_abs: float, df: int) -> float:
    if t_abs == 0.0:
        return 1.0
    return min(1.0, max(0.0, ibeta(0.5 * df, 0.5, df / (df + t_abs * t_abs))))


def t_crit(df: int) -> float:
    lo, hi = 1.0, 20.0
    while t_p_two(hi, df) > 0.05:
        hi *= 2.0
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        if t_p_two(mid, df) > 0.05:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def parse_dmy(raw: str, hebrew: bool) -> Optional[str]:
    parts = raw.strip().replace("/", "-").split("-")
    if len(parts) != 3:
        return None
    if len(parts[0]) == 4 and parts[0].isdigit():
        y, m, d = to_int(parts[0]), to_int(parts[1]), to_int(parts[2])
        if y and m and d:
            try:
                return datetime.date(y, m, d).isoformat()
            except ValueError:
                return None
        return None
    d = to_int(parts[0])
    y = to_int(parts[2])
    mr = parts[1].strip()
    m = to_int(mr)
    if m is None and hebrew and mr in HEBREW:
        m = HEBREW[mr]
    if d is None or m is None or y is None:
        return None
    try:
        return datetime.date(y, m, d).isoformat()
    except ValueError:
        return None


def parse_icis(row: Dict[str, str], m: int, max_c: int) -> Tuple[Optional[Tuple[float, ...]], Optional[str]]:
    vals: List[float] = []
    for k in range(1, m + 1):
        v = to_float(row.get(f"ICI{k}", ""))
        if v is None or v < MIN_ICI:
            return None, "ici"
        vals.append(v)
    for k in range(m + 1, max_c + 1):
        raw = row.get(f"ICI{k}", "").strip()
        if raw:
            v = to_float(raw)
            if v is None or abs(v) > 0.0:
                return None, "trailing_ici"
    return tuple(vals), None


def load_data(data_dir: pathlib.Path, pairs_csv: pathlib.Path) -> Dict[str, Any]:
    hashes: Dict[str, str] = {}
    for sid, rel in DATASET_PATHS.items():
        fp = data_dir.joinpath(*rel)
        if not fp.is_file():
            raise FileNotFoundError(f"Missing {sid} file: {fp.name}")
        dig = file_sha256(fp)
        if dig != PINNED_HASHES[sid]:
            raise AssertionError(f"{sid} SHA-256 mismatch: {dig} != {PINNED_HASHES[sid]}")
        hashes[sid] = dig
    hashes["coda_pairs_csv"] = file_sha256(pairs_csv)

    pairs: Dict[str, List[Tuple[int, int, int]]] = defaultdict(list)
    with pairs_csv.open("r", encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            ln = int(r["line"])
            oln = int(r["other_line"])
            ct = r.get("click_twice", "").strip()
            behind = int(ct) if ct else max(ln, oln)
            pairs[r["table"].strip()].append((ln, oln, behind))

    rows: Dict[str, List[Dict[str, Any]]] = {c: [] for c in COHORTS_13}
    stats: Dict[str, Any] = {}

    # S02
    s02_ex: Counter[str] = Counter()
    s02_tot = 0
    s02_seen = set()
    s02_dups = 0
    s02_coarse = 0
    with data_dir.joinpath(*DATASET_PATHS["S02"]).open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            s02_tot += 1
            ds = r.get("date", "").strip()
            if len(ds) != 10:
                s02_ex["date"] += 1
                continue
            try:
                iso = datetime.date.fromisoformat(ds).isoformat()
            except ValueError:
                s02_ex["date"] += 1
                continue
            clan = r.get("clan_name", "").strip()
            if clan not in {"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}:
                s02_ex["clan"] += 1
                continue
            n = to_int(r.get("nclicks", ""))
            if n is None or n < 4 or n > 10:
                s02_ex["nclicks"] += 1
                continue
            ct = to_int(r.get("coda_type", ""))
            if ct is None:
                s02_ex["coda_type_non_numeric"] += 1
                continue
            icis, err = parse_icis(r, n - 1, 30)
            if err:
                s02_ex[err] += 1
                continue
            coh = f"S02_{clan}"
            key = (coh, iso, n, tuple(round(x, 6) for x in icis))
            if key in s02_seen:
                s02_dups += 1
                continue
            s02_seen.add(key)
            coarse = ("1992-06-01" <= iso <= "1993-04-30") and all(
                abs(g - 0.005 * round(g / 0.005)) < 0.000051 for g in icis
            )
            if coarse:
                s02_coarse += 1
            rows[coh].append({
                "date": iso,
                "ctype": str(ct),
                "n": n,
                "log_icis": tuple(math.log(x) for x in icis),
                "coarse": coarse,
            })
    stats["S02"] = {
        "total_rows": s02_tot,
        "excluded": dict(s02_ex),
        "duplicates_collapsed": s02_dups,
        "coarse_step_rows_retained": s02_coarse,
        "retained_unique": sum(len(rows[c]) for c in COHORTS_12[:7]),
    }

    # S782M
    s7_ex: Counter[str] = Counter()
    s7_tot = 0
    s7_seen = set()
    s7_dups = 0
    with data_dir.joinpath(*DATASET_PATHS["S782M"]).open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            s7_tot += 1
            if r.get("codacontam", "").strip().lower() != "clean":
                s7_ex["contam"] += 1
                continue
            y, m, d = to_int(r.get("year", "")), to_int(r.get("month", "")), to_int(r.get("day", ""))
            if y is None or m is None or d is None:
                s7_ex["date"] += 1
                continue
            try:
                iso = datetime.date(y, m, d).isoformat()
            except ValueError:
                s7_ex["date"] += 1
                continue
            loc = r.get("loc", "").strip()
            if loc not in {"BAL", "HEL"}:
                s7_ex["loc"] += 1
                continue
            n = to_int(r.get("nclicks", ""))
            if n is None or n < 4 or n > 10:
                s7_ex["nclicks"] += 1
                continue
            ct = to_int(r.get("codatype", ""))
            if ct is None:
                s7_ex["codatype_non_numeric"] += 1
                continue
            icis, err = parse_icis(r, n - 1, 9)
            if err:
                s7_ex[err] += 1
                continue
            if to_int(r.get("codanum", "")) in T3340_IDS:
                s7_ex["t3340_second"] += 1
                continue
            coh = f"S782M_{loc}"
            key = (coh, iso, n, tuple(round(x, 6) for x in icis))
            if key in s7_seen:
                s7_dups += 1
                continue
            s7_seen.add(key)
            rows[coh].append({"date": iso, "ctype": str(ct), "n": n, "log_icis": tuple(math.log(x) for x in icis)})
    stats["S782M"] = {
        "total_rows": s7_tot,
        "excluded": dict(s7_ex),
        "duplicates_collapsed": s7_dups,
        "retained_unique": len(rows["S782M_BAL"]) + len(rows["S782M_HEL"]),
    }

    # S01
    s01_ex: Counter[str] = Counter()
    s01_tot = 0
    s01_ok: List[Tuple[str, int, str, str, int, Tuple[float, ...]]] = []
    with data_dir.joinpath(*DATASET_PATHS["S01"]).open("r", encoding="utf-8-sig", newline="") as fh:
        for ln, r in enumerate(csv.DictReader(fh), 2):
            s01_tot += 1
            iso = parse_dmy(r.get("Date", ""), False)
            if iso is None:
                s01_ex["date"] += 1
                continue
            clan = r.get("Clan", "").strip()
            if clan not in {"EC1", "EC2"}:
                s01_ex["clan"] += 1
                continue
            ct = r.get("CodaType", "").strip()
            if ct.lower() in BAD_TYPES or ct.lower().endswith("-noise"):
                s01_ex["codatype"] += 1
                continue
            n = to_int(r.get("nClicks", ""))
            if n is None or n < 4 or n > 10:
                s01_ex["nclicks"] += 1
                continue
            icis, err = parse_icis(r, n - 1, 9)
            if err:
                s01_ex[err] += 1
                continue
            s01_ok.append((f"S01_{clan}", ln, iso, ct, n, icis))
    s01_lines = {x[1] for x in s01_ok}
    s01_p = [p for p in pairs["DominicaCodas"] if p[0] in s01_lines and p[1] in s01_lines]
    s01_drop = {p[2] for p in s01_p}
    s01_seen = set()
    s01_pdrop = 0
    s01_edup = 0
    for coh, ln, iso, ct, n, icis in s01_ok:
        if ln in s01_drop:
            s01_pdrop += 1
            continue
        key = (coh, iso, n, tuple(round(x, 6) for x in icis))
        if key in s01_seen:
            s01_edup += 1
            continue
        s01_seen.add(key)
        rows[coh].append({"date": iso, "ctype": ct, "n": n, "log_icis": tuple(math.log(x) for x in icis)})
    stats["S01"] = {
        "total_rows": s01_tot,
        "excluded": dict(s01_ex),
        "coda_pairs_matched": len(s01_p),
        "coda_pairs_dropped": s01_pdrop,
        "exact_duplicates_collapsed": s01_edup,
        "retained_unique": len(rows["S01_EC1"]) + len(rows["S01_EC2"]),
    }

    # S03
    s03_ex: Counter[str] = Counter()
    s03_tot = 0
    s03_seen = set()
    s03_dups = 0
    with data_dir.joinpath(*DATASET_PATHS["S03"]).open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            s03_tot += 1
            ds = r.get("date", "").strip()
            if len(ds) != 8 or not ds.isdigit():
                s03_ex["date"] += 1
                continue
            try:
                iso = datetime.date(int(ds[:4]), int(ds[4:6]), int(ds[6:8])).isoformat()
            except ValueError:
                s03_ex["date"] += 1
                continue
            raw_v = [r.get(f"ICI{k}", "").strip() for k in range(1, 26)]
            m = 0
            empty = False
            bad_c = False
            for rv in raw_v:
                if rv == "":
                    empty = True
                elif empty:
                    bad_c = True
                    break
                else:
                    m += 1
            if bad_c:
                s03_ex["non_contiguous_ici"] += 1
                continue
            n = m + 1
            if n < 4 or n > 10:
                s03_ex["nclicks"] += 1
                continue
            icis_l = []
            bad_i = False
            for k in range(m):
                v = to_float(raw_v[k])
                if v is None or v < MIN_ICI:
                    bad_i = True
                    break
                icis_l.append(v)
            if bad_i:
                s03_ex["ici"] += 1
                continue
            icis = tuple(icis_l)
            key = ("S03_GAL", iso, n, tuple(round(x, 6) for x in icis))
            if key in s03_seen:
                s03_dups += 1
                continue
            s03_seen.add(key)
            rows["S03_GAL"].append({"date": iso, "ctype": "UNTYPED", "n": n, "log_icis": tuple(math.log(x) for x in icis)})
    stats["S03"] = {
        "total_rows": s03_tot,
        "excluded": dict(s03_ex),
        "duplicates_collapsed": s03_dups,
        "retained_unique": len(rows["S03_GAL"]),
    }

    # S19A
    s19_ex: Counter[str] = Counter()
    s19_tot = 0
    s19_ok: List[Tuple[int, str, str, int, Tuple[float, ...]]] = []
    tag_dates: Dict[str, set[str]] = defaultdict(set)
    all_dates = set()
    with data_dir.joinpath(*DATASET_PATHS["S19A"]).open("r", encoding="utf-8-sig", newline="") as fh:
        for ln, r in enumerate(csv.DictReader(fh), 2):
            s19_tot += 1
            iso = parse_dmy(r.get("Date", ""), True)
            tag = r.get("Tag", "").strip()
            if iso and tag:
                all_dates.add(iso)
                tag_dates[tag].add(iso)
            foc = to_float(r.get("Focal", ""))
            if foc != 1.0:
                s19_ex["non_focal"] += 1
                continue
            if iso is None:
                s19_ex["date"] += 1
                continue
            tsto = to_float(r.get("TsTo", ""))
            if tsto is None:
                s19_ex["tsto"] += 1
                continue
            if tag == "sw106a" and tsto >= SW106A_LIMIT:
                s19_ex["sw106a_tag_off"] += 1
                continue
            ct = r.get("guy_coda_type", "").strip()
            if ct.lower() in BAD_TYPES or ct.lower().endswith("-noise"):
                s19_ex["codatype"] += 1
                continue
            n = to_int(r.get("nClicks", ""))
            if n is None or n < 4 or n > 10:
                s19_ex["nclicks"] += 1
                continue
            icis, err = parse_icis(r, n - 1, 40)
            if err:
                s19_ex[err] += 1
                continue
            s19_ok.append((ln, iso, ct, n, icis))
    assert len(all_dates) == 14
    assert all(len(ds) == 1 for ds in tag_dates.values())

    s19_lines = {x[0] for x in s19_ok}
    s19_p = [p for p in pairs["S19A"] if p[0] in s19_lines and p[1] in s19_lines]
    drop_once = {p[2] for p in s19_p}
    drop_both = {ln for p in s19_p for ln in (p[0], p[1])}

    def build_s19(drop_set: set[int]) -> Tuple[List[Dict[str, Any]], int, int]:
        out = []
        seen = set()
        pd = ed = 0
        for ln, iso, ct, n, icis in s19_ok:
            if ln in drop_set:
                pd += 1
                continue
            key = (iso, n, tuple(round(x, 6) for x in icis))
            if key in seen:
                ed += 1
                continue
            seen.add(key)
            out.append({"date": iso, "ctype": ct, "n": n, "log_icis": tuple(math.log(x) for x in icis)})
        return out, pd, ed

    rows["S19A_FOCAL"], p_once, e_once = build_s19(drop_once)
    s19_both_rows, p_both, e_both = build_s19(drop_both)
    stats["S19A"] = {
        "total_rows": s19_tot,
        "excluded": dict(s19_ex),
        "coda_pairs_matched_dual_focal": len(s19_p),
        "coda_pairs_dropped_once": p_once,
        "exact_duplicates_collapsed_once": e_once,
        "retained_unique": len(rows["S19A_FOCAL"]),
        "retained_unique_drop_both": len(s19_both_rows),
    }

    return {"checksums": hashes, "stats": stats, "rows": rows, "s19_both": s19_both_rows}


def slope_w(m: int) -> List[float]:
    us = [k / (m - 1) - 0.5 for k in range(m)]
    sxx = sum(u * u for u in us)
    return [u / sxx for u in us]


SW = {m: slope_w(m) for m in range(3, 10)}


def calc_ls(vecs: Sequence[Tuple[float, ...]], m: int, mad: bool) -> Tuple[List[float], List[List[float]]]:
    ns = len(vecs)
    ls = []
    res = [[] for _ in range(ns)]
    for k in range(m):
        col = [v[k] for v in vecs]
        if not mad:
            mu = sum(col) / ns
            ss = 0.0
            for i, x in enumerate(col):
                d = x - mu
                res[i].append(d)
                ss += d * d
            ls.append(0.5 * math.log(ss / (ns - 1) + EPS_VAR))
        else:
            mk = med(col)
            devs = []
            for i, x in enumerate(col):
                d = x - mk
                res[i].append(d)
                devs.append(abs(d))
            md = MAD_CONST * med(devs)
            ls.append(0.5 * math.log(md * md + EPS_VAR))
    return ls, res


def eval_cohort(
    rows: Sequence[Dict[str, Any]],
    cidx: int,
    spec_idx: int,
    min_s: int = 5,
    mad: bool = False,
) -> Dict[str, Any]:
    strata_raw: Dict[Tuple[str, str, int], List[Tuple[float, ...]]] = defaultdict(list)
    for r in rows:
        strata_raw[(r["date"], r["ctype"], r["n"])].append(r["log_icis"])

    by_d: Dict[str, List[Tuple[float, int, int, Dict[str, float], List[List[float]]]]] = defaultdict(list)
    q_strata = 0
    q_codas = 0
    for (d, ct, n) in sorted(strata_raw.keys()):
        vecs = strata_raw[(d, ct, n)]
        if len(vecs) < min_s:
            continue
        m = n - 1
        ls, res = calc_ls(vecs, m, mad)
        l_int = sum(ls[1:-1]) / (m - 2)
        cons = {
            "delta_term": ls[-1] - l_int,
            "delta_open": ls[0] - l_int,
            "slope_pos": sum(w * v for w, v in zip(SW[m], ls)),
            "delta_term_open": ls[-1] - ls[0],
        }
        q_strata += 1
        q_codas += len(vecs)
        by_d[d].append((float(len(vecs) - 1), m, len(vecs), cons, res))

    dates = sorted(by_d.keys())
    nd = len(dates)
    if nd == 0:
        empty = {
            "equal_date_mean": None,
            "boot_ci_low": None,
            "boot_ci_high": None,
            "boot_se": None,
            "p_perm": None,
            "lodo_min": None,
            "lodo_max": None,
            "classification": "UNDERPOWERED",
        }
        return {
            "n_codas": len(rows),
            "n_qualifying_dates": 0,
            "n_qualifying_strata": 0,
            "n_qualifying_codas": 0,
            "metrics": {m: dict(empty) for m in METRICS},
        }

    dvals: Dict[str, List[float]] = {mn: [] for mn in METRICS}
    for d in dates:
        sl = by_d[d]
        ws = sum(s[0] for s in sl)
        for mn in METRICS:
            dvals[mn].append(sum(s[0] * s[3][mn] for s in sl) / ws)
    ests = {mn: sum(dvals[mn]) / nd for mn in METRICS}

    brng = random.Random(BASE_SEED + 1000 * spec_idx + cidx)
    bdraws: Dict[str, List[float]] = {mn: [] for mn in METRICS}
    for _ in range(BOOT_N):
        ix = [brng.randrange(nd) for _ in range(nd)]
        for mn in METRICS:
            dv = dvals[mn]
            bdraws[mn].append(sum(dv[i] for i in ix) / nd)

    prng = random.Random(BASE_SEED + 100000 + 1000 * spec_idx + cidx)
    pex = {mn: 0 for mn in METRICS}
    for _ in range(PERM_N):
        acc = {mn: 0.0 for mn in METRICS}
        for d in dates:
            sl = by_d[d]
            ws = sum(s[0] for s in sl)
            dt = do = sp = dto = 0.0
            for dfw, m, ns, _c, res in sl:
                cols = [[] for _ in range(m)]
                for v in res:
                    tv = v[:]
                    prng.shuffle(tv)
                    for k in range(m):
                        cols[k].append(tv[k])
                ls = []
                for k in range(m):
                    col = cols[k]
                    if not mad:
                        s1 = sum(col)
                        s2 = sum(x * x for x in col)
                        vk = max(0.0, (s2 - s1 * s1 / ns) / (ns - 1))
                        ls.append(0.5 * math.log(vk + EPS_VAR))
                    else:
                        mk = med(col)
                        md = MAD_CONST * med([abs(x - mk) for x in col])
                        ls.append(0.5 * math.log(md * md + EPS_VAR))
                lint = sum(ls[1:-1]) / (m - 2)
                dt += dfw * (ls[-1] - lint)
                do += dfw * (ls[0] - lint)
                sp += dfw * sum(w * x for w, x in zip(SW[m], ls))
                dto += dfw * (ls[-1] - ls[0])
            acc["delta_term"] += dt / ws
            acc["delta_open"] += do / ws
            acc["slope_pos"] += sp / ws
            acc["delta_term_open"] += dto / ws
        for mn in METRICS:
            if abs(acc[mn] / nd) >= abs(ests[mn]) - 1e-15:
                pex[mn] += 1

    mout = {}
    for mn in METRICS:
        dv = dvals[mn]
        est = ests[mn]
        ds = sorted(bdraws[mn])
        lo, hi = quant(ds, 0.025), quant(ds, 0.975)
        bm = sum(ds) / BOOT_N
        se = math.sqrt(sum((x - bm) ** 2 for x in ds) / (BOOT_N - 1)) if nd >= 2 else 0.0
        pp = (1 + pex[mn]) / (PERM_N + 1)
        cls = "UNDERPOWERED" if nd < 5 else ("POS_GRADIENT" if est > 0 and lo > 0 and pp < 0.05 else ("NEG_GRADIENT" if est < 0 and hi < 0 and pp < 0.05 else "NULL"))
        lodo = [(sum(dv) - v) / (nd - 1) for v in dv] if nd >= 2 else []
        mout[mn] = {
            "equal_date_mean": est,
            "boot_ci_low": lo,
            "boot_ci_high": hi,
            "boot_se": se,
            "p_perm": pp,
            "lodo_min": min(lodo) if lodo else None,
            "lodo_max": max(lodo) if lodo else None,
            "classification": cls,
        }
    return {
        "n_codas": len(rows),
        "n_qualifying_dates": nd,
        "n_qualifying_strata": q_strata,
        "n_qualifying_codas": q_codas,
        "metrics": mout,
    }


def meta_re(items: Sequence[Tuple[str, float, float]]) -> Dict[str, Any]:
    k = len(items)
    if k == 1:
        _, e, s = items[0]
        return {"k": 1, "re_mean": e, "re_se": s, "re_ci_low": e - Z_95 * s, "re_ci_high": e + Z_95 * s, "re_p": math.erfc(abs(e / s) / math.sqrt(2.0)), "cochran_q": 0.0, "i2_pct": 0.0, "tau2": 0.0, "hk_ci_low": None, "hk_ci_high": None, "hk_p": None}
    vs = [s * s for _, _, s in items]
    ws = [1.0 / v for v in vs]
    sw = sum(ws)
    sw2 = sum(w * w for w in ws)
    fe = sum(w * e for w, (_, e, _) in zip(ws, items)) / sw
    q = sum(w * (e - fe) ** 2 for w, (_, e, _) in zip(ws, items))
    df = k - 1
    i2 = max(0.0, (q - df) / q) * 100.0 if q > 0 else 0.0
    tau2 = max(0.0, (q - df) / (sw - sw2 / sw))
    wre = [1.0 / (v + tau2) for v in vs]
    swre = sum(wre)
    re_m = sum(w * e for w, (_, e, _) in zip(wre, items)) / swre
    re_s = math.sqrt(1.0 / swre)
    re_p = math.erfc(abs(re_m / re_s) / math.sqrt(2.0))
    q_hk = max(1.0, sum(w * (e - re_m) ** 2 for w, (_, e, _) in zip(wre, items)) / df)
    hk_s = math.sqrt(q_hk) * re_s
    tc = t_crit(df)
    hk_p = t_p_two(abs(re_m / hk_s), df)
    out = {
        "k": k,
        "re_mean": re_m,
        "re_se": re_s,
        "re_ci_low": re_m - Z_95 * re_s,
        "re_ci_high": re_m + Z_95 * re_s,
        "re_p": re_p,
        "cochran_q": q,
        "i2_pct": i2,
        "tau2": tau2,
        "hk_ci_low": re_m - tc * hk_s,
        "hk_ci_high": re_m + tc * hk_s,
        "hk_p": hk_p,
    }
    if k >= 3:
        hp = t_crit(k - 2) * math.sqrt(tau2 + re_s * re_s)
        out["pred_ci_low"] = re_m - hp
        out["pred_ci_high"] = re_m + hp
    return out


def rollup_m(cohorts: Dict[str, Any]) -> Dict[str, Any]:
    out = {}
    for mn in METRICS:
        pairs = []
        nps = nns = npsig = nnsig = 0
        for cn in COHORTS_12:
            c = cohorts[cn]
            mc = c["metrics"][mn]
            e = mc["equal_date_mean"]
            s = mc["boot_se"]
            if e is not None:
                if e > 0:
                    nps += 1
                elif e < 0:
                    nns += 1
            if mc["classification"] == "POS_GRADIENT":
                npsig += 1
            elif mc["classification"] == "NEG_GRADIENT":
                nnsig += 1
            if c["n_qualifying_dates"] >= 2 and e is not None and s and s > 0:
                pairs.append((cn, e, s))
        m12 = meta_re(pairs)
        pm = {n: (e, s) for n, e, s in pairs}

        def comb(pfx: str, lbl: str):
            sub = [(n, e, s) for n, e, s in pairs if n.startswith(pfx)]
            if not sub:
                return None
            if len(sub) == 1:
                return (lbl, sub[0][1], sub[0][2])
            mm = meta_re(sub)
            return (lbl, mm["re_mean"], mm["re_se"])

        g6 = [x for x in [comb("S02_", "S02")] if x] + [(cn, pm[cn][0], pm[cn][1]) for cn in ("S782M_BAL", "S782M_HEL", "S01_EC1", "S01_EC2", "S03_GAL") if cn in pm]
        g4 = [x for x in [comb("S02_", "S02"), comb("S782M_", "S782M"), comb("S01_", "S01"), comb("S03_", "S03")] if x]
        loco = {pairs[i][0]: meta_re([p for j, p in enumerate(pairs) if j != i]) for i in range(len(pairs))}
        out[mn] = {
            "meta": m12,
            "meta_6_groups": meta_re(g6),
            "meta_4_groups": meta_re(g4),
            "loco": loco,
            "n_pos_sign": nps,
            "n_neg_sign": nns,
            "n_pos_sig": npsig,
            "n_neg_sig": nnsig,
        }
    return out


def assert_close(label: str, a: Any, b: Any, diffs: List[float]) -> None:
    if a is None or b is None:
        if a != b:
            raise AssertionError(f"{label}: {a} != {b}")
        return
    d = abs(float(a) - float(b))
    diffs.append(d)
    if d > TOL:
        raise AssertionError(f"{label}: {a} vs {b} (diff={d})")


_CHK_JOBS: Dict[Tuple[str, str], Tuple[List[Dict[str, Any]], int, int, int, bool]] = {}


def _run_chk_job(k: Tuple[str, str]) -> Tuple[Tuple[str, str], Dict[str, Any]]:
    r, i, si, ms, md = _CHK_JOBS[k]
    return k, eval_cohort(r, i, si, min_s=ms, mad=md)


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent verifier for coda-gap-variance-profile.")
    ap.add_argument("--data-dir", type=pathlib.Path, required=True)
    ap.add_argument("--results", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parent / "results.json")
    args = ap.parse_args()

    exp_dir = pathlib.Path(__file__).resolve().parent
    pairs_csv = exp_dir.parents[1] / "tools" / "coda-pairs.csv"
    res = json.loads(args.results.read_text(encoding="utf-8"))
    data = load_data(args.data_dir.expanduser().resolve(), pairs_csv)

    for k, v in data["checksums"].items():
        assert res["checksums"][k] == v, f"checksum mismatch {k}"
    for sid, st in data["stats"].items():
        for fld in ("total_rows", "retained_unique"):
            assert res["dataset_stats"][sid][fld] == st[fld], f"{sid}.{fld} mismatch"
        assert res["dataset_stats"][sid]["excluded"] == st["excluded"], f"{sid}.excluded mismatch"

    diffs: List[float] = []

    def check_cohort_obj(tag: str, got: Dict[str, Any], exp: Dict[str, Any]) -> None:
        for f in ("n_codas", "n_qualifying_dates", "n_qualifying_strata", "n_qualifying_codas"):
            assert got[f] == exp[f], f"{tag}.{f}: {got[f]} != {exp[f]}"
        for mn in METRICS:
            gm, em = got["metrics"][mn], exp["metrics"][mn]
            assert gm["classification"] == em["classification"], f"{tag}.{mn}.cls"
            for num_k in ("equal_date_mean", "boot_ci_low", "boot_ci_high", "boot_se", "p_perm", "lodo_min", "lodo_max"):
                assert_close(f"{tag}.{mn}.{num_k}", gm[num_k], em[num_k], diffs)

    def check_meta_obj(tag: str, gm: Dict[str, Any], em: Dict[str, Any]) -> None:
        assert gm["k"] == em["k"], f"{tag}.k"
        for num_k in ("re_mean", "re_se", "re_ci_low", "re_ci_high", "re_p", "cochran_q", "i2_pct", "tau2", "hk_ci_low", "hk_ci_high", "hk_p"):
            assert_close(f"{tag}.{num_k}", gm[num_k], em[num_k], diffs)
        if "pred_ci_low" in em:
            assert_close(f"{tag}.pred_ci_low", gm.get("pred_ci_low"), em["pred_ci_low"], diffs)
            assert_close(f"{tag}.pred_ci_high", gm.get("pred_ci_high"), em["pred_ci_high"], diffs)

    def check_rollup(tag: str, got_r: Dict[str, Any], exp_r: Dict[str, Any]) -> None:
        for mn in METRICS:
            gr, er = got_r[mn], exp_r[mn]
            for cnt_k in ("n_pos_sign", "n_neg_sign", "n_pos_sig", "n_neg_sig"):
                assert gr[cnt_k] == er[cnt_k], f"{tag}.{mn}.{cnt_k}"
            check_meta_obj(f"{tag}.{mn}.meta", gr["meta"], er["meta"])
            check_meta_obj(f"{tag}.{mn}.meta_6", gr["meta_6_groups"], er["meta_6_groups"])
            check_meta_obj(f"{tag}.{mn}.meta_4", gr["meta_4_groups"], er["meta_4_groups"])
            for lc, lm in er["loco"].items():
                check_meta_obj(f"{tag}.{mn}.loco.{lc}", gr["loco"][lc], lm)

    rows = data["rows"]
    jobs: Dict[Tuple[str, str], Tuple[List[Dict[str, Any]], int, int, int, bool]] = {}
    for i, c in enumerate(COHORTS_13):
        jobs[("primary", c)] = (rows[c], i, 0, 5, False)
        jobs[("mad", c)] = (rows[c], i, 4, 5, True)
        jobs[("ms10", c)] = (rows[c], i, 5, 10, False)
    for i, c in enumerate(COHORTS_12[:7]):
        jobs[("fg", c)] = ([r for r in rows[c] if not r["coarse"]], i, 1, 5, False)
        jobs[("p93", c)] = ([r for r in rows[c] if r["date"] >= "1994-01-01"], i, 2, 5, False)
    jobs[("omit", "S02_REG")] = ([r for r in rows["S02_REG"] if r["date"] != "2000-04-09"], 0, 3, 5, False)
    jobs[("s19_both", "S19A_FOCAL")] = (data["s19_both"], 12, 6, 5, False)

    ordered = sorted(jobs.keys(), key=lambda k: len(jobs[k][0]), reverse=True)
    _CHK_JOBS.clear()
    _CHK_JOBS.update(jobs)
    rmap: Dict[Tuple[str, str], Dict[str, Any]] = {}
    workers = min(4, os.cpu_count() or 1)
    if workers > 1 and "fork" in multiprocessing.get_all_start_methods():
        ctx = multiprocessing.get_context("fork")
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as ex:
            for k, val in ex.map(_run_chk_job, ordered):
                rmap[k] = val
    else:
        for k in ordered:
            _, val = _run_chk_job(k)
            rmap[k] = val
    _CHK_JOBS.clear()

    prim = {c: rmap[("primary", c)] for c in COHORTS_13}
    for c in COHORTS_13:
        check_cohort_obj(f"primary.{c}", prim[c], res["primary"]["cohorts"][c])
    prim_r = rollup_m(prim)
    check_rollup("primary.rollup_12", prim_r, res["primary"]["rollup_12"])

    fg = dict(prim)
    for c in COHORTS_12[:7]:
        fg[c] = rmap[("fg", c)]
        check_cohort_obj(f"fg.{c}", fg[c], res["sensitivities"]["s02_fine_grid"]["s02_cohorts"][c])
    fg_r = rollup_m(fg)
    check_rollup("fg.rollup_12", fg_r, res["sensitivities"]["s02_fine_grid"]["rollup_12"])

    p93 = dict(prim)
    for c in COHORTS_12[:7]:
        p93[c] = rmap[("p93", c)]
        check_cohort_obj(f"p93.{c}", p93[c], res["sensitivities"]["s02_post1993"]["s02_cohorts"][c])
    p93_r = rollup_m(p93)
    check_rollup("p93.rollup_12", p93_r, res["sensitivities"]["s02_post1993"]["rollup_12"])

    omit = dict(prim)
    omit["S02_REG"] = rmap[("omit", "S02_REG")]
    check_cohort_obj("omit.S02_REG", omit["S02_REG"], res["sensitivities"]["s02_reg_omit_20000409"]["s02_reg"])
    omit_r = rollup_m(omit)
    check_rollup("omit.rollup_12", omit_r, res["sensitivities"]["s02_reg_omit_20000409"]["rollup_12"])

    mad = {c: rmap[("mad", c)] for c in COHORTS_13}
    for c in COHORTS_13:
        check_cohort_obj(f"mad.{c}", mad[c], res["sensitivities"]["mad_robust"]["cohorts"][c])
    mad_r = rollup_m(mad)
    check_rollup("mad.rollup_12", mad_r, res["sensitivities"]["mad_robust"]["rollup_12"])

    ms10 = {c: rmap[("ms10", c)] for c in COHORTS_13}
    for c in COHORTS_13:
        check_cohort_obj(f"ms10.{c}", ms10[c], res["sensitivities"]["min_stratum_10"]["cohorts"][c])
    ms10_r = rollup_m(ms10)
    check_rollup("ms10.rollup_12", ms10_r, res["sensitivities"]["min_stratum_10"]["rollup_12"])

    s19b = rmap[("s19_both", "S19A_FOCAL")]
    check_cohort_obj("s19_both", s19b, res["sensitivities"]["s19a_focal_drop_both"])

    # Independently verify verdict
    any_pass = False
    for mn in PRIMARY_3:
        pr = prim_r[mn]
        pm = pr["meta"]
        for sign, opp in ((1, "NEG_GRADIENT"), (-1, "POS_GRADIENT")):
            if sign > 0:
                ok = (
                    pm["re_mean"] > 0 and pm["re_ci_low"] > 0 and pm["re_p"] < BONF_ALPHA
                    and pm["hk_ci_low"] is not None and pm["hk_ci_low"] > 0
                    and len(pr["loco"]) == 12 and all(v["re_ci_low"] > 0 for v in pr["loco"].values())
                    and pr["n_pos_sign"] >= 8 and pr["n_pos_sig"] >= 5
                    and fg_r[mn]["meta"]["re_ci_low"] > 0 and p93_r[mn]["meta"]["re_ci_low"] > 0
                    and omit_r[mn]["meta"]["re_ci_low"] > 0 and mad_r[mn]["meta"]["re_ci_low"] > 0
                    and ms10_r[mn]["meta"]["re_ci_low"] > 0
                    and prim["S19A_FOCAL"]["metrics"][mn]["classification"] != opp
                )
            else:
                ok = (
                    pm["re_mean"] < 0 and pm["re_ci_high"] < 0 and pm["re_p"] < BONF_ALPHA
                    and pm["hk_ci_high"] is not None and pm["hk_ci_high"] < 0
                    and len(pr["loco"]) == 12 and all(v["re_ci_high"] < 0 for v in pr["loco"].values())
                    and pr["n_neg_sign"] >= 8 and pr["n_neg_sig"] >= 5
                    and fg_r[mn]["meta"]["re_ci_high"] < 0 and p93_r[mn]["meta"]["re_ci_high"] < 0
                    and omit_r[mn]["meta"]["re_ci_high"] < 0 and mad_r[mn]["meta"]["re_ci_high"] < 0
                    and ms10_r[mn]["meta"]["re_ci_high"] < 0
                    and prim["S19A_FOCAL"]["metrics"][mn]["classification"] != opp
                )
            if ok:
                any_pass = True

    exp_v = "CONSISTENT_GRADIENT" if any_pass else "HETEROGENEOUS_OR_NULL"
    exp_dest = "theories/current/coda-gap-variance-profile.md" if any_pass else "theories/failed/coda-gap-variance-profile.md"
    assert res["verdict"] == exp_v, f"verdict {res['verdict']} != {exp_v}"
    assert res["destination"] == exp_dest, f"destination {res['destination']} != {exp_dest}"

    print(f"CHECK PASS: verified {len(diffs)} values (max_diff={max(diffs):.3e}), verdict={exp_v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
