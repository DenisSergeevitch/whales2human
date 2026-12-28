#!/usr/bin/env python3
"""Independent stdlib-only verifier for coda-transition-irreversibility.

Zero imports from score.py. Reads the raw CSVs directly.

Covered, planned numbers (same seeds, exact agreement):
  hashes, row counts, jumps, dates, both direction statistics and I_off, the
  turned-days null and the planned shuffle for 11 sets and the S02 clans, both
  nulls again without the top date, bootstrap intervals of the two primary
  sets, and the planned verdict, derived here from the recomputed numbers.
Covered, added after scoring (another shuffle, an exact draw for the shorter
  sequences with near types cut, other seeds, agreement within a tolerance):
  every test with no equal neighbours, in blocks of ten and with near types
  cut, the share of near jumps, the jumps over a removed row and the
  calibration on the Dominica set.
Not covered: the raw-sequence shuffle, bootstrap intervals of the other sets,
  the lists of top pairs, the calibration on S782M and S02, and whether the
  order in a table is order in time.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import itertools
import json
import math
import os
import random
import re
import sys
from collections import Counter, defaultdict, deque
from fractions import Fraction
from multiprocessing import Pool
from pathlib import Path
from typing import Any

PINNED_HASHES = {
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
}

HEB_MAP = {
    "ינואר": "01",
    "פברואר": "02",
    "מרץ": "03",
    "אפריל": "04",
    "מאי": "05",
    "יוני": "06",
    "יולי": "07",
    "אוגוסט": "08",
    "ספטמבר": "09",
    "אוקטובר": "10",
    "נובמבר": "11",
    "דצמבר": "12",
}

BAD_GEN = {"", "noise", "-noise", "i", "na", "#n/a", "nan", "none"}
BAD_SIMP = {"", "na", "#n/a", "noise", "nan", "none"}


def digest_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def to_float(s: str) -> float | None:
    t = s.strip()
    if not t:
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def to_int(s: str) -> int | None:
    v = to_float(s)
    if v is None or abs(v - round(v)) > 1e-9:
        return None
    return int(round(v))


def to_ns_fraction(s: str) -> int | None:
    t = s.strip()
    if not t:
        return None
    try:
        q = Fraction(t)
    except ValueError:
        return None
    return round(q * 1_000_000_000)


def norm_date_s19a(raw: str) -> str | None:
    s = raw.strip()
    if not s:
        return None
    for k, v in HEB_MAP.items():
        s = s.replace(k, v)
    toks = s.replace("/", "-").split("-")
    if len(toks) != 3:
        return None
    try:
        a, b, c = int(toks[0]), int(toks[1]), int(toks[2])
        if len(toks[0]) == 4:
            return datetime.date(a, b, c).isoformat()
        return datetime.date(c, b, a).isoformat()
    except ValueError:
        return None


def norm_date_dmy(raw: str) -> str | None:
    toks = raw.strip().replace("/", "-").split("-")
    if len(toks) != 3:
        return None
    try:
        return datetime.date(int(toks[2]), int(toks[1]), int(toks[0])).isoformat()
    except ValueError:
        return None


def norm_date_iso(raw: str) -> str | None:
    toks = raw.strip().split("-")
    if len(toks) != 3 or len(toks[0]) != 4:
        return None
    try:
        return datetime.date(int(toks[0]), int(toks[1]), int(toks[2])).isoformat()
    except ValueError:
        return None


def lin_pct(arr: list[float], p: float) -> float:
    if not arr:
        return 0.0
    if len(arr) == 1:
        return arr[0]
    pos = p * (len(arr) - 1)
    i0 = math.floor(pos)
    i1 = math.ceil(pos)
    if i0 == i1:
        return arr[i0]
    w = pos - i0
    return arr[i0] * (1.0 - w) + arr[i1] * w


def load_s19a_indep(path: Path) -> tuple[dict[str, list[tuple[str, str, list[str]]]], dict[str, int]]:
    rows: list[dict[str, Any]] = []
    n_csv = 0
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for idx, rec in enumerate(csv.DictReader(fh), start=1):
            n_csv += 1
            if to_float(rec.get("Focal", "")) != 1.0:
                continue
            dt = norm_date_s19a(rec.get("Date", ""))
            ts = to_float(rec.get("TsTo", ""))
            tag = rec.get("Tag", "").strip()
            nc = to_int(rec.get("nClicks", ""))
            ct = rec.get("guy_coda_type", "").strip()
            if dt is None or ts is None or not tag or nc is None or nc < 3 or nc > 41:
                continue
            if ct.lower() in BAD_GEN or ct.lower().endswith("-noise"):
                continue
            icis = []
            valid = True
            for k in range(1, nc):
                iv = to_float(rec.get(f"ICI{k}", ""))
                if iv is None or iv < 0.015:
                    valid = False
                    break
                icis.append(iv)
            if not valid:
                continue
            tday = tag[:-1] if len(tag) >= 2 and tag[-1].isalpha() else tag
            rows.append(
                {"idx": idx, "date": dt, "tag": tag, "tday": tday, "ts": ts, "nc": nc, "icis": icis, "ct": ct}
            )

    # Independent BFS connected components for cross-tag duplicates
    adj: dict[int, list[int]] = defaultdict(list)
    by_tn: dict[tuple[str, int], list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        by_tn[(r["tday"], r["nc"])].append(i)
    n_pairs = 0
    for grp in by_tn.values():
        for i_pos in range(len(grp)):
            i = grp[i_pos]
            for j_pos in range(i_pos + 1, len(grp)):
                j = grp[j_pos]
                if rows[i]["tag"] == rows[j]["tag"]:
                    continue
                if max(abs(a - b) for a, b in zip(rows[i]["icis"], rows[j]["icis"])) <= 0.002:
                    n_pairs += 1
                    adj[i].append(j)
                    adj[j].append(i)

    visited = [False] * len(rows)
    keep_one = set()
    drop_both = set()
    for i in range(len(rows)):
        if visited[i]:
            continue
        comp = []
        q = deque([i])
        visited[i] = True
        while q:
            u = q.popleft()
            comp.append(u)
            for v in adj[u]:
                if not visited[v]:
                    visited[v] = True
                    q.append(v)
        keep_one.add(min(comp, key=lambda x: rows[x]["idx"]))
        if len(comp) == 1:
            drop_both.add(comp[0])

    def build(subset_rows: list[dict[str, Any]], gap: float) -> list[tuple[str, str, list[str]]]:
        grp: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for r in subset_rows:
            grp[(r["date"], r["tag"])].append(r)
        out = []
        for dt, tag in sorted(grp):
            srows = sorted(grp[(dt, tag)], key=lambda r: (r["ts"], r["idx"]))
            buf = [srows[0]["ct"]]
            bi = 0
            for prev, cur in zip(srows, srows[1:]):
                if cur["ts"] - prev["ts"] > gap:
                    out.append((dt, f"{tag}#b{bi:04d}", buf))
                    bi += 1
                    buf = [cur["ct"]]
                else:
                    buf.append(cur["ct"])
            out.append((dt, f"{tag}#b{bi:04d}", buf))
        return out

    r_dedup = [rows[i] for i in sorted(keep_one)]
    r_drop = [rows[i] for i in sorted(drop_both)]
    return (
        {
            "S19A_FOCAL_DEDUP": build(r_dedup, 60.0),
            "S19A_FOCAL_DROP_BOTH": build(r_drop, 60.0),
            "S19A_FOCAL_RAW": build(rows, 60.0),
            "S19A_FOCAL_GAP15S": build(r_dedup, 15.0),
        },
        {
            "n_csv_rows": n_csv,
            "n_valid_focal": len(rows),
            "n_cross_tag_dup_pairs": n_pairs,
            "n_keep_one": len(r_dedup),
            "n_drop_both": len(r_drop),
        },
    )


def load_s782m_indep(path: Path) -> tuple[dict[str, list[tuple[str, str, list[str]]]], dict[str, int]]:
    n_csv = 0
    n_contam = 0
    seen = set()
    n_dups = 0
    dedup = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for idx, rec in enumerate(csv.DictReader(fh), start=1):
            n_csv += 1
            if rec.get("codacontam", "").strip().lower() != "clean":
                n_contam += 1
                continue
            y, mo, d = to_int(rec.get("year", "")), to_int(rec.get("month", "")), to_int(rec.get("day", ""))
            if y is None or mo is None or d is None:
                continue
            try:
                dt = datetime.date(y, mo, d).isoformat()
            except ValueError:
                continue
            loc = rec.get("loc", "").strip()
            fid = rec.get("file", "").strip()
            ct = rec.get("codatype", "").strip()
            nc = to_int(rec.get("nclicks", ""))
            if not loc or not fid or ct.lower() in BAD_SIMP or nc is None or nc < 3 or nc > 10:
                continue
            ns_list = []
            ok = True
            for k in range(1, nc):
                ns = to_ns_fraction(rec.get(f"ICI{k}", ""))
                if ns is None or ns <= 0:
                    ok = False
                    break
                ns_list.append(ns)
            if not ok:
                continue
            key = (dt, loc, nc, tuple(ns_list))
            if key in seen:
                n_dups += 1
                continue
            seen.add(key)
            cn = to_int(rec.get("codanum", ""))
            cmax = to_float(rec.get("codamax", ""))
            dedup.append(
                {
                    "idx": idx,
                    "date": dt,
                    "loc": loc,
                    "file": fid,
                    "cn": cn if cn is not None else 10**12,
                    "ct": ct,
                    "cmax": cmax,
                }
            )

    def build(srows: list[dict[str, Any]]) -> list[tuple[str, str, list[str]]]:
        grp: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
        for r in srows:
            grp[(r["date"], r["loc"], r["file"])].append(r)
        out = []
        for dt, loc, fid in sorted(grp):
            seq = sorted(grp[(dt, loc, fid)], key=lambda r: (r["cn"], r["idx"]))
            out.append((dt, f"{loc}:{fid}", [r["ct"] for r in seq]))
        return out

    return (
        {
            "S782M_CLEAN_DEDUP": build(dedup),
            "S782M_CLEAN_CONF80": build([r for r in dedup if r["cmax"] is not None and r["cmax"] >= 0.80]),
            "S782M_BAL": build([r for r in dedup if r["loc"] == "BAL"]),
            "S782M_HEL": build([r for r in dedup if r["loc"] == "HEL"]),
        },
        {
            "n_csv_rows": n_csv,
            "n_contaminated_dropped": n_contam,
            "n_exact_dups_removed": n_dups,
            "n_clean_dedup": len(dedup),
        },
    )


def load_s01_indep(path: Path) -> dict[str, list[tuple[str, str, list[str]]]]:
    rows = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for idx, rec in enumerate(csv.DictReader(fh), start=1):
            dt = norm_date_dmy(rec.get("Date", ""))
            nc = to_int(rec.get("nClicks", ""))
            ct = rec.get("CodaType", "").strip()
            if dt is None or nc is None or nc < 3 or nc > 10:
                continue
            if ct.lower() in BAD_GEN or ct.lower().endswith("-noise"):
                continue
            if any((to_float(rec.get(f"ICI{k}", "")) or -1.0) < 0.015 for k in range(1, nc)):
                continue
            cn = to_int(rec.get("codaNUM2018", ""))
            rows.append(
                {"idx": idx, "date": dt, "unit": rec.get("Unit", "").strip(), "cn": cn if cn is not None else 10**12, "ct": ct}
            )

    def build(srows: list[dict[str, Any]]) -> list[tuple[str, str, list[str]]]:
        grp: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for r in srows:
            grp[(r["date"], r["unit"])].append(r)
        out = []
        for dt, u in sorted(grp):
            seq = sorted(grp[(dt, u)], key=lambda r: (r["cn"], r["idx"]))
            out.append((dt, f"U:{u}", [r["ct"] for r in seq]))
        return out

    return {"S01_ALL": build(rows), "S01_PRE2014": build([r for r in rows if r["date"] < "2014-01-01"])}


def load_s02_indep(path: Path) -> dict[str, list[tuple[str, str, list[str]]]]:
    seen = set()
    rows = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for idx, rec in enumerate(csv.DictReader(fh), start=1):
            dt = norm_date_iso(rec.get("date", ""))
            clan = rec.get("clan_name", "").strip()
            ct = rec.get("coda_type", "").strip()
            grpvar = rec.get("grpvar", "").strip()
            nc = to_int(rec.get("nclicks", ""))
            if dt is None or clan.lower() in BAD_SIMP or ct.lower() in BAD_SIMP or not grpvar or nc is None or nc < 3 or nc > 31:
                continue
            ns_list = []
            ok = True
            for k in range(1, nc):
                rv = rec.get(f"ICI{k}", "")
                fv = to_float(rv)
                ns = to_ns_fraction(rv)
                if fv is None or ns is None or fv < 0.015:
                    ok = False
                    break
                ns_list.append(ns)
            if not ok:
                continue
            key = (dt, grpvar, nc, tuple(ns_list))
            if key in seen:
                continue
            seen.add(key)
            cn = to_int(rec.get("coda_number", ""))
            rows.append(
                {"idx": idx, "date": dt, "clan": clan, "grpvar": grpvar, "cn": cn if cn is not None else 10**12, "ct": ct}
            )

    def build(srows: list[dict[str, Any]]) -> list[tuple[str, str, list[str]]]:
        grp: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for r in srows:
            grp[(r["date"], r["grpvar"])].append(r)
        out = []
        for dt, g in sorted(grp):
            seq = sorted(grp[(dt, g)], key=lambda r: (r["cn"], r["idx"]))
            out.append((dt, f"G:{g}", [r["ct"] for r in seq]))
        return out

    sets = {"S02_ALL": build(rows)}
    for c in sorted({r["clan"] for r in rows}):
        sets[f"S02_{c}"] = build([r for r in rows if r["clan"] == c])
    return sets


def mi_bits(mat: dict[tuple[int, int], int], total: int) -> float:
    if total == 0:
        return 0.0
    row_s: dict[int, int] = defaultdict(int)
    col_s: dict[int, int] = defaultdict(int)
    for (u, v), c in mat.items():
        row_s[u] += c
        col_s[v] += c
    # Equivalent log2(c * total / (row_s[u] * col_s[v]))
    acc = 0.0
    for (u, v), c in mat.items():
        acc += (c / total) * math.log2((c * total) / (row_s[u] * col_s[v]))
    return acc


def asym_stats(diffs: dict[tuple[int, int], int], sums: dict[tuple[int, int], int], total: int) -> tuple[float, float]:
    if total == 0:
        return 0.0, 0.0
    tv = sum(abs(diffs.get(k, 0)) for k, s in sums.items() if s > 0) / total
    c2 = sum((diffs.get(k, 0) ** 2) / s for k, s in sums.items() if s > 0)
    return tv, c2


def assert_close(label: str, a: float, b: float, tol: float = 1e-10) -> None:
    if abs(a - b) > tol:
        raise AssertionError(f"Mismatch on {label}: got {a!r}, expected {b!r} (diff={abs(a-b):.3e})")


def verify_cohort(name: str, bouts: list[tuple[str, str, list[str]]], expected: dict[str, Any], seeds: dict[str, int], n_null: int, n_boot: int) -> dict[str, Any]:
    sbouts = sorted(bouts, key=lambda x: (x[0], x[1]))
    vocab = sorted({t for _, _, seq in sbouts for t in seq})
    t2i = {t: i for i, t in enumerate(vocab)}

    n_rows = sum(len(s) for _, _, s in sbouts)
    assert n_rows == expected["n_rows_valid"], f"{name}: n_rows_valid {n_rows} != {expected['n_rows_valid']}"

    raw_tr = 0
    self_tr = 0
    off_tr = 0
    bouts_j = 0
    d_cnt: dict[str, dict[tuple[int, int], int]] = defaultdict(lambda: defaultdict(int))
    d_rseq: dict[str, list[list[int]]] = defaultdict(list)
    all_rseq: list[list[int]] = []
    all_raw: list[list[int]] = []
    tot_cnt: dict[tuple[int, int], int] = defaultdict(int)

    for dt, _, s_str in sbouts:
        s = [t2i[t] for t in s_str]
        raw_tr += max(0, len(s) - 1)
        rseq = []
        for x in s:
            if not rseq or rseq[-1] != x:
                rseq.append(x)
            else:
                self_tr += 1
        if len(rseq) >= 2:
            bouts_j += 1
            all_rseq.append(rseq)
            all_raw.append(s)
            d_rseq[dt].append(rseq)
            for u, v in zip(rseq, rseq[1:]):
                d_cnt[dt][(u, v)] += 1
                tot_cnt[(u, v)] += 1
                off_tr += 1

    dates = sorted(d_cnt.keys())
    assert len(dates) == expected["n_dates"], f"{name}: n_dates"
    assert off_tr == expected["n_offdiag"], f"{name}: n_offdiag"
    assert self_tr == expected["n_self_transitions"], f"{name}: n_self_transitions"
    assert raw_tr == expected["n_raw_transitions"], f"{name}: n_raw_transitions"
    assert bouts_j == expected["n_bouts_with_jumps"], f"{name}: n_bouts_with_jumps"

    d_diffs: dict[str, list[tuple[tuple[int, int], int]]] = {}
    d_sums: dict[str, list[tuple[tuple[int, int], int]]] = {}
    d_noff: dict[str, int] = {}
    tot_diffs: dict[tuple[int, int], int] = defaultdict(int)
    tot_sums: dict[tuple[int, int], int] = defaultdict(int)
    for dt in dates:
        dc = d_cnt[dt]
        pairs = sorted({(min(u, v), max(u, v)) for u, v in dc})
        dl, sl = [], []
        dn = 0
        for u, v in pairs:
            nab, nba = dc.get((u, v), 0), dc.get((v, u), 0)
            dn += nab + nba
            if nab != nba:
                dl.append(((u, v), nab - nba))
                tot_diffs[(u, v)] += nab - nba
            sl.append(((u, v), nab + nba))
            tot_sums[(u, v)] += nab + nba
        d_diffs[dt], d_sums[dt], d_noff[dt] = dl, sl, dn

    tv_obs, c2_obs = asym_stats(tot_diffs, tot_sums, off_tr)
    mi_obs = mi_bits(tot_cnt, off_tr)
    assert_close(f"{name}.tv_asym", tv_obs, expected["tv_asym"])
    assert_close(f"{name}.chi2_asym", c2_obs, expected["chi2_asym"])
    assert_close(f"{name}.i_off_bits", mi_obs, expected["i_off_bits"])

    def without(dt: str) -> tuple[dict, dict, int, float]:
        """Observed pair differences, pair sums, jumps and I_off with one date left out."""
        day_dif, day_tot = dict(d_diffs[dt]), dict(d_sums[dt])
        dif = {k: v - day_dif.get(k, 0) for k, v in tot_diffs.items()}
        tot = {k: v - day_tot.get(k, 0) for k, v in tot_sums.items()}
        left = {k: v - d_cnt[dt].get(k, 0) for k, v in tot_cnt.items()}
        n_left = off_tr - d_noff[dt]
        return dif, tot, n_left, mi_bits({k: v for k, v in left.items() if v}, n_left)

    def reversal(ds: list[str], dif: dict, tot: dict, n: int) -> tuple[float, float, float]:
        tv0, c0 = asym_stats(dif, tot, n)
        rng = random.Random(seeds["rev_null"])
        ge_tv = ge_c2 = 0
        tv_sum = 0.0
        for _ in range(n_null):
            acc: dict[tuple[int, int], int] = defaultdict(int)
            for dt in ds:
                sgn = rng.choice((-1, 1))
                for k, dv in d_diffs[dt]:
                    acc[k] += sgn * dv
            tv_r, c2_r = asym_stats(acc, tot, n)
            tv_sum += tv_r
            ge_tv += tv_r >= tv0 - 1e-15
            ge_c2 += c2_r >= c0 - 1e-15
        return (1 + ge_tv) / (n_null + 1), (1 + ge_c2) / (n_null + 1), tv0 - tv_sum / n_null

    def planned_shuffle(seqs: list[list[int]], obs: float) -> tuple[float, float]:
        rng_m = random.Random(seeds["mi_null_run"])
        ge_m = 0
        m_sum = 0.0
        for _ in range(n_null):
            mc: dict[tuple[int, int], int] = defaultdict(int)
            mn = 0
            for seq in seqs:
                cp = list(seq)
                rng_m.shuffle(cp)
                for u, v in zip(cp, cp[1:]):
                    if u != v:
                        mc[(u, v)] += 1
                        mn += 1
            mr = mi_bits(mc, mn)
            m_sum += mr
            ge_m += mr >= obs - 1e-15
        return (1 + ge_m) / (n_null + 1), obs - m_sum / n_null

    p_tv, p_c2, ex_tv = reversal(dates, tot_diffs, tot_sums, off_tr)
    assert_close(f"{name}.p_rev_tv", p_tv, expected["rev_null"]["p_rev_tv"])
    assert_close(f"{name}.p_rev_chi2", p_c2, expected["rev_null"]["p_rev_chi2"])
    assert_close(f"{name}.excess_tv", ex_tv, expected["rev_null"]["excess_tv"])
    p_mi, ex_mi = planned_shuffle(all_rseq, mi_obs)
    assert_close(f"{name}.p_mi_run", p_mi, expected["mi_null_run"]["p_mi"])
    assert_close(f"{name}.excess_mi_run", ex_mi, expected["mi_null_run"]["excess_mi"])

    # The date that carries most of each statistic, and both tests without it
    lodo = expected["lodo"]
    parts = {dt: without(dt) for dt in dates}
    top_tv = min(dates, key=lambda dt: (asym_stats(*parts[dt][:3])[0], dt))
    top_mi = min(dates, key=lambda dt: (parts[dt][3], dt))
    assert (top_tv, top_mi) == (lodo["top_leverage_tv_date"], lodo["top_leverage_mi_date"]), f"{name}: top dates"
    p_tv_d, p_c2_d, _ = reversal([dt for dt in dates if dt != top_tv], *parts[top_tv][:3])
    p_mi_d, ex_mi_d = planned_shuffle([s for dt in dates if dt != top_mi for s in d_rseq[dt]], parts[top_mi][3])
    assert_close(f"{name}.p_rev_tv_drop_top", p_tv_d, lodo["p_rev_tv_drop_top"])
    assert_close(f"{name}.p_rev_chi2_drop_top", p_c2_d, lodo["p_rev_chi2_drop_top"])
    assert_close(f"{name}.p_mi_run_drop_top", p_mi_d, lodo["p_mi_run_drop_top"])
    assert_close(f"{name}.excess_mi_run_drop_top", ex_mi_d, lodo["excess_mi_run_drop_top"])
    found = {
        "enough": len(dates) >= 10 and off_tr >= 100,
        "p_tv": p_tv, "p_c2": p_c2, "ex_tv": ex_tv, "p_tv_d": p_tv_d, "p_c2_d": p_c2_d,
        "p_mi": p_mi, "ex_mi": ex_mi, "p_mi_d": p_mi_d, "top_mi": top_mi,
    }

    # Verify bootstrap CIs for primary cohorts
    if name in ("S19A_FOCAL_DEDUP", "S782M_CLEAN_DEDUP"):
        rng_br = random.Random(seeds["boot_rev"])
        btv, bextv = [], []
        for _ in range(n_boot):
            mult = Counter(dates[rng_br.randrange(len(dates))] for _ in range(len(dates)))
            bd, bdr, bs = defaultdict(int), defaultdict(int), defaultdict(int)
            bn = 0
            for dt in sorted(mult):
                w = mult[dt]
                sgn = rng_br.choice((-1, 1))
                bn += w * d_noff[dt]
                for k, dv in d_diffs[dt]:
                    bd[k] += w * dv
                    bdr[k] += sgn * w * dv
                for k, sv in d_sums[dt]:
                    bs[k] += w * sv
            t1, _ = asym_stats(bd, bs, bn)
            t2, _ = asym_stats(bdr, bs, bn)
            btv.append(t1)
            bextv.append(t1 - t2)
        btv.sort()
        bextv.sort()
        assert_close(f"{name}.tv_boot_lo", lin_pct(btv, 0.025), expected["tv_boot_ci95"][0])
        assert_close(f"{name}.tv_boot_hi", lin_pct(btv, 0.975), expected["tv_boot_ci95"][1])
        assert_close(f"{name}.ex_tv_boot_lo", lin_pct(bextv, 0.025), expected["excess_tv_boot_ci95"][0])
        assert_close(f"{name}.ex_tv_boot_hi", lin_pct(bextv, 0.975), expected["excess_tv_boot_ci95"][1])

        rng_bm = random.Random(seeds["boot_mi"])
        bmi, bexmi = [], []
        for _ in range(n_boot):
            mult = Counter(dates[rng_bm.randrange(len(dates))] for _ in range(len(dates)))
            bc, bnc = defaultdict(int), defaultdict(int)
            bn = bnn = 0
            for dt in sorted(mult):
                w = mult[dt]
                for pair, c in d_cnt[dt].items():
                    bc[pair] += w * c
                    bn += w * c
                for _ in range(w):
                    for seq in d_rseq[dt]:
                        cp = list(seq)
                        rng_bm.shuffle(cp)
                        for u, v in zip(cp, cp[1:]):
                            if u != v:
                                bnc[(u, v)] += 1
                                bnn += 1
            m1 = mi_bits(bc, bn)
            m2 = mi_bits(bnc, bnn)
            bmi.append(m1)
            bexmi.append(m1 - m2)
        bmi.sort()
        bexmi.sort()
        assert_close(f"{name}.mi_boot_lo", lin_pct(bmi, 0.025), expected["mi_boot_ci95"][0])
        assert_close(f"{name}.mi_boot_hi", lin_pct(bmi, 0.975), expected["mi_boot_ci95"][1])
        assert_close(f"{name}.ex_mi_boot_lo", lin_pct(bexmi, 0.025), expected["excess_mi_run_boot_ci95"][0])
        assert_close(f"{name}.ex_mi_boot_hi", lin_pct(bexmi, 0.975), expected["excess_mi_run_boot_ci95"][1])
        found["lo_tv"], found["lo_mi"] = lin_pct(bextv, 0.025), lin_pct(bexmi, 0.025)
    return found


def planned_verdict(found: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Section 4 of the frozen plan, from the numbers recomputed here."""
    s19, med = found["S19A_FOCAL_DEDUP"], found["S782M_CLEAN_DEDUP"]

    def direction(f: dict[str, Any]) -> bool:
        return f["enough"] and max(f["p_tv"], f["p_c2"]) < 0.05 and min(f["ex_tv"], f["lo_tv"]) > 0 and min(f["p_tv_d"], f["p_c2_d"]) < 0.05

    def coupling(f: dict[str, Any]) -> bool:
        return f["enough"] and max(f["p_mi"], f["p_mi_d"]) < 0.05 and min(f["ex_mi"], f["lo_mi"]) > 0

    gone = [min(found[k]["p_tv"], found[k]["p_c2"]) >= 0.10 for k in ("S19A_FOCAL_DROP_BOTH", "S782M_CLEAN_CONF80")]
    d, c = [direction(s19), direction(med)], [coupling(s19), coupling(med)]
    if (all(d) and not any(gone)) or (all(c) and any(d)):
        name, folder = "SUPPORTED_CROSS_OCEAN", "current"
    elif any(d) or all(c):
        name, folder = "PARTIAL_SINGLE_OCEAN_OR_SYMMETRIC_MARKOV", "current"
    else:
        name, folder = "HETEROGENEOUS_OR_NULL", "failed"
    return {
        "verdict": name,
        "destination": f"theories/{folder}/coda-transition-irreversibility.md",
        "s19a_passes_irreversibility": d[0],
        "s782m_passes_irreversibility": d[1],
        "s19a_passes_markov_mi": c[0],
        "s782m_passes_markov_mi": c[1],
        "s19a_drop_both_collapsed": gone[0],
        "s782m_conf80_collapsed": gone[1],
    }


