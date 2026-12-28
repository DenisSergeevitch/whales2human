#!/usr/bin/env python3
"""Cross-ocean replication and place/unit/contamination audit of T-2020.

Standard library only. Verifies pinned SHA-256 checksums before parsing and
writes derived counts and permutation statistics to JSON (no raw rows or local
paths).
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
from typing import Any, Callable

PINNED_SHA256 = {
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
}

BAD_LABELS = frozenset({"", "na", "#n/a", "noise", "-noise"})
MIN_GAP = Decimal("0.015")
TOL = Decimal("0.002")
CENTISECOND = Decimal("0.01")
DEFAULT_REPS = 999
DEFAULT_SEED = 20261225
MIN_QUALIFYING_DATES = 5


def verify_sha256(path: Path, expected: str, label: str) -> None:
    digest = hashlib.sha256(path.read_bytes()).hexdigest().lower()
    if digest != expected:
        raise ValueError(f"{label} SHA-256 mismatch: got {digest}, expected {expected}")


def max_decimal_places(raw_icis: list[str]) -> int:
    best = 0
    for s in raw_icis:
        if "." in s:
            best = max(best, len(s.split(".", 1)[1]))
    return best


def parse_ici_vector(raw_icis: list[str]) -> tuple[list[Decimal], int] | str:
    gaps: list[Decimal] = []
    try:
        for s in raw_icis:
            x = Decimal(s)
            if not x.is_finite() or x < MIN_GAP:
                return "ici"
            gaps.append(x)
    except (InvalidOperation, ValueError):
        return "ici"
    duration = sum(gaps, Decimal(0))
    if not duration.is_finite():
        return "duration"
    dur_bin = int((duration / CENTISECOND).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return gaps, dur_bin


def parse_nclicks(raw: str) -> int | None:
    try:
        d = Decimal(raw)
        if d != d.to_integral_value():
            return None
        val = int(d)
        return val if 3 <= val <= 10 else None
    except (InvalidOperation, ValueError):
        return None


def load_s782m(path: Path) -> tuple[list[dict[str, Any]], Counter[str], int]:
    verify_sha256(path, PINNED_SHA256["S782M"], "S782M")
    rows: list[dict[str, Any]] = []
    excluded: Counter[str] = Counter()
    total = 0
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = set(reader.fieldnames or [])
        required = {"date", "codatype", "loc", "socunit", "codacontam", "nclicks", "ICI1"}
        if not required <= fields:
            raise ValueError(f"S782M missing columns: {sorted(required - fields)}")
        for idx, row in enumerate(reader):
            total += 1
            raw_date = (row.get("date") or "").strip()
            parts = raw_date.split("/")
            if len(parts) != 3:
                excluded["date"] += 1
                continue
            try:
                m, d, y = int(parts[0]), int(parts[1]), int(parts[2])
                iso_date = datetime.date(y, m, d).isoformat()
                if (row.get("year") or "").strip() and int(row["year"].strip()) != y:
                    excluded["date"] += 1
                    continue
                if (row.get("month") or "").strip() and int(row["month"].strip()) != m:
                    excluded["date"] += 1
                    continue
                if (row.get("day") or "").strip() and int(row["day"].strip()) != d:
                    excluded["date"] += 1
                    continue
            except ValueError:
                excluded["date"] += 1
                continue

            codatype = (row.get("codatype") or "").strip()
            if codatype.lower() in BAD_LABELS:
                excluded["labels"] += 1
                continue

            nc = parse_nclicks((row.get("nclicks") or "").strip())
            if nc is None:
                excluded["nclicks"] += 1
                continue

            raw_icis = [(row.get(f"ICI{i}") or "").strip() for i in range(1, nc)]
            parsed_ici = parse_ici_vector(raw_icis)
            if isinstance(parsed_ici, str):
                excluded[parsed_ici] += 1
                continue
            gaps, dur_bin = parsed_ici

            rows.append({
                "idx": idx,
                "codanum": (row.get("codanum") or "").strip(),
                "date": iso_date,
                "codatype": codatype,
                "loc": (row.get("loc") or "").strip(),
                "socunit": (row.get("socunit") or "").strip(),
                "codacontam": (row.get("codacontam") or "").strip().lower(),
                "nclicks": nc,
                "dur_bin": dur_bin,
                "gaps": gaps,
                "max_dec": max_decimal_places(raw_icis),
            })
    return rows, excluded, total


def load_s01(path: Path, allow_hyphen: bool = False) -> tuple[list[dict[str, Any]], Counter[str], int]:
    verify_sha256(path, PINNED_SHA256["S01"], "S01")
    rows: list[dict[str, Any]] = []
    excluded: Counter[str] = Counter()
    total = 0
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = set(reader.fieldnames or [])
        required = {"Date", "Clan", "CodaType", "Unit", "IDN", "nClicks", "ICI1"}
        if not required <= fields:
            raise ValueError(f"S01 missing columns: {sorted(required - fields)}")
        for idx, row in enumerate(reader):
            total += 1
            raw_date = (row.get("Date") or "").strip()
            if "/" in raw_date:
                parts = raw_date.split("/")
            elif allow_hyphen and "-" in raw_date:
                parts = raw_date.split("-")
            else:
                parts = []
            if len(parts) != 3:
                excluded["date"] += 1
                continue
            try:
                d, m, y = int(parts[0]), int(parts[1]), int(parts[2])
                iso_date = datetime.date(y, m, d).isoformat()
            except ValueError:
                excluded["date"] += 1
                continue

            clan = (row.get("Clan") or "").strip()
            codatype = (row.get("CodaType") or "").strip()
            if clan.lower() in BAD_LABELS or codatype.lower() in BAD_LABELS:
                excluded["labels"] += 1
                continue

            nc = parse_nclicks((row.get("nClicks") or "").strip())
            if nc is None:
                excluded["nclicks"] += 1
                continue

            raw_icis = [(row.get(f"ICI{i}") or "").strip() for i in range(1, nc)]
            parsed_ici = parse_ici_vector(raw_icis)
            if isinstance(parsed_ici, str):
                excluded[parsed_ici] += 1
                continue
            gaps, dur_bin = parsed_ici

            rows.append({
                "idx": idx,
                "date": iso_date,
                "clan": clan,
                "codatype": codatype,
                "unit": (row.get("Unit") or "").strip(),
                "idn": (row.get("IDN") or "").strip(),
                "nclicks": nc,
                "dur_bin": dur_bin,
                "gaps": gaps,
                "max_dec": max_decimal_places(raw_icis),
            })
    return rows, excluded, total


def load_s03(path: Path) -> tuple[list[dict[str, Any]], Counter[str], int]:
    verify_sha256(path, PINNED_SHA256["S03"], "S03")
    rows: list[dict[str, Any]] = []
    excluded: Counter[str] = Counter()
    total = 0
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = set(reader.fieldnames or [])
        required = {"date", "ICI1"}
        if not required <= fields:
            raise ValueError(f"S03 missing columns: {sorted(required - fields)}")
        for idx, row in enumerate(reader):
            total += 1
            raw_date = (row.get("date") or "").strip()
            if len(raw_date) != 8 or not raw_date.isdigit():
                excluded["date"] += 1
                continue
            try:
                y, m, d = int(raw_date[0:4]), int(raw_date[4:6]), int(raw_date[6:8])
                iso_date = datetime.date(y, m, d).isoformat()
            except ValueError:
                excluded["date"] += 1
                continue

            raw_icis: list[str] = []
            seen_empty = False
            malformed_gap = False
            for i in range(1, 26):
                val = (row.get(f"ICI{i}") or "").strip()
                if val == "":
                    seen_empty = True
                else:
                    if seen_empty:
                        malformed_gap = True
                        break
                    raw_icis.append(val)
            if malformed_gap:
                excluded["nclicks"] += 1
                continue
            nc = 1 + len(raw_icis)
            if not (3 <= nc <= 10):
                excluded["nclicks"] += 1
                continue

            parsed_ici = parse_ici_vector(raw_icis)
            if isinstance(parsed_ici, str):
                excluded[parsed_ici] += 1
                continue
            gaps, dur_bin = parsed_ici

            rows.append({
                "idx": idx,
                "date": iso_date,
                "nclicks": nc,
                "dur_bin": dur_bin,
                "gaps": gaps,
                "max_dec": max_decimal_places(raw_icis),
            })
    return rows, excluded, total


def build_panels(
    rows: list[dict[str, Any]],
    key_fn: Callable[[dict[str, Any]], tuple[Any, ...]],
) -> list[tuple[tuple[Any, ...], list[dict[str, Any]], list[tuple[int, int]]]]:
    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        groups[key_fn(r)].append(r)

    prepared: list[tuple[tuple[Any, ...], list[dict[str, Any]], list[tuple[int, int]]]] = []
    for key in sorted(groups):
        vals = groups[key]
        counts = Counter(r["date"] for r in vals)
        if len(counts) < 2 or not any(c >= 2 for c in counts.values()):
            continue
        k = len(vals[0]["gaps"])
        dim = max(
            range(k),
            key=lambda p: max(r["gaps"][p] for r in vals) - min(r["gaps"][p] for r in vals),
        )
        order = sorted(range(len(vals)), key=lambda i: (vals[i]["gaps"][dim], i))
        edges: list[tuple[int, int]] = []
        for at, i in enumerate(order):
            vi = vals[i]["gaps"]
            vi_dim = vi[dim]
            for nxt in range(at + 1, len(order)):
                j = order[nxt]
                vj = vals[j]["gaps"]
                if vj[dim] - vi_dim > TOL:
                    break
                if all(abs(a - b) <= TOL for a, b in zip(vi, vj)):
                    edges.append((min(i, j), max(i, j)))
        edges.sort()
        prepared.append((key, vals, edges))
    return prepared


def score_prepared(
    prepared: list[tuple[tuple[Any, ...], list[dict[str, Any]], list[tuple[int, int]]]],
    omitted_date: str | None = None,
) -> tuple[int, int, Counter[str], Counter[str], list[tuple[list[str], list[tuple[int, int]]]]]:
    hits = 0
    denom = 0
    date_denom: Counter[str] = Counter()
    date_hits: Counter[str] = Counter()
    eligible: list[tuple[list[str], list[tuple[int, int]]]] = []

    for _key, all_vals, all_edges in prepared:
        if omitted_date is None:
            dates = [r["date"] for r in all_vals]
            edges = all_edges
        else:
            old_to_new: dict[int, int] = {}
            dates = []
            for old_i, r in enumerate(all_vals):
                if r["date"] != omitted_date:
                    old_to_new[old_i] = len(dates)
                    dates.append(r["date"])
            counts = Counter(dates)
            if len(counts) < 2 or not any(c >= 2 for c in counts.values()):
                continue
            edges = [
                (old_to_new[i], old_to_new[j])
                for i, j in all_edges
                if i in old_to_new and j in old_to_new
            ]

        counts = Counter(dates)
        for d, c in counts.items():
            if c >= 2:
                pairs = c * (c - 1) // 2
                denom += pairs
                date_denom[d] += pairs
        for i, j in edges:
            if dates[i] == dates[j]:
                hits += 1
                date_hits[dates[i]] += 1
        eligible.append((dates, edges))
    return hits, denom, date_denom, date_hits, eligible


def exact_null_mean(eligible: list[tuple[list[str], list[tuple[int, int]]]]) -> float:
    expected_hits = 0.0
    denom = 0
    for dates, edges in eligible:
        counts = Counter(dates)
        n = len(dates)
        denom += sum(c * (c - 1) // 2 for c in counts.values())
        q = sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))
        expected_hits += len(edges) * q
    return expected_hits / denom if denom else math.nan


def run_permutations(
    eligible: list[tuple[list[str], list[tuple[int, int]]]],
    denom: int,
    reps: int,
    seed: int,
) -> list[float]:
    rng = random.Random(seed)
    active = [(dates, edges) for dates, edges in eligible if edges]
    out: list[float] = []
    for _ in range(reps):
        num = 0
        for dates, edges in active:
            shuffled = dates.copy()
            rng.shuffle(shuffled)
            for i, j in edges:
                if shuffled[i] == shuffled[j]:
                    num += 1
        out.append(num / denom)
    return out


def evaluate_spec(
    name: str,
    rows: list[dict[str, Any]],
    key_fn: Callable[[dict[str, Any]], tuple[Any, ...]],
    reps: int,
    seed: int,
    compute_lodo: bool = True,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    prepared = build_panels(rows, key_fn)
    retained_rows = [r for _, vals, _ in prepared for r in vals]
    retained_rows.sort(key=lambda r: r["idx"])

    hits, denom, date_denom, date_hits, eligible = score_prepared(prepared)
    qual_dates = sorted(date_denom)

    base_out: dict[str, Any] = {
        "spec": name,
        "admitted_rows": len(rows),
        "retained_rows": len(retained_rows),
        "eligible_panels": len(prepared),
        "active_panels": sum(1 for _, _, e in prepared if e),
        "candidate_near_pairs": sum(len(e) for _, _, e in prepared),
        "qualifying_dates": len(qual_dates),
        "near_pairs": hits,
        "eligible_pairs": denom,
    }

    if denom == 0 or len(qual_dates) < MIN_QUALIFYING_DATES:
        base_out["status"] = "INCONCLUSIVE"
        base_out["reason"] = (
            f"qualifying_dates={len(qual_dates)} < {MIN_QUALIFYING_DATES}"
            if len(qual_dates) < MIN_QUALIFYING_DATES
            else "eligible_pairs=0"
        )
        return base_out, retained_rows

    obs_rate = hits / denom
    ex_null = exact_null_mean(eligible)
    null = run_permutations(eligible, denom, reps, seed)
    mc_mean = statistics.fmean(null)
    mc_median = statistics.median(null)
    mc_min = min(null)
    mc_max = max(null)
    ge_count = sum(1 for x in null if x >= obs_rate)
    p_val = (1 + ge_count) / (reps + 1)
    excess_pp = 100.0 * (obs_rate - ex_null)
    mc_excess_pp = 100.0 * (obs_rate - mc_mean)

    top_date = max(qual_dates, key=lambda d: (date_hits[d], date_denom[d], d))
    top_date_hits = date_hits[top_date]
    top_date_denom = date_denom[top_date]
    top_date_share = (top_date_hits / hits) if hits > 0 else 0.0

    base_out.update({
        "status": "SCORED",
        "observed_rate": round(obs_rate, 10),
        "exact_null_mean": round(ex_null, 10),
        "excess_pp": round(excess_pp, 6),
        "mc_reps": reps,
        "mc_seed": seed,
        "mc_null_mean": round(mc_mean, 10),
        "mc_null_median": round(mc_median, 10),
        "mc_null_min": round(mc_min, 10),
        "mc_null_max": round(mc_max, 10),
        "mc_excess_pp": round(mc_excess_pp, 6),
        "mc_ge_count": ge_count,
        "p_one_sided": round(p_val, 6),
        "top_collision_date": top_date,
        "top_collision_date_hits": top_date_hits,
        "top_collision_date_denom": top_date_denom,
        "top_collision_date_share": round(top_date_share, 6),
    })

    if compute_lodo:
        lodo_excesses: list[tuple[str, float]] = []
        for d in qual_dates:
            lh, ld, _, _, le = score_prepared(prepared, omitted_date=d)
            if ld > 0:
                lm = exact_null_mean(le)
                lodo_excesses.append((d, 100.0 * ((lh / ld) - lm)))
        min_d, min_ex = min(lodo_excesses, key=lambda x: (x[1], x[0]))
        max_d, max_ex = max(lodo_excesses, key=lambda x: (x[1], x[0]))
        base_out.update({
            "min_lodo_excess_pp": round(min_ex, 6),
            "min_lodo_date": min_d,
            "max_lodo_excess_pp": round(max_ex, 6),
            "max_lodo_date": max_d,
            "lodo_all_positive": bool(min_ex > 0.0),
        })

    return base_out, retained_rows


def precision_summary(rows: list[dict[str, Any]]) -> dict[str, int]:
    c = Counter(r["max_dec"] for r in rows)
    return {str(k): c[k] for k in sorted(c)}


def audit_s782m_duplicates(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Post-hoc (added after scoring) inventory of exact and <=0.25 ms same-date duplicates in S782M."""
    by_date_vec: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by_date_vec[(r["date"], r["nclicks"], tuple(r["gaps"]))].append(r)

    exact_by_date: Counter[str] = Counter()
    exact_locs: Counter[str] = Counter()
    exact_pairs: list[dict[str, Any]] = []
    exact_extra_rows = 0
    for key in sorted(by_date_vec):
        grp = sorted(by_date_vec[key], key=lambda x: x["idx"])
        if len(grp) > 1:
            extra = len(grp) - 1
            exact_extra_rows += extra
            exact_by_date[grp[0]["date"]] += extra
            for r in grp[1:]:
                exact_locs[r["loc"]] += 1
            exact_pairs.append({
                "date": grp[0]["date"],
                "loc": grp[0]["loc"],
                "codatype": grp[0]["codatype"],
                "nclicks": grp[0]["nclicks"],
                "codanums": [r["codanum"] for r in grp],
            })

    by_date_nc: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by_date_nc[(r["date"], r["nclicks"])].append(r)

    eps_015 = Decimal("0.00015")
    eps_025 = Decimal("0.00025")
    near_015_pairs: list[dict[str, Any]] = []
    near_025_pairs: list[dict[str, Any]] = []
    for key in sorted(by_date_nc):
        grp = sorted(by_date_nc[key], key=lambda x: x["idx"])
        for i in range(len(grp)):
            vi = grp[i]["gaps"]
            for j in range(i + 1, len(grp)):
                vj = grp[j]["gaps"]
                md = max(abs(a - b) for a, b in zip(vi, vj))
                if Decimal(0) < md <= eps_025:
                    entry = {
                        "date": grp[i]["date"],
                        "loc": grp[i]["loc"],
                        "codatype": grp[i]["codatype"],
                        "nclicks": grp[i]["nclicks"],
                        "codanums": [grp[i]["codanum"], grp[j]["codanum"]],
                        "max_diff_ms": round(float(md * Decimal("1000")), 4),
                    }
                    near_025_pairs.append(entry)
                    if md <= eps_015:
                        near_015_pairs.append(entry)

    return {
        "exact_duplicate_rows": exact_extra_rows,
        "exact_duplicate_groups": len(exact_pairs),
        "all_exact_duplicates_balearic": set(exact_locs.keys()) == {"BAL"},
        "exact_duplicates_by_loc": dict(sorted(exact_locs.items())),
        "exact_duplicates_by_date": dict(sorted(exact_by_date.items())),
        "exact_duplicate_pairs": exact_pairs,
        "nonzero_within_0.15ms_pairs_count": len(near_015_pairs),
        "nonzero_within_0.25ms_pairs_count": len(near_025_pairs),
        "nonzero_within_0.25ms_pairs": near_025_pairs,
    }


