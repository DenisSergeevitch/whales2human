#!/usr/bin/env python3
"""Pre-registered scorer for coda transition time-irreversibility and off-diagonal Markov MI.

Python 3.11+ standard library only. Deterministic seeds, exact SHA-256 verification.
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
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from multiprocessing import Pool
from pathlib import Path
from typing import Any

EXPECTED_SHA256 = {
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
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

BAD_TYPES_GENERAL = {"", "noise", "-noise", "i", "na", "#n/a", "nan", "none"}
BAD_TYPES_SIMPLE = {"", "na", "#n/a", "noise", "nan", "none"}

DUP_TOL_S = 0.002
MIN_GAP_S = 0.015
N_NULL = 1000
N_BOOT = 1000

SEED_REV = 20261226
SEED_BOOT_REV = 20261227
SEED_MI_RUN = 20261228
SEED_MI_RAW = 20261229
SEED_BOOT_MI = 20261230


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_sha256(path: Path, expected: str, label: str) -> str:
    actual = sha256_file(path)
    if actual != expected:
        raise ValueError(
            f"SHA-256 mismatch for {label} ({path.name}): expected {expected}, got {actual}"
        )
    return actual


def parse_float(val: str) -> float | None:
    s = val.strip()
    if not s:
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def parse_int_strict(val: str) -> int | None:
    s = val.strip()
    if not s:
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    if not math.isfinite(x) or abs(x - round(x)) > 1e-9:
        return None
    return int(round(x))


def parse_ns_exact(val: str) -> int | None:
    s = val.strip()
    if not s:
        return None
    try:
        d = Decimal(s)
    except InvalidOperation:
        return None
    if not d.is_finite():
        return None
    return int((d * Decimal(10**9)).to_integral_value())


def parse_date_s19a(raw: str) -> str | None:
    s = raw.strip()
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
        p0, p1, p2 = int(parts[0]), int(parts[1]), int(parts[2])
    except ValueError:
        return None
    if len(parts[0]) == 4:
        y, m, d = p0, p1, p2
    else:
        d, m, y = p0, p1, p2
    try:
        return datetime.date(y, m, d).isoformat()
    except ValueError:
        return None


def parse_date_dmy(raw: str) -> str | None:
    s = raw.strip().replace("/", "-")
    parts = s.split("-")
    if len(parts) != 3:
        return None
    try:
        d, m, y = int(parts[0]), int(parts[1]), int(parts[2])
        return datetime.date(y, m, d).isoformat()
    except ValueError:
        return None


def parse_date_iso(raw: str) -> str | None:
    s = raw.strip()
    parts = s.split("-")
    if len(parts) != 3 or len(parts[0]) != 4:
        return None
    try:
        y, m, d = int(parts[0]), int(parts[1]), int(parts[2])
        return datetime.date(y, m, d).isoformat()
    except ValueError:
        return None


def is_valid_type_general(raw: str) -> str | None:
    t = raw.strip()
    tl = t.lower()
    if tl in BAD_TYPES_GENERAL or tl.endswith("-noise"):
        return None
    return t


def is_valid_type_simple(raw: str) -> str | None:
    t = raw.strip()
    if t.lower() in BAD_TYPES_SIMPLE:
        return None
    return t


def quantile_linear(sorted_vals: list[float], p: float) -> float:
    n = len(sorted_vals)
    if n == 0:
        return 0.0
    if n == 1:
        return sorted_vals[0]
    idx = p * (n - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return sorted_vals[lo]
    frac = idx - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


# ---------------------------------------------------------------------------
# Dataset loaders (returning list of bouts: (date, bout_id, [type_str, ...]))
# ---------------------------------------------------------------------------


def load_s19a(path: Path) -> tuple[dict[str, list[tuple[str, str, list[str]]]], dict[str, int]]:
    valid_rows: list[dict[str, Any]] = []
    n_total = 0
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row_idx, row in enumerate(reader, start=1):
            n_total += 1
            focal = parse_float(row.get("Focal", ""))
            if focal is None or focal != 1.0:
                continue
            date_iso = parse_date_s19a(row.get("Date", ""))
            if date_iso is None:
                continue
            tsto = parse_float(row.get("TsTo", ""))
            if tsto is None:
                continue
            tag = row.get("Tag", "").strip()
            if not tag:
                continue
            nc = parse_int_strict(row.get("nClicks", ""))
            if nc is None or nc < 3 or nc > 41:
                continue
            ctype = is_valid_type_general(row.get("guy_coda_type", ""))
            if ctype is None:
                continue
            m = nc - 1
            icis: list[float] = []
            ok = True
            for k in range(1, m + 1):
                v = parse_float(row.get(f"ICI{k}", ""))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                icis.append(v)
            if not ok:
                continue
            tag_day = tag[:-1] if len(tag) >= 2 and tag[-1].isalpha() else tag
            valid_rows.append(
                {
                    "row_idx": row_idx,
                    "date": date_iso,
                    "tag": tag,
                    "tag_day": tag_day,
                    "tsto": tsto,
                    "nc": nc,
                    "icis": icis,
                    "type": ctype,
                }
            )

    # Cross-tag duplicate detection via union-find on (tag_day, nc) buckets
    n_v = len(valid_rows)
    parent = list(range(n_v))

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

    buckets: dict[tuple[str, int], list[int]] = defaultdict(list)
    for idx, r in enumerate(valid_rows):
        buckets[(r["tag_day"], r["nc"])].append(idx)

    n_dup_pairs = 0
    for idxs in buckets.values():
        L = len(idxs)
        if L < 2:
            continue
        for a_i in range(L):
            ia = idxs[a_i]
            ra = valid_rows[ia]
            tag_a = ra["tag"]
            icis_a = ra["icis"]
            for b_i in range(a_i + 1, L):
                ib = idxs[b_i]
                rb = valid_rows[ib]
                if rb["tag"] == tag_a:
                    continue
                icis_b = rb["icis"]
                match = True
                for x, y in zip(icis_a, icis_b):
                    if abs(x - y) > DUP_TOL_S:
                        match = False
                        break
                if match:
                    n_dup_pairs += 1
                    union(ia, ib)

    comps: dict[int, list[int]] = defaultdict(list)
    for i in range(n_v):
        comps[find(i)].append(i)

    keep_one_idxs: set[int] = set()
    drop_both_idxs: set[int] = set()
    for members in comps.values():
        keep_one_idxs.add(min(members, key=lambda i: valid_rows[i]["row_idx"]))
        if len(members) == 1:
            drop_both_idxs.add(members[0])

    def segment_bouts(rows: list[dict[str, Any]], gap_s: float) -> list[tuple[str, str, list[str]]]:
        by_dt: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for r in rows:
            by_dt[(r["date"], r["tag"])].append(r)
        bouts: list[tuple[str, str, list[str]]] = []
        for (date_iso, tag) in sorted(by_dt.keys()):
            seq_rows = sorted(by_dt[(date_iso, tag)], key=lambda r: (r["tsto"], r["row_idx"]))
            cur: list[str] = [seq_rows[0]["type"]]
            bout_num = 0
            for prev_r, cur_r in zip(seq_rows, seq_rows[1:]):
                if cur_r["tsto"] - prev_r["tsto"] > gap_s:
                    bouts.append((date_iso, f"{tag}#b{bout_num:04d}", cur))
                    bout_num += 1
                    cur = [cur_r["type"]]
                else:
                    cur.append(cur_r["type"])
            bouts.append((date_iso, f"{tag}#b{bout_num:04d}", cur))
        return bouts

    rows_dedup = [valid_rows[i] for i in sorted(keep_one_idxs)]
    rows_drop_both = [valid_rows[i] for i in sorted(drop_both_idxs)]

    cohorts = {
        "S19A_FOCAL_DEDUP": segment_bouts(rows_dedup, 60.0),
        "S19A_FOCAL_DROP_BOTH": segment_bouts(rows_drop_both, 60.0),
        "S19A_FOCAL_RAW": segment_bouts(valid_rows, 60.0),
        "S19A_FOCAL_GAP15S": segment_bouts(rows_dedup, 15.0),
    }
    hygiene = {
        "n_csv_rows": n_total,
        "n_valid_focal": n_v,
        "n_cross_tag_dup_pairs": n_dup_pairs,
        "n_keep_one": len(rows_dedup),
        "n_drop_both": len(rows_drop_both),
        "n_removed_keep_one": n_v - len(rows_dedup),
        "n_removed_drop_both": n_v - len(rows_drop_both),
    }
    return cohorts, hygiene


def load_s782m(path: Path) -> tuple[dict[str, list[tuple[str, str, list[str]]]], dict[str, int]]:
    clean_rows: list[dict[str, Any]] = []
    file_order: dict[tuple[str, ...], list[tuple[int, int]]] = defaultdict(list)
    n_total = 0
    n_contaminated = 0
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row_idx, row in enumerate(reader, start=1):
            n_total += 1
            num = parse_int_strict(row.get("codanum", ""))
            file_order[tuple(row.get(k, "").strip() for k in ("year", "month", "day", "loc", "file"))].append(
                (num if num is not None else 10**12, row_idx)
            )
            contam = row.get("codacontam", "").strip().lower()
            if contam != "clean":
                n_contaminated += 1
                continue
            y = parse_int_strict(row.get("year", ""))
            mo = parse_int_strict(row.get("month", ""))
            d = parse_int_strict(row.get("day", ""))
            if y is None or mo is None or d is None:
                continue
            try:
                date_iso = datetime.date(y, mo, d).isoformat()
            except ValueError:
                continue
            loc = row.get("loc", "").strip()
            file_id = row.get("file", "").strip()
            ctype = is_valid_type_simple(row.get("codatype", ""))
            if not loc or not file_id or ctype is None:
                continue
            nc = parse_int_strict(row.get("nclicks", ""))
            if nc is None or nc < 3 or nc > 10:
                continue
            m = nc - 1
            ici_ns: list[int] = []
            ok = True
            for k in range(1, m + 1):
                ns = parse_ns_exact(row.get(f"ICI{k}", ""))
                if ns is None or ns <= 0:
                    ok = False
                    break
                ici_ns.append(ns)
            if not ok:
                continue
            codanum = parse_int_strict(row.get("codanum", ""))
            codamax = parse_float(row.get("codamax", ""))
            clean_rows.append(
                {
                    "row_idx": row_idx,
                    "date": date_iso,
                    "loc": loc,
                    "file": file_id,
                    "codanum": codanum if codanum is not None else 10**12,
                    "nc": nc,
                    "ici_key": (date_iso, loc, nc, tuple(ici_ns)),
                    "type": ctype,
                    "codamax": codamax,
                }
            )

    seen_keys: set[Any] = set()
    dedup_rows: list[dict[str, Any]] = []
    n_exact_dups = 0
    for r in clean_rows:
        if r["ici_key"] in seen_keys:
            n_exact_dups += 1
            continue
        seen_keys.add(r["ici_key"])
        dedup_rows.append(r)

    def make_bouts(rows: list[dict[str, Any]]) -> list[tuple[str, str, list[str]]]:
        by_file: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
        for r in rows:
            by_file[(r["date"], r["loc"], r["file"])].append(r)
        bouts: list[tuple[str, str, list[str]]] = []
        for (date_iso, loc, file_id) in sorted(by_file.keys()):
            seq_rows = sorted(
                by_file[(date_iso, loc, file_id)], key=lambda r: (r["codanum"], r["row_idx"])
            )
            bouts.append((date_iso, f"{loc}:{file_id}", [r["type"] for r in seq_rows]))
        return bouts

    conf80_rows = [r for r in dedup_rows if r["codamax"] is not None and r["codamax"] >= 0.80]
    bal_rows = [r for r in dedup_rows if r["loc"] == "BAL"]
    hel_rows = [r for r in dedup_rows if r["loc"] == "HEL"]

    cohorts = {
        "S782M_CLEAN_DEDUP": make_bouts(dedup_rows),
        "S782M_CLEAN_CONF80": make_bouts(conf80_rows),
        "S782M_BAL": make_bouts(bal_rows),
        "S782M_HEL": make_bouts(hel_rows),
    }
    type_of = {r["row_idx"]: r["type"] for r in dedup_rows}
    bridged = 0
    for order in file_order.values():
        prev, gap = None, False
        for _, row_idx in sorted(order):
            if row_idx not in type_of:
                gap = True
                continue
            if prev is not None and type_of[row_idx] != prev and gap:
                bridged += 1
            prev, gap = type_of[row_idx], False
    hygiene = {
        "n_csv_rows": n_total,
        "n_contaminated_dropped": n_contaminated,
        "n_valid_clean_before_dedup": len(clean_rows),
        "n_exact_dups_removed": n_exact_dups,
        "n_clean_dedup": len(dedup_rows),
        "n_clean_conf80": len(conf80_rows),
        "n_bal": len(bal_rows),
        "n_hel": len(hel_rows),
        "n_jumps_over_removed_row": bridged,
    }
    return cohorts, hygiene


def load_s01(path: Path) -> tuple[dict[str, list[tuple[str, str, list[str]]]], dict[str, int]]:
    valid_rows: list[dict[str, Any]] = []
    n_total = 0
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row_idx, row in enumerate(reader, start=1):
            n_total += 1
            date_iso = parse_date_dmy(row.get("Date", ""))
            if date_iso is None:
                continue
            nc = parse_int_strict(row.get("nClicks", ""))
            if nc is None or nc < 3 or nc > 10:
                continue
            ctype = is_valid_type_general(row.get("CodaType", ""))
            if ctype is None:
                continue
            m = nc - 1
            ok = True
            for k in range(1, m + 1):
                v = parse_float(row.get(f"ICI{k}", ""))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
            if not ok:
                continue
            unit = row.get("Unit", "").strip()
            cnum = parse_int_strict(row.get("codaNUM2018", ""))
            valid_rows.append(
                {
                    "row_idx": row_idx,
                    "date": date_iso,
                    "unit": unit,
                    "cnum": cnum if cnum is not None else 10**12,
                    "type": ctype,
                }
            )

    def make_bouts(rows: list[dict[str, Any]]) -> list[tuple[str, str, list[str]]]:
        by_du: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for r in rows:
            by_du[(r["date"], r["unit"])].append(r)
        bouts: list[tuple[str, str, list[str]]] = []
        for (date_iso, unit) in sorted(by_du.keys()):
            seq_rows = sorted(by_du[(date_iso, unit)], key=lambda r: (r["cnum"], r["row_idx"]))
            bouts.append((date_iso, f"U:{unit}", [r["type"] for r in seq_rows]))
        return bouts

    pre2014_rows = [r for r in valid_rows if r["date"] < "2014-01-01"]
    cohorts = {
        "S01_ALL": make_bouts(valid_rows),
        "S01_PRE2014": make_bouts(pre2014_rows),
    }
    hygiene = {
        "n_csv_rows": n_total,
        "n_valid": len(valid_rows),
        "n_pre2014": len(pre2014_rows),
    }
    return cohorts, hygiene


def load_s02(
    path: Path,
) -> tuple[dict[str, list[tuple[str, str, list[str]]]], dict[str, list[tuple[str, str, list[str]]]], dict[str, int]]:
    valid_rows: list[dict[str, Any]] = []
    n_total = 0
    seen_keys: set[Any] = set()
    n_exact_dups = 0
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row_idx, row in enumerate(reader, start=1):
            n_total += 1
            date_iso = parse_date_iso(row.get("date", ""))
            if date_iso is None:
                continue
            clan = is_valid_type_simple(row.get("clan_name", ""))
            ctype = is_valid_type_simple(row.get("coda_type", ""))
            grpvar = row.get("grpvar", "").strip()
            if clan is None or ctype is None or not grpvar:
                continue
            nc = parse_int_strict(row.get("nclicks", ""))
            if nc is None or nc < 3 or nc > 31:
                continue
            m = nc - 1
            ici_ns: list[int] = []
            ok = True
            for k in range(1, m + 1):
                raw_v = row.get(f"ICI{k}", "")
                v = parse_float(raw_v)
                ns = parse_ns_exact(raw_v)
                if v is None or ns is None or v < MIN_GAP_S:
                    ok = False
                    break
                ici_ns.append(ns)
            if not ok:
                continue
            key = (date_iso, grpvar, nc, tuple(ici_ns))
            if key in seen_keys:
                n_exact_dups += 1
                continue
            seen_keys.add(key)
            cnum = parse_int_strict(row.get("coda_number", ""))
            valid_rows.append(
                {
                    "row_idx": row_idx,
                    "date": date_iso,
                    "clan": clan,
                    "grpvar": grpvar,
                    "cnum": cnum if cnum is not None else 10**12,
                    "type": ctype,
                }
            )

    def make_bouts(rows: list[dict[str, Any]]) -> list[tuple[str, str, list[str]]]:
        by_dg: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for r in rows:
            by_dg[(r["date"], r["grpvar"])].append(r)
        bouts: list[tuple[str, str, list[str]]] = []
        for (date_iso, grpvar) in sorted(by_dg.keys()):
            seq_rows = sorted(by_dg[(date_iso, grpvar)], key=lambda r: (r["cnum"], r["row_idx"]))
            bouts.append((date_iso, f"G:{grpvar}", [r["type"] for r in seq_rows]))
        return bouts

    by_clan_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in valid_rows:
        by_clan_rows[r["clan"]].append(r)

    clan_bouts = {clan: make_bouts(rows) for clan, rows in sorted(by_clan_rows.items())}
    hygiene = {
        "n_csv_rows": n_total,
        "n_exact_dups_removed": n_exact_dups,
        "n_valid_dedup": len(valid_rows),
        "n_clans": len(clan_bouts),
    }
    return {"S02_ALL": make_bouts(valid_rows)}, clan_bouts, hygiene


# ---------------------------------------------------------------------------
# Statistical core
# ---------------------------------------------------------------------------


def run_collapse(seq: list[int]) -> list[int]:
    if not seq:
        return []
    out = [seq[0]]
    for x in seq[1:]:
        if x != out[-1]:
            out.append(x)
    return out


def compute_mi_from_counts(counts: dict[tuple[int, int], int], n_off: int) -> float:
    if n_off <= 0:
        return 0.0
    out_tot: dict[int, int] = defaultdict(int)
    in_tot: dict[int, int] = defaultdict(int)
    for (a, b), c in counts.items():
        out_tot[a] += c
        in_tot[b] += c
    inv_n = 1.0 / n_off
    mi = 0.0
    for (a, b), c in counts.items():
        p_ab = c * inv_n
        p_a = out_tot[a] * inv_n
        p_b = in_tot[b] * inv_n
        mi += p_ab * math.log2(p_ab / (p_a * p_b))
    return mi


def compute_asym_from_diffs(
    diffs: dict[tuple[int, int], int], sums: dict[tuple[int, int], int], n_off: int
) -> tuple[float, float]:
    if n_off <= 0:
        return 0.0, 0.0
    tv_num = 0
    chi2 = 0.0
    for pair, s in sums.items():
        if s <= 0:
            continue
        d = diffs.get(pair, 0)
        if d != 0:
            tv_num += abs(d)
            chi2 += (d * d) / s
    return tv_num / n_off, chi2


def eval_reversal_null(
    dates: list[str],
    date_diffs: dict[str, list[tuple[tuple[int, int], int]]],
    total_sums: dict[tuple[int, int], int],
    n_off: int,
    obs_tv: float,
    obs_chi2: float,
    n_draws: int,
    seed: int,
) -> dict[str, Any]:
    rng = random.Random(seed)
    tv_vals: list[float] = []
    chi2_vals: list[float] = []
    ge_tv = 0
    ge_chi2 = 0
    for _ in range(n_draws):
        d_acc: dict[tuple[int, int], int] = defaultdict(int)
        for dt in dates:
            sgn = rng.choice((-1, 1))
            if sgn == 1:
                for pair, dv in date_diffs[dt]:
                    d_acc[pair] += dv
            else:
                for pair, dv in date_diffs[dt]:
                    d_acc[pair] -= dv
        tv_r, chi2_r = compute_asym_from_diffs(d_acc, total_sums, n_off)
        tv_vals.append(tv_r)
        chi2_vals.append(chi2_r)
        if tv_r >= obs_tv - 1e-15:
            ge_tv += 1
        if chi2_r >= obs_chi2 - 1e-15:
            ge_chi2 += 1
    mean_tv = sum(tv_vals) / n_draws
    mean_chi2 = sum(chi2_vals) / n_draws
    sd_tv = math.sqrt(sum((x - mean_tv) ** 2 for x in tv_vals) / n_draws)
    sd_chi2 = math.sqrt(sum((x - mean_chi2) ** 2 for x in chi2_vals) / n_draws)
    tv_sorted = sorted(tv_vals)
    chi2_sorted = sorted(chi2_vals)
    return {
        "n_draws": n_draws,
        "p_rev_tv": (1 + ge_tv) / (n_draws + 1),
        "p_rev_chi2": (1 + ge_chi2) / (n_draws + 1),
        "null_mean_tv": mean_tv,
        "null_sd_tv": sd_tv,
        "null_p95_tv": quantile_linear(tv_sorted, 0.95),
        "excess_tv": obs_tv - mean_tv,
        "null_mean_chi2": mean_chi2,
        "null_sd_chi2": sd_chi2,
        "null_p95_chi2": quantile_linear(chi2_sorted, 0.95),
        "excess_chi2": obs_chi2 - mean_chi2,
    }


def eval_mi_perm_null(
    seqs: list[list[int]],
    obs_mi: float,
    n_draws: int,
    seed: int,
) -> dict[str, Any]:
    rng = random.Random(seed)
    mi_vals: list[float] = []
    ge_mi = 0
    for _ in range(n_draws):
        counts: dict[tuple[int, int], int] = defaultdict(int)
        n_off = 0
        for s in seqs:
            buf = s[:]
            rng.shuffle(buf)
            prev = buf[0]
            for cur in buf[1:]:
                if cur != prev:
                    counts[(prev, cur)] += 1
                    n_off += 1
                prev = cur
        mi_r = compute_mi_from_counts(counts, n_off)
        mi_vals.append(mi_r)
        if mi_r >= obs_mi - 1e-15:
            ge_mi += 1
    mean_mi = sum(mi_vals) / n_draws
    sd_mi = math.sqrt(sum((x - mean_mi) ** 2 for x in mi_vals) / n_draws)
    mi_sorted = sorted(mi_vals)
    return {
        "n_draws": n_draws,
        "p_mi": (1 + ge_mi) / (n_draws + 1),
        "null_mean_mi": mean_mi,
        "null_sd_mi": sd_mi,
        "null_p95_mi": quantile_linear(mi_sorted, 0.95),
        "excess_mi": obs_mi - mean_mi,
    }


def analyze_cohort(name: str, bouts: list[tuple[str, str, list[str]]]) -> dict[str, Any]:
    # Sort bouts deterministically by (date, bout_id)
    bouts_sorted = sorted(bouts, key=lambda x: (x[0], x[1]))
    n_rows_valid = sum(len(seq) for _, _, seq in bouts_sorted)
    n_bouts_total = len(bouts_sorted)

    # Map types to sorted integer IDs
    all_types = sorted({t for _, _, seq in bouts_sorted for t in seq})
    type_to_id = {t: i for i, t in enumerate(all_types)}

    n_raw_transitions = 0
    n_self_transitions = 0
    n_offdiag = 0
    n_bouts_with_jumps = 0

    date_counts: dict[str, dict[tuple[int, int], int]] = defaultdict(lambda: defaultdict(int))
    date_run_seqs: dict[str, list[list[int]]] = defaultdict(list)
    date_raw_seqs: dict[str, list[list[int]]] = defaultdict(list)
    all_run_seqs: list[list[int]] = []
    all_raw_seqs: list[list[int]] = []
    total_counts: dict[tuple[int, int], int] = defaultdict(int)

    for date_iso, _, seq_str in bouts_sorted:
        seq = [type_to_id[t] for t in seq_str]
        if len(seq) >= 2:
            n_raw_transitions += len(seq) - 1
            for a, b in zip(seq, seq[1:]):
                if a == b:
                    n_self_transitions += 1
        rseq = run_collapse(seq)
        if len(rseq) >= 2:
            n_bouts_with_jumps += 1
            all_run_seqs.append(rseq)
            all_raw_seqs.append(seq)
            date_run_seqs[date_iso].append(rseq)
            date_raw_seqs[date_iso].append(seq)
            dc = date_counts[date_iso]
            for a, b in zip(rseq, rseq[1:]):
                dc[(a, b)] += 1
                total_counts[(a, b)] += 1
                n_offdiag += 1

    dates = sorted(date_counts.keys())
    n_dates = len(dates)
    active_types = sorted({a for a, _ in total_counts.keys()} | {b for _, b in total_counts.keys()})

    if n_offdiag == 0 or n_dates == 0:
        return {
            "cohort": name,
            "n_rows_valid": n_rows_valid,
            "n_bouts_total": n_bouts_total,
            "n_bouts_with_jumps": n_bouts_with_jumps,
            "n_dates": n_dates,
            "n_types": len(active_types),
            "n_raw_transitions": n_raw_transitions,
            "n_self_transitions": n_self_transitions,
            "self_transition_rate": (n_self_transitions / n_raw_transitions) if n_raw_transitions > 0 else 0.0,
            "n_offdiag": 0,
        }

    # Build unordered-pair diffs and sums per date and overall
    date_diffs: dict[str, list[tuple[tuple[int, int], int]]] = {}
    date_sums: dict[str, list[tuple[tuple[int, int], int]]] = {}
    date_noff: dict[str, int] = {}
    total_diffs: dict[tuple[int, int], int] = defaultdict(int)
    total_sums: dict[tuple[int, int], int] = defaultdict(int)

    for dt in dates:
        dc = date_counts[dt]
        pairs = sorted({(a, b) if a < b else (b, a) for (a, b) in dc.keys()})
        d_list: list[tuple[tuple[int, int], int]] = []
        s_list: list[tuple[tuple[int, int], int]] = []
        dn = 0
        for (a, b) in pairs:
            nab = dc.get((a, b), 0)
            nba = dc.get((b, a), 0)
            dv = nab - nba
            sv = nab + nba
            dn += sv
            if dv != 0:
                d_list.append(((a, b), dv))
                total_diffs[(a, b)] += dv
            s_list.append(((a, b), sv))
            total_sums[(a, b)] += sv
        date_diffs[dt] = d_list
        date_sums[dt] = s_list
        date_noff[dt] = dn

    obs_tv, obs_chi2 = compute_asym_from_diffs(total_diffs, total_sums, n_offdiag)
    obs_mi = compute_mi_from_counts(total_counts, n_offdiag)

    # 1. Primary reversal null
    rev_null = eval_reversal_null(
        dates, date_diffs, total_sums, n_offdiag, obs_tv, obs_chi2, N_NULL, SEED_REV
    )

    # 2. Date-cluster bootstrap for TV_asym and excess_TV_asym
    rng_br = random.Random(SEED_BOOT_REV)
    boot_tv: list[float] = []
    boot_excess_tv: list[float] = []
    for _ in range(N_BOOT):
        mult = Counter(dates[rng_br.randrange(n_dates)] for _ in range(n_dates))
        b_diffs: dict[tuple[int, int], int] = defaultdict(int)
        b_diffs_rev: dict[tuple[int, int], int] = defaultdict(int)
        b_sums: dict[tuple[int, int], int] = defaultdict(int)
        b_noff = 0
        for dt in sorted(mult.keys()):
            w = mult[dt]
            sgn = rng_br.choice((-1, 1))
            b_noff += w * date_noff[dt]
            for pair, dv in date_diffs[dt]:
                wdv = w * dv
                b_diffs[pair] += wdv
                b_diffs_rev[pair] += sgn * wdv
            for pair, sv in date_sums[dt]:
                b_sums[pair] += w * sv
        tv_b, _ = compute_asym_from_diffs(b_diffs, b_sums, b_noff)
        tv_rev_b, _ = compute_asym_from_diffs(b_diffs_rev, b_sums, b_noff)
        boot_tv.append(tv_b)
        boot_excess_tv.append(tv_b - tv_rev_b)
    boot_tv.sort()
    boot_excess_tv.sort()

    # 3. MI permutation nulls (run-collapsed primary + raw secondary)
    mi_null_run = eval_mi_perm_null(all_run_seqs, obs_mi, N_NULL, SEED_MI_RUN)
    mi_null_raw = eval_mi_perm_null(all_raw_seqs, obs_mi, N_NULL, SEED_MI_RAW)

    # 4. Date-cluster bootstrap for I_off and excess_I_off_run
    rng_bm = random.Random(SEED_BOOT_MI)
    boot_mi: list[float] = []
    boot_excess_mi: list[float] = []
    for _ in range(N_BOOT):
        mult = Counter(dates[rng_bm.randrange(n_dates)] for _ in range(n_dates))
        b_counts: dict[tuple[int, int], int] = defaultdict(int)
        b_noff = 0
        b_null_counts: dict[tuple[int, int], int] = defaultdict(int)
        b_null_noff = 0
        for dt in sorted(mult.keys()):
            w = mult[dt]
            for (a, b), c in date_counts[dt].items():
                wc = w * c
                b_counts[(a, b)] += wc
                b_noff += wc
            for _copy in range(w):
                for s in date_run_seqs[dt]:
                    buf = s[:]
                    rng_bm.shuffle(buf)
                    prev = buf[0]
                    for cur in buf[1:]:
                        if cur != prev:
                            b_null_counts[(prev, cur)] += 1
                            b_null_noff += 1
                        prev = cur
        mi_b = compute_mi_from_counts(b_counts, b_noff)
        mi_null_b = compute_mi_from_counts(b_null_counts, b_null_noff)
        boot_mi.append(mi_b)
        boot_excess_mi.append(mi_b - mi_null_b)
    boot_mi.sort()
    boot_excess_mi.sort()

    # 5. LODO sensitivity
    lodo_tv: list[tuple[float, str]] = []
    lodo_chi2: list[tuple[float, str]] = []
    lodo_mi: list[tuple[float, str]] = []
    if n_dates >= 2:
        for drop_dt in dates:
            rem_noff = n_offdiag - date_noff[drop_dt]
            if rem_noff <= 0:
                continue
            rem_diffs = dict(total_diffs)
            for pair, dv in date_diffs[drop_dt]:
                rem_diffs[pair] = rem_diffs.get(pair, 0) - dv
            rem_sums = dict(total_sums)
            for pair, sv in date_sums[drop_dt]:
                rem_sums[pair] = rem_sums.get(pair, 0) - sv
            tv_d, chi2_d = compute_asym_from_diffs(rem_diffs, rem_sums, rem_noff)
            lodo_tv.append((tv_d, drop_dt))
            lodo_chi2.append((chi2_d, drop_dt))

            rem_counts = dict(total_counts)
            for (a, b), c in date_counts[drop_dt].items():
                nv = rem_counts[(a, b)] - c
                if nv <= 0:
                    del rem_counts[(a, b)]
                else:
                    rem_counts[(a, b)] = nv
            mi_d = compute_mi_from_counts(rem_counts, rem_noff)
            lodo_mi.append((mi_d, drop_dt))

    lodo_summary: dict[str, Any] = {}
    if lodo_tv:
        min_tv, top_tv_date = min(lodo_tv, key=lambda x: (x[0], x[1]))
        max_tv, _ = max(lodo_tv, key=lambda x: (x[0], x[1]))
        min_chi2, top_chi2_date = min(lodo_chi2, key=lambda x: (x[0], x[1]))
        max_chi2, _ = max(lodo_chi2, key=lambda x: (x[0], x[1]))
        min_mi, top_mi_date = min(lodo_mi, key=lambda x: (x[0], x[1]))
        max_mi, _ = max(lodo_mi, key=lambda x: (x[0], x[1]))

        # Re-run reversal null without top_tv_date
        rem_dates_tv = [d for d in dates if d != top_tv_date]
        rem_noff_tv = n_offdiag - date_noff[top_tv_date]
        rem_diffs_tv = dict(total_diffs)
        for pair, dv in date_diffs[top_tv_date]:
            rem_diffs_tv[pair] = rem_diffs_tv.get(pair, 0) - dv
        rem_sums_tv = dict(total_sums)
        for pair, sv in date_sums[top_tv_date]:
            rem_sums_tv[pair] = rem_sums_tv.get(pair, 0) - sv
        obs_tv_rem, obs_chi2_rem = compute_asym_from_diffs(rem_diffs_tv, rem_sums_tv, rem_noff_tv)
        rev_drop_top = eval_reversal_null(
            rem_dates_tv,
            date_diffs,
            rem_sums_tv,
            rem_noff_tv,
            obs_tv_rem,
            obs_chi2_rem,
            N_NULL,
            SEED_REV,
        )

        # Re-run MI run-collapsed null without top_mi_date
        rem_seqs_mi = [s for d in dates if d != top_mi_date for s in date_run_seqs[d]]
        mi_drop_top = eval_mi_perm_null(rem_seqs_mi, min_mi, N_NULL, SEED_MI_RUN)

        lodo_summary = {
            "tv_min": min_tv,
            "tv_max": max_tv,
            "top_leverage_tv_date": top_tv_date,
            "chi2_min": min_chi2,
            "chi2_max": max_chi2,
            "top_leverage_chi2_date": top_chi2_date,
            "p_rev_tv_drop_top": rev_drop_top["p_rev_tv"],
            "p_rev_chi2_drop_top": rev_drop_top["p_rev_chi2"],
            "excess_tv_drop_top": rev_drop_top["excess_tv"],
            "mi_min": min_mi,
            "mi_max": max_mi,
            "top_leverage_mi_date": top_mi_date,
            "p_mi_run_drop_top": mi_drop_top["p_mi"],
            "excess_mi_run_drop_top": mi_drop_top["excess_mi"],
        }

    # 6. Top-10 per-pair asymmetry breakdown
    pair_rows: list[dict[str, Any]] = []
    for (a, b), sv in total_sums.items():
        if sv <= 0:
            continue
        nab = total_counts.get((a, b), 0)
        nba = total_counts.get((b, a), 0)
        diff = nab - nba
        p_chi2 = (diff * diff) / sv
        n_fwd = 0
        n_rev = 0
        n_tie = 0
        for dt in dates:
            dc = date_counts[dt]
            dab = dc.get((a, b), 0)
            dba = dc.get((b, a), 0)
            if dab == 0 and dba == 0:
                continue
            if dab > dba:
                n_fwd += 1
            elif dba > dab:
                n_rev += 1
            else:
                n_tie += 1
        ta, tb = all_types[a], all_types[b]
        pair_rows.append(
            {
                "type_a": ta,
                "type_b": tb,
                "n_a_to_b": nab,
                "n_b_to_a": nba,
                "n_total": sv,
                "net_diff": diff,
                "chi2_contrib": p_chi2,
                "n_dates_a_to_b": n_fwd,
                "n_dates_b_to_a": n_rev,
                "n_dates_tied_nonzero": n_tie,
            }
        )
    pair_rows.sort(
        key=lambda r: (-r["chi2_contrib"], -abs(r["net_diff"]), r["type_a"], r["type_b"])
    )

    return {
        "cohort": name,
        "n_rows_valid": n_rows_valid,
        "n_bouts_total": n_bouts_total,
        "n_bouts_with_jumps": n_bouts_with_jumps,
        "n_dates": n_dates,
        "n_types": len(active_types),
        "n_raw_transitions": n_raw_transitions,
        "n_self_transitions": n_self_transitions,
        "self_transition_rate": (n_self_transitions / n_raw_transitions) if n_raw_transitions > 0 else 0.0,
        "n_offdiag": n_offdiag,
        "tv_asym": obs_tv,
        "chi2_asym": obs_chi2,
        "rev_null": rev_null,
        "tv_boot_ci95": [quantile_linear(boot_tv, 0.025), quantile_linear(boot_tv, 0.975)],
        "excess_tv_boot_ci95": [
            quantile_linear(boot_excess_tv, 0.025),
            quantile_linear(boot_excess_tv, 0.975),
        ],
        "i_off_bits": obs_mi,
        "mi_null_run": mi_null_run,
        "mi_null_raw": mi_null_raw,
        "mi_boot_ci95": [quantile_linear(boot_mi, 0.025), quantile_linear(boot_mi, 0.975)],
        "excess_mi_run_boot_ci95": [
            quantile_linear(boot_excess_mi, 0.025),
            quantile_linear(boot_excess_mi, 0.975),
        ],
        "lodo": lodo_summary,
        "top_pairs": pair_rows[:10],
    }


def passes_irreversibility(res: dict[str, Any]) -> bool:
    if res.get("n_dates", 0) < 10 or res.get("n_offdiag", 0) < 100:
        return False
    rn = res["rev_null"]
    lodo = res["lodo"]
    return (
        rn["p_rev_tv"] < 0.05
        and rn["p_rev_chi2"] < 0.05
        and rn["excess_tv"] > 0.0
        and res["excess_tv_boot_ci95"][0] > 0.0
        and (lodo["p_rev_tv_drop_top"] < 0.05 or lodo["p_rev_chi2_drop_top"] < 0.05)
    )


def passes_markov_mi(res: dict[str, Any]) -> bool:
    if res.get("n_dates", 0) < 10 or res.get("n_offdiag", 0) < 100:
        return False
    mn = res["mi_null_run"]
    lodo = res["lodo"]
    return (
        mn["p_mi"] < 0.05
        and mn["excess_mi"] > 0.0
        and res["excess_mi_run_boot_ci95"][0] > 0.0
        and lodo["p_mi_run_drop_top"] < 0.05
    )


def evaluate_verdict(results_by_cohort: dict[str, dict[str, Any]]) -> dict[str, Any]:
    s19a = results_by_cohort["S19A_FOCAL_DEDUP"]
    s782m = results_by_cohort["S782M_CLEAN_DEDUP"]
    s19a_drop = results_by_cohort["S19A_FOCAL_DROP_BOTH"]
    s782m_c80 = results_by_cohort["S782M_CLEAN_CONF80"]

    p_irrev_s19a = passes_irreversibility(s19a)
    p_irrev_s782m = passes_irreversibility(s782m)
    p_mi_s19a = passes_markov_mi(s19a)
    p_mi_s782m = passes_markov_mi(s782m)

    s19a_drop_collapsed = (
        s19a_drop["rev_null"]["p_rev_tv"] >= 0.10 and s19a_drop["rev_null"]["p_rev_chi2"] >= 0.10
    )
    s782m_c80_collapsed = (
        s782m_c80["rev_null"]["p_rev_tv"] >= 0.10 and s782m_c80["rev_null"]["p_rev_chi2"] >= 0.10
    )

    irrev_both = p_irrev_s19a and p_irrev_s782m and (not s19a_drop_collapsed) and (not s782m_c80_collapsed)
    mi_both = p_mi_s19a and p_mi_s782m
    irrev_any = p_irrev_s19a or p_irrev_s782m

    if irrev_both or (mi_both and irrev_any):
        verdict = "SUPPORTED_CROSS_OCEAN"
        destination = "theories/current/coda-transition-irreversibility.md"
    elif irrev_any or mi_both:
        verdict = "PARTIAL_SINGLE_OCEAN_OR_SYMMETRIC_MARKOV"
        destination = "theories/current/coda-transition-irreversibility.md"
    else:
        verdict = "HETEROGENEOUS_OR_NULL"
        destination = "theories/failed/coda-transition-irreversibility.md"

    return {
        "verdict": verdict,
        "destination": destination,
        "s19a_passes_irreversibility": p_irrev_s19a,
        "s782m_passes_irreversibility": p_irrev_s782m,
        "s19a_passes_markov_mi": p_mi_s19a,
        "s782m_passes_markov_mi": p_mi_s782m,
        "s19a_drop_both_collapsed": s19a_drop_collapsed,
        "s782m_conf80_collapsed": s782m_c80_collapsed,
    }


# ---------------------------------------------------------------------------
# Added after scoring (27 December 2026, after review). Not in the frozen plan.
# The planned shuffle can put two equal types side by side and then drops that
# pair, so it does not keep X_t != X_(t+1). The shuffle below never does.
# ---------------------------------------------------------------------------

SEED_ADDED = 20261231
N_ADDED = 1000
N_ADDED_S02 = 200
BLOCK = 10
# "10i" in S19A means ten clicks or more. 41 of its 52 scored codas have 15 or more.
TEN_OR_MORE = {"10i": 18}


def type_clicks(label: str, override: dict[str, int] | None = None) -> int:
    """Clicks named by a published type: 5R1 is 5, 1+1+3 is 5, S782M 43 is 4, S02 1010 is 10."""
    if override and label in override:
        return override[label]
    if label == "1+31":
        return 4
    if "+" in label:
        return sum(int(x) for x in label.split("+"))
    if not label.isdigit():
        return int("".join(ch for ch in label[:2] if ch.isdigit()))
    return 10 if label.startswith("10") else int(label[0])


def shuffle_apart(seq: list[int], rng: random.Random, close: list[list[bool]], block: int = 0) -> list[int]:
    """Random swaps and turned stretches, inside blocks if block > 0, that never leave a close pair side by side.

    The swaps are those of constrained_block_shuffle in ../coda_order_reversibility.py (T-1852,
    @Against61), copied because that file needs NumPy. Swaps alone miss some orders when near
    types are forbidden too, so every second move turns a stretch round instead.
    """
    x = seq[:]
    n = len(x)
    size = block or n
    for step in range(24 * n):
        i = rng.randrange(n)
        start = i // size * size
        j = rng.randrange(start, min(n, start + size))
        if step % 2:
            if i > j:
                i, j = j, i
            if not ((i > 0 and close[x[i - 1]][x[j]]) or (j + 1 < n and close[x[i]][x[j + 1]])):
                x[i : j + 1] = x[i : j + 1][::-1]
            continue
        if x[i] == x[j]:
            continue
        x[i], x[j] = x[j], x[i]
        if (
            (i > 0 and close[x[i - 1]][x[i]])
            or (i + 1 < n and close[x[i]][x[i + 1]])
            or (j > 0 and close[x[j - 1]][x[j]])
            or (j + 1 < n and close[x[j]][x[j + 1]])
        ):
            x[i], x[j] = x[j], x[i]
    return x


def shuffle_planned(seq: list[int], rng: random.Random) -> list[int]:
    x = seq[:]
    rng.shuffle(x)
    return x


def mi_of(seqs: list[list[int]]) -> tuple[float, int]:
    counts: dict[tuple[int, int], int] = defaultdict(int)
    n = 0
    for s in seqs:
        for a, b in zip(s, s[1:]):
            if a != b:
                counts[(a, b)] += 1
                n += 1
    return compute_mi_from_counts(counts, n), n


def keep_apart(seq: list[str], override: dict[str, int] | None) -> list[str]:
    """Drop each call within one click of the last kept call (strict_no_pm1 of T-1852)."""
    out = seq[:1]
    for t in seq[1:]:
        if abs(type_clicks(t, override) - type_clicks(out[-1], override)) > 1:
            out.append(t)
    return out


def added_test(job: tuple[Any, ...]) -> tuple[Any, dict[str, Any]]:
    key, seqs, near, block, override, n_draws = job
    if near:
        seqs = [keep_apart(s, override) for s in seqs]
    seqs = [s for s in seqs if len(s) >= 2]
    types = sorted({t for s in seqs for t in s})
    ident = {t: i for i, t in enumerate(types)}
    clicks = [type_clicks(t, override) for t in types]
    close = [[abs(p - q) <= 1 if near else i == j for j, q in enumerate(clicks)] for i, p in enumerate(clicks)]
    coded = [[ident[t] for t in s] for s in seqs]
    obs, n = mi_of(coded)
    rng = random.Random(SEED_ADDED)
    vals = sorted(mi_of([shuffle_apart(s, rng, close, block) for s in coded])[0] for _ in range(n_draws))
    mean = sum(vals) / n_draws
    return key, {
        "n_jumps": n,
        "n_draws": n_draws,
        "i_off_bits": obs,
        "excess_mi": obs - mean,
        "p_mi": (1 + sum(v >= obs - 1e-12 for v in vals)) / (n_draws + 1),
        "excess_needed": quantile_linear(vals, 0.95) - mean,
    }


def calibrate(job: tuple[Any, ...]) -> tuple[Any, dict[str, Any]]:
    """Put each sequence in random order without repeats, then test it with both shuffles."""
    key, seqs, n_sets, n_draws = job
    types = sorted({t for s in seqs for t in s})
    ident = {t: i for i, t in enumerate(types)}
    close = [[i == j for j in range(len(types))] for i in range(len(types))]
    coded = [[ident[t] for t in s] for s in seqs if len(s) >= 2]
    rng = random.Random(SEED_ADDED + 1)
    n_jumps = mi_of(coded)[1]
    kept = [mi_of([shuffle_planned(s, rng) for s in coded])[1] for _ in range(100)]
    low = {"planned_shuffle": 0, "no_equal_neighbours": 0}
    for _ in range(n_sets):
        made = [shuffle_apart(s, rng, close) for s in coded]
        obs = mi_of(made)[0]
        for name in low:
            ge = 0
            for _ in range(n_draws):
                draw = [shuffle_planned(s, rng) if name == "planned_shuffle" else shuffle_apart(s, rng, close) for s in made]
                ge += mi_of(draw)[0] >= obs - 1e-12
            low[name] += (1 + ge) / (n_draws + 1) < 0.05
    return key, {
        "n_sets": n_sets,
        "n_draws": n_draws,
        "sets_with_p_below_05": low,
        "planned_shuffle_lost_share": 1 - sum(kept) / len(kept) / n_jumps,
    }


def added_after_scoring(
    cohorts: dict[str, list[tuple[str, str, list[str]]]], planned: dict[str, dict[str, Any]], bridged: int
) -> dict[str, Any]:
    jobs: list[tuple[Any, ...]] = []
    calib: list[tuple[Any, ...]] = []
    share: dict[str, float] = {}
    sets = {"S19A_FOCAL_DEDUP": (200, 99), "S782M_CLEAN_DEDUP": (40, 99), "S02_ALL": (5, 99)}
    for name, bouts in cohorts.items():
        dated = [(d, run_collapse(seq)) for d, _, seq in sorted(bouts, key=lambda x: (x[0], x[1]))]
        seqs = [s for _, s in dated]
        pairs = [(a, b) for s in seqs for a, b in zip(s, s[1:])]
        share[name] = sum(abs(type_clicks(a) - type_clicks(b)) <= 1 for a, b in pairs) / len(pairs)
        top = planned[name]["lodo"]["top_leverage_mi_date"]
        n = N_ADDED_S02 if name.startswith("S02") else N_ADDED
        jobs += [
            ((name, "no_equal_neighbours"), seqs, False, 0, None, n),
            ((name, "without_top_date"), [s for d, s in dated if d != top], False, 0, None, n),
            ((name, "blocks_of_ten"), seqs, False, BLOCK, None, n),
            ((name, "over_one_click_apart"), seqs, True, 0, None, n),
        ]
        if name.startswith("S19A"):
            jobs.append(((name, "over_one_click_apart_10i_as_18"), seqs, True, 0, TEN_OR_MORE, n))
        if name in sets:
            calib.append((name, seqs, *sets[name]))
    tests: dict[str, dict[str, Any]] = {name: {} for name in cohorts}
    with Pool() as pool:
        calibration = pool.map_async(calibrate, calib, 1)
        for (name, test), res in pool.imap(added_test, jobs, 1):
            tests[name][test] = res
        return {
            "note": "Added after scoring, 27 December 2026. Not in the frozen plan.",
            "seed": SEED_ADDED,
            "share_of_jumps_within_one_click": share,
            "s782m_jumps_over_removed_row": bridged,
            "tests": tests,
            "calibration": dict(calibration.get()),
        }


def main() -> None:
    parser = argparse.ArgumentParser(description="Score coda transition irreversibility & off-diagonal Markov MI.")
    parser.add_argument(
        "--inputs-dir",
        type=Path,
        default=Path(os.environ.get("WHALES2HUMAN_INPUTS", ".")),
        help="Root directory containing S19A/, S782M/, S01/, S02/.",
    )
    parser.add_argument("--s19a", type=Path, default=None)
    parser.add_argument("--s782m", type=Path, default=None)
    parser.add_argument("--s01", type=Path, default=None)
    parser.add_argument("--s02", type=Path, default=None)
    parser.add_argument(
        "--json-out",
        type=Path,
        default=Path("experiments/coda-transition-irreversibility/results.json"),
    )
    parser.add_argument(
        "--added-only",
        action="store_true",
        help="Keep the planned numbers in --json-out and only redo the analyses added after scoring.",
    )
    args = parser.parse_args()

    p_s19a = args.s19a or (args.inputs_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv")
    p_s782m = args.s782m or (args.inputs_dir / "S782M" / "data_MedSpermWhales_AnalysedCodas.csv")
    p_s01 = args.s01 or (args.inputs_dir / "S01" / "DominicaCodas.csv")
    p_s02 = args.s02 or (args.inputs_dir / "S02" / "pacific_coda_data.csv")

    verified_hashes = {
        "S19A": {"file": p_s19a.name, "sha256": verify_sha256(p_s19a, EXPECTED_SHA256["S19A"], "S19A")},
        "S782M": {"file": p_s782m.name, "sha256": verify_sha256(p_s782m, EXPECTED_SHA256["S782M"], "S782M")},
        "S01": {"file": p_s01.name, "sha256": verify_sha256(p_s01, EXPECTED_SHA256["S01"], "S01")},
        "S02": {"file": p_s02.name, "sha256": verify_sha256(p_s02, EXPECTED_SHA256["S02"], "S02")},
    }

    s19a_cohorts, s19a_hyg = load_s19a(p_s19a)
    s782m_cohorts, s782m_hyg = load_s782m(p_s782m)
    s01_cohorts, s01_hyg = load_s01(p_s01)
    s02_cohorts, s02_clans, s02_hyg = load_s02(p_s02)

    if args.added_only:
        payload = json.loads(args.json_out.read_text(encoding="utf-8"))
        planned = payload["cohorts"] | {f"S02_{c}": r for c, r in payload["s02_clans"].items()}
        shuffled = {**s19a_cohorts, **s782m_cohorts, **s02_cohorts}
        shuffled |= {f"S02_{c}": b for c, b in sorted(s02_clans.items()) if c in payload["s02_clans"]}
        payload["added_after_scoring"] = added_after_scoring(
            shuffled, planned, s782m_hyg["n_jumps_over_removed_row"]
        )
        args.json_out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        for name, tests in payload["added_after_scoring"]["tests"].items():
            print(name, {k: (r["n_jumps"], round(r["excess_mi"], 4), round(r["p_mi"], 4)) for k, r in tests.items()})
        print(payload["added_after_scoring"]["calibration"])
        return

    ordered_cohorts: list[tuple[str, list[tuple[str, str, list[str]]]]] = [
        ("S19A_FOCAL_DEDUP", s19a_cohorts["S19A_FOCAL_DEDUP"]),
        ("S19A_FOCAL_DROP_BOTH", s19a_cohorts["S19A_FOCAL_DROP_BOTH"]),
        ("S19A_FOCAL_RAW", s19a_cohorts["S19A_FOCAL_RAW"]),
        ("S19A_FOCAL_GAP15S", s19a_cohorts["S19A_FOCAL_GAP15S"]),
        ("S782M_CLEAN_DEDUP", s782m_cohorts["S782M_CLEAN_DEDUP"]),
        ("S782M_CLEAN_CONF80", s782m_cohorts["S782M_CLEAN_CONF80"]),
        ("S782M_BAL", s782m_cohorts["S782M_BAL"]),
        ("S782M_HEL", s782m_cohorts["S782M_HEL"]),
        ("S01_ALL", s01_cohorts["S01_ALL"]),
        ("S01_PRE2014", s01_cohorts["S01_PRE2014"]),
        ("S02_ALL", s02_cohorts["S02_ALL"]),
    ]

    results_by_cohort: dict[str, dict[str, Any]] = {}
    for cname, bouts in ordered_cohorts:
        results_by_cohort[cname] = analyze_cohort(cname, bouts)

    # S02 per-clan breakdown for clans with >= 5 dates and >= 50 offdiag transitions
    s02_clan_results: dict[str, dict[str, Any]] = {}
    for clan, bouts in sorted(s02_clans.items()):
        res = analyze_cohort(f"S02_CLAN_{clan}", bouts)
        if res.get("n_dates", 0) >= 5 and res.get("n_offdiag", 0) >= 50:
            s02_clan_results[clan] = res

    verdict_info = evaluate_verdict(results_by_cohort)

    payload = {
        "schema_version": 1,
        "experiment": "coda-transition-irreversibility",
        "frozen_plan_commit": "2e1b1c598",
        "seeds": {
            "rev_null": SEED_REV,
            "boot_rev": SEED_BOOT_REV,
            "mi_null_run": SEED_MI_RUN,
            "mi_null_raw": SEED_MI_RAW,
            "boot_mi": SEED_BOOT_MI,
        },
        "n_null": N_NULL,
        "n_boot": N_BOOT,
        "inputs": verified_hashes,
        "hygiene": {
            "S19A": s19a_hyg,
            "S782M": s782m_hyg,
            "S01": s01_hyg,
            "S02": s02_hyg,
        },
        "verdict": verdict_info,
        "cohorts": results_by_cohort,
        "s02_clans": s02_clan_results,
    }

    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    with args.json_out.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, sort_keys=False)
        f.write("\n")

    print(f"VERDICT: {verdict_info['verdict']} -> {verdict_info['destination']}")
    for cname in [
        "S19A_FOCAL_DEDUP",
        "S19A_FOCAL_DROP_BOTH",
        "S19A_FOCAL_GAP15S",
        "S782M_CLEAN_DEDUP",
        "S782M_CLEAN_CONF80",
        "S782M_BAL",
        "S782M_HEL",
        "S01_ALL",
        "S01_PRE2014",
        "S02_ALL",
    ]:
        r = results_by_cohort[cname]
        print(
            f"{cname:22s} dates={r['n_dates']:3d} off={r['n_offdiag']:5d} "
            f"TV={r['tv_asym']:.4f} (ex={r['rev_null']['excess_tv']:+.4f}, p_tv={r['rev_null']['p_rev_tv']:.4f}, p_c2={r['rev_null']['p_rev_chi2']:.4f}) "
            f"MI={r['i_off_bits']:.4f} (ex_run={r['mi_null_run']['excess_mi']:+.4f}, p_mi={r['mi_null_run']['p_mi']:.4f})"
        )


if __name__ == "__main__":
    main()