# --- Added after scoring: recount with a differently written shuffle ---------

TOLERANCE_BITS = 0.015
N_DRAWS = 200
N_DRAWS_S02 = 40


def reinsert(seq: list, rng: random.Random, clash: Any, block: int = 0, rounds: int = 25) -> list:
    """Take one item out and put it back elsewhere in its block, or turn a stretch round.
    Undo if two neighbours clash."""
    x = list(seq)
    size = block or len(x)
    for _ in range(rounds * len(x)):
        i = rng.randrange(len(x))
        lo = i - i % size
        hi = min(len(x), lo + size)
        j = rng.randrange(lo, hi)
        if i == j:
            continue
        if rng.random() < 0.5:
            a, b = min(i, j), max(i, j) + 1
            y = x[:a] + x[a:b][::-1] + x[b:]
            if not any(0 < k < len(x) and clash(y[k - 1], y[k]) for k in (a, b)):
                x = y
            continue
        item = x.pop(i)
        x.insert(j, item)
        # New neighbours can only appear around the gap and around the item
        spots = {i, i + 1, j, j + 1}
        if any(0 < k < len(x) and clash(x[k - 1], x[k]) for k in spots):
            x.pop(j)
            x.insert(i, item)
    return x


def test_reinsert() -> None:
    """All orders of a small bag without equal neighbours must come out equally often."""
    bag = "AABBCD"
    orders = {p for p in itertools.permutations(bag) if all(a != b for a, b in zip(p, p[1:]))}
    rng = random.Random(1)
    n = 200 * len(orders)
    seen = Counter(tuple(reinsert(list("ABABCD"), rng, lambda a, b: a == b)) for _ in range(n))
    assert set(seen) == orders, "reinsert misses or invents an order"
    chi2 = sum((seen[o] - 200) ** 2 / 200 for o in orders)
    assert chi2 < len(orders) + 4 * math.sqrt(2 * len(orders)), f"reinsert is not even: chi2 {chi2:.1f}"