def dedup_within_panel_date(
    rows: list[dict[str, Any]],
    key_fn: Callable[[dict[str, Any]], tuple[Any, ...]],
    eps: Decimal,
) -> tuple[list[dict[str, Any]], int]:
    """Post-hoc (added after scoring) greedy deduplication within each (date, panel_key) in file order."""
    buckets: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        buckets[(r["date"], key_fn(r))].append(r)

    kept: list[dict[str, Any]] = []
    removed = 0
    for bkey in sorted(buckets):
        grp = sorted(buckets[bkey], key=lambda x: x["idx"])
        chosen: list[dict[str, Any]] = []
        for r in grp:
            if any(all(abs(a - b) <= eps for a, b in zip(r["gaps"], c["gaps"])) for c in chosen):
                removed += 1
            else:
                chosen.append(r)
        kept.extend(chosen)
    kept.sort(key=lambda x: x["idx"])
    return kept, removed


def compute_distance_profile(
    rows: list[dict[str, Any]],
    key_fn: Callable[[dict[str, Any]], tuple[Any, ...]],
    thresholds_ms: list[str],
) -> dict[str, Any]:
    """Post-hoc (added after scoring) multi-threshold L-infinity distance profile without duration bin."""
    thresh_sec = [(t, Decimal(t) / Decimal("1000")) for t in thresholds_ms]
    max_tol = thresh_sec[-1][1]

    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        groups[key_fn(r)].append(r)

    obs: dict[str, int] = {t: 0 for t in thresholds_ms}
    exp: dict[str, float] = {t: 0.0 for t in thresholds_ms}
    eligible_panels = 0
    eligible_pairs = 0
    retained_rows = 0

    for key in sorted(groups):
        vals = groups[key]
        counts = Counter(r["date"] for r in vals)
        if len(counts) < 2 or not any(c >= 2 for c in counts.values()):
            continue
        eligible_panels += 1
        retained_rows += len(vals)
        n = len(vals)
        eligible_pairs += sum(c * (c - 1) // 2 for c in counts.values())
        q = sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))

        k = len(vals[0]["gaps"])
        dim = max(
            range(k),
            key=lambda p: max(r["gaps"][p] for r in vals) - min(r["gaps"][p] for r in vals),
        )
        order = sorted(range(n), key=lambda i: (vals[i]["gaps"][dim], i))
        cand_panel: dict[str, int] = {t: 0 for t in thresholds_ms}
        for at, i in enumerate(order):
            vi = vals[i]["gaps"]
            vi_dim = vi[dim]
            di = vals[i]["date"]
            for nxt in range(at + 1, n):
                j = order[nxt]
                vj = vals[j]["gaps"]
                if vj[dim] - vi_dim > max_tol:
                    break
                md = max(abs(a - b) for a, b in zip(vi, vj))
                if md <= max_tol:
                    same_d = di == vals[j]["date"]
                    for t_str, t_s in thresh_sec:
                        if md <= t_s:
                            cand_panel[t_str] += 1
                            if same_d:
                                obs[t_str] += 1
        for t_str in thresholds_ms:
            exp[t_str] += cand_panel[t_str] * q

    profile_rows: dict[str, Any] = {}
    for t_str in thresholds_ms:
        e_val = exp[t_str]
        o_val = obs[t_str]
        profile_rows[t_str] = {
            "observed": o_val,
            "expected": round(e_val, 6),
            "obs_over_exp": round(o_val / e_val, 6) if e_val > 0 else None,
        }

    return {
        "admitted_rows": len(rows),
        "retained_rows": retained_rows,
        "eligible_panels": eligible_panels,
        "eligible_pairs": eligible_pairs,
        "thresholds": profile_rows,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Score T8 cross-ocean near-collision replication.")
    ap.add_argument("--s782m", type=Path, required=True)
    ap.add_argument("--s01", type=Path, required=True)
    ap.add_argument("--s03", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--permutations", type=int, default=DEFAULT_REPS)
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = ap.parse_args()

    if args.permutations != DEFAULT_REPS or args.seed != DEFAULT_SEED:
        ap.error(f"frozen plan requires --permutations {DEFAULT_REPS} --seed {DEFAULT_SEED}")

    s782m_rows, s782m_excl, s782m_total = load_s782m(args.s782m)
    s01_rows, s01_excl, s01_total = load_s01(args.s01)
    s03_rows, s03_excl, s03_total = load_s03(args.s03)

    specs: dict[str, Any] = {}
    matched: dict[str, Any] = {}

    # S782M key functions
    k_s782m_base = lambda r: (r["codatype"], r["nclicks"], r["dur_bin"])
    k_s782m_loc = lambda r: (r["codatype"], r["nclicks"], r["dur_bin"], r["loc"])
    k_s782m_loc_unit = lambda r: (r["codatype"], r["nclicks"], r["dur_bin"], r["loc"], r["socunit"])
    k_s782m_unit = lambda r: (r["codatype"], r["nclicks"], r["dur_bin"], r["socunit"])

    s782m_loc_valid = [r for r in s782m_rows if r["loc"].lower() not in BAD_LABELS]
    s782m_clean = [r for r in s782m_rows if r["codacontam"] == "clean"]
    s782m_clean_loc = [r for r in s782m_clean if r["loc"].lower() not in BAD_LABELS]
    s782m_contam = [r for r in s782m_rows if r["codacontam"] == "contam"]
    s782m_hel = [r for r in s782m_rows if r["socunit"].lower() not in BAD_LABELS]

    specs["S782M_BASE"], _ = evaluate_spec("S782M_BASE", s782m_rows, k_s782m_base, args.permutations, args.seed, True)
    specs["S782M_PLUS_LOC"], ret_s782m_loc = evaluate_spec("S782M_PLUS_LOC", s782m_loc_valid, k_s782m_loc, args.permutations, args.seed, True)
    specs["S782M_PLUS_LOC_UNIT"], ret_s782m_loc_unit = evaluate_spec("S782M_PLUS_LOC_UNIT", s782m_loc_valid, k_s782m_loc_unit, args.permutations, args.seed, True)
    specs["S782M_CLEAN_BASE"], _ = evaluate_spec("S782M_CLEAN_BASE", s782m_clean, k_s782m_base, args.permutations, args.seed, True)
    specs["S782M_CLEAN_PLUS_LOC"], _ = evaluate_spec("S782M_CLEAN_PLUS_LOC", s782m_clean_loc, k_s782m_loc, args.permutations, args.seed, True)
    specs["S782M_CLEAN_PLUS_LOC_UNIT"], _ = evaluate_spec("S782M_CLEAN_PLUS_LOC_UNIT", s782m_clean_loc, k_s782m_loc_unit, args.permutations, args.seed, True)
    specs["S782M_CONTAM_BASE"], _ = evaluate_spec("S782M_CONTAM_BASE", s782m_contam, k_s782m_base, args.permutations, args.seed, True)

    # S782M matched-sample nesting audits
    m_loc_merged_base, _ = evaluate_spec("S782M_MATCHED_LOC_MERGED_BASE", ret_s782m_loc, k_s782m_base, args.permutations, args.seed, False)
    matched["S782M_MATCHED_LOC"] = {
        "fine": specs["S782M_PLUS_LOC"],
        "merged_base": m_loc_merged_base,
        "same_pair_set": (
            specs["S782M_PLUS_LOC"]["eligible_pairs"] == m_loc_merged_base["eligible_pairs"]
            and specs["S782M_PLUS_LOC"]["near_pairs"] == m_loc_merged_base["near_pairs"]
        ),
    }

    m_lu_merged_loc, _ = evaluate_spec("S782M_MATCHED_LOC_UNIT_MERGED_LOC", ret_s782m_loc_unit, k_s782m_loc, args.permutations, args.seed, False)
    m_lu_merged_base, _ = evaluate_spec("S782M_MATCHED_LOC_UNIT_MERGED_BASE", ret_s782m_loc_unit, k_s782m_base, args.permutations, args.seed, False)
    matched["S782M_MATCHED_LOC_UNIT"] = {
        "fine": specs["S782M_PLUS_LOC_UNIT"],
        "merged_loc": m_lu_merged_loc,
        "merged_base": m_lu_merged_base,
        "same_pair_set_vs_loc": (
            specs["S782M_PLUS_LOC_UNIT"]["eligible_pairs"] == m_lu_merged_loc["eligible_pairs"]
            and specs["S782M_PLUS_LOC_UNIT"]["near_pairs"] == m_lu_merged_loc["near_pairs"]
        ),
        "same_pair_set_vs_base": (
            specs["S782M_PLUS_LOC_UNIT"]["eligible_pairs"] == m_lu_merged_base["eligible_pairs"]
            and specs["S782M_PLUS_LOC_UNIT"]["near_pairs"] == m_lu_merged_base["near_pairs"]
        ),
    }

    hel_unit_res, ret_hel_unit = evaluate_spec("S782M_HEL_UNIT", s782m_hel, k_s782m_unit, args.permutations, args.seed, True)
    hel_merged_base, _ = evaluate_spec("S782M_HEL_MERGED_BASE", ret_hel_unit, k_s782m_base, args.permutations, args.seed, False)
    matched["S782M_HEL_UNIT"] = {
        "fine": hel_unit_res,
        "merged_base": hel_merged_base,
        "same_pair_set": (
            hel_unit_res["eligible_pairs"] == hel_merged_base["eligible_pairs"]
            and hel_unit_res["near_pairs"] == hel_merged_base["near_pairs"]
        ),
    }

    # S01 key functions
    k_s01_base = lambda r: (r["clan"], r["codatype"], r["nclicks"], r["dur_bin"])
    k_s01_unit = lambda r: (r["clan"], r["codatype"], r["nclicks"], r["dur_bin"], r["unit"])
    k_s01_unit_idn = lambda r: (r["clan"], r["codatype"], r["nclicks"], r["dur_bin"], r["unit"], r["idn"])

    s01_unit_valid = [r for r in s01_rows if r["unit"].lower() not in BAD_LABELS]
    s01_idn_valid = [r for r in s01_unit_valid if r["idn"] != ""]
    s01_known_idn = [r for r in s01_idn_valid if r["idn"] != "0"]

    specs["S01_BASE"], _ = evaluate_spec("S01_BASE", s01_rows, k_s01_base, args.permutations, args.seed, True)
    specs["S01_PLUS_UNIT"], ret_s01_unit = evaluate_spec("S01_PLUS_UNIT", s01_unit_valid, k_s01_unit, args.permutations, args.seed, True)
    specs["S01_PLUS_UNIT_IDN"], ret_s01_unit_idn = evaluate_spec("S01_PLUS_UNIT_IDN", s01_idn_valid, k_s01_unit_idn, args.permutations, args.seed, True)

    m_s01_unit_base, _ = evaluate_spec("S01_MATCHED_UNIT_MERGED_BASE", ret_s01_unit, k_s01_base, args.permutations, args.seed, False)
    matched["S01_MATCHED_UNIT"] = {
        "fine": specs["S01_PLUS_UNIT"],
        "merged_base": m_s01_unit_base,
        "same_pair_set": (
            specs["S01_PLUS_UNIT"]["eligible_pairs"] == m_s01_unit_base["eligible_pairs"]
            and specs["S01_PLUS_UNIT"]["near_pairs"] == m_s01_unit_base["near_pairs"]
        ),
    }

    m_s01_ui_unit, _ = evaluate_spec("S01_MATCHED_UNIT_IDN_MERGED_UNIT", ret_s01_unit_idn, k_s01_unit, args.permutations, args.seed, False)
    m_s01_ui_base, _ = evaluate_spec("S01_MATCHED_UNIT_IDN_MERGED_BASE", ret_s01_unit_idn, k_s01_base, args.permutations, args.seed, False)
    matched["S01_MATCHED_UNIT_IDN"] = {
        "fine": specs["S01_PLUS_UNIT_IDN"],
        "merged_unit": m_s01_ui_unit,
        "merged_base": m_s01_ui_base,
        "same_pair_set_vs_unit": (
            specs["S01_PLUS_UNIT_IDN"]["eligible_pairs"] == m_s01_ui_unit["eligible_pairs"]
            and specs["S01_PLUS_UNIT_IDN"]["near_pairs"] == m_s01_ui_unit["near_pairs"]
        ),
        "same_pair_set_vs_base": (
            specs["S01_PLUS_UNIT_IDN"]["eligible_pairs"] == m_s01_ui_base["eligible_pairs"]
            and specs["S01_PLUS_UNIT_IDN"]["near_pairs"] == m_s01_ui_base["near_pairs"]
        ),
    }

    s01_known_res, ret_s01_known = evaluate_spec("S01_KNOWN_IDN_UNIT_IDN", s01_known_idn, k_s01_unit_idn, args.permutations, args.seed, True)
    s01_known_merged_unit, _ = evaluate_spec("S01_KNOWN_IDN_MERGED_UNIT", ret_s01_known, k_s01_unit, args.permutations, args.seed, False)
    s01_known_merged_base, _ = evaluate_spec("S01_KNOWN_IDN_MERGED_BASE", ret_s01_known, k_s01_base, args.permutations, args.seed, False)
    matched["S01_KNOWN_IDN"] = {
        "fine": s01_known_res,
        "merged_unit": s01_known_merged_unit,
        "merged_base": s01_known_merged_base,
        "same_pair_set_vs_unit": (
            s01_known_res["eligible_pairs"] == s01_known_merged_unit["eligible_pairs"]
            and s01_known_res["near_pairs"] == s01_known_merged_unit["near_pairs"]
        ),
        "same_pair_set_vs_base": (
            s01_known_res["eligible_pairs"] == s01_known_merged_base["eligible_pairs"]
            and s01_known_res["near_pairs"] == s01_known_merged_base["near_pairs"]
        ),
    }

    # S03
    k_s03_base = lambda r: (r["nclicks"], r["dur_bin"])
    specs["S03_BASE"], _ = evaluate_spec("S03_BASE", s03_rows, k_s03_base, args.permutations, args.seed, True)

    # Post-hoc sensitivity: S01 with both DD/MM/YYYY and hyphenated DD-MM-YYYY (2014-2016)
    s01_all_rows, s01_all_excl, _ = load_s01(args.s01, allow_hyphen=True)
    s01_all_u = [r for r in s01_all_rows if r["unit"].lower() not in BAD_LABELS]
    s01_all_ui = [r for r in s01_all_u if r["idn"] != ""]
    post_hoc: dict[str, Any] = {
        "note": "Post-hoc S01 sensitivity accepting both DD/MM/YYYY (2005-2012) and hyphenated DD-MM-YYYY (2014-2016, 1,922 rows excluded by frozen slash-only parser).",
        "s01_all_dates_admitted_rows": len(s01_all_rows),
        "s01_all_dates_excluded": dict(sorted(s01_all_excl.items())),
    }
    post_hoc["S01_ALL_DATES_BASE"], _ = evaluate_spec("S01_ALL_DATES_BASE", s01_all_rows, k_s01_base, args.permutations, args.seed, True)
    post_hoc["S01_ALL_DATES_PLUS_UNIT"], _ = evaluate_spec("S01_ALL_DATES_PLUS_UNIT", s01_all_u, k_s01_unit, args.permutations, args.seed, True)
    post_hoc["S01_ALL_DATES_PLUS_UNIT_IDN"], _ = evaluate_spec("S01_ALL_DATES_PLUS_UNIT_IDN", s01_all_ui, k_s01_unit_idn, args.permutations, args.seed, True)

    # Post-hoc duplicate & multi-threshold distance-profile audits (added after scoring)
    dedup_specs = [
        ("S782M_BASE", s782m_rows, k_s782m_base),
        ("S782M_PLUS_LOC", s782m_loc_valid, k_s782m_loc),
        ("S782M_PLUS_LOC_UNIT", s782m_loc_valid, k_s782m_loc_unit),
        ("S01_BASE", s01_rows, k_s01_base),
        ("S01_PLUS_UNIT_IDN", s01_idn_valid, k_s01_unit_idn),
    ]
    dedup_results: dict[str, dict[str, Any]] = {}
    for mode_name, eps in (
        ("equal_rows_once", Decimal("0")),
        ("within_0.25ms_once", Decimal("0.00025")),
    ):
        mode_map: dict[str, Any] = {}
        for sname, srows, kfn in dedup_specs:
            kept, removed = dedup_within_panel_date(srows, kfn, eps)
            res, _ = evaluate_spec(f"{sname}_{mode_name.upper()}", kept, kfn, args.permutations, args.seed, True)
            res["rows_removed"] = removed
            mode_map[sname] = res
        dedup_results[mode_name] = mode_map

    profile_thresholds = ["0.25", "1", "2", "4", "8", "16", "24"]
    k_s782m_nobin = lambda r: (r["codatype"], r["nclicks"])
    k_s782m_nobin_lu = lambda r: (r["codatype"], r["nclicks"], r["loc"], r["socunit"])
    k_s01_nobin = lambda r: (r["clan"], r["codatype"], r["nclicks"])
    k_s01_nobin_ui = lambda r: (r["clan"], r["codatype"], r["nclicks"], r["unit"], r["idn"])

    distance_profile = {
        "note": "Added after scoring. Multi-threshold L-infinity distance profile without the 10 ms duration bin; observed same-date pair counts vs exact panel-wise permutation expectation.",
        "thresholds_ms": [float(t) if "." in t else int(t) for t in profile_thresholds],
        "S782M_FORM_CLICKS": compute_distance_profile(s782m_rows, k_s782m_nobin, profile_thresholds),
        "S782M_PLUS_LOC_UNIT": compute_distance_profile(s782m_loc_valid, k_s782m_nobin_lu, profile_thresholds),
        "S01_FORM_CLICKS": compute_distance_profile(s01_rows, k_s01_nobin, profile_thresholds),
        "S01_PLUS_UNIT_IDN": compute_distance_profile(s01_idn_valid, k_s01_nobin_ui, profile_thresholds),
    }

    posthoc_audits: dict[str, Any] = {
        "label": "added after scoring",
        "note": "Post-hoc duplicate-row and multi-threshold distance-profile audits added after scoring in response to scientific review; frozen primary counts are unchanged.",
        "s782m_duplicate_inventory": audit_s782m_duplicates(s782m_rows),
        "dedup": dedup_results,
        "distance_profile": distance_profile,
    }

    # Pre-registered verdict evaluation
    def replicates_base(res: dict[str, Any]) -> bool:
        return (
            res.get("status") == "SCORED"
            and res["excess_pp"] > 0.0
            and res["p_one_sided"] <= 0.01
            and bool(res.get("lodo_all_positive"))
        )

    def has_robust_residual(res: dict[str, Any]) -> bool:
        return (
            res.get("status") == "SCORED"
            and res["excess_pp"] > 0.0
            and res["p_one_sided"] <= 0.01
            and bool(res.get("lodo_all_positive"))
        )

    base_rep = {
        "S782M": replicates_base(specs["S782M_BASE"]),
        "S01": replicates_base(specs["S01_BASE"]),
        "S03": replicates_base(specs["S03_BASE"]),
    }
    n_rep = sum(base_rep.values())
    finest_residual = {
        "S782M_PLUS_LOC_UNIT": has_robust_residual(specs["S782M_PLUS_LOC_UNIT"]),
        "S01_PLUS_UNIT_IDN": has_robust_residual(specs["S01_PLUS_UNIT_IDN"]),
    }

    if n_rep == 0:
        verdict = "FAILED_REPLICATION"
        destination = "theories/failed/near-collision-cross-ocean.md"
    elif n_rep == 1:
        verdict = "PARTIAL_REPLICATION"
        destination = "theories/current/near-collision-cross-ocean.md"
    else:
        if any(finest_residual.values()):
            verdict = "REPLICATED_WITH_RESIDUAL"
        else:
            verdict = "REPLICATED_CONFOUNDED_BY_STRUCTURE"
        destination = "theories/current/near-collision-cross-ocean.md"

    output = {
        "experiment": "near-collision-cross-ocean",
        "frozen_plan_commit": "ab9c4918989fdfcffd43692aea30d887cb82c60f",
        "parameters": {
            "tolerance_sec": str(TOL),
            "min_gap_sec": str(MIN_GAP),
            "duration_bin_sec": str(CENTISECOND),
            "nclicks_range": [3, 10],
            "permutations": args.permutations,
            "seed": args.seed,
            "min_qualifying_dates": MIN_QUALIFYING_DATES,
        },
        "inputs": {
            "S782M": {
                "filename": args.s782m.name,
                "sha256": PINNED_SHA256["S782M"],
                "total_rows": s782m_total,
                "admitted_rows": len(s782m_rows),
                "excluded": dict(sorted(s782m_excl.items())),
                "max_decimal_places": precision_summary(s782m_rows),
            },
            "S01": {
                "filename": args.s01.name,
                "sha256": PINNED_SHA256["S01"],
                "total_rows": s01_total,
                "admitted_rows": len(s01_rows),
                "excluded": dict(sorted(s01_excl.items())),
                "max_decimal_places": precision_summary(s01_rows),
            },
            "S03": {
                "filename": args.s03.name,
                "sha256": PINNED_SHA256["S03"],
                "total_rows": s03_total,
                "admitted_rows": len(s03_rows),
                "excluded": dict(sorted(s03_excl.items())),
                "max_decimal_places": precision_summary(s03_rows),
            },
        },
        "specs": specs,
        "matched_audits": matched,
        "post_hoc_sensitivities": post_hoc,
        "posthoc": posthoc_audits,
        "verdict_summary": {
            "base_replications": base_rep,
            "replicated_count": n_rep,
            "finest_conditioning_residuals": finest_residual,
            "verdict": verdict,
            "destination": destination,
        },
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(output, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(f"VERDICT: {verdict} ({n_rep}/3 base replications) -> {destination}")
    for k, v in specs.items():
        if v["status"] == "SCORED":
            print(
                f"  {k:26s}: {v['near_pairs']:5d}/{v['eligible_pairs']:6d} "
                f"({100*v['observed_rate']:6.3f}% vs {100*v['exact_null_mean']:6.3f}% exact null, "
                f"excess={v['excess_pp']:+7.3f} pp, p={v['p_one_sided']:.3f}, "
                f"lodo=[{v['min_lodo_excess_pp']:+.3f}, {v['max_lodo_excess_pp']:+.3f}])"
            )
        else:
            print(f"  {k:26s}: INCONCLUSIVE ({v['reason']}, hits={v['near_pairs']}, denom={v['eligible_pairs']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
