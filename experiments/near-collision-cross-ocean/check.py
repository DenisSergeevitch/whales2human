#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/near-collision-cross-ocean/results.json.

Imports NOTHING from score.py. Independently checks pinned SHA-256 digests,
re-parses all three CSVs onto an exact integer picosecond grid, rebuilds all
panels and candidate near-pairs via brute-force pairwise comparison, replays
all 999 date-label permutations (seed 20261225), recomputes exact expectations
and leave-one-date-out bounds, and verifies every field in results.json.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

EXPECTED_HASHES = {
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
}
SCALE = 10**12  # exact picosecond integer grid
MIN_GAP_PS = 15 * 10**9  # 0.015 s
TOL_PS = 2 * 10**9  # 0.002 s
DISALLOWED = {"", "na", "#n/a", "noise", "-noise"}


def check_hash(p: Path, want: str, tag: str) -> None:
    got = hashlib.sha256(p.read_bytes()).hexdigest()
    if got != want:
        raise AssertionError(f"{tag} hash mismatch: {got} != {want}")


def to_ps_and_bin(raw_list: list[str]) -> tuple[tuple[int, ...], int] | str:
    decs: list[Decimal] = []
    ps_vals: list[int] = []
    for s in raw_list:
        try:
            d = Decimal(s)
        except InvalidOperation:
            return "ici"
        if not d.is_finite():
            return "ici"
        scaled = d * SCALE
        if scaled != scaled.to_integral_value():
            raise AssertionError(f"decimal precision exceeded 1e-12: {s}")
        val = int(scaled)
        if val < MIN_GAP_PS:
            return "ici"
        decs.append(d)
        ps_vals.append(val)
    total_d = sum(decs, Decimal(0))
    if not total_d.is_finite():
        return "duration"
    dbin = int((total_d * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return tuple(ps_vals), dbin


def int_nclicks(s: str) -> int | None:
    try:
        d = Decimal(s)
    except InvalidOperation:
        return None
    if d != d.to_integral_value():
        return None
    n = int(d)
    return n if 3 <= n <= 10 else None


def read_s782m(path: Path) -> tuple[list[dict[str, Any]], int]:
    check_hash(path, EXPECTED_HASHES["S782M"], "S782M")
    out: list[dict[str, Any]] = []
    total = 0
    with path.open(newline="", encoding="utf-8-sig") as fh:
        for i, row in enumerate(csv.DictReader(fh)):
            total += 1
            ds = (row.get("date") or "").strip()
            parts = ds.split("/")
            if len(parts) != 3:
                continue
            try:
                mm, dd, yy = int(parts[0]), int(parts[1]), int(parts[2])
                iso = datetime.date(yy, mm, dd).isoformat()
                for col, exp in (("year", yy), ("month", mm), ("day", dd)):
                    v = (row.get(col) or "").strip()
                    if v and int(v) != exp:
                        raise ValueError("mismatch")
            except ValueError:
                continue
            ct = (row.get("codatype") or "").strip()
            if ct.lower() in DISALLOWED:
                continue
            nc = int_nclicks((row.get("nclicks") or "").strip())
            if nc is None:
                continue
            raw_icis = [(row.get(f"ICI{k}") or "").strip() for k in range(1, nc)]
            res = to_ps_and_bin(raw_icis)
            if isinstance(res, str):
                continue
            vec, dbin = res
            out.append({
                "row_i": i,
                "codanum": (row.get("codanum") or "").strip(),
                "date": iso,
                "codatype": ct,
                "loc": (row.get("loc") or "").strip(),
                "socunit": (row.get("socunit") or "").strip(),
                "codacontam": (row.get("codacontam") or "").strip().lower(),
                "nclicks": nc,
                "dur_bin": dbin,
                "vec": vec,
            })
    return out, total


def read_s01(path: Path, allow_hyphen: bool = False) -> tuple[list[dict[str, Any]], int]:
    check_hash(path, EXPECTED_HASHES["S01"], "S01")
    out: list[dict[str, Any]] = []
    total = 0
    with path.open(newline="", encoding="utf-8-sig") as fh:
        for i, row in enumerate(csv.DictReader(fh)):
            total += 1
            ds = (row.get("Date") or "").strip()
            if "/" in ds:
                parts = ds.split("/")
            elif allow_hyphen and "-" in ds:
                parts = ds.split("-")
            else:
                parts = []
            if len(parts) != 3:
                continue
            try:
                dd, mm, yy = int(parts[0]), int(parts[1]), int(parts[2])
                iso = datetime.date(yy, mm, dd).isoformat()
            except ValueError:
                continue
            clan = (row.get("Clan") or "").strip()
            ct = (row.get("CodaType") or "").strip()
            if clan.lower() in DISALLOWED or ct.lower() in DISALLOWED:
                continue
            nc = int_nclicks((row.get("nClicks") or "").strip())
            if nc is None:
                continue
            raw_icis = [(row.get(f"ICI{k}") or "").strip() for k in range(1, nc)]
            res = to_ps_and_bin(raw_icis)
            if isinstance(res, str):
                continue
            vec, dbin = res
            out.append({
                "row_i": i,
                "date": iso,
                "clan": clan,
                "codatype": ct,
                "unit": (row.get("Unit") or "").strip(),
                "idn": (row.get("IDN") or "").strip(),
                "nclicks": nc,
                "dur_bin": dbin,
                "vec": vec,
            })
    return out, total


def read_s03(path: Path) -> tuple[list[dict[str, Any]], int]:
    check_hash(path, EXPECTED_HASHES["S03"], "S03")
    out: list[dict[str, Any]] = []
    total = 0
    with path.open(newline="", encoding="utf-8-sig") as fh:
        for i, row in enumerate(csv.DictReader(fh)):
            total += 1
            ds = (row.get("date") or "").strip()
            if len(ds) != 8 or not ds.isdigit():
                continue
            try:
                iso = datetime.date(int(ds[:4]), int(ds[4:6]), int(ds[6:8])).isoformat()
            except ValueError:
                continue
            raw_icis: list[str] = []
            gap_seen = False
            bad = False
            for k in range(1, 26):
                s = (row.get(f"ICI{k}") or "").strip()
                if s == "":
                    gap_seen = True
                else:
                    if gap_seen:
                        bad = True
                        break
                    raw_icis.append(s)
            if bad:
                continue
            nc = 1 + len(raw_icis)
            if not (3 <= nc <= 10):
                continue
            res = to_ps_and_bin(raw_icis)
            if isinstance(res, str):
                continue
            vec, dbin = res
            out.append({
                "row_i": i,
                "date": iso,
                "nclicks": nc,
                "dur_bin": dbin,
                "vec": vec,
            })
    return out, total


def indep_score(
    rows: list[dict[str, Any]],
    key_fn,
    reps: int,
    seed: int,
    do_lodo: bool,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    buckets: dict[tuple, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        buckets[key_fn(r)].append(r)

    panels: list[tuple[tuple, list[dict[str, Any]], list[tuple[int, int]]]] = []
    for k in sorted(buckets):
        grp = buckets[k]
        dc = Counter(r["date"] for r in grp)
        if len(dc) < 2 or max(dc.values()) < 2:
            continue
        # Independent brute-force pairwise check on exact picosecond integer grid
        n = len(grp)
        vecs = [r["vec"] for r in grp]
        edges: list[tuple[int, int]] = []
        for i in range(n):
            vi = vecs[i]
            for j in range(i + 1, n):
                vj = vecs[j]
                ok = True
                for a, b in zip(vi, vj):
                    if abs(a - b) > TOL_PS:
                        ok = False
                        break
                if ok:
                    edges.append((i, j))
        panels.append((k, grp, edges))

    retained = [r for _, grp, _ in panels for r in grp]
    retained.sort(key=lambda r: r["row_i"])

    hits = 0
    denom = 0
    d_denom: Counter[str] = Counter()
    d_hits: Counter[str] = Counter()
    ex_hits = 0.0
    for _, grp, edges in panels:
        dates = [r["date"] for r in grp]
        dc = Counter(dates)
        n = len(dates)
        for d, c in dc.items():
            if c >= 2:
                p = c * (c - 1) // 2
                denom += p
                d_denom[d] += p
        q = sum(c * (c - 1) for c in dc.values()) / (n * (n - 1))
        ex_hits += len(edges) * q
        for i, j in edges:
            if dates[i] == dates[j]:
                hits += 1
                d_hits[dates[i]] += 1

    qual_dates = sorted(d_denom)
    res: dict[str, Any] = {
        "admitted_rows": len(rows),
        "retained_rows": len(retained),
        "eligible_panels": len(panels),
        "active_panels": sum(1 for _, _, e in panels if e),
        "candidate_near_pairs": sum(len(e) for _, _, e in panels),
        "qualifying_dates": len(qual_dates),
        "near_pairs": hits,
        "eligible_pairs": denom,
    }
    if denom == 0 or len(qual_dates) < 5:
        res["status"] = "INCONCLUSIVE"
        return res, retained

    obs = hits / denom
    ex_mean = ex_hits / denom
    rng = random.Random(seed)
    active = [([r["date"] for r in grp], edges) for _, grp, edges in panels if edges]
    null_vals: list[float] = []
    for _ in range(reps):
        c_hits = 0
        for dates, edges in active:
            shuf = list(dates)
            rng.shuffle(shuf)
            c_hits += sum(1 for i, j in edges if shuf[i] == shuf[j])
        null_vals.append(c_hits / denom)

    ge = sum(1 for v in null_vals if v >= obs)
    res.update({
        "status": "SCORED",
        "observed_rate": obs,
        "exact_null_mean": ex_mean,
        "excess_pp": 100.0 * (obs - ex_mean),
        "mc_null_mean": statistics.fmean(null_vals),
        "mc_null_median": statistics.median(null_vals),
        "mc_null_min": min(null_vals),
        "mc_null_max": max(null_vals),
        "mc_ge_count": ge,
        "p_one_sided": (1 + ge) / (reps + 1),
    })

    if do_lodo:
        lodos: list[tuple[str, float]] = []
        for omit in qual_dates:
            lh = ld = 0
            lex = 0.0
            for _, grp, edges in panels:
                idx_map = {}
                dates = []
                for old_i, r in enumerate(grp):
                    if r["date"] != omit:
                        idx_map[old_i] = len(dates)
                        dates.append(r["date"])
                dc = Counter(dates)
                if len(dc) < 2 or max(dc.values()) < 2:
                    continue
                n = len(dates)
                ld += sum(c * (c - 1) // 2 for c in dc.values())
                q = sum(c * (c - 1) for c in dc.values()) / (n * (n - 1))
                kept_e = [(idx_map[i], idx_map[j]) for i, j in edges if i in idx_map and j in idx_map]
                lex += len(kept_e) * q
                lh += sum(1 for i, j in kept_e if dates[i] == dates[j])
            if ld > 0:
                lodos.append((omit, 100.0 * ((lh / ld) - (lex / ld))))
        min_d, min_v = min(lodos, key=lambda x: (x[1], x[0]))
        max_d, max_v = max(lodos, key=lambda x: (x[1], x[0]))
        res.update({
            "min_lodo_excess_pp": min_v,
            "min_lodo_date": min_d,
            "max_lodo_excess_pp": max_v,
            "max_lodo_date": max_d,
            "lodo_all_positive": min_v > 0.0,
        })
    return res, retained


def assert_close(tag: str, got: dict[str, Any], want: dict[str, Any], check_lodo: bool) -> None:
    int_keys = [
        "admitted_rows", "retained_rows", "eligible_panels", "active_panels",
        "candidate_near_pairs", "qualifying_dates", "near_pairs", "eligible_pairs",
    ]
    if got["status"] != want["status"]:
        raise AssertionError(f"{tag}: status {got['status']} != {want['status']}")
    for k in int_keys:
        if got[k] != want[k]:
            raise AssertionError(f"{tag}.{k}: {got[k]} != {want[k]}")
    if got["status"] != "SCORED":
        return
    if got["mc_ge_count"] != want["mc_ge_count"]:
        raise AssertionError(f"{tag}.mc_ge_count: {got['mc_ge_count']} != {want['mc_ge_count']}")
    for k, tol in (
        ("observed_rate", 1e-9),
        ("exact_null_mean", 1e-9),
        ("mc_null_mean", 1e-9),
        ("mc_null_median", 1e-9),
        ("mc_null_min", 1e-9),
        ("mc_null_max", 1e-9),
        ("excess_pp", 1e-5),
        ("p_one_sided", 1e-6),
    ):
        if abs(got[k] - want[k]) > tol:
            raise AssertionError(f"{tag}.{k}: {got[k]} != {want[k]} (tol={tol})")
    if check_lodo:
        for k, tol in (("min_lodo_excess_pp", 1e-5), ("max_lodo_excess_pp", 1e-5)):
            if abs(got[k] - want[k]) > tol:
                raise AssertionError(f"{tag}.{k}: {got[k]} != {want[k]}")
        for k in ("min_lodo_date", "max_lodo_date", "lodo_all_positive"):
            if got[k] != want[k]:
                raise AssertionError(f"{tag}.{k}: {got[k]} != {want[k]}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent verifier for T8 results.json.")
    ap.add_argument("--s782m", type=Path, required=True)
    ap.add_argument("--s01", type=Path, required=True)
    ap.add_argument("--s03", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    args = ap.parse_args()

    recorded = json.loads(args.results.read_text(encoding="utf-8"))
    reps = recorded["parameters"]["permutations"]
    seed = recorded["parameters"]["seed"]
    if reps != 999 or seed != 20261225:
        raise AssertionError(f"unexpected reps/seed: {reps}/{seed}")

    s782m, s782m_tot = read_s782m(args.s782m)
    s01, s01_tot = read_s01(args.s01)
    s03, s03_tot = read_s03(args.s03)

    assert recorded["inputs"]["S782M"]["total_rows"] == s782m_tot
    assert recorded["inputs"]["S01"]["total_rows"] == s01_tot
    assert recorded["inputs"]["S03"]["total_rows"] == s03_tot

    k7_b = lambda r: (r["codatype"], r["nclicks"], r["dur_bin"])
    k7_l = lambda r: (r["codatype"], r["nclicks"], r["dur_bin"], r["loc"])
    k7_lu = lambda r: (r["codatype"], r["nclicks"], r["dur_bin"], r["loc"], r["socunit"])
    k7_u = lambda r: (r["codatype"], r["nclicks"], r["dur_bin"], r["socunit"])

    s7_loc = [r for r in s782m if r["loc"].lower() not in DISALLOWED]
    s7_clean = [r for r in s782m if r["codacontam"] == "clean"]
    s7_clean_loc = [r for r in s7_clean if r["loc"].lower() not in DISALLOWED]
    s7_contam = [r for r in s782m if r["codacontam"] == "contam"]
    s7_hel = [r for r in s782m if r["socunit"].lower() not in DISALLOWED]

    k1_b = lambda r: (r["clan"], r["codatype"], r["nclicks"], r["dur_bin"])
    k1_u = lambda r: (r["clan"], r["codatype"], r["nclicks"], r["dur_bin"], r["unit"])
    k1_ui = lambda r: (r["clan"], r["codatype"], r["nclicks"], r["dur_bin"], r["unit"], r["idn"])

    s1_u = [r for r in s01 if r["unit"].lower() not in DISALLOWED]
    s1_ui = [r for r in s1_u if r["idn"] != ""]
    s1_known = [r for r in s1_ui if r["idn"] != "0"]

    k3_b = lambda r: (r["nclicks"], r["dur_bin"])

    # Verify all primary specs
    checks = [
        ("S782M_BASE", s782m, k7_b),
        ("S782M_PLUS_LOC", s7_loc, k7_l),
        ("S782M_PLUS_LOC_UNIT", s7_loc, k7_lu),
        ("S782M_CLEAN_BASE", s7_clean, k7_b),
        ("S782M_CLEAN_PLUS_LOC", s7_clean_loc, k7_l),
        ("S782M_CLEAN_PLUS_LOC_UNIT", s7_clean_loc, k7_lu),
        ("S782M_CONTAM_BASE", s7_contam, k7_b),
        ("S01_BASE", s01, k1_b),
        ("S01_PLUS_UNIT", s1_u, k1_u),
        ("S01_PLUS_UNIT_IDN", s1_ui, k1_ui),
        ("S03_BASE", s03, k3_b),
    ]
    retained_map: dict[str, list[dict[str, Any]]] = {}
    for name, rows, fn in checks:
        got, ret = indep_score(rows, fn, reps, seed, True)
        retained_map[name] = ret
        assert_close(name, got, recorded["specs"][name], True)

    # Verify matched audits
    ma = recorded["matched_audits"]
    g, _ = indep_score(retained_map["S782M_PLUS_LOC"], k7_b, reps, seed, False)
    assert_close("S782M_MATCHED_LOC.merged_base", g, ma["S782M_MATCHED_LOC"]["merged_base"], False)

    g, _ = indep_score(retained_map["S782M_PLUS_LOC_UNIT"], k7_l, reps, seed, False)
    assert_close("S782M_MATCHED_LOC_UNIT.merged_loc", g, ma["S782M_MATCHED_LOC_UNIT"]["merged_loc"], False)
    g, _ = indep_score(retained_map["S782M_PLUS_LOC_UNIT"], k7_b, reps, seed, False)
    assert_close("S782M_MATCHED_LOC_UNIT.merged_base", g, ma["S782M_MATCHED_LOC_UNIT"]["merged_base"], False)

    g_hel, ret_hel = indep_score(s7_hel, k7_u, reps, seed, True)
    assert_close("S782M_HEL_UNIT.fine", g_hel, ma["S782M_HEL_UNIT"]["fine"], True)
    g_hel_b, _ = indep_score(ret_hel, k7_b, reps, seed, False)
    assert_close("S782M_HEL_UNIT.merged_base", g_hel_b, ma["S782M_HEL_UNIT"]["merged_base"], False)

    g, _ = indep_score(retained_map["S01_PLUS_UNIT"], k1_b, reps, seed, False)
    assert_close("S01_MATCHED_UNIT.merged_base", g, ma["S01_MATCHED_UNIT"]["merged_base"], False)

    g, _ = indep_score(retained_map["S01_PLUS_UNIT_IDN"], k1_u, reps, seed, False)
    assert_close("S01_MATCHED_UNIT_IDN.merged_unit", g, ma["S01_MATCHED_UNIT_IDN"]["merged_unit"], False)
    g, _ = indep_score(retained_map["S01_PLUS_UNIT_IDN"], k1_b, reps, seed, False)
    assert_close("S01_MATCHED_UNIT_IDN.merged_base", g, ma["S01_MATCHED_UNIT_IDN"]["merged_base"], False)

    g_kn, ret_kn = indep_score(s1_known, k1_ui, reps, seed, True)
    assert_close("S01_KNOWN_IDN.fine", g_kn, ma["S01_KNOWN_IDN"]["fine"], True)
    g_kn_u, _ = indep_score(ret_kn, k1_u, reps, seed, False)
    assert_close("S01_KNOWN_IDN.merged_unit", g_kn_u, ma["S01_KNOWN_IDN"]["merged_unit"], False)
    g_kn_b, _ = indep_score(ret_kn, k1_b, reps, seed, False)
    assert_close("S01_KNOWN_IDN.merged_base", g_kn_b, ma["S01_KNOWN_IDN"]["merged_base"], False)

    # Verify post-hoc S01_ALL_DATES sensitivity
    ph = recorded["post_hoc_sensitivities"]
    s01_all, _ = read_s01(args.s01, allow_hyphen=True)
    assert ph["s01_all_dates_admitted_rows"] == len(s01_all)
    s1_all_u = [r for r in s01_all if r["unit"].lower() not in DISALLOWED]
    s1_all_ui = [r for r in s1_all_u if r["idn"] != ""]
    for name, rows, fn in (
        ("S01_ALL_DATES_BASE", s01_all, k1_b),
        ("S01_ALL_DATES_PLUS_UNIT", s1_all_u, k1_u),
        ("S01_ALL_DATES_PLUS_UNIT_IDN", s1_all_ui, k1_ui),
    ):
        got, _ = indep_score(rows, fn, reps, seed, True)
        assert_close(f"post_hoc.{name}", got, ph[name], True)

    # Verify post-hoc duplicate inventory, dedup audits, and distance profile (added after scoring)
    posthoc = recorded["posthoc"]
    assert posthoc["label"] == "added after scoring"

    # 1. S782M duplicate inventory on exact picosecond integer grid
    inv = posthoc["s782m_duplicate_inventory"]
    exact_groups: dict[tuple, list[dict[str, Any]]] = defaultdict(list)
    for r in s782m:
        exact_groups[(r["date"], r["nclicks"], r["vec"])].append(r)
    ex_extra = 0
    ex_locs: Counter[str] = Counter()
    ex_dates: Counter[str] = Counter()
    ex_cnums: list[list[str]] = []
    for k in sorted(exact_groups):
        grp = sorted(exact_groups[k], key=lambda x: x["row_i"])
        if len(grp) > 1:
            ex_extra += len(grp) - 1
            ex_dates[grp[0]["date"]] += len(grp) - 1
            for r in grp[1:]:
                ex_locs[r["loc"]] += 1
            ex_cnums.append([r["codanum"] for r in grp])
    assert inv["exact_duplicate_rows"] == ex_extra == 19, f"exact dup count mismatch: {inv['exact_duplicate_rows']} vs {ex_extra}"
    assert inv["all_exact_duplicates_balearic"] is True and set(ex_locs.keys()) == {"BAL"}
    assert inv["exact_duplicates_by_date"] == dict(sorted(ex_dates.items()))
    assert sorted(p["codanums"] for p in inv["exact_duplicate_pairs"]) == sorted(ex_cnums)

    by_d_nc: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    for r in s782m:
        by_d_nc[(r["date"], r["nclicks"])].append(r)
    ps_015 = 150 * 10**6  # 0.15 ms in ps
    ps_025 = 250 * 10**6  # 0.25 ms in ps
    cnt_015 = 0
    cnt_025 = 0
    for k in sorted(by_d_nc):
        grp = sorted(by_d_nc[k], key=lambda x: x["row_i"])
        for i in range(len(grp)):
            vi = grp[i]["vec"]
            for j in range(i + 1, len(grp)):
                vj = grp[j]["vec"]
                md = max(abs(a - b) for a, b in zip(vi, vj))
                if 0 < md <= ps_025:
                    cnt_025 += 1
                    if md <= ps_015:
                        cnt_015 += 1
    assert inv["nonzero_within_0.15ms_pairs_count"] == cnt_015 == 7
    assert inv["nonzero_within_0.25ms_pairs_count"] == cnt_025 == 7

    # 2. Dedup specs (equal_rows_once and within_0.25ms_once)
    def indep_dedup(rows: list[dict[str, Any]], key_fn, eps_ps: int) -> tuple[list[dict[str, Any]], int]:
        buckets: dict[tuple, list[dict[str, Any]]] = defaultdict(list)
        for r in rows:
            buckets[(r["date"], key_fn(r))].append(r)
        kept: list[dict[str, Any]] = []
        removed = 0
        for bk in sorted(buckets):
            grp = sorted(buckets[bk], key=lambda x: x["row_i"])
            chosen: list[dict[str, Any]] = []
            for r in grp:
                vi = r["vec"]
                dup = False
                for c in chosen:
                    if all(abs(a - b) <= eps_ps for a, b in zip(vi, c["vec"])):
                        dup = True
                        break
                if dup:
                    removed += 1
                else:
                    chosen.append(r)
            kept.extend(chosen)
        kept.sort(key=lambda x: x["row_i"])
        return kept, removed

    dedup_checks = [
        ("S782M_BASE", s782m, k7_b),
        ("S782M_PLUS_LOC", s7_loc, k7_l),
        ("S782M_PLUS_LOC_UNIT", s7_loc, k7_lu),
        ("S01_BASE", s01, k1_b),
        ("S01_PLUS_UNIT_IDN", s1_ui, k1_ui),
    ]
    for mode_name, eps_ps in (("equal_rows_once", 0), ("within_0.25ms_once", ps_025)):
        for sname, srows, kfn in dedup_checks:
            kept, rem = indep_dedup(srows, kfn, eps_ps)
            want = posthoc["dedup"][mode_name][sname]
            if rem != want["rows_removed"]:
                raise AssertionError(f"posthoc.dedup.{mode_name}.{sname}.rows_removed: {rem} != {want['rows_removed']}")
            got, _ = indep_score(kept, kfn, reps, seed, True)
            assert_close(f"posthoc.dedup.{mode_name}.{sname}", got, want, True)

    # 3. Multi-threshold distance profile (without 10 ms duration bin) on exact picosecond grid
    thresh_ps = [
        ("0.25", 250 * 10**6),
        ("1", 1 * 10**9),
        ("2", 2 * 10**9),
        ("4", 4 * 10**9),
        ("8", 8 * 10**9),
        ("16", 16 * 10**9),
        ("24", 24 * 10**9),
    ]
    max_ps = thresh_ps[-1][1]

    def indep_profile(rows: list[dict[str, Any]], key_fn) -> dict[str, Any]:
        buckets: dict[tuple, list[dict[str, Any]]] = defaultdict(list)
        for r in rows:
            buckets[key_fn(r)].append(r)
        obs = {t: 0 for t, _ in thresh_ps}
        exp = {t: 0.0 for t, _ in thresh_ps}
        ep = 0
        denom = 0
        ret = 0
        for bk in sorted(buckets):
            grp = buckets[bk]
            dc = Counter(r["date"] for r in grp)
            if len(dc) < 2 or max(dc.values()) < 2:
                continue
            ep += 1
            n = len(grp)
            ret += n
            denom += sum(c * (c - 1) // 2 for c in dc.values())
            q = sum(c * (c - 1) for c in dc.values()) / (n * (n - 1))
            vecs = [r["vec"] for r in grp]
            dates = [r["date"] for r in grp]
            cand = {t: 0 for t, _ in thresh_ps}
            for i in range(n):
                vi = vecs[i]
                di = dates[i]
                for j in range(i + 1, n):
                    vj = vecs[j]
                    md = max(abs(a - b) for a, b in zip(vi, vj))
                    if md <= max_ps:
                        same_d = di == dates[j]
                        for t_str, t_p in thresh_ps:
                            if md <= t_p:
                                cand[t_str] += 1
                                if same_d:
                                    obs[t_str] += 1
            for t_str, _ in thresh_ps:
                exp[t_str] += cand[t_str] * q
        return {
            "admitted_rows": len(rows),
            "retained_rows": ret,
            "eligible_panels": ep,
            "eligible_pairs": denom,
            "obs": obs,
            "exp": exp,
        }

    k7_nb = lambda r: (r["codatype"], r["nclicks"])
    k7_nlu = lambda r: (r["codatype"], r["nclicks"], r["loc"], r["socunit"])
    k1_nb = lambda r: (r["clan"], r["codatype"], r["nclicks"])
    k1_nui = lambda r: (r["clan"], r["codatype"], r["nclicks"], r["unit"], r["idn"])

    dp_rec = posthoc["distance_profile"]
    for pname, prows, pfn in (
        ("S782M_FORM_CLICKS", s782m, k7_nb),
        ("S782M_PLUS_LOC_UNIT", s7_loc, k7_nlu),
        ("S01_FORM_CLICKS", s01, k1_nb),
        ("S01_PLUS_UNIT_IDN", s1_ui, k1_nui),
    ):
        got_p = indep_profile(prows, pfn)
        want_p = dp_rec[pname]
        for k in ("admitted_rows", "retained_rows", "eligible_panels", "eligible_pairs"):
            if got_p[k] != want_p[k]:
                raise AssertionError(f"posthoc.distance_profile.{pname}.{k}: {got_p[k]} != {want_p[k]}")
        for t_str, _ in thresh_ps:
            wt = want_p["thresholds"][t_str]
            if got_p["obs"][t_str] != wt["observed"]:
                raise AssertionError(f"posthoc.distance_profile.{pname}.{t_str}.observed: {got_p['obs'][t_str]} != {wt['observed']}")
            if abs(got_p["exp"][t_str] - wt["expected"]) > 1e-5:
                raise AssertionError(f"posthoc.distance_profile.{pname}.{t_str}.expected: {got_p['exp'][t_str]} != {wt['expected']}")
            got_ratio = got_p["obs"][t_str] / got_p["exp"][t_str]
            if abs(got_ratio - wt["obs_over_exp"]) > 1e-5:
                raise AssertionError(f"posthoc.distance_profile.{pname}.{t_str}.obs_over_exp: {got_ratio} != {wt['obs_over_exp']}")

    print(
        "CHECK PASS: all 11 primary specs, 6 matched-sample audits, 3 post-hoc S01 all-dates specs, "
        "S782M duplicate inventory (19 exact BAL + 7 <=0.15ms pairs), 10 post-hoc dedup specs, "
        "and 4 multi-threshold distance profiles verified independently."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