def even_orders(seq: list[str], table: dict[str, int]) -> Any:
    """Exact draw: every order without near neighbours is equally likely. Counts the ways to go on
    from each point. Returns None for a long sequence with too many points to count."""
    size = sorted({table[t] for t in seq})
    start = tuple(sum(table[t] == c for t in seq) for c in size)
    if math.prod(c + 1 for c in start) > 20_000:
        return None
    ways: dict[tuple[tuple[int, ...], int | None], int] = {}

    def nexts(left: tuple[int, ...], last: int | None) -> list[tuple[int, tuple[int, ...]]]:
        return [
            (j, left[:j] + (left[j] - 1,) + left[j + 1 :])
            for j in range(len(size))
            if left[j] and (last is None or abs(size[j] - size[last]) > 1)
        ]

    def count(left: tuple[int, ...], last: int | None) -> int:
        if not any(left):
            return 1
        if (left, last) not in ways:
            ways[left, last] = sum(count(rest, j) for j, rest in nexts(left, last))
        return ways[left, last]

    def draw(rng: random.Random) -> list[str]:
        bags = [rng.sample(b, len(b)) for b in ([t for t in seq if table[t] == c] for c in size)]
        left, last, out = start, None, []
        while any(left):
            options = nexts(left, last)
            last, left = rng.choices(options, [count(rest, j) for j, rest in options])[0]
            out.append(bags[last].pop())
        return out

    return draw


