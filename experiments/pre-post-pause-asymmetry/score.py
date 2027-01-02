#!/usr/bin/env python3
"""Pre-registered scorer for pre-coda planning latency vs. post-coda recovery asymmetry.

Implements experiments/pre-post-pause-asymmetry/plan.md using Python 3.11+ standard library
only. Deterministic seeds; no external data rows written to output. Runs that are not in the
plan stand under "Added after scoring" in main() and in the list "added_after_scoring" of the output.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import random
import re
from collections import defaultdict
from dataclasses import dataclass, replace
from pathlib import Path

EXPECTED_SHAS = {
    "s19a": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "s01_dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
}

HEBREW_MONTHS = {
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

UNCLASSIFIED_TYPES = frozenset({"", "noise", "-noise", "i", "na", "#n/a"})
MIN_ICI_S = 0.015
DUP_TOL_S = 0.002
SKIP_TAGS = frozenset({"sw15_091a", "sw15_078c"})  # planned, S06 names: match no tag in S19A
SKIP_TAGS_S19A = frozenset({"sw091a", "sw078c"})  # the same two tags as S19A writes them
LONG_CLICKS = 10

BOOT_B = 2000
BOOT_SEED = 20261226
PERM_P = 2000
PERM_SEED = 20261227


@dataclass(frozen=True)
class CodaRow:
    row_idx: int
    date: str
    tag: str
    tag_day: str
    tsto: float
    duration: float
    nclicks: int
    ctype: str
    ctype_classified: bool
    whale_label: str
    icis: tuple[float, ...] | None


@dataclass(frozen=True)
class InteriorCoda:
    date: str
    tag: str
    stratum: tuple[str, ...]
    ctype: str
    ctype_classified: bool
    whale_label: str
    row_indices: tuple[int, int, int]
    g_pre: float
    g_post: float
    d_curr: float
    d_prev: float
    d_next: float
    c_curr: float
    c_prev: float
    c_next: float


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_float(val: str | None) -> float | None:
    s = (val or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def normalize_s19a_date(raw: str | None) -> str | None:
    s = (raw or "").strip()
    if not s:
        return None
    for heb, num in HEBREW_MONTHS.items():
        if heb in s:
            s = s.replace(heb, num)
    s = s.replace("/", "-")
    parts = s.split("-")
    if len(parts) != 3:
        return None
    try:
        if len(parts[0]) == 4:
            y, m, d = int(parts[0]), int(parts[1]), int(parts[2])
        else:
            d, m, y = int(parts[0]), int(parts[1]), int(parts[2])
        return datetime.date(y, m, d).isoformat()
    except ValueError:
        return None


def tag_day_key(tag: str) -> str:
    t = tag.strip()
    return t[:-1] if len(t) >= 2 and t[-1].isalpha() else t


def is_classified_type(val: str | None) -> tuple[str, bool]:
    ct = (val or "").strip()
    low = ct.lower()
    ok = (low not in UNCLASSIFIED_TYPES) and (not low.endswith("-noise"))
    return ct, ok


def extract_icis(row: dict[str, str], nclicks: int) -> tuple[float, ...] | None:
    if nclicks < 2:
        return None
    gaps: list[float] = []
    for k in range(1, nclicks):
        v = parse_float(row.get(f"ICI{k}"))
        if v is None or v < MIN_ICI_S:
            return None
        gaps.append(v)
    return tuple(gaps)


def load_s19a(path: Path) -> tuple[list[CodaRow], dict[str, int]]:
    rows: list[CodaRow] = []
    stats = {
        "total_rows": 0,
        "focal_rows": 0,
        "eligible_rows": 0,
        "dropped_bad_date_or_tag": 0,
        "dropped_bad_timing_or_clicks": 0,
    }
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row_idx, r in enumerate(reader, start=1):
            stats["total_rows"] += 1
            foc = parse_float(r.get("Focal"))
            if foc != 1.0:
                continue
            stats["focal_rows"] += 1
            tag = (r.get("Tag") or "").strip()
            date = normalize_s19a_date(r.get("Date"))
            if not tag or date is None:
                stats["dropped_bad_date_or_tag"] += 1
                continue
            tsto = parse_float(r.get("TsTo"))
            dur = parse_float(r.get("Duration"))
            nc_f = parse_float(r.get("nClicks"))
            if (
                tsto is None
                or dur is None
                or dur <= 0.0
                or nc_f is None
                or abs(nc_f - round(nc_f)) > 1e-9
                or int(round(nc_f)) < 2
            ):
                stats["dropped_bad_timing_or_clicks"] += 1
                continue
            nc = int(round(nc_f))
            ctype, ctype_ok = is_classified_type(r.get("guy_coda_type"))
            name = (r.get("Name") or "").strip()
            if name:
                whale_label = name
            else:
                idn_f = parse_float(r.get("IDN"))
                if idn_f is not None and abs(idn_f - round(idn_f)) < 1e-9 and int(round(idn_f)) > 0:
                    whale_label = f"IDN_{int(round(idn_f))}"
                else:
                    whale_label = "UNKNOWN"
            icis = extract_icis(r, nc)
            rows.append(
                CodaRow(
                    row_idx=row_idx,
                    date=date,
                    tag=tag,
                    tag_day=tag_day_key(tag),
                    tsto=tsto,
                    duration=dur,
                    nclicks=nc,
                    ctype=ctype,
                    ctype_classified=ctype_ok,
                    whale_label=whale_label,
                    icis=icis,
                )
            )
            stats["eligible_rows"] += 1
    return rows, stats


def load_s01_dialogues(path: Path) -> tuple[list[CodaRow], dict[str, int]]:
    rows: list[CodaRow] = []
    stats = {
        "total_rows": 0,
        "whale1_rows": 0,
        "eligible_rows": 0,
        "dropped_bad_rec": 0,
        "dropped_bad_timing_or_clicks": 0,
    }
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row_idx, r in enumerate(reader, start=1):
            stats["total_rows"] += 1
            wh = parse_float(r.get("Whale"))
            if wh != 1.0:
                continue
            stats["whale1_rows"] += 1
            rec = (r.get("REC") or "").strip()
            if not rec:
                stats["dropped_bad_rec"] += 1
                continue
            tsto = parse_float(r.get("TsTo"))
            dur = parse_float(r.get("Duration"))
            nc_f = parse_float(r.get("nClicks"))
            if (
                tsto is None
                or dur is None
                or dur <= 0.0
                or nc_f is None
                or abs(nc_f - round(nc_f)) > 1e-9
                or int(round(nc_f)) < 2
            ):
                stats["dropped_bad_timing_or_clicks"] += 1
                continue
            nc = int(round(nc_f))
            rday = tag_day_key(rec)
            rows.append(
                CodaRow(
                    row_idx=row_idx,
                    date=rday,
                    tag=rec,
                    tag_day=rday,
                    tsto=tsto,
                    duration=dur,
                    nclicks=nc,
                    ctype="",
                    ctype_classified=False,
                    whale_label=rec,
                    icis=None,
                )
            )
            stats["eligible_rows"] += 1
    return rows, stats


def find_s19a_cross_tag_dups(rows: list[CodaRow]) -> tuple[set[int], set[int], dict[str, int]]:
    by_group: dict[tuple[str, int], list[CodaRow]] = defaultdict(list)
    for r in rows:
        if r.icis is not None:
            by_group[(r.tag_day, r.nclicks)].append(r)

    parent: dict[int, int] = {}

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    pair_count = 0
    for items in by_group.values():
        n = len(items)
        for i in range(n):
            ri = items[i]
            gi = ri.icis
            assert gi is not None
            for j in range(i + 1, n):
                rj = items[j]
                if ri.tag == rj.tag:
                    continue
                gj = rj.icis
                assert gj is not None
                if max(abs(a - b) for a, b in zip(gi, gj)) <= DUP_TOL_S:
                    pair_count += 1
                    parent.setdefault(ri.row_idx, ri.row_idx)
                    parent.setdefault(rj.row_idx, rj.row_idx)
                    union(ri.row_idx, rj.row_idx)

    comps: dict[int, list[int]] = defaultdict(list)
    for idx in parent:
        comps[find(idx)].append(idx)

    drop_keep_one: set[int] = set()
    drop_both: set[int] = set()
    for members in comps.values():
        if len(members) < 2:
            continue
        members.sort()
        drop_both.update(members)
        drop_keep_one.update(members[1:])

    info = {
        "duplicate_pairs": pair_count,
        "duplicate_components": sum(1 for m in comps.values() if len(m) >= 2),
        "flagged_rows_drop_both": len(drop_both),
        "flagged_rows_keep_one_removed": len(drop_keep_one),
    }
    return drop_keep_one, drop_both, info


def build_interior_codas(
    rows: list[CodaRow],
    cap_s: float,
    stratum_mode: str = "date_tag",
    excluded_row_indices: set[int] | None = None,
    excluded_tags: frozenset[str] | None = None,
) -> tuple[list[InteriorCoda], dict[str, int]]:
    streams: dict[tuple[str, str], list[CodaRow]] = defaultdict(list)
    for r in rows:
        if excluded_tags and r.tag.lower() in excluded_tags:
            continue
        streams[(r.date, r.tag)].append(r)

    interior: list[InteriorCoda] = []
    diag = {
        "streams": len(streams),
        "adjacent_pairs_total": 0,
        "adjacent_pairs_nonpositive_gap": 0,
        "adjacent_pairs_gt_cap": 0,
        "adjacent_pairs_valid": 0,
        "interior_codas_raw": 0,
        "interior_codas_excluded_by_dedup": 0,
        "interior_codas_excluded_unclassified_type": 0,
        "interior_codas_final": 0,
    }

    for (date, tag), stream in sorted(streams.items()):
        stream.sort(key=lambda x: (x.tsto, x.row_idx))
        n = len(stream)
        for i in range(1, n):
            gap = stream[i].tsto - (stream[i - 1].tsto + stream[i - 1].duration)
            diag["adjacent_pairs_total"] += 1
            if gap <= 0.0:
                diag["adjacent_pairs_nonpositive_gap"] += 1
            elif gap > cap_s:
                diag["adjacent_pairs_gt_cap"] += 1
            else:
                diag["adjacent_pairs_valid"] += 1

        for i in range(1, n - 1):
            r_prev = stream[i - 1]
            r_curr = stream[i]
            r_next = stream[i + 1]
            gap_pre = r_curr.tsto - (r_prev.tsto + r_prev.duration)
            gap_post = r_next.tsto - (r_curr.tsto + r_curr.duration)
            if not (0.0 < gap_pre <= cap_s and 0.0 < gap_post <= cap_s):
                continue
            diag["interior_codas_raw"] += 1
            triple = (r_prev.row_idx, r_curr.row_idx, r_next.row_idx)
            if excluded_row_indices and any(idx in excluded_row_indices for idx in triple):
                diag["interior_codas_excluded_by_dedup"] += 1
                continue
            if stratum_mode == "date_tag_type":
                if not r_curr.ctype_classified:
                    diag["interior_codas_excluded_unclassified_type"] += 1
                    continue
                stratum = (date, tag, r_curr.ctype)
            else:
                stratum = (date, tag)

            interior.append(
                InteriorCoda(
                    date=date,
                    tag=tag,
                    stratum=stratum,
                    ctype=r_curr.ctype,
                    ctype_classified=r_curr.ctype_classified,
                    whale_label=r_curr.whale_label,
                    row_indices=triple,
                    g_pre=math.log(gap_pre),
                    g_post=math.log(gap_post),
                    d_curr=math.log(r_curr.duration),
                    d_prev=math.log(r_prev.duration),
                    d_next=math.log(r_next.duration),
                    c_curr=float(r_curr.nclicks),
                    c_prev=float(r_prev.nclicks),
                    c_next=float(r_next.nclicks),
                )
            )
            diag["interior_codas_final"] += 1
    return interior, diag


# Sufficient statistics over 8 demeaned variables:
# 0: g_pre, 1: g_post, 2: d_curr, 3: d_prev, 4: d_next, 5: c_curr, 6: c_prev, 7: c_next
NVARS = 8
REV_MAP = (1, 0, 2, 4, 3, 5, 7, 6)


def demean_interior(
    interior: list[InteriorCoda],
) -> tuple[list[tuple[str, tuple[float, ...], InteriorCoda]], dict[str, int]]:
    by_stratum: dict[tuple[str, ...], list[InteriorCoda]] = defaultdict(list)
    for item in interior:
        by_stratum[item.stratum].append(item)

    demeaned: list[tuple[str, tuple[float, ...], InteriorCoda]] = []
    kept_strata = 0
    dropped_singleton_strata = 0
    for stratum, items in sorted(by_stratum.items()):
        m = len(items)
        if m < 2:
            dropped_singleton_strata += 1
            continue
        kept_strata += 1
        sums = [0.0] * NVARS
        for it in items:
            vals = (it.g_pre, it.g_post, it.d_curr, it.d_prev, it.d_next, it.c_curr, it.c_prev, it.c_next)
            for k in range(NVARS):
                sums[k] += vals[k]
        means = [s / m for s in sums]
        for it in items:
            vals = (it.g_pre, it.g_post, it.d_curr, it.d_prev, it.d_next, it.c_curr, it.c_prev, it.c_next)
            dvals = tuple(vals[k] - means[k] for k in range(NVARS))
            demeaned.append((it.date, dvals, it))

    meta = {
        "n_demeaned": len(demeaned),
        "kept_strata": kept_strata,
        "dropped_singleton_strata": dropped_singleton_strata,
    }
    return demeaned, meta


def compute_gram(vecs: list[tuple[float, ...]]) -> list[float]:
    # Flattened 8x8 symmetric matrix
    g = [0.0] * (NVARS * NVARS)
    for v in vecs:
        for i in range(NVARS):
            vi = v[i]
            base = i * NVARS
            for j in range(i, NVARS):
                g[base + j] += vi * v[j]
    for i in range(NVARS):
        for j in range(i):
            g[i * NVARS + j] = g[j * NVARS + i]
    return g


def reverse_gram(g: list[float]) -> list[float]:
    out = [0.0] * (NVARS * NVARS)
    for i in range(NVARS):
        ri = REV_MAP[i]
        for j in range(NVARS):
            rj = REV_MAP[j]
            out[i * NVARS + j] = g[ri * NVARS + rj]
    return out


def safe_corr_from_gram(g: list[float], i: int, j: int) -> float | None:
    sii = g[i * NVARS + i]
    sjj = g[j * NVARS + j]
    if sii <= 1e-15 or sjj <= 1e-15:
        return None
    r = g[i * NVARS + j] / math.sqrt(sii * sjj)
    return max(-1.0, min(1.0, r))


def safe_partial_corr_from_gram(g: list[float], x: int, y: int, z: int) -> float | None:
    szz = g[z * NVARS + z]
    if szz <= 1e-15:
        return safe_corr_from_gram(g, x, y)
    sxx = g[x * NVARS + x]
    syy = g[y * NVARS + y]
    sxy = g[x * NVARS + y]
    sxz = g[x * NVARS + z]
    syz = g[y * NVARS + z]
    rxx = sxx - (sxz * sxz) / szz
    ryy = syy - (syz * syz) / szz
    rxy = sxy - (sxz * syz) / szz
    if rxx <= 1e-15 or ryy <= 1e-15:
        return None
    r = rxy / math.sqrt(rxx * ryy)
    return max(-1.0, min(1.0, r))


def metrics_from_gram(g: list[float]) -> dict[str, float | None]:
    r_pre = safe_corr_from_gram(g, 0, 2)
    r_post = safe_corr_from_gram(g, 1, 2)
    delta_asym = (r_pre - r_post) if (r_pre is not None and r_post is not None) else None

    r_pre_p = safe_partial_corr_from_gram(g, 0, 2, 3)
    r_post_p = safe_partial_corr_from_gram(g, 1, 2, 4)
    delta_asym_p = (r_pre_p - r_post_p) if (r_pre_p is not None and r_post_p is not None) else None

    r_pre_c = safe_corr_from_gram(g, 0, 5)
    r_post_c = safe_corr_from_gram(g, 1, 5)
    delta_asym_c = (r_pre_c - r_post_c) if (r_pre_c is not None and r_post_c is not None) else None

    r_pre_cp = safe_partial_corr_from_gram(g, 0, 5, 6)
    r_post_cp = safe_partial_corr_from_gram(g, 1, 5, 7)
    delta_asym_cp = (r_pre_cp - r_post_cp) if (r_pre_cp is not None and r_post_cp is not None) else None

    r_auto_dur = safe_corr_from_gram(g, 2, 3)
    r_auto_gap = safe_corr_from_gram(g, 0, 1)

    return {
        "r_pre": r_pre,
        "r_post": r_post,
        "delta_asym": delta_asym,
        "r_pre_partial": r_pre_p,
        "r_post_partial": r_post_p,
        "delta_asym_partial": delta_asym_p,
        "r_pre_clicks": r_pre_c,
        "r_post_clicks": r_post_c,
        "delta_asym_clicks": delta_asym_c,
        "r_pre_clicks_partial": r_pre_cp,
        "r_post_clicks_partial": r_post_cp,
        "delta_asym_clicks_partial": delta_asym_cp,
        "r_autocorr_dur": r_auto_dur,
        "r_autocorr_gap": r_auto_gap,
    }


def quantile_linear(sorted_vals: list[float], p: float) -> float:
    n = len(sorted_vals)
    idx = p * (n - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return sorted_vals[lo]
    frac = idx - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def analyze_subset(
    interior: list[InteriorCoda],
    diag: dict[str, int],
    run_full_inference: bool = True,
) -> dict:
    demeaned, dmeta = demean_interior(interior)
    by_date: dict[str, list[tuple[float, ...]]] = defaultdict(list)
    for d, vec, _ in demeaned:
        by_date[d].append(vec)

    dates = sorted(by_date.keys())
    date_grams = {d: compute_gram(by_date[d]) for d in dates}
    date_grams_rev = {d: reverse_gram(date_grams[d]) for d in dates}

    total_gram = [0.0] * (NVARS * NVARS)
    for d in dates:
        gd = date_grams[d]
        for k in range(NVARS * NVARS):
            total_gram[k] += gd[k]

    point = metrics_from_gram(total_gram)

    # Per-date paired summary (dates with >= 10 interior codas)
    per_date_rows = []
    for d in dates:
        n_d = len(by_date[d])
        m_d = metrics_from_gram(date_grams[d])
        per_date_rows.append(
            {
                "date": d,
                "n": n_d,
                "r_pre": m_d["r_pre"],
                "r_post": m_d["r_post"],
                "delta_asym": m_d["delta_asym"],
                "r_pre_partial": m_d["r_pre_partial"],
                "r_post_partial": m_d["r_post_partial"],
                "delta_asym_partial": m_d["delta_asym_partial"],
            }
        )

    qual_dates = [
        r
        for r in per_date_rows
        if r["n"] >= 10 and r["delta_asym"] is not None and r["delta_asym_partial"] is not None
    ]
    date_paired = {
        "n_dates_total": len(dates),
        "n_dates_ge_10": len(qual_dates),
        "delta_asym_date_mean": (
            sum(r["delta_asym"] for r in qual_dates) / len(qual_dates) if qual_dates else None
        ),
        "delta_asym_dates_pos": sum(1 for r in qual_dates if r["delta_asym"] > 0),
        "delta_asym_dates_neg": sum(1 for r in qual_dates if r["delta_asym"] < 0),
        "delta_asym_partial_date_mean": (
            sum(r["delta_asym_partial"] for r in qual_dates) / len(qual_dates) if qual_dates else None
        ),
        "delta_asym_partial_dates_pos": sum(1 for r in qual_dates if r["delta_asym_partial"] > 0),
        "delta_asym_partial_dates_neg": sum(1 for r in qual_dates if r["delta_asym_partial"] < 0),
    }

    res: dict = {
        "diagnostics": {**diag, **dmeta, "n_dates": len(dates)},
        "point": point,
        "date_paired": date_paired,
    }

    if not run_full_inference or len(dates) < 2:
        return res

    # Date-cluster refit bootstrap
    rng_boot = random.Random(BOOT_SEED)
    nd = len(dates)
    boot_keys = [
        "r_pre",
        "r_post",
        "delta_asym",
        "r_pre_partial",
        "r_post_partial",
        "delta_asym_partial",
        "r_pre_clicks",
        "r_post_clicks",
        "delta_asym_clicks",
        "r_pre_clicks_partial",
        "r_post_clicks_partial",
        "delta_asym_clicks_partial",
    ]
    boot_samples: dict[str, list[float]] = {k: [] for k in boot_keys}
    grams_list = [date_grams[d] for d in dates]
    for _ in range(BOOT_B):
        bg = [0.0] * (NVARS * NVARS)
        for _ in range(nd):
            gd = grams_list[rng_boot.randrange(nd)]
            for k in range(NVARS * NVARS):
                bg[k] += gd[k]
        bm = metrics_from_gram(bg)
        for k in boot_keys:
            if bm[k] is not None:
                boot_samples[k].append(bm[k])

    boot_ci = {}
    for k in boot_keys:
        vals = sorted(boot_samples[k])
        if vals:
            boot_ci[k] = [quantile_linear(vals, 0.025), quantile_linear(vals, 0.975)]
        else:
            boot_ci[k] = [None, None]

    # Within-date time-reversal sign-flip permutation test
    rng_perm = random.Random(PERM_SEED)
    grams_rev_list = [date_grams_rev[d] for d in dates]
    perm_keys = ["delta_asym", "delta_asym_partial", "delta_asym_clicks", "delta_asym_clicks_partial"]
    perm_ge = {k: 0 for k in perm_keys}
    for _ in range(PERM_P):
        pg = [0.0] * (NVARS * NVARS)
        for idx in range(nd):
            gd = grams_list[idx] if rng_perm.getrandbits(1) else grams_rev_list[idx]
            for k in range(NVARS * NVARS):
                pg[k] += gd[k]
        pm = metrics_from_gram(pg)
        for k in perm_keys:
            if pm[k] is not None and point[k] is not None and abs(pm[k]) >= abs(point[k]) - 1e-15:
                perm_ge[k] += 1

    perm_pvals = {k: (1 + perm_ge[k]) / (PERM_P + 1) for k in perm_keys}

    # LODO sensitivity
    lodo_rows = []
    for d in dates:
        lg = [total_gram[k] - date_grams[d][k] for k in range(NVARS * NVARS)]
        lm = metrics_from_gram(lg)
        lodo_rows.append(
            {
                "dropped_date": d,
                "n_dropped": len(by_date[d]),
                "r_pre": lm["r_pre"],
                "r_post": lm["r_post"],
                "delta_asym": lm["delta_asym"],
                "r_pre_partial": lm["r_pre_partial"],
                "r_post_partial": lm["r_post_partial"],
                "delta_asym_partial": lm["delta_asym_partial"],
            }
        )

    lodo_da = [r["delta_asym"] for r in lodo_rows if r["delta_asym"] is not None]
    lodo_dap = [r["delta_asym_partial"] for r in lodo_rows if r["delta_asym_partial"] is not None]
    lodo_summary = {
        "n_dates": len(dates),
        "delta_asym_min": min(lodo_da) if lodo_da else None,
        "delta_asym_max": max(lodo_da) if lodo_da else None,
        "delta_asym_all_positive": all(v > 0 for v in lodo_da) if lodo_da else False,
        "delta_asym_all_negative": all(v < 0 for v in lodo_da) if lodo_da else False,
        "delta_asym_partial_min": min(lodo_dap) if lodo_dap else None,
        "delta_asym_partial_max": max(lodo_dap) if lodo_dap else None,
        "delta_asym_partial_all_positive": all(v > 0 for v in lodo_dap) if lodo_dap else False,
        "delta_asym_partial_all_negative": all(v < 0 for v in lodo_dap) if lodo_dap else False,
        "per_date": lodo_rows,
    }

    res["bootstrap_95ci"] = boot_ci
    res["time_reversal_perm_p"] = perm_pvals
    res["lodo"] = lodo_summary
    return res


def breakdown_by_group(
    interior: list[InteriorCoda],
    key_fn,
    min_n: int = 30,
    centre_group: bool = False,
) -> list[dict]:
    demeaned, _ = demean_interior(interior)
    groups: dict[str, list[tuple[float, ...]]] = defaultdict(list)
    for _, vec, it in demeaned:
        k = key_fn(it)
        if k is not None:
            groups[k].append(vec)
    out = []
    for k, vecs in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        if len(vecs) < min_n:
            continue
        if centre_group:
            means = [sum(col) / len(vecs) for col in zip(*vecs)]
            vecs = [tuple(x - m for x, m in zip(v, means)) for v in vecs]
        m = metrics_from_gram(compute_gram(vecs))
        out.append(
            {
                "group": k,
                "n": len(vecs),
                "r_pre": m["r_pre"],
                "r_post": m["r_post"],
                "delta_asym": m["delta_asym"],
                "r_pre_partial": m["r_pre_partial"],
                "r_post_partial": m["r_post_partial"],
                "delta_asym_partial": m["delta_asym_partial"],
            }
        )
    return out


def evaluate_verdict(
    primary: dict,
    cap5: dict,
    cap20: dict,
    keep1: dict,
    drop2: dict,
) -> dict:
    p = primary["point"]
    ci = primary["bootstrap_95ci"]
    pv = primary["time_reversal_perm_p"]
    lodo = primary["lodo"]

    def check_dir(sign: int) -> dict[str, bool]:
        if sign > 0:
            c1 = (
                p["delta_asym"] is not None
                and p["delta_asym"] > 0
                and ci["delta_asym"][0] is not None
                and ci["delta_asym"][0] > 0
                and pv["delta_asym"] < 0.01
            )
            c2 = (
                p["delta_asym_partial"] is not None
                and p["delta_asym_partial"] > 0
                and ci["delta_asym_partial"][0] is not None
                and ci["delta_asym_partial"][0] > 0
                and pv["delta_asym_partial"] < 0.01
            )
            c3 = (
                (cap5["point"]["delta_asym"] or 0) > 0
                and (cap5["point"]["delta_asym_partial"] or 0) > 0
                and (cap20["point"]["delta_asym"] or 0) > 0
                and (cap20["point"]["delta_asym_partial"] or 0) > 0
                and (keep1["point"]["delta_asym"] or 0) > 0
                and (keep1["point"]["delta_asym_partial"] or 0) > 0
                and (drop2["point"]["delta_asym"] or 0) > 0
                and (drop2["point"]["delta_asym_partial"] or 0) > 0
                and lodo["delta_asym_all_positive"]
                and lodo["delta_asym_partial_all_positive"]
            )
        else:
            c1 = (
                p["delta_asym"] is not None
                and p["delta_asym"] < 0
                and ci["delta_asym"][1] is not None
                and ci["delta_asym"][1] < 0
                and pv["delta_asym"] < 0.01
            )
            c2 = (
                p["delta_asym_partial"] is not None
                and p["delta_asym_partial"] < 0
                and ci["delta_asym_partial"][1] is not None
                and ci["delta_asym_partial"][1] < 0
                and pv["delta_asym_partial"] < 0.01
            )
            c3 = (
                (cap5["point"]["delta_asym"] or 0) < 0
                and (cap5["point"]["delta_asym_partial"] or 0) < 0
                and (cap20["point"]["delta_asym"] or 0) < 0
                and (cap20["point"]["delta_asym_partial"] or 0) < 0
                and (keep1["point"]["delta_asym"] or 0) < 0
                and (keep1["point"]["delta_asym_partial"] or 0) < 0
                and (drop2["point"]["delta_asym"] or 0) < 0
                and (drop2["point"]["delta_asym_partial"] or 0) < 0
                and lodo["delta_asym_all_negative"]
                and lodo["delta_asym_partial_all_negative"]
            )
        return {"criterion_1_raw": c1, "criterion_2_partial": c2, "criterion_3_sensitivities_lodo": c3}

    plan_chk = check_dir(+1)
    rec_chk = check_dir(-1)
    if all(plan_chk.values()):
        verdict = "PLANNING_DOMINANT"
        dest = "theories/current/pre-post-pause-asymmetry.md"
    elif all(rec_chk.values()):
        verdict = "RECOVERY_DOMINANT"
        dest = "theories/current/pre-post-pause-asymmetry.md"
    else:
        verdict = "SYMMETRIC_OR_NULL"
        dest = "theories/failed/pre-post-pause-asymmetry.md"

    return {
        "verdict": verdict,
        "destination": dest,
        "planning_criteria": plan_chk,
        "recovery_criteria": rec_chk,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Score pre-coda vs post-coda pause asymmetry.")
    ap.add_argument(
        "--input-root",
        type=Path,
        default=Path(os.environ.get("WHALES2HUMAN_INPUTS", str(Path.home() / "whales2human-inputs"))),
        help="Root directory containing S19A/ and S01/ inputs.",
    )
    ap.add_argument(
        "--out",
        type=Path,
        default=Path("experiments/pre-post-pause-asymmetry/results.json"),
        help="Output JSON path.",
    )
    args = ap.parse_args()

    paths = {
        "s19a": args.input_root / "S19A/dswp-2014-2016-retagged-maor-2025.csv",
        "s01_dialogues": args.input_root / "S01/sperm-whale-dialogues.csv",
    }

    verified_shas = {}
    for key, p in paths.items():
        got = sha256_file(p)
        if got != EXPECTED_SHAS[key]:
            raise ValueError(f"SHA mismatch for {key}: got {got}, expected {EXPECTED_SHAS[key]}")
        verified_shas[key] = got

    s19a_rows, s19a_load = load_s19a(paths["s19a"])
    s01_rows, s01_load = load_s01_dialogues(paths["s01_dialogues"])
    dup_keep1, dup_drop2, dup_info = find_s19a_cross_tag_dups(s19a_rows)

    # S19A Primary & Sensitivities
    int_primary, diag_primary = build_interior_codas(s19a_rows, cap_s=10.0, stratum_mode="date_tag")
    res_primary = analyze_subset(int_primary, diag_primary, run_full_inference=True)

    int_cap5, diag_cap5 = build_interior_codas(s19a_rows, cap_s=5.0, stratum_mode="date_tag")
    res_cap5 = analyze_subset(int_cap5, diag_cap5, run_full_inference=True)

    int_cap20, diag_cap20 = build_interior_codas(s19a_rows, cap_s=20.0, stratum_mode="date_tag")
    res_cap20 = analyze_subset(int_cap20, diag_cap20, run_full_inference=True)

    int_keep1, diag_keep1 = build_interior_codas(
        s19a_rows, cap_s=10.0, stratum_mode="date_tag", excluded_row_indices=dup_keep1
    )
    res_keep1 = analyze_subset(int_keep1, diag_keep1, run_full_inference=True)

    int_drop2, diag_drop2 = build_interior_codas(
        s19a_rows, cap_s=10.0, stratum_mode="date_tag", excluded_row_indices=dup_drop2
    )
    res_drop2 = analyze_subset(int_drop2, diag_drop2, run_full_inference=True)

    int_noskip, diag_noskip = build_interior_codas(
        s19a_rows, cap_s=10.0, stratum_mode="date_tag", excluded_tags=SKIP_TAGS
    )
    res_noskip = analyze_subset(int_noskip, diag_noskip, run_full_inference=True)

    int_within_type, diag_within_type = build_interior_codas(
        s19a_rows, cap_s=10.0, stratum_mode="date_tag_type"
    )
    res_within_type = analyze_subset(int_within_type, diag_within_type, run_full_inference=True)

    int_within_type_drop2, diag_within_type_drop2 = build_interior_codas(
        s19a_rows, cap_s=10.0, stratum_mode="date_tag_type", excluded_row_indices=dup_drop2
    )
    res_within_type_drop2 = analyze_subset(
        int_within_type_drop2, diag_within_type_drop2, run_full_inference=True
    )

    # S01 Overlap Check
    int_s01, diag_s01 = build_interior_codas(s01_rows, cap_s=10.0, stratum_mode="date_tag")
    res_s01 = analyze_subset(int_s01, diag_s01, run_full_inference=True)

    int_s01_cap5, diag_s01_cap5 = build_interior_codas(s01_rows, cap_s=5.0, stratum_mode="date_tag")
    res_s01_cap5 = analyze_subset(int_s01_cap5, diag_s01_cap5, run_full_inference=True)

    int_s01_cap20, diag_s01_cap20 = build_interior_codas(s01_rows, cap_s=20.0, stratum_mode="date_tag")
    res_s01_cap20 = analyze_subset(int_s01_cap20, diag_s01_cap20, run_full_inference=True)

    # Breakdowns on S19A_PRIMARY
    per_whale = breakdown_by_group(int_primary, lambda it: it.whale_label, min_n=30)
    per_type = breakdown_by_group(
        int_primary, lambda it: it.ctype if it.ctype_classified else None, min_n=30
    )

    # Added after scoring
    added = {"S19A_WITHIN_TYPE_DROP_BOTH": res_within_type_drop2}

    int_fixed, diag_fixed = build_interior_codas(s19a_rows, cap_s=10.0, excluded_tags=SKIP_TAGS_S19A)
    added["S19A_NO_SKIP_TAGS_FIXED"] = analyze_subset(int_fixed, diag_fixed)

    # S01 grouped by real date. REC starts with the tag name that S19A dates.
    tag_date = {r.tag: r.date for r in s19a_rows}
    for cap, planned in ((10, int_s01), (5, int_s01_cap5), (20, int_s01_cap20)):
        dated = [replace(it, date=tag_date[it.tag[:6]]) for it in planned]
        added[f"S01_BY_EXCERPT_CAP{cap}"] = analyze_subset(dated, {})
        added[f"S01_BY_TAG_CAP{cap}"] = analyze_subset(
            [replace(it, stratum=(it.date, it.tag[:6])) for it in dated], {}
        )

    # The primary codas with other gap measures and other screens.
    by_idx = {r.row_idx: r for r in s19a_rows}
    s01_by_idx = {r.row_idx: r for r in s01_rows}
    triples = [(it, *(by_idx[k] for k in it.row_indices)) for it in int_primary]

    def regap(gap) -> list[InteriorCoda]:
        return [
            replace(it, g_pre=math.log(gap(a, b)), g_post=math.log(gap(b, c))) for it, a, b, c in triples
        ]

    added["S19A_START_TO_START"] = analyze_subset(regap(lambda a, b: b.tsto - a.tsto), {})
    added["S19A_END_TO_END"] = analyze_subset(
        regap(lambda a, b: b.tsto + b.duration - a.tsto - a.duration), {}
    )
    added["S19A_NO_LONG_CODA"] = analyze_subset(
        [it for it, a, b, c in triples if max(a.nclicks, b.nclicks, c.nclicks) <= LONG_CLICKS], {}
    )

    other: dict[str, list[float]] = defaultdict(list)  # starts of codas labelled Focal == 0
    with paths["s19a"].open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if parse_float(r["Focal"]) == 0.0:
                other[r["Tag"].strip()].append(float(r["TsTo"]))
    clean = [
        it for it, a, _, c in triples if not any(a.tsto <= t <= c.tsto + c.duration for t in other[it.tag])
    ]
    added["S19A_NO_OTHER_CODA"] = analyze_subset(clean, {})
    in_gap = sum(
        any(a.tsto + a.duration < t < b.tsto or b.tsto + b.duration < t < c.tsto for t in other[it.tag])
        for it, a, b, c in triples
    )

    def signature(it: InteriorCoda, rows: dict[int, CodaRow]) -> tuple:
        gaps = (math.exp(it.g_pre), math.exp(it.g_post), math.exp(it.d_curr))
        return (it.tag[:6], *(rows[k].nclicks for k in it.row_indices), *(round(g, 2) for g in gaps))

    in_s01 = {signature(it, s01_by_idx) for it in int_s01}
    added["S19A_SHARED_WITH_S01"] = analyze_subset(
        [it for it in int_primary if signature(it, by_idx) in in_s01], {}
    )
    s01_dur = {(r.tag[:6], round(r.tsto, 2)): r.duration for r in s01_rows}
    longer = sum(r.duration > s01_dur.get((r.tag, round(r.tsto, 2)), math.inf) + 0.1 for r in s19a_rows)

    planned_types = {r["group"] for r in per_type}
    per_type_centred = breakdown_by_group(
        int_within_type, lambda it: it.ctype if it.ctype in planned_types else None, min_n=2
    )
    per_type_regrouped = breakdown_by_group(
        int_primary, lambda it: it.ctype if it.ctype_classified else None, centre_group=True
    )

    verdict = evaluate_verdict(res_primary, res_cap5, res_cap20, res_keep1, res_drop2)

    out = {
        "meta": {
            "experiment": "pre-post-pause-asymmetry",
            "boot_b": BOOT_B,
            "boot_seed": BOOT_SEED,
            "perm_p": PERM_P,
            "perm_seed": PERM_SEED,
            "verified_shas": verified_shas,
        },
        "load_stats": {
            "s19a": s19a_load,
            "s19a_cross_tag_dups": dup_info,
            "s01_dialogues": s01_load,
        },
        "added_counts": {
            "triples_with_other_coda_start": len(triples) - len(clean),
            "triples_with_other_coda_start_in_a_gap": in_gap,
            "s19a_codas_longer_than_same_start_in_s01": longer,
        },
        "added_after_scoring": list(added),
        "verdict": verdict,
        "analyses": {
            "S19A_PRIMARY": res_primary,
            "S19A_CAP5": res_cap5,
            "S19A_CAP20": res_cap20,
            "S19A_DEDUP_KEEP_ONE": res_keep1,
            "S19A_DEDUP_DROP_BOTH": res_drop2,
            "S19A_NO_SKIP_TAGS": res_noskip,
            "S19A_WITHIN_TYPE": res_within_type,
            "S01_OVERLAP_CAP10": res_s01,
            "S01_OVERLAP_CAP5": res_s01_cap5,
            "S01_OVERLAP_CAP20": res_s01_cap20,
            **added,
        },
        "breakdowns": {
            "S19A_PRIMARY_PER_WHALE": per_whale,
            "S19A_PRIMARY_PER_TYPE": per_type,
            "ADDED_PER_TYPE_CENTRED": per_type_centred,
            "ADDED_PER_TYPE_REGROUPED": per_type_regrouped,
        },
    }
    for name, r in out["analyses"].items():
        if name != "S19A_PRIMARY":
            del r["lodo"]["per_date"]

    args.out.parent.mkdir(parents=True, exist_ok=True)
    # Put every innermost object or list on one line, so the file stays short.
    text = re.sub(r"[\[{][^\[\]{}]*[\]}]", lambda m: " ".join(m.group().split()), json.dumps(out, indent=1))
    args.out.write_text(text + "\n", encoding="utf-8")

    # Concise stdout summary
    pt = res_primary["point"]
    ci = res_primary["bootstrap_95ci"]
    pv = res_primary["time_reversal_perm_p"]
    print(f"VERDICT: {verdict['verdict']} -> {verdict['destination']}")
    print(
        f"S19A_PRIMARY (n={res_primary['diagnostics']['n_demeaned']}, dates={res_primary['diagnostics']['n_dates']}): "
        f"r_pre={pt['r_pre']:+.4f}, r_post={pt['r_post']:+.4f}, "
        f"Delta_asym={pt['delta_asym']:+.4f} CI[{ci['delta_asym'][0]:+.4f}, {ci['delta_asym'][1]:+.4f}] p_rev={pv['delta_asym']:.4f}"
    )
    print(
        f"S19A_PRIMARY partial: "
        f"r_pre_p={pt['r_pre_partial']:+.4f}, r_post_p={pt['r_post_partial']:+.4f}, "
        f"Delta_asym_p={pt['delta_asym_partial']:+.4f} CI[{ci['delta_asym_partial'][0]:+.4f}, {ci['delta_asym_partial'][1]:+.4f}] p_rev={pv['delta_asym_partial']:.4f}"
    )
    wt = res_within_type["point"]
    wt_ci = res_within_type["bootstrap_95ci"]
    wt_pv = res_within_type["time_reversal_perm_p"]
    print(
        f"S19A_WITHIN_TYPE (n={res_within_type['diagnostics']['n_demeaned']}): "
        f"r_pre={wt['r_pre']:+.4f}, r_post={wt['r_post']:+.4f}, "
        f"Delta_asym={wt['delta_asym']:+.4f} CI[{wt_ci['delta_asym'][0]:+.4f}, {wt_ci['delta_asym'][1]:+.4f}] p_rev={wt_pv['delta_asym']:.4f} | "
        f"partial={wt['delta_asym_partial']:+.4f} CI[{wt_ci['delta_asym_partial'][0]:+.4f}, {wt_ci['delta_asym_partial'][1]:+.4f}] p_rev={wt_pv['delta_asym_partial']:.4f}"
    )
    s01p = res_s01["point"]
    s01_ci = res_s01["bootstrap_95ci"]
    s01_pv = res_s01["time_reversal_perm_p"]
    print(
        f"S01_OVERLAP (n={res_s01['diagnostics']['n_demeaned']}, dates={res_s01['diagnostics']['n_dates']}): "
        f"r_pre={s01p['r_pre']:+.4f}, r_post={s01p['r_post']:+.4f}, "
        f"Delta_asym={s01p['delta_asym']:+.4f} CI[{s01_ci['delta_asym'][0]:+.4f}, {s01_ci['delta_asym'][1]:+.4f}] p_rev={s01_pv['delta_asym']:.4f} | "
        f"partial={s01p['delta_asym_partial']:+.4f} CI[{s01_ci['delta_asym_partial'][0]:+.4f}, {s01_ci['delta_asym_partial'][1]:+.4f}] p_rev={s01_pv['delta_asym_partial']:.4f}"
    )


if __name__ == "__main__":
    main()
