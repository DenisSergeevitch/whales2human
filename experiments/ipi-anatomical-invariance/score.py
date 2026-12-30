#!/usr/bin/env python3
"""Pre-registered scoring script: Within-(Name, Date) anatomical invariance of
coda mean IPI in S19A (dswp-2014-2016-retagged-maor-2025.csv).

Standard library only (Python 3.11+).
Frozen plan: experiments/ipi-anatomical-invariance/plan.md (commit 9711f58c0b).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import math
import os
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

EXPECTED_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
FROZEN_PLAN_COMMIT = "9711f58c0b"

HEBREW_MONTHS = {
    "מרץ": "03",
    "מאי": "05",
}

IPI_SENTINEL = 65535.0
IPI_MIN_MS = 0.5
IPI_MAX_MS = 15.0
ICI_MIN_S = 0.005
ICI_MAX_S = 5.0
MIN_CLICKS = 3
MIN_VALID_IPI = 3
SINGLE_TAG_TSTO_TOL_S = 0.05
SINGLE_TAG_ICI_TOL_S = 0.005
SINGLE_TAG_DUR_TOL_S = 0.020

B_PERM = 1999
B_BOOT = 1999
SEED_PERM_T1 = 202612281
SEED_PERM_T2 = 202612282
SEED_PERM_T3 = 202612283
SEED_BOOT = 202612284

THRESH_T1_BETA = 0.005
THRESH_T2_BETA = 0.020
THRESH_T3_R2_ADJ = 0.020
ALPHA_DETECT = 0.01
ALPHA_BORDERLINE = 0.05
SURVIVAL_FRAC = 0.50


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_data_path(data_arg: str | None, data_dir_arg: str | None) -> Path:
    candidates: list[Path] = []
    if data_arg:
        candidates.append(Path(data_arg))
    if data_dir_arg:
        d = Path(data_dir_arg)
        candidates.append(d / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv")
        candidates.append(d / "dswp-2014-2016-retagged-maor-2025.csv")
    env_csv = os.environ.get("WHALES_S19A_CSV")
    if env_csv:
        candidates.append(Path(env_csv))
    env_dir = os.environ.get("WHALES_DATA_DIR")
    if env_dir:
        d = Path(env_dir)
        candidates.append(d / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv")
        candidates.append(d / "dswp-2014-2016-retagged-maor-2025.csv")
    root = repo_root()
    for parent in (root.parent, root.parent.parent):
        candidates.append(parent / "whales2human-inputs" / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv")
    for c in candidates:
        if c.is_file():
            return c
    raise FileNotFoundError(
        "Could not locate S19A CSV (dswp-2014-2016-retagged-maor-2025.csv). "
        "Pass --data PATH, --data-dir DIR, or set WHALES_S19A_CSV."
    )


def parse_iso_date(raw: str) -> str:
    s = raw.strip()
    for heb, num in HEBREW_MONTHS.items():
        s = s.replace(heb, num)
    parts = s.split("-")
    if len(parts) != 3:
        raise ValueError(f"Unrecognized Date format: {raw!r}")
    dd, mm, yyyy = parts
    if not (dd.isdigit() and mm.isdigit() and yyyy.isdigit()):
        raise ValueError(f"Non-numeric Date component after Hebrew mapping: {raw!r} -> {s!r}")
    d_i, m_i, y_i = int(dd), int(mm), int(yyyy)
    if not (1 <= d_i <= 31 and 1 <= m_i <= 12 and 2000 <= y_i <= 2030):
        raise ValueError(f"Out-of-range Date: {raw!r}")
    return f"{y_i:04d}-{m_i:02d}-{d_i:02d}"


def parse_float(raw: str | None) -> float | None:
    if raw is None:
        return None
    s = raw.strip()
    if not s:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def parse_focal(raw: str | None) -> int | None:
    if raw is None:
        return None
    s = raw.strip()
    if s in ("1", "1.0"):
        return 1
    if s in ("0", "0.0"):
        return 0
    return None


def parse_overlap_flag(raw: str | None) -> bool:
    if raw is None:
        return False
    return raw.strip().lower() not in {"", "[]", "nan", "none"}


def parse_coda_type(raw: str | None) -> str | None:
    if raw is None:
        return None
    s = raw.strip()
    if not s or s.lower() in {"na", "nan", "none"}:
        return None
    return s


def load_coda_pairs_s19a(pairs_csv: Path) -> tuple[set[int], list[tuple[int, int]]]:
    drop_lines: set[int] = set()
    pair_list: list[tuple[int, int]] = []
    with pairs_csv.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r.get("table") != "S19A":
                continue
            l1 = int(r["line"])
            l2 = int(r["other_line"])
            ct = int(r["click_twice"]) if r.get("click_twice", "").strip() else 0
            drop_lines.add(ct if ct else max(l1, l2))
            pair_list.append((l1, l2))
    return drop_lines, pair_list


def load_s06_end_cutoffs(s06_path: Path) -> dict[str, float]:
    spec = importlib.util.spec_from_file_location("_s06_cutoffs", s06_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load s06 module from {s06_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return {str(k): float(v) for k, v in mod.END.items()}


def map_s19a_tag_to_s06(tag: str, date_iso: str) -> str:
    if tag.startswith("sw") and "_" not in tag and len(date_iso) >= 4:
        return f"sw{date_iso[2:4]}_{tag[2:]}"
    return tag


def apply_attachment_screen(
    dedup_rows: list[dict[str, Any]],
    s06_end_cutoffs: dict[str, float],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    kept: list[dict[str, Any]] = []
    triggered: dict[str, dict[str, Any]] = {}
    for r in dedup_rows:
        s06_key = map_s19a_tag_to_s06(r["tag"], r["date"])
        cutoff = s06_end_cutoffs.get(s06_key)
        if cutoff is not None and r["tsto"] is not None and r["tsto"] >= cutoff:
            entry = triggered.setdefault(
                s06_key,
                {
                    "s19a_tag": r["tag"],
                    "cutoff_s": cutoff,
                    "excluded_dedup_total": 0,
                    "excluded_focal1": 0,
                    "excluded_focal0": 0,
                    "excluded_focal1_lines": [],
                },
            )
            entry["excluded_dedup_total"] += 1
            if r["focal"] == 1:
                entry["excluded_focal1"] += 1
                entry["excluded_focal1_lines"].append(r["line"])
            elif r["focal"] == 0:
                entry["excluded_focal0"] += 1
            continue
        kept.append(r)
    for entry in triggered.values():
        entry["excluded_focal1_lines"].sort()
    return kept, {k: triggered[k] for k in sorted(triggered)}


def linear_quantile(sorted_vals: list[float], q: float) -> float:
    m = len(sorted_vals)
    if m == 0:
        return float("nan")
    if m == 1:
        return sorted_vals[0]
    pos = q * (m - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def load_and_clean(data_path: Path, pairs_path: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    actual_sha = sha256_file(data_path)
    if actual_sha != EXPECTED_SHA256:
        raise ValueError(f"SHA-256 mismatch: expected {EXPECTED_SHA256}, got {actual_sha}")

    cross_tag_drop, pair_list = load_coda_pairs_s19a(pairs_path)

    raw_rows: list[dict[str, Any]] = []
    focal_by_line: dict[int, int | None] = {}
    sentinels_stripped_all = 0

    with data_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for line_no, r in enumerate(reader, start=2):
            focal = parse_focal(r.get("Focal"))
            focal_by_line[line_no] = focal
            n_clicks_f = parse_float(r.get("nClicks"))
            n_clicks = int(n_clicks_f) if n_clicks_f is not None else 0
            tsto = parse_float(r.get("TsTo"))
            dur = parse_float(r.get("Duration"))
            date_iso = parse_iso_date(r["Date"])
            tag = (r.get("Tag") or "").strip()
            name = (r.get("Name") or "").strip()
            ctype = parse_coda_type(r.get("guy_coda_type"))
            is_ov = parse_overlap_flag(r.get("overlap_pair"))
            is_rev_ov = parse_overlap_flag(r.get("reverse_overlap_pair"))

            # Extract valid ICIs for single-tag duplicate check
            icis: list[float | None] = []
            for k in range(1, min(max(n_clicks - 1, 0), 40) + 1):
                v = parse_float(r.get(f"ICI{k}"))
                if v is not None and ICI_MIN_S <= v <= ICI_MAX_S:
                    icis.append(v)
                else:
                    icis.append(None)

            # Extract valid IPIs, stripping 65535.0 sentinels
            ipis: list[float] = []
            row_sentinels = 0
            for k in range(1, min(max(n_clicks, 0), 40) + 1):
                v = parse_float(r.get(f"IPI{k}"))
                if v is None:
                    continue
                if abs(v - IPI_SENTINEL) < 1e-6:
                    row_sentinels += 1
                    sentinels_stripped_all += 1
                    continue
                if IPI_MIN_MS <= v <= IPI_MAX_MS:
                    ipis.append(v)

            raw_rows.append({
                "line": line_no,
                "tag": tag,
                "date": date_iso,
                "name": name,
                "focal": focal,
                "n_clicks": n_clicks,
                "tsto": tsto,
                "duration": dur,
                "ln_dur": math.log(dur) if (dur is not None and dur > 0.0) else None,
                "coda_type": ctype,
                "is_overlap": is_ov,
                "is_any_overlap": is_ov or is_rev_ov,
                "icis": icis,
                "n_valid_ipi": len(ipis),
                "n_sentinels": row_sentinels,
                "mean_ipi": (sum(ipis) / len(ipis)) if ipis else None,
                "median_ipi": statistics.median(ipis) if ipis else None,
            })

    # Dual-focal pair lines (both sides Focal == 1)
    dual_focal_lines: set[int] = set()
    n_dual_focal_pairs = 0
    for l1, l2 in pair_list:
        if focal_by_line.get(l1) == 1 and focal_by_line.get(l2) == 1:
            dual_focal_lines.add(l1)
            dual_focal_lines.add(l2)
            n_dual_focal_pairs += 1

    # Step 1: Cross-tag deduplication via tools/coda-pairs.csv
    after_cross = [r for r in raw_rows if r["line"] not in cross_tag_drop]
    n_dropped_cross = len(raw_rows) - len(after_cross)

    # Step 2: Single-tag duplicate check
    by_tag: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in after_cross:
        by_tag[r["tag"]].append(r)

    single_tag_drop: set[int] = set()
    for tag, trows in by_tag.items():
        trows_sorted = sorted(
            trows,
            key=lambda x: (x["tsto"] if x["tsto"] is not None else float("inf"), x["line"]),
        )
        kept: list[dict[str, Any]] = []
        for row in trows_sorted:
            is_dup = False
            if row["tsto"] is not None:
                for prev in reversed(kept):
                    if prev["tsto"] is None:
                        continue
                    if row["tsto"] - prev["tsto"] > SINGLE_TAG_TSTO_TOL_S:
                        break
                    if prev["n_clicks"] != row["n_clicks"]:
                        continue
                    shared_icis = [
                        (a, b)
                        for a, b in zip(prev["icis"], row["icis"])
                        if a is not None and b is not None
                    ]
                    ici_match = len(shared_icis) >= 2 and all(
                        abs(a - b) <= SINGLE_TAG_ICI_TOL_S for a, b in shared_icis
                    )
                    dur_match = (
                        prev["duration"] is not None
                        and row["duration"] is not None
                        and abs(prev["duration"] - row["duration"]) <= SINGLE_TAG_DUR_TOL_S
                    )
                    if ici_match or dur_match:
                        is_dup = True
                        break
            if is_dup:
                single_tag_drop.add(row["line"])
            else:
                kept.append(row)

    dedup_rows = [r for r in after_cross if r["line"] not in single_tag_drop]
    for r in dedup_rows:
        r["in_dual_focal_pair"] = r["line"] in dual_focal_lines

    funnel = {
        "sha256": actual_sha,
        "raw_rows": len(raw_rows),
        "cross_tag_pairs_in_list": len(pair_list),
        "dropped_cross_tag_coda_pairs": n_dropped_cross,
        "dropped_single_tag_duplicates": len(single_tag_drop),
        "after_dedup_rows": len(dedup_rows),
        "dual_focal_pairs_in_list": n_dual_focal_pairs,
        "sentinels_65535_stripped_raw": sentinels_stripped_all,
        "sentinels_65535_stripped_dedup": sum(r["n_sentinels"] for r in dedup_rows),
    }
    return dedup_rows, funnel


def filter_arm(
    dedup_rows: list[dict[str, Any]],
    *,
    focal_val: int,
    require_named: bool,
    exclude_overlap: bool = False,
    exclude_any_overlap: bool = False,
    exclude_dual_focal: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    counts = {
        "input_dedup": len(dedup_rows),
        "focal_match": 0,
        "excluded_unid_or_empty_name": 0,
        "excluded_overlap": 0,
        "excluded_dual_focal": 0,
        "excluded_clicks_or_ipi": 0,
        "excluded_duration": 0,
        "excluded_singleton_stratum": 0,
        "eligible_codas": 0,
    }
    stage: list[dict[str, Any]] = []
    for r in dedup_rows:
        if r["focal"] != focal_val:
            continue
        counts["focal_match"] += 1
        if require_named:
            if not r["name"] or r["name"].upper() == "UNID":
                counts["excluded_unid_or_empty_name"] += 1
                continue
        else:
            if not r["tag"]:
                counts["excluded_unid_or_empty_name"] += 1
                continue
        if exclude_any_overlap and r["is_any_overlap"]:
            counts["excluded_overlap"] += 1
            continue
        if exclude_overlap and r["is_overlap"]:
            counts["excluded_overlap"] += 1
            continue
        if exclude_dual_focal and r["in_dual_focal_pair"]:
            counts["excluded_dual_focal"] += 1
            continue
        if r["n_clicks"] < MIN_CLICKS or r["n_valid_ipi"] < MIN_VALID_IPI or r["mean_ipi"] is None:
            counts["excluded_clicks_or_ipi"] += 1
            continue
        if r["ln_dur"] is None:
            counts["excluded_duration"] += 1
            continue
        stratum = (r["name"], r["date"]) if require_named else (r["tag"], r["date"])
        stage.append({**r, "stratum": stratum})

    by_stratum: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in stage:
        by_stratum[r["stratum"]].append(r)

    eligible: list[dict[str, Any]] = []
    for st in sorted(by_stratum.keys()):
        srows = sorted(by_stratum[st], key=lambda x: x["line"])
        if len(srows) < 2:
            counts["excluded_singleton_stratum"] += len(srows)
            continue
        eligible.extend(srows)
    counts["eligible_codas"] = len(eligible)
    return eligible, counts


def fit_test1_from_strata(strata: list[tuple[list[float], list[float]]]) -> tuple[float, float]:
    """strata: list of (x1_list, y_list) per stratum."""
    s11 = 0.0
    s1y = 0.0
    syy = 0.0
    for xs, ys in strata:
        n = len(ys)
        if n < 2:
            continue
        mx = sum(xs) / n
        my = sum(ys) / n
        for x, y in zip(xs, ys):
            dx = x - mx
            dy = y - my
            s11 += dx * dx
            s1y += dx * dy
            syy += dy * dy
    if s11 <= 0.0 or syy <= 0.0:
        return float("nan"), float("nan")
    beta = s1y / s11
    r2 = (s1y * s1y) / (s11 * syy)
    return beta, r2


def fit_test2_from_strata(
    strata: list[tuple[list[float], list[float], list[float]]]
) -> tuple[float, float, float, float]:
    """strata: list of (x1_list, x2_list, y_list) per stratum.
    Returns (beta2_lndur, beta1_joint, r2_joint, partial_r2_lndur).
    """
    s11 = 0.0
    s22 = 0.0
    s12 = 0.0
    s1y = 0.0
    s2y = 0.0
    syy = 0.0
    for x1s, x2s, ys in strata:
        n = len(ys)
        if n < 2:
            continue
        m1 = sum(x1s) / n
        m2 = sum(x2s) / n
        my = sum(ys) / n
        for x1, x2, y in zip(x1s, x2s, ys):
            d1 = x1 - m1
            d2 = x2 - m2
            dy = y - my
            s11 += d1 * d1
            s22 += d2 * d2
            s12 += d1 * d2
            s1y += d1 * dy
            s2y += d2 * dy
            syy += dy * dy
    det = s11 * s22 - s12 * s12
    if det <= 1e-18 or syy <= 0.0 or s11 <= 0.0:
        return float("nan"), float("nan"), float("nan"), float("nan")
    beta1 = (s22 * s1y - s12 * s2y) / det
    beta2 = (s11 * s2y - s12 * s1y) / det
    ss_reg = beta1 * s1y + beta2 * s2y
    r2_joint = max(0.0, min(1.0, ss_reg / syy))
    ss_resid_1 = max(0.0, syy - (s1y * s1y) / s11)
    ss_resid_12 = max(0.0, syy - ss_reg)
    partial_r2 = (ss_resid_1 - ss_resid_12) / ss_resid_1 if ss_resid_1 > 1e-18 else float("nan")
    return beta2, beta1, r2_joint, partial_r2


def fit_test3_from_strata(
    strata: list[tuple[list[str], list[float]]]
) -> tuple[float, float, float, int, int, int]:
    """strata: list of (types_list, y_list) per stratum.
    Returns (r2_type, r2_type_adj, f_type, df_type, df_resid, df_0).
    """
    sst = 0.0
    ss_type = 0.0
    df_0 = 0
    df_type = 0
    df_resid = 0
    for ts, ys in strata:
        n = len(ys)
        if n < 3:
            continue
        by_t: dict[str, list[float]] = defaultdict(list)
        for t, y in zip(ts, ys):
            by_t[t].append(y)
        if len(by_t) < 2:
            continue
        my = sum(ys) / n
        for y in ys:
            dy = y - my
            sst += dy * dy
        for vals in by_t.values():
            nt = len(vals)
            mt = sum(vals) / nt
            ss_type += nt * (mt - my) ** 2
        df_0 += n - 1
        df_type += len(by_t) - 1
        df_resid += n - len(by_t)

    if sst <= 0.0 or df_type <= 0 or df_resid <= 0 or df_0 <= 0:
        return float("nan"), float("nan"), float("nan"), df_type, df_resid, df_0
    ss_resid = max(0.0, sst - ss_type)
    r2 = ss_type / sst
    r2_adj = 1.0 - (ss_resid / df_resid) / (sst / df_0)
    f_stat = (ss_type / df_type) / (ss_resid / df_resid) if ss_resid > 0.0 else float("inf")
    return r2, r2_adj, f_stat, df_type, df_resid, df_0


def prepare_type_rows(rows: list[dict[str, Any]], min_cell_n: int = 1) -> list[dict[str, Any]]:
    typed = [r for r in rows if r["coda_type"] is not None]
    if min_cell_n > 1:
        cell_counts: dict[tuple[Any, str], int] = defaultdict(int)
        for r in typed:
            cell_counts[(r["stratum"], r["coda_type"])] += 1
        typed = [r for r in typed if cell_counts[(r["stratum"], r["coda_type"])] >= min_cell_n]
    by_st: dict[Any, list[dict[str, Any]]] = defaultdict(list)
    for r in typed:
        by_st[r["stratum"]].append(r)
    out: list[dict[str, Any]] = []
    for st in sorted(by_st.keys()):
        srows = sorted(by_st[st], key=lambda x: x["line"])
        if len(srows) >= 3 and len({r["coda_type"] for r in srows}) >= 2:
            out.extend(srows)
    return out


def group_rows_by_stratum(rows: list[dict[str, Any]]) -> list[tuple[Any, list[dict[str, Any]]]]:
    by_st: dict[Any, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        by_st[r["stratum"]].append(r)
    return [(st, sorted(by_st[st], key=lambda x: x["line"])) for st in sorted(by_st.keys())]


def analyze_arm(
    rows: list[dict[str, Any]],
    outcome_key: str,
    *,
    run_lodo: bool = False,
    run_whales: bool = False,
    min_cell_n: int = 1,
) -> dict[str, Any]:
    grouped = group_rows_by_stratum(rows)
    t1_strata = [([float(r["n_clicks"]) for r in sr], [float(r[outcome_key]) for r in sr]) for _, sr in grouped]
    t2_strata = [
        (
            [float(r["n_clicks"]) for r in sr],
            [float(r["ln_dur"]) for r in sr],
            [float(r[outcome_key]) for r in sr],
        )
        for _, sr in grouped
    ]

    type_rows = prepare_type_rows(rows, min_cell_n=min_cell_n)
    grouped_t3 = group_rows_by_stratum(type_rows)
    t3_strata = [([str(r["coda_type"]) for r in sr], [float(r[outcome_key]) for r in sr]) for _, sr in grouped_t3]

    # Point estimates
    b1_obs, r2_1_obs = fit_test1_from_strata(t1_strata)
    b2_obs, b1_joint_obs, r2_joint_obs, pr2_2_obs = fit_test2_from_strata(t2_strata)
    r2_3_obs, r2_3_adj_obs, f3_obs, df_type, df_resid, df_0 = fit_test3_from_strata(t3_strata)

    # Permutations (within-stratum)
    rng1 = random.Random(SEED_PERM_T1)
    ge1 = 0
    for _ in range(B_PERM):
        p_strata = []
        for xs, ys in t1_strata:
            yc = list(ys)
            rng1.shuffle(yc)
            p_strata.append((xs, yc))
        b_p, _ = fit_test1_from_strata(p_strata)
        if abs(b_p) >= abs(b1_obs) - 1e-15:
            ge1 += 1
    p1 = (1 + ge1) / (B_PERM + 1)

    rng2 = random.Random(SEED_PERM_T2)
    ge2 = 0
    for _ in range(B_PERM):
        p_strata2 = []
        for x1s, x2s, ys in t2_strata:
            yc = list(ys)
            rng2.shuffle(yc)
            p_strata2.append((x1s, x2s, yc))
        b_p, _, _, _ = fit_test2_from_strata(p_strata2)
        if abs(b_p) >= abs(b2_obs) - 1e-15:
            ge2 += 1
    p2 = (1 + ge2) / (B_PERM + 1)

    rng3 = random.Random(SEED_PERM_T3)
    ge3 = 0
    perm_r2_3_vals: list[float] = []
    if not math.isnan(r2_3_obs):
        for _ in range(B_PERM):
            p_strata3 = []
            for ts, ys in t3_strata:
                yc = list(ys)
                rng3.shuffle(yc)
                p_strata3.append((ts, yc))
            r2_p, _, _, _, _, _ = fit_test3_from_strata(p_strata3)
            if not math.isnan(r2_p):
                perm_r2_3_vals.append(r2_p)
                if r2_p >= r2_3_obs - 1e-15:
                    ge3 += 1
        p3 = (1 + ge3) / (B_PERM + 1)
        perm_mean_r2_3 = sum(perm_r2_3_vals) / len(perm_r2_3_vals) if perm_r2_3_vals else float("nan")
        excess_r2_3 = r2_3_obs - perm_mean_r2_3
    else:
        p3 = float("nan")
        perm_mean_r2_3 = float("nan")
        excess_r2_3 = float("nan")

    # Date-cluster bootstrap (refitting on each draw)
    by_date_t12: dict[str, list[tuple[list[float], list[float], list[float]]]] = defaultdict(list)
    for (st_who, st_date), sr in grouped:
        by_date_t12[st_date].append((
            [float(r["n_clicks"]) for r in sr],
            [float(r["ln_dur"]) for r in sr],
            [float(r[outcome_key]) for r in sr],
        ))
    by_date_t3: dict[str, list[tuple[list[str], list[float]]]] = defaultdict(list)
    for (st_who, st_date), sr in grouped_t3:
        by_date_t3[st_date].append((
            [str(r["coda_type"]) for r in sr],
            [float(r[outcome_key]) for r in sr],
        ))

    dates_all = sorted(by_date_t12.keys())
    rng_boot = random.Random(SEED_BOOT)
    boot_b1: list[float] = []
    boot_b2: list[float] = []
    boot_r2_3: list[float] = []
    boot_r2_3_adj: list[float] = []
    n_dates_all = len(dates_all)
    for _ in range(B_BOOT):
        sampled = [dates_all[rng_boot.randrange(n_dates_all)] for _ in range(n_dates_all)]
        b_t1: list[tuple[list[float], list[float]]] = []
        b_t2: list[tuple[list[float], list[float], list[float]]] = []
        b_t3: list[tuple[list[str], list[float]]] = []
        for d in sampled:
            for x1s, x2s, ys in by_date_t12[d]:
                b_t1.append((x1s, ys))
                b_t2.append((x1s, x2s, ys))
            for ts, ys in by_date_t3.get(d, ()):
                b_t3.append((ts, ys))
        v1, _ = fit_test1_from_strata(b_t1)
        if math.isfinite(v1):
            boot_b1.append(v1)
        v2, _, _, _ = fit_test2_from_strata(b_t2)
        if math.isfinite(v2):
            boot_b2.append(v2)
        v3, v3_adj, _, _, _, _ = fit_test3_from_strata(b_t3)
        if math.isfinite(v3) and math.isfinite(v3_adj):
            boot_r2_3.append(v3)
            boot_r2_3_adj.append(v3_adj)

    boot_b1.sort()
    boot_b2.sort()
    boot_r2_3.sort()
    boot_r2_3_adj.sort()

    ci_b1 = [linear_quantile(boot_b1, 0.025), linear_quantile(boot_b1, 0.975)]
    ci_b2 = [linear_quantile(boot_b2, 0.025), linear_quantile(boot_b2, 0.975)]
    ci_r2_3 = [linear_quantile(boot_r2_3, 0.025), linear_quantile(boot_r2_3, 0.975)]
    ci_r2_3_adj = [linear_quantile(boot_r2_3_adj, 0.025), linear_quantile(boot_r2_3_adj, 0.975)]

    all_y = [float(r[outcome_key]) for r in rows]
    res: dict[str, Any] = {
        "outcome": outcome_key,
        "n_codas": len(rows),
        "n_strata": len(grouped),
        "n_dates": len(dates_all),
        "n_entities": len({st[0] for st, _ in grouped}),
        "ipi_mean_ms": sum(all_y) / len(all_y) if all_y else float("nan"),
        "ipi_sd_ms": statistics.stdev(all_y) if len(all_y) >= 2 else float("nan"),
        "test1_nclicks": {
            "beta_ms_per_click": b1_obs,
            "r2_within": r2_1_obs,
            "p_perm_two_sided": p1,
            "boot_ci95": ci_b1,
            "boot_valid_draws": len(boot_b1),
        },
        "test2_lndur_given_nclicks": {
            "beta_ms_per_lndur": b2_obs,
            "beta_ms_per_doubling": b2_obs * math.log(2.0),
            "beta_nclicks_joint": b1_joint_obs,
            "r2_joint_within": r2_joint_obs,
            "partial_r2_lndur": pr2_2_obs,
            "p_perm_two_sided": p2,
            "boot_ci95": ci_b2,
            "boot_valid_draws": len(boot_b2),
        },
        "test3_coda_type": {
            "n_codas": len(type_rows),
            "n_strata": len(grouped_t3),
            "n_dates": len(by_date_t3),
            "n_unique_types": len({r["coda_type"] for r in type_rows}),
            "df_0": df_0,
            "df_type": df_type,
            "df_resid": df_resid,
            "r2_type": r2_3_obs,
            "r2_type_adj": r2_3_adj_obs,
            "f_type": f3_obs,
            "perm_null_mean_r2_type": perm_mean_r2_3,
            "excess_r2_type": excess_r2_3,
            "p_perm_one_sided": p3,
            "boot_ci95_r2_type": ci_r2_3,
            "boot_ci95_r2_type_adj": ci_r2_3_adj,
            "boot_valid_draws": len(boot_r2_3_adj),
        },
    }

    if run_lodo:
        lodo_rows = []
        for drop_d in dates_all:
            sub_t1 = [(x1s, ys) for d in dates_all if d != drop_d for x1s, _, ys in by_date_t12[d]]
            sub_t2 = [(x1s, x2s, ys) for d in dates_all if d != drop_d for x1s, x2s, ys in by_date_t12[d]]
            sub_t3 = [(ts, ys) for d in by_date_t3 if d != drop_d for ts, ys in by_date_t3[d]]
            lb1, _ = fit_test1_from_strata(sub_t1)
            lb2, _, _, _ = fit_test2_from_strata(sub_t2)
            lr2, lr2_adj, lf3, _, _, _ = fit_test3_from_strata(sub_t3)
            lodo_rows.append({
                "dropped_date": drop_d,
                "beta_nclicks": lb1,
                "beta_lndur_given_nclicks": lb2,
                "r2_type": lr2,
                "r2_type_adj": lr2_adj,
                "f_type": lf3,
            })
        res["lodo"] = {
            "per_date": lodo_rows,
            "beta_nclicks_min": min(x["beta_nclicks"] for x in lodo_rows),
            "beta_nclicks_max": max(x["beta_nclicks"] for x in lodo_rows),
            "beta_lndur_min": min(x["beta_lndur_given_nclicks"] for x in lodo_rows),
            "beta_lndur_max": max(x["beta_lndur_given_nclicks"] for x in lodo_rows),
            "r2_type_min": min(x["r2_type"] for x in lodo_rows),
            "r2_type_max": max(x["r2_type"] for x in lodo_rows),
            "r2_type_adj_min": min(x["r2_type_adj"] for x in lodo_rows),
            "r2_type_adj_max": max(x["r2_type_adj"] for x in lodo_rows),
        }

    if run_whales:
        by_whale: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in rows:
            by_whale[r["name"]].append(r)
        whale_list = []
        for w in sorted(by_whale.keys()):
            wrows = by_whale[w]
            if len(wrows) < 10:
                continue
            w_grouped = group_rows_by_stratum(wrows)
            wt1 = [([float(r["n_clicks"]) for r in sr], [float(r[outcome_key]) for r in sr]) for _, sr in w_grouped]
            wt2 = [
                (
                    [float(r["n_clicks"]) for r in sr],
                    [float(r["ln_dur"]) for r in sr],
                    [float(r[outcome_key]) for r in sr],
                )
                for _, sr in w_grouped
            ]
            w_type_rows = prepare_type_rows(wrows, min_cell_n=1)
            wt3_g = group_rows_by_stratum(w_type_rows)
            wt3 = [([str(r["coda_type"]) for r in sr], [float(r[outcome_key]) for r in sr]) for _, sr in wt3_g]
            wb1, _ = fit_test1_from_strata(wt1)
            wb2, _, _, _ = fit_test2_from_strata(wt2)
            wr2, wr2_adj, wf3, _, _, _ = fit_test3_from_strata(wt3)
            wy = [float(r[outcome_key]) for r in wrows]
            whale_list.append({
                "name": w,
                "n_codas": len(wrows),
                "n_dates": len({r["date"] for r in wrows}),
                "ipi_mean_ms": sum(wy) / len(wy),
                "ipi_sd_ms": statistics.stdev(wy) if len(wy) >= 2 else float("nan"),
                "beta_nclicks": wb1,
                "beta_lndur_given_nclicks": wb2,
                "r2_type": wr2,
                "r2_type_adj": wr2_adj,
                "n_type_codas": len(w_type_rows),
            })
        res["per_whale"] = whale_list

    return res


def evaluate_verdict(
    primary: dict[str, Any],
    s1_median: dict[str, Any],
    s2_non_overlap: dict[str, Any],
) -> dict[str, Any]:
    lodo = primary["lodo"]

    def ci_excludes_zero(ci: list[float]) -> bool:
        return (ci[0] > 0.0 and ci[1] > 0.0) or (ci[0] < 0.0 and ci[1] < 0.0)

    def range_excludes_zero(lo: float, hi: float) -> bool:
        return (lo > 0.0 and hi > 0.0) or (lo < 0.0 and hi < 0.0)

    def same_sign_and_50pct(obs: float, sens: float) -> bool:
        if obs == 0.0 or not math.isfinite(sens):
            return False
        return (obs * sens > 0.0) and (abs(sens) >= SURVIVAL_FRAC * abs(obs))

    # Test 1
    t1 = primary["test1_nclicks"]
    t1_det = (
        t1["p_perm_two_sided"] < ALPHA_DETECT
        and ci_excludes_zero(t1["boot_ci95"])
        and range_excludes_zero(lodo["beta_nclicks_min"], lodo["beta_nclicks_max"])
        and abs(t1["beta_ms_per_click"]) >= THRESH_T1_BETA
    )
    t1_bord = (not t1_det) and (
        t1["p_perm_two_sided"] < ALPHA_BORDERLINE and ci_excludes_zero(t1["boot_ci95"])
    )
    t1_surv_s1 = (
        s1_median["test1_nclicks"]["p_perm_two_sided"] < ALPHA_DETECT
        and same_sign_and_50pct(t1["beta_ms_per_click"], s1_median["test1_nclicks"]["beta_ms_per_click"])
    )
    t1_surv_s2 = (
        s2_non_overlap["test1_nclicks"]["p_perm_two_sided"] < ALPHA_DETECT
        and same_sign_and_50pct(t1["beta_ms_per_click"], s2_non_overlap["test1_nclicks"]["beta_ms_per_click"])
    )

    # Test 2
    t2 = primary["test2_lndur_given_nclicks"]
    t2_det = (
        t2["p_perm_two_sided"] < ALPHA_DETECT
        and ci_excludes_zero(t2["boot_ci95"])
        and range_excludes_zero(lodo["beta_lndur_min"], lodo["beta_lndur_max"])
        and abs(t2["beta_ms_per_lndur"]) >= THRESH_T2_BETA
    )
    t2_bord = (not t2_det) and (
        t2["p_perm_two_sided"] < ALPHA_BORDERLINE and ci_excludes_zero(t2["boot_ci95"])
    )
    t2_surv_s1 = (
        s1_median["test2_lndur_given_nclicks"]["p_perm_two_sided"] < ALPHA_DETECT
        and same_sign_and_50pct(
            t2["beta_ms_per_lndur"], s1_median["test2_lndur_given_nclicks"]["beta_ms_per_lndur"]
        )
    )
    t2_surv_s2 = (
        s2_non_overlap["test2_lndur_given_nclicks"]["p_perm_two_sided"] < ALPHA_DETECT
        and same_sign_and_50pct(
            t2["beta_ms_per_lndur"], s2_non_overlap["test2_lndur_given_nclicks"]["beta_ms_per_lndur"]
        )
    )

    # Test 3
    t3 = primary["test3_coda_type"]
    t3_det = (
        t3["p_perm_one_sided"] < ALPHA_DETECT
        and t3["r2_type_adj"] >= THRESH_T3_R2_ADJ
        and t3["boot_ci95_r2_type_adj"][0] > 0.0
        and lodo["r2_type_adj_min"] > 0.0
    )
    t3_bord = (not t3_det) and (
        t3["p_perm_one_sided"] < ALPHA_BORDERLINE and t3["boot_ci95_r2_type_adj"][0] > 0.0
    )
    t3_surv_s1 = (
        s1_median["test3_coda_type"]["p_perm_one_sided"] < ALPHA_DETECT
        and same_sign_and_50pct(t3["r2_type_adj"], s1_median["test3_coda_type"]["r2_type_adj"])
    )
    t3_surv_s2 = (
        s2_non_overlap["test3_coda_type"]["p_perm_one_sided"] < ALPHA_DETECT
        and same_sign_and_50pct(t3["r2_type_adj"], s2_non_overlap["test3_coda_type"]["r2_type_adj"])
    )

    per_test = {
        "test1_nclicks": {
            "detected": t1_det,
            "borderline": t1_bord,
            "survives_s1_median": t1_surv_s1,
            "survives_s2_non_overlap": t1_surv_s2,
            "survives_both": t1_det and t1_surv_s1 and t1_surv_s2,
        },
        "test2_lndur_given_nclicks": {
            "detected": t2_det,
            "borderline": t2_bord,
            "survives_s1_median": t2_surv_s1,
            "survives_s2_non_overlap": t2_surv_s2,
            "survives_both": t2_det and t2_surv_s1 and t2_surv_s2,
        },
        "test3_coda_type": {
            "detected": t3_det,
            "borderline": t3_bord,
            "survives_s1_median": t3_surv_s1,
            "survives_s2_non_overlap": t3_surv_s2,
            "survives_both": t3_det and t3_surv_s1 and t3_surv_s2,
        },
    }

    any_survives_both = any(v["survives_both"] for v in per_test.values())
    any_detected = any(v["detected"] for v in per_test.values())
    any_borderline = any(v["borderline"] for v in per_test.values())

    if any_survives_both:
        verdict = "COVARIES_WITH_STRUCTURE"
        destination = "theories/current/ipi-anatomical-invariance.md"
    elif any_detected or any_borderline:
        verdict = "MIXED_OR_OVERLAP_ARTIFACT"
        destination = "theories/current/ipi-anatomical-invariance.md"
    else:
        verdict = "INVARIANT_WITHIN_WHALE"
        destination = "theories/failed/ipi-anatomical-invariance.md"

    return {
        "verdict": verdict,
        "destination": destination,
        "per_test": per_test,
    }


def run_self_test() -> None:
    # Verify exact fixed-effects OLS and ANOVA on synthetic data with known ground truth
    rng = random.Random(42)
    rows = []
    line = 2
    true_b1 = 0.025
    true_b2 = -0.080
    type_shifts = {"A": 0.0, "B": 0.15, "C": -0.15}
    for d_idx in range(6):
        date = f"2015-03-{d_idx + 1:02d}"
        for w_idx in range(2):
            name = f"WHALE_{w_idx}"
            base_ipi = 3.0 + 0.5 * w_idx + 0.05 * d_idx
            for c_idx in range(18):
                n_clicks = 3 + (c_idx % 6)
                ln_dur = math.log(0.4 + 0.1 * n_clicks) + (0.2 if c_idx % 2 == 0 else -0.2)
                ctype = ["A", "B", "C"][c_idx % 3]
                y_ols = base_ipi + true_b1 * n_clicks + true_b2 * ln_dur
                rows.append({
                    "line": line,
                    "stratum": (name, date),
                    "date": date,
                    "name": name,
                    "n_clicks": n_clicks,
                    "ln_dur": ln_dur,
                    "coda_type": ctype,
                    "y_ols": y_ols,
                    "y_type": base_ipi + type_shifts[ctype] + rng.gauss(0.0, 0.001),
                })
                line += 1
    grouped = group_rows_by_stratum(rows)
    t2_strata = [
        ([float(r["n_clicks"]) for r in sr], [float(r["ln_dur"]) for r in sr], [float(r["y_ols"]) for r in sr])
        for _, sr in grouped
    ]
    b2, b1, r2_j, pr2 = fit_test2_from_strata(t2_strata)
    assert abs(b1 - true_b1) < 1e-12, f"Expected {true_b1}, got {b1}"
    assert abs(b2 - true_b2) < 1e-12, f"Expected {true_b2}, got {b2}"
    assert abs(r2_j - 1.0) < 1e-12, f"Expected R2=1.0, got {r2_j}"

    t3_strata = [([str(r["coda_type"]) for r in sr], [float(r["y_type"]) for r in sr]) for _, sr in grouped]
    r2_3, r2_3_adj, f3, df_t, df_r, df_0 = fit_test3_from_strata(t3_strata)
    assert r2_3 > 0.999 and r2_3_adj > 0.999 and f3 > 1000.0
    assert df_t == 24 and df_r == 180 and df_0 == 204
    print("SELF_TEST_PASS")


def main() -> None:
    parser = argparse.ArgumentParser(description="Score within-(Name, Date) IPI anatomical invariance in S19A.")
    parser.add_argument("--data", type=str, default=None, help="Path to dswp-2014-2016-retagged-maor-2025.csv")
    parser.add_argument("--data-dir", type=str, default=None, help="Directory containing S19A CSV")
    parser.add_argument("--coda-pairs", type=str, default=None, help="Path to tools/coda-pairs.csv")
    parser.add_argument(
        "--json-out",
        type=str,
        default=str(Path(__file__).resolve().with_name("results.json")),
        help="Path to write results JSON",
    )
    parser.add_argument("--self-test", action="store_true", help="Run offline synthetic self-test and exit")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return

    data_path = resolve_data_path(args.data, args.data_dir)
    pairs_path = Path(args.coda_pairs) if args.coda_pairs else (repo_root() / "tools" / "coda-pairs.csv")
    if not pairs_path.is_file():
        raise FileNotFoundError(f"Could not find coda-pairs.csv at {pairs_path}")
    s06_path = repo_root() / "tools" / "s06.py"
    if not s06_path.is_file():
        raise FileNotFoundError(f"Could not find s06.py at {s06_path}")

    dedup_rows, global_funnel = load_and_clean(data_path, pairs_path)

    primary_rows, primary_funnel = filter_arm(dedup_rows, focal_val=1, require_named=True)
    s2_rows, s2_funnel = filter_arm(dedup_rows, focal_val=1, require_named=True, exclude_overlap=True)
    s2_strict_rows, s2_strict_funnel = filter_arm(
        dedup_rows, focal_val=1, require_named=True, exclude_any_overlap=True
    )
    s3_rows, s3_funnel = filter_arm(dedup_rows, focal_val=0, require_named=False)
    s4_rows, s4_funnel = filter_arm(dedup_rows, focal_val=1, require_named=True, exclude_dual_focal=True)

    primary_res = analyze_arm(primary_rows, "mean_ipi", run_lodo=True, run_whales=True)
    s1_res = analyze_arm(primary_rows, "median_ipi", run_lodo=True, run_whales=False)
    s2_res = analyze_arm(s2_rows, "mean_ipi", run_lodo=False, run_whales=False)
    s2_strict_res = analyze_arm(s2_strict_rows, "mean_ipi", run_lodo=False, run_whales=False)
    s3_res = analyze_arm(s3_rows, "mean_ipi", run_lodo=False, run_whales=False)
    s4_res = analyze_arm(s4_rows, "mean_ipi", run_lodo=False, run_whales=False)
    s5_res = analyze_arm(primary_rows, "mean_ipi", run_lodo=False, run_whales=False, min_cell_n=3)

    decision = evaluate_verdict(primary_res, s1_res, s2_res)

    # Post-hoc attachment-cutoff sensitivity (tools/s06.py:31 END cutoffs; sw106a TsTo < 30625.0 s)
    s06_end_cutoffs = load_s06_end_cutoffs(s06_path)
    att_dedup_rows, att_triggered = apply_attachment_screen(dedup_rows, s06_end_cutoffs)
    att_primary_rows, att_primary_funnel = filter_arm(att_dedup_rows, focal_val=1, require_named=True)
    att_s2_rows, att_s2_funnel = filter_arm(att_dedup_rows, focal_val=1, require_named=True, exclude_overlap=True)
    att_s2_strict_rows, att_s2_strict_funnel = filter_arm(
        att_dedup_rows, focal_val=1, require_named=True, exclude_any_overlap=True
    )
    att_s3_rows, att_s3_funnel = filter_arm(att_dedup_rows, focal_val=0, require_named=False)
    att_s4_rows, att_s4_funnel = filter_arm(att_dedup_rows, focal_val=1, require_named=True, exclude_dual_focal=True)

    att_primary_res = analyze_arm(att_primary_rows, "mean_ipi", run_lodo=True, run_whales=True)
    att_s1_res = analyze_arm(att_primary_rows, "median_ipi", run_lodo=True, run_whales=False)
    att_s2_res = analyze_arm(att_s2_rows, "mean_ipi", run_lodo=False, run_whales=False)
    att_s2_strict_res = analyze_arm(att_s2_strict_rows, "mean_ipi", run_lodo=False, run_whales=False)
    att_s3_res = analyze_arm(att_s3_rows, "mean_ipi", run_lodo=False, run_whales=False)
    att_s4_res = analyze_arm(att_s4_rows, "mean_ipi", run_lodo=False, run_whales=False)
    att_s5_res = analyze_arm(att_primary_rows, "mean_ipi", run_lodo=False, run_whales=False, min_cell_n=3)
    att_decision = evaluate_verdict(att_primary_res, att_s1_res, att_s2_res)

    payload = {
        "experiment": "ipi-anatomical-invariance",
        "frozen_plan_commit": FROZEN_PLAN_COMMIT,
        "parameters": {
            "expected_sha256": EXPECTED_SHA256,
            "b_perm": B_PERM,
            "b_boot": B_BOOT,
            "seeds": {
                "perm_t1": SEED_PERM_T1,
                "perm_t2": SEED_PERM_T2,
                "perm_t3": SEED_PERM_T3,
                "boot": SEED_BOOT,
            },
            "thresholds": {
                "beta_nclicks_ms": THRESH_T1_BETA,
                "beta_lndur_ms": THRESH_T2_BETA,
                "r2_type_adj": THRESH_T3_R2_ADJ,
                "alpha_detect": ALPHA_DETECT,
                "alpha_borderline": ALPHA_BORDERLINE,
                "survival_frac": SURVIVAL_FRAC,
            },
        },
        "funnel": {
            "global": global_funnel,
            "primary_focal1": primary_funnel,
            "s2_non_overlap": s2_funnel,
            "s2_strict_non_overlap": s2_strict_funnel,
            "s3_focal0": s3_funnel,
            "s4_drop_dual_focal": s4_funnel,
        },
        "primary_focal1_mean_ipi": primary_res,
        "sensitivities": {
            "s1_focal1_median_ipi": s1_res,
            "s2_focal1_non_overlap": s2_res,
            "s2_focal1_strict_non_overlap": s2_strict_res,
            "s3_focal0_mean_ipi": s3_res,
            "s4_focal1_drop_dual_focal": s4_res,
            "s5_focal1_type_min_cell_3": s5_res["test3_coda_type"],
        },
        "decision": decision,
        "post_hoc_attachment_screen": {
            "description": (
                "Post-hoc sensitivity screening S19A against tools/s06.py:31 END attachment cutoffs "
                "(sw14_106a / sw106a TsTo < 30625.0 s; excludes 25 post-detachment Focal==1 FRUIT "
                "codas on S19A lines 3272 and 3289 onward, and 34 post-detachment Focal==0 sw106a codas)."
            ),
            "cutoff_source": "tools/s06.py:31",
            "excluded_dedup_rows_total": len(dedup_rows) - len(att_dedup_rows),
            "cutoffs_triggered": att_triggered,
            "funnel": {
                "primary_focal1": att_primary_funnel,
                "s2_non_overlap": att_s2_funnel,
                "s2_strict_non_overlap": att_s2_strict_funnel,
                "s3_focal0": att_s3_funnel,
                "s4_drop_dual_focal": att_s4_funnel,
            },
            "primary_focal1_mean_ipi": att_primary_res,
            "sensitivities": {
                "s1_focal1_median_ipi": att_s1_res,
                "s2_focal1_non_overlap": att_s2_res,
                "s2_focal1_strict_non_overlap": att_s2_strict_res,
                "s3_focal0_mean_ipi": att_s3_res,
                "s4_focal1_drop_dual_focal": att_s4_res,
                "s5_focal1_type_min_cell_3": att_s5_res["test3_coda_type"],
            },
            "decision": att_decision,
        },
    }

    def sanitize_json(obj: Any) -> Any:
        if isinstance(obj, float):
            return obj if math.isfinite(obj) else None
        if isinstance(obj, dict):
            return {k: sanitize_json(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [sanitize_json(v) for v in obj]
        return obj

    out_path = Path(args.json_out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(sanitize_json(payload), indent=2, sort_keys=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )

    t1 = primary_res["test1_nclicks"]
    t2 = primary_res["test2_lndur_given_nclicks"]
    t3 = primary_res["test3_coda_type"]
    print(f"verdict: {decision['verdict']} -> {decision['destination']}")
    print(
        f"primary Focal==1 (n={primary_res['n_codas']}, strata={primary_res['n_strata']}, dates={primary_res['n_dates']}):"
    )
    print(
        f"  T1 beta_nclicks = {t1['beta_ms_per_click']:+.6f} ms/click "
        f"(95% CI [{t1['boot_ci95'][0]:+.6f}, {t1['boot_ci95'][1]:+.6f}], p={t1['p_perm_two_sided']:.4f})"
    )
    print(
        f"  T2 beta_lndur|n = {t2['beta_ms_per_lndur']:+.6f} ms "
        f"(95% CI [{t2['boot_ci95'][0]:+.6f}, {t2['boot_ci95'][1]:+.6f}], p={t2['p_perm_two_sided']:.4f})"
    )
    print(
        f"  T3 R2_type      = {t3['r2_type']:.6f}, R2_adj = {t3['r2_type_adj']:+.6f} "
        f"(95% CI [{t3['boot_ci95_r2_type_adj'][0]:+.6f}, {t3['boot_ci95_r2_type_adj'][1]:+.6f}], "
        f"p={t3['p_perm_one_sided']:.4f})"
    )
    at1 = att_primary_res["test1_nclicks"]
    at2 = att_primary_res["test2_lndur_given_nclicks"]
    at3 = att_primary_res["test3_coda_type"]
    print(
        f"post-hoc attachment-screened Focal==1 (n={att_primary_res['n_codas']}, strata={att_primary_res['n_strata']}, "
        f"dates={att_primary_res['n_dates']}, verdict={att_decision['verdict']}):"
    )
    print(
        f"  T1 beta_nclicks = {at1['beta_ms_per_click']:+.6f} ms/click "
        f"(95% CI [{at1['boot_ci95'][0]:+.6f}, {at1['boot_ci95'][1]:+.6f}], p={at1['p_perm_two_sided']:.4f})"
    )
    print(
        f"  T2 beta_lndur|n = {at2['beta_ms_per_lndur']:+.6f} ms "
        f"(95% CI [{at2['boot_ci95'][0]:+.6f}, {at2['boot_ci95'][1]:+.6f}], p={at2['p_perm_two_sided']:.4f})"
    )
    print(
        f"  T3 R2_type      = {at3['r2_type']:.6f}, R2_adj = {at3['r2_type_adj']:+.6f} "
        f"(95% CI [{at3['boot_ci95_r2_type_adj'][0]:+.6f}, {at3['boot_ci95_r2_type_adj'][1]:+.6f}], "
        f"p={at3['p_perm_one_sided']:.4f})"
    )


if __name__ == "__main__":
    main()