def clicks_in(label: str) -> int:
    """Click number a published type stands for."""
    named = {"1+1+3": 5, "2+3": 5, "1+31": 4}
    if label in named:
        return named[label]
    m = re.fullmatch(r"(10|\d)(?:[A-Z]\d?|i|\d+)", label)
    assert m, f"unknown type {label}"
    return int(m.group(1))


def pairs_mi(seqs: list[list[str]]) -> tuple[float, int]:
    c = Counter(p for s in seqs for p in zip(s, s[1:]) if p[0] != p[1])
    return mi_bits(c, sum(c.values())), sum(c.values())


def recount(seqs: list[list[str]], clash: Any, block: int, draws: int, seed: int, table: dict[str, int] | None) -> dict[str, float]:
    seqs = [s for s in seqs if len(s) > 1]
    obs, n = pairs_mi(seqs)
    rng = random.Random(seed)
    exact = [even_orders(s, table) if table else None for s in seqs]
    vals = [
        pairs_mi([e(rng) if e else reinsert(s, rng, clash, block, 24) for s, e in zip(seqs, exact)])[0]
        for _ in range(draws)
    ]
    return {"n_jumps": n, "i_off_bits": obs, "excess_mi": obs - sum(vals) / draws, "p_mi": (1 + sum(v >= obs - 1e-12 for v in vals)) / (draws + 1)}


def verify_added(job: tuple[str, list[tuple[str, str, list[str]]], dict[str, Any], str]) -> str:
    name, bouts, added, top = job
    dated = [(d, [t for t, _ in itertools.groupby(s)]) for d, _, s in sorted(bouts, key=lambda b: b[:2])]
    seqs = [s for _, s in dated]
    jumps = [p for s in seqs for p in zip(s, s[1:])]
    near = sum(abs(clicks_in(a) - clicks_in(b)) < 2 for a, b in jumps) / len(jumps)
    assert_close(f"{name}.near share", near, added["share_of_jumps_within_one_click"][name])

    lines = []
    draws = N_DRAWS_S02 if name.startswith("S02") else N_DRAWS
    for test, want in added["tests"][name].items():
        clicks = (lambda t: 18 if t == "10i" else clicks_in(t)) if test.endswith("10i_as_18") else clicks_in
        use, clash, table = seqs, lambda a, b: a == b, None
        if test == "without_top_date":
            use = [s for d, s in dated if d != top]
        if test.startswith("over_one_click_apart"):
            table = {t: clicks(t) for s in seqs for t in s}
            use = []
            for s in seqs:
                kept: list[str] = []
                for t in s:
                    if not kept or abs(table[t] - table[kept[-1]]) >= 2:
                        kept.append(t)
                use.append(kept)
            clash = lambda a, b, table=table: abs(table[a] - table[b]) < 2
        got = recount(use, clash, 10 if test == "blocks_of_ten" else 0, draws, 77, table)
        assert got["n_jumps"] == want["n_jumps"], f"{name}.{test}: jumps"
        assert_close(f"{name}.{test}.i_off", got["i_off_bits"], want["i_off_bits"])
        assert_close(f"{name}.{test}.excess", got["excess_mi"], want["excess_mi"], TOLERANCE_BITS)
        # The p values come from different draws, so they may differ by four standard errors
        assert_close(f"{name}.{test}.p", got["p_mi"], want["p_mi"], 4 * math.sqrt(want["p_mi"] / draws) + 1 / draws)
        lines.append(f"  {name} {test}: {want['excess_mi']:+.4f} here {got['excess_mi']:+.4f}, p {want['p_mi']:.3f} here {got['p_mi']:.3f}")
    return "\n".join(lines)


def calibrate_s19a(bouts: list[tuple[str, str, list[str]]]) -> dict[str, int]:
    """Random order without repeats, 60 sets: how often is p < .05 with each shuffle?"""
    seqs = [[t for t, _ in itertools.groupby(s)] for _, _, s in bouts]
    seqs = [s for s in seqs if len(s) > 1]
    rng = random.Random(78)
    clash = lambda a, b: a == b
    low = {"planned_shuffle": 0, "no_equal_neighbours": 0}
    for _ in range(60):
        made = [reinsert(s, rng, clash) for s in seqs]
        obs = pairs_mi(made)[0]
        for kind in low:
            draws = [
                pairs_mi([rng.sample(s, len(s)) if kind == "planned_shuffle" else reinsert(s, rng, clash) for s in made])[0]
                for _ in range(39)
            ]
            low[kind] += (1 + sum(v >= obs - 1e-12 for v in draws)) / 40 < 0.05
    return low


def jumps_over_removed(path: Path) -> int:
    """Jumps of the main S782M set with a row between them that the filters removed."""
    files: dict[tuple[str, ...], list[tuple[int, int, str | None]]] = defaultdict(list)
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for idx, r in enumerate(csv.DictReader(fh)):
            nc = to_int(r["nclicks"]) or 0
            gaps = tuple(to_ns_fraction(r[f"ICI{k}"]) for k in range(1, nc)) if 3 <= nc <= 10 else ()
            day = (r["year"], r["month"], r["day"])
            ok = r["codacontam"].strip().lower() == "clean" and gaps and all(g and g > 0 for g in gaps)
            ok = ok and r["codatype"].strip().lower() not in BAD_SIMP
            if ok:
                ok = (day, r["loc"], gaps) not in seen
                seen.add((day, r["loc"], gaps))
            num = to_int(r["codanum"])
            files[(*day, r["loc"], r["file"])].append((10**12 if num is None else num, idx, r["codatype"].strip() if ok else None))
    count = 0
    for rows in files.values():
        kinds = [t for _, _, t in sorted(rows, key=lambda z: z[:2])]
        at = [i for i, t in enumerate(kinds) if t is not None]
        count += sum(j - i > 1 and kinds[i] != kinds[j] for i, j in zip(at, at[1:]))
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description="Independent verifier for coda-transition-irreversibility.")
    parser.add_argument(
        "--inputs-dir",
        type=Path,
        default=Path(os.environ.get("WHALES2HUMAN_INPUTS", ".")),
    )
    parser.add_argument(
        "--results",
        type=Path,
        default=Path("experiments/coda-transition-irreversibility/results.json"),
    )
    args = parser.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))

    paths = {
        "S19A": args.inputs_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv",
        "S782M": args.inputs_dir / "S782M" / "data_MedSpermWhales_AnalysedCodas.csv",
        "S01": args.inputs_dir / "S01" / "DominicaCodas.csv",
        "S02": args.inputs_dir / "S02" / "pacific_coda_data.csv",
    }

    for key, p in paths.items():
        if not p.exists():
            print(f"MISSING INPUT: {p}", file=sys.stderr)
            sys.exit(2)
        got = digest_file(p)
        assert got == PINNED_HASHES[key], f"Hash mismatch for {key}: {got}"
        assert got == res["inputs"][key]["sha256"], f"results.json hash mismatch for {key}"

    s19a_c, s19a_h = load_s19a_indep(paths["S19A"])
    s782m_c, s782m_h = load_s782m_indep(paths["S782M"])
    s01_c = load_s01_indep(paths["S01"])
    s02_c = load_s02_indep(paths["S02"])

    for k, v in s19a_h.items():
        assert res["hygiene"]["S19A"][k] == v, f"S19A hygiene {k}"
    for k, v in s782m_h.items():
        assert res["hygiene"]["S782M"][k] == v, f"S782M hygiene {k}"

    all_cohorts = {}
    all_cohorts.update(s19a_c)
    all_cohorts.update(s782m_c)
    all_cohorts.update(s01_c)
    all_cohorts.update(s02_c)

    seeds = res["seeds"]
    n_null = res["n_null"]
    n_boot = res["n_boot"]

    expected = res["cohorts"] | {f"S02_{c}": r for c, r in res["s02_clans"].items()}
    assert set(all_cohorts) == set(expected), "the sets differ"
    found = {c: verify_cohort(c, b, expected[c], seeds, n_null, n_boot) for c, b in all_cohorts.items()}

    v = planned_verdict(found)
    for k, want in v.items():
        assert res["verdict"][k] == want, f"verdict {k}: {res['verdict'][k]} but recomputed {want}"
    print(f"Planned numbers agree: 4 hashes, {len(found)} sets, verdict of the plan {v['verdict']}.")

    added = res["added_after_scoring"]
    test_reinsert()
    assert set(added["tests"]) == {c for c in found if not c.startswith("S01")}, "added sets differ"
    assert jumps_over_removed(paths["S782M"]) == added["s782m_jumps_over_removed_row"], "jumps over a removed row"
    with Pool() as pool:
        jobs = [(c, all_cohorts[c], added, found[c]["top_mi"]) for c in added["tests"]]
        for text in pool.imap(verify_added, jobs, 1):
            print(text)
    low = calibrate_s19a(all_cohorts["S19A_FOCAL_DEDUP"])
    print(f"Random order, S19A, sets of 60 with p < .05: {low}")
    assert low["no_equal_neighbours"] <= 9, "the new shuffle finds order in random order"
    print("CHECK PASS")


if __name__ == "__main__":
    main()
