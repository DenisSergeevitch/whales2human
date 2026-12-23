#!/usr/bin/env python3
"""T-2334: Episode-opener leadership vs shared setting (T-1560 follow-up).

Implements the frozen plan in experiments/episode-opener/plan.md.
Verifies SHA-256 checksums of all inputs before reading.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import os
import random
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

S01_SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S04_MANIFEST = Path(__file__).resolve().parent / "s04.sha256"

BOOT_N = 10_000
BOOT_SEED = 20261224
CALIB_WORLDS = 200
CALIB_SEED = 20261224


@dataclass(frozen=True)
class Call:
    row_idx: int
    date: str
    tag: str
    rec: str
    caller: str
    tsto: float
    duration: float
    n_clicks: int
    icis: tuple[float, ...]
    kind: tuple[int, str]
    focal: int | None = None
    guy_type: str | None = None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_sha256(path: Path, expected: str, label: str) -> None:
    if not path.is_file():
        raise FileNotFoundError(f"Missing {label}: {path}")
    got = sha256_file(path)
    if got != expected:
        raise ValueError(
            f"SHA-256 mismatch for {label} ({path.name}): expected {expected}, got {got}"
        )


def compute_kind(
    n_clicks: int, icis: Sequence[float], ratio_thresh: float = 1.5, click_only: bool = False
) -> tuple[int, str]:
    if click_only:
        return (n_clicks, "C")
    g_min = min(icis)
    g_max = max(icis)
    if g_max / g_min < ratio_thresh:
        return (n_clicks, "R")
    geom = math.sqrt(g_min * g_max)
    pat = "".join("L" if g > geom else "S" for g in icis)
    return (n_clicks, pat)


HEBREW_MONTHS = {
    "ינו": "01",
    "פבר": "02",
    "מרץ": "03",
    "אפר": "04",
    "מאי": "05",
    "יונ": "06",
    "יול": "07",
    "אוג": "08",
    "ספט": "09",
    "אוק": "10",
    "נוב": "11",
    "דצמ": "12",
}


def normalize_dmy(d: str) -> str:
    d = d.strip()
    parts = d.split("-")
    if len(parts) == 3 and len(parts[0]) == 2 and len(parts[2]) == 4:
        mm = HEBREW_MONTHS.get(parts[1], parts[1])
        return f"{parts[2]}-{mm}-{parts[0]}"
    return d


def dedup_calls(calls: Sequence[Call]) -> tuple[list[Call], int]:
    """T-1560 exact dedup rule: within each date, iterate in file order."""
    by_date_kept: dict[str, list[Call]] = defaultdict(list)
    kept: list[Call] = []
    dropped = 0
    for c in calls:
        is_dup = False
        for prev in by_date_kept[c.date]:
            if prev.n_clicks != c.n_clicks:
                continue
            same_scope = (prev.tag != c.tag) or (
                prev.rec == c.rec and abs(prev.tsto - c.tsto) < 0.5
            )
            if not same_scope:
                continue
            if all(abs(a - b) <= 0.002 for a, b in zip(prev.icis, c.icis)):
                is_dup = True
                break
        if is_dup:
            dropped += 1
        else:
            by_date_kept[c.date].append(c)
            kept.append(c)
    return kept, dropped


def load_s19a(
    path: Path, ratio_thresh: float = 1.5, click_only: bool = False
) -> tuple[list[Call], dict[str, str], dict[str, int]]:
    verify_sha256(path, S19A_SHA256, "S19A")
    calls: list[Call] = []
    tag_to_date: dict[str, str] = {}
    stats = Counter()
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader):
            stats["total_rows"] += 1
            tag = (row.get("Tag") or "").strip()
            date = normalize_dmy(row.get("Date") or "")
            if tag and date:
                tag_to_date[tag] = date
            try:
                n_clicks = int(float(row["nClicks"]))
            except (KeyError, ValueError, TypeError):
                stats["drop_bad_nclicks"] += 1
                continue
            if n_clicks < 3:
                stats["drop_lt3_clicks"] += 1
                continue
            try:
                tsto = float(row["TsTo"])
            except (KeyError, ValueError, TypeError):
                stats["drop_bad_tsto"] += 1
                continue
            caller = (row.get("Whale") or "").strip()
            rec = (row.get("REC") or "").strip()
            if not caller or not rec or not tag or not date:
                stats["drop_missing_meta"] += 1
                continue
            icis: list[float] = []
            bad_ici = False
            for j in range(1, n_clicks):
                try:
                    val = float(row[f"ICI{j}"])
                except (KeyError, ValueError, TypeError):
                    bad_ici = True
                    break
                if not math.isfinite(val) or val <= 0.0:
                    bad_ici = True
                    break
                icis.append(val)
            if bad_ici:
                stats["drop_bad_ici"] += 1
                continue
            focal_raw = (row.get("Focal") or "").strip()
            focal: int | None = None
            if focal_raw != "":
                try:
                    focal = int(float(focal_raw))
                except ValueError:
                    focal = None
            guy_type = (row.get("guy_coda_type") or "").strip() or None
            kind = compute_kind(n_clicks, icis, ratio_thresh=ratio_thresh, click_only=click_only)
            calls.append(
                Call(
                    row_idx=idx,
                    date=date,
                    tag=tag,
                    rec=rec,
                    caller=caller,
                    tsto=tsto,
                    duration=sum(icis),
                    n_clicks=n_clicks,
                    icis=tuple(icis),
                    kind=kind,
                    focal=focal,
                    guy_type=guy_type,
                )
            )
    kept, dropped = dedup_calls(calls)
    stats["eligible_pre_dedup"] = len(calls)
    stats["dropped_dedup"] = dropped
    stats["surviving"] = len(kept)
    return kept, tag_to_date, dict(stats)


def load_s01(
    path: Path,
    tag_to_date: dict[str, str],
    ratio_thresh: float = 1.5,
    click_only: bool = False,
) -> tuple[list[Call], dict[str, int]]:
    verify_sha256(path, S01_SHA256, "S01")
    calls: list[Call] = []
    stats = Counter()
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader):
            stats["total_rows"] += 1
            rec = (row.get("REC") or "").strip()
            tag = rec[:6]
            date = tag_to_date.get(tag, "")
            if not date:
                raise ValueError(f"Unmapped S01 tag {tag!r} from REC={rec!r}")
            try:
                n_clicks = int(float(row["nClicks"]))
            except (KeyError, ValueError, TypeError):
                stats["drop_bad_nclicks"] += 1
                continue
            if n_clicks < 3:
                stats["drop_lt3_clicks"] += 1
                continue
            try:
                tsto = float(row["TsTo"])
            except (KeyError, ValueError, TypeError):
                stats["drop_bad_tsto"] += 1
                continue
            caller = (row.get("Whale") or "").strip()
            if not caller or not rec:
                stats["drop_missing_meta"] += 1
                continue
            icis: list[float] = []
            bad_ici = False
            for j in range(1, n_clicks):
                try:
                    val = float(row[f"ICI{j}"])
                except (KeyError, ValueError, TypeError):
                    bad_ici = True
                    break
                if not math.isfinite(val) or val <= 0.0:
                    bad_ici = True
                    break
                icis.append(val)
            if bad_ici:
                stats["drop_bad_ici"] += 1
                continue
            kind = compute_kind(n_clicks, icis, ratio_thresh=ratio_thresh, click_only=click_only)
            calls.append(
                Call(
                    row_idx=idx,
                    date=date,
                    tag=tag,
                    rec=rec,
                    caller=caller,
                    tsto=tsto,
                    duration=sum(icis),
                    n_clicks=n_clicks,
                    icis=tuple(icis),
                    kind=kind,
                )
            )
    kept, dropped = dedup_calls(calls)
    stats["eligible_pre_dedup"] = len(calls)
    stats["dropped_dedup"] = dropped
    stats["surviving"] = len(kept)
    return kept, dict(stats)


def load_s04(
    s04_dir: Path, ratio_thresh: float = 1.5, click_only: bool = False
) -> tuple[list[Call], dict[str, int]]:
    import xlrd  # optional dependency, only needed for --s04

    manifest: list[tuple[str, str]] = []
    with S04_MANIFEST.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            digest, fname = line.split(None, 1)
            manifest.append((digest, fname.strip()))

    s04_dates = {
        "sw140a": "2018-05-20",
        "sw140b": "2018-05-20",
        "sw143a": "2018-05-23",
    }
    calls: list[Call] = []
    stats = Counter()
    row_counter = 0
    for expected_sha, fname in manifest:
        fpath = s04_dir / fname
        verify_sha256(fpath, expected_sha, f"S04/{fname}")
        tag = fname.split("_")[0]
        date = s04_dates[tag]
        rec = fname[:-4]
        wb = xlrd.open_workbook(str(fpath))
        sh = wb.sheet_by_index(0)
        headers = [str(sh.cell_value(0, c)).strip().lower() for c in range(sh.ncols)]
        size_col = next(i for i, h in enumerate(headers) if "size" in h)
        focal_col = next(i for i, h in enumerate(headers) if "focal" in h)
        toa_col = next(i for i, h in enumerate(headers) if "toa" in h)
        for r in range(1, sh.nrows):
            stats["total_rows"] += 1
            row_counter += 1
            try:
                n_clicks = int(float(sh.cell_value(r, size_col)))
                focal_val = int(float(sh.cell_value(r, focal_col)))
            except (ValueError, TypeError):
                stats["drop_bad_meta"] += 1
                continue
            if n_clicks < 3:
                stats["drop_lt3_clicks"] += 1
                continue
            if focal_val not in (0, 1):
                stats["drop_bad_focal"] += 1
                continue
            toas: list[float] = []
            bad = False
            for c_idx in range(toa_col, toa_col + n_clicks):
                if c_idx >= sh.ncols:
                    bad = True
                    break
                try:
                    t = float(sh.cell_value(r, c_idx))
                except (ValueError, TypeError):
                    bad = True
                    break
                if not math.isfinite(t):
                    bad = True
                    break
                toas.append(t)
            if bad or len(toas) != n_clicks:
                stats["drop_bad_toa"] += 1
                continue
            icis = [toas[j + 1] - toas[j] for j in range(n_clicks - 1)]
            if any(g <= 0.0 for g in icis):
                stats["drop_bad_ici"] += 1
                continue
            kind = compute_kind(n_clicks, icis, ratio_thresh=ratio_thresh, click_only=click_only)
            calls.append(
                Call(
                    row_idx=row_counter,
                    date=date,
                    tag=tag,
                    rec=rec,
                    caller=str(focal_val),
                    tsto=toas[0],
                    duration=sum(icis),
                    n_clicks=n_clicks,
                    icis=tuple(icis),
                    kind=kind,
                    focal=focal_val,
                )
            )
    kept, dropped = dedup_calls(calls)
    stats["eligible_pre_dedup"] = len(calls)
    stats["dropped_dedup"] = dropped
    stats["surviving"] = len(kept)
    return kept, dict(stats)


def modal_kind(ep_calls: Sequence[Call], kind_fn) -> object:
    counts = Counter(kind_fn(c) for c in ep_calls)
    max_c = max(counts.values())
    tied = {k for k, v in counts.items() if v == max_c}
    if len(tied) == 1:
        return next(iter(tied))
    # Break ties by most recent appearance (largest TsTo, then largest row_idx)
    best_call = max((c for c in ep_calls if kind_fn(c) in tied), key=lambda c: (c.tsto, c.row_idx))
    return kind_fn(best_call)


def exact_sign_flip_p(values: Sequence[float]) -> float:
    d = len(values)
    if d == 0:
        return float("nan")
    obs = abs(sum(values) / d)
    if obs == 0.0:
        return 1.0
    if d > 20:
        rng = random.Random(BOOT_SEED)
        ge = 0
        n_mc = 100_000
        for _ in range(n_mc):
            s = sum(v if rng.random() < 0.5 else -v for v in values) / d
            if abs(s) >= obs - 1e-15:
                ge += 1
        return (ge + 1) / (n_mc + 1)
    total = 1 << d
    ge = 0
    for mask in range(total):
        s = 0.0
        for i in range(d):
            s += values[i] if (mask & (1 << i)) else -values[i]
        if abs(s / d) >= obs - 1e-15:
            ge += 1
    return ge / total


def bootstrap_ci(values: Sequence[float], n_boot: int = BOOT_N, seed: int = BOOT_SEED) -> tuple[float, float]:
    d = len(values)
    if d == 0:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    means = []
    for _ in range(n_boot):
        means.append(sum(values[rng.randrange(d)] for _ in range(d)) / d)
    means.sort()
    lo = means[int(0.025 * n_boot)]
    hi = means[int(0.975 * n_boot)]
    return (lo, hi)


def lodo_range(values: Sequence[float]) -> tuple[float, float]:
    d = len(values)
    if d <= 1:
        return (float("nan"), float("nan"))
    tot = sum(values)
    lodos = [(tot - v) / (d - 1) for v in values]
    return (min(lodos), max(lodos))


def summarize_by_date(ep_rows: Sequence[dict], metric_key: str, compute_ci: bool = True) -> dict:
    by_date: dict[str, list[float]] = defaultdict(list)
    for r in ep_rows:
        by_date[r["date"]].append(r[metric_key])
    dates = sorted(by_date.keys())
    date_means = [sum(by_date[d]) / len(by_date[d]) for d in dates]
    n_ep = len(ep_rows)
    n_dates = len(dates)
    eq_date = sum(date_means) / n_dates if n_dates else float("nan")
    eq_ep = sum(r[metric_key] for r in ep_rows) / n_ep if n_ep else float("nan")
    ci_lo, ci_hi = bootstrap_ci(date_means) if compute_ci else (float("nan"), float("nan"))
    p_flip = exact_sign_flip_p(date_means)
    lodo_lo, lodo_hi = lodo_range(date_means) if compute_ci else (float("nan"), float("nan"))
    pos_dates = sum(1 for v in date_means if v > 0)
    neg_dates = sum(1 for v in date_means if v < 0)
    zero_dates = sum(1 for v in date_means if v == 0)
    return {
        "n_ep": n_ep,
        "n_dates": n_dates,
        "eq_date": eq_date,
        "ci_lo": ci_lo,
        "ci_hi": ci_hi,
        "p_flip": p_flip,
        "lodo_lo": lodo_lo,
        "lodo_hi": lodo_hi,
        "pos_dates": pos_dates,
        "neg_dates": neg_dates,
        "zero_dates": zero_dates,
        "eq_ep": eq_ep,
        "per_date": {d: (len(by_date[d]), sum(by_date[d]) / len(by_date[d])) for d in dates},
    }


def evaluate_corpus(
    calls: Sequence[Call],
    gap_sec: float = 60.0,
    use_guy_type: bool = False,
    require_tracked_focal: bool = False,
    fast_calib: bool = False,
) -> dict:
    kind_fn = (lambda c: c.guy_type) if use_guy_type else (lambda c: c.kind)
    if use_guy_type:
        calls = [c for c in calls if c.guy_type is not None]

    by_rec: dict[str, list[Call]] = defaultdict(list)
    for c in calls:
        by_rec[c.rec].append(c)
    for rec in by_rec:
        by_rec[rec].sort(key=lambda c: (c.tsto, c.row_idx))

    # Build episode metadata & sort within each tag
    episodes: dict[str, dict] = {}
    by_tag: dict[str, list[str]] = defaultdict(list)
    for rec, clist in by_rec.items():
        t_start = clist[0].tsto
        t_end = max(c.tsto + c.duration for c in clist)
        tag = clist[0].tag
        date = clist[0].date
        episodes[rec] = {
            "rec": rec,
            "tag": tag,
            "date": date,
            "calls": clist,
            "t_start": t_start,
            "t_end": t_end,
            "has_focal": any(c.focal == 1 for c in clist),
        }
        by_tag[tag].append(rec)

    prev_ep_map: dict[str, tuple[str, float]] = {}
    for tag, recs in by_tag.items():
        recs.sort(key=lambda r: (episodes[r]["t_start"], r))
        for i in range(1, len(recs)):
            cur = recs[i]
            prv = recs[i - 1]
            gap = episodes[cur]["t_start"] - episodes[prv]["t_end"]
            prev_ep_map[cur] = (prv, gap)

    exclusions = Counter()
    t1_rows: list[dict] = []
    t2a_rows: list[dict] = []
    t2b_rows: list[dict] = []
    t2c_diff_rows: list[dict] = []
    t2c_switch_rows: list[dict] = []

    for rec in sorted(episodes.keys()):
        ep = episodes[rec]
        clist: list[Call] = ep["calls"]
        callers = {c.caller for c in clist}
        if len(callers) < 2:
            exclusions["single_voice"] += 1
            continue
        t0 = clist[0].tsto
        tied_callers = {c.caller for c in clist if c.tsto == t0}
        if len(tied_callers) > 1:
            exclusions["ambiguous_onset_tie"] += 1
            continue
        caller_a = clist[0].caller
        k_first = kind_fn(clist[0])
        a_calls = [c for c in clist if c.caller == caller_a]
        other_calls = [c for c in clist if c.caller != caller_a]
        if not other_calls:
            exclusions["no_other_calls"] += 1
            continue

        # Test 1: Opener vs preceding episode on switch episodes
        is_switch_ep = False
        if rec in prev_ep_map:
            prv_rec, gap = prev_ep_map[rec]
            if gap < gap_sec:
                exclusions["t1_gap_too_short"] += 1
            elif require_tracked_focal and not (ep["has_focal"] and episodes[prv_rec]["has_focal"]):
                exclusions["t1_no_tracked_focal"] += 1
            else:
                k_prev = modal_kind(episodes[prv_rec]["calls"], kind_fn)
                if k_first == k_prev:
                    exclusions["t1_same_as_prev"] += 1
                else:
                    later_other = [c for c in other_calls if c.tsto > t0]
                    if not later_other:
                        exclusions["t1_no_later_other"] += 1
                    else:
                        is_switch_ep = True
                        m_first = sum(1 for c in later_other if kind_fn(c) == k_first) / len(later_other)
                        m_prev = sum(1 for c in later_other if kind_fn(c) == k_prev) / len(later_other)
                        t1_rows.append(
                            {
                                "date": ep["date"],
                                "tag": ep["tag"],
                                "rec": rec,
                                "prev_rec": prv_rec,
                                "gap_sec": gap,
                                "caller_a": caller_a,
                                "k_first": str(k_first),
                                "k_prev": str(k_prev),
                                "n_other_later": len(later_other),
                                "m_first": m_first,
                                "m_prev": m_prev,
                                "delta": m_first - m_prev,
                            }
                        )
        else:
            exclusions["t1_first_ep_on_tag"] += 1

        # Test 2: First-vs-last order asymmetry of opening voice A
        if len(a_calls) < 2:
            exclusions["t2_caller_a_lt2"] += 1
            continue
        k_last = kind_fn(a_calls[-1])
        t_last = a_calls[-1].tsto
        m_first_all = sum(1 for c in other_calls if kind_fn(c) == k_first) / len(other_calls)
        m_last_all = sum(1 for c in other_calls if kind_fn(c) == k_last) / len(other_calls)
        row_2a = {
            "date": ep["date"],
            "tag": ep["tag"],
            "rec": rec,
            "caller_a": caller_a,
            "n_a": len(a_calls),
            "n_other": len(other_calls),
            "k_first": str(k_first),
            "k_last": str(k_last),
            "m_first": m_first_all,
            "m_last": m_last_all,
            "delta": m_first_all - m_last_all,
        }
        t2a_rows.append(row_2a)
        if k_first != k_last:
            t2c_diff_rows.append(row_2a)
        if is_switch_ep:
            t2c_switch_rows.append(row_2a)

        # Test 2b: Strict temporal mirror (forward after t0 vs backward before t_last)
        fwd_other = [c for c in other_calls if c.tsto > t0]
        bwd_other = [c for c in other_calls if c.tsto < t_last]
        if fwd_other and bwd_other:
            m_fwd = sum(1 for c in fwd_other if kind_fn(c) == k_first) / len(fwd_other)
            m_bwd = sum(1 for c in bwd_other if kind_fn(c) == k_last) / len(bwd_other)
            t2b_rows.append(
                {
                    "date": ep["date"],
                    "tag": ep["tag"],
                    "rec": rec,
                    "n_fwd": len(fwd_other),
                    "n_bwd": len(bwd_other),
                    "m_fwd": m_fwd,
                    "m_bwd": m_bwd,
                    "delta": m_fwd - m_bwd,
                }
            )
        else:
            exclusions["t2b_missing_mirror_side"] += 1

    if fast_calib:
        return {
            "t1": summarize_by_date(t1_rows, "delta", compute_ci=False),
            "t2a": summarize_by_date(t2a_rows, "delta", compute_ci=False),
        }

    s_t1 = summarize_by_date(t1_rows, "delta")
    s_t1_mf = summarize_by_date(t1_rows, "m_first")
    s_t1_mp = summarize_by_date(t1_rows, "m_prev")
    s_t2a = summarize_by_date(t2a_rows, "delta")
    s_t2a_mf = summarize_by_date(t2a_rows, "m_first")
    s_t2a_ml = summarize_by_date(t2a_rows, "m_last")
    s_t2b = summarize_by_date(t2b_rows, "delta")
    s_t2b_mf = summarize_by_date(t2b_rows, "m_fwd")
    s_t2b_mb = summarize_by_date(t2b_rows, "m_bwd")
    s_t2c_diff = summarize_by_date(t2c_diff_rows, "delta")
    s_t2c_sw = summarize_by_date(t2c_switch_rows, "delta")

    verdict = classify_verdict(s_t1, s_t2a, s_t2b)

    return {
        "n_episodes_total": len(episodes),
        "exclusions": dict(exclusions),
        "t1": s_t1,
        "t1_m_first": s_t1_mf["eq_date"],
        "t1_m_prev": s_t1_mp["eq_date"],
        "t2a": s_t2a,
        "t2a_m_first": s_t2a_mf["eq_date"],
        "t2a_m_last": s_t2a_ml["eq_date"],
        "t2b": s_t2b,
        "t2b_m_fwd": s_t2b_mf["eq_date"],
        "t2b_m_bwd": s_t2b_mb["eq_date"],
        "t2c_diff": s_t2c_diff,
        "t2c_switch": s_t2c_sw,
        "t1_rows": t1_rows,
        "t2a_rows": t2a_rows,
        "verdict": verdict,
    }


def classify_verdict(s_t1: dict, s_t2a: dict, s_t2b: dict) -> str:
    if s_t1["n_dates"] < 8 or s_t2a["n_dates"] < 8:
        return "INCONCLUSIVE (fewer than 8 dates)"
    t1_pos = s_t1["eq_date"] > 0 and s_t1["p_flip"] < 0.05 and s_t1["ci_lo"] > 0
    if not t1_pos:
        return "INCONCLUSIVE (Test 1 did not establish episode setting)"
    if (
        s_t2a["eq_date"] > 0
        and s_t2a["p_flip"] < 0.05
        and s_t2a["ci_lo"] > 0
        and s_t2a["lodo_lo"] > 0
        and s_t2b["eq_date"] > 0
    ):
        return "OPENER LEADERSHIP (H1)"
    if (
        s_t2a["eq_date"] < 0
        and s_t2a["p_flip"] < 0.05
        and s_t2a["ci_hi"] < 0
        and s_t2a["lodo_hi"] < 0
        and s_t2b["eq_date"] < 0
    ):
        return "GRADUAL CONVERGENCE / FOLLOWER SETTLING (H2)"
    if s_t2a["p_flip"] >= 0.05 and s_t2a["ci_lo"] <= 0 <= s_t2a["ci_hi"]:
        if s_t2a["ci_lo"] >= -0.10 and s_t2a["ci_hi"] <= 0.10:
            return "SYMMETRIC SHARED SETTING (H0 — leadership refuted within ±0.10)"
        return "INCONCLUSIVE (Test 2a CI extends beyond ±0.10)"
    return "INCONCLUSIVE (mixed / LODO or mirror disagreement)"


def run_synthetic_calibration(s01_calls: Sequence[Call]) -> None:
    """Run 200 synthetic worlds on the real S01 timetable (kinds replaced)."""
    rng = random.Random(CALIB_SEED)
    bg_kinds = [(5, "R"), (5, "SLLS"), (4, "R"), (6, "R"), (7, "R"), (3, "R")]

    by_rec: dict[str, list[Call]] = defaultdict(list)
    for c in s01_calls:
        by_rec[c.rec].append(c)
    for rec in by_rec:
        by_rec[rec].sort(key=lambda c: (c.tsto, c.row_idx))

    print(f"=== SYNTHETIC CALIBRATION ({CALIB_WORLDS} worlds on real S01 timetable) ===")
    for world_type in ("W0_symmetric", "W1_leadership", "W2_convergence"):
        t1_pos = 0
        t2a_pos = 0
        t2a_neg = 0
        t2a_means = []
        for _ in range(CALIB_WORLDS):
            syn_calls: list[Call] = []
            for rec, clist in by_rec.items():
                ep_k = rng.choice(bg_kinds)
                other_ks = [k for k in bg_kinds if k != ep_k]
                caller_a = clist[0].caller
                n = len(clist)
                for pos, c in enumerate(clist):
                    frac = pos / max(1, n - 1)
                    if world_type == "W0_symmetric":
                        k = ep_k if rng.random() < 0.65 else rng.choice(other_ks)
                    elif world_type == "W1_leadership":
                        if pos == 0:
                            k = ep_k
                        elif c.caller == caller_a:
                            # A drifts away from ep_k in later calls
                            k = ep_k if rng.random() < 0.55 else rng.choice(other_ks)
                        else:
                            k = ep_k if rng.random() < 0.75 else rng.choice(other_ks)
                    else:  # W2_convergence
                        p_shared = 0.25 + 0.55 * frac
                        k = ep_k if rng.random() < p_shared else rng.choice(other_ks)
                    syn_calls.append(
                        Call(
                            row_idx=c.row_idx,
                            date=c.date,
                            tag=c.tag,
                            rec=c.rec,
                            caller=c.caller,
                            tsto=c.tsto,
                            duration=c.duration,
                            n_clicks=c.n_clicks,
                            icis=c.icis,
                            kind=k,
                        )
                    )
            res = evaluate_corpus(syn_calls, gap_sec=60.0, fast_calib=True)
            s1, s2 = res["t1"], res["t2a"]
            if s1["eq_date"] > 0 and s1["p_flip"] < 0.05:
                t1_pos += 1
            if s2["eq_date"] > 0 and s2["p_flip"] < 0.05:
                t2a_pos += 1
            if s2["eq_date"] < 0 and s2["p_flip"] < 0.05:
                t2a_neg += 1
            t2a_means.append(s2["eq_date"])
        mean_d = sum(t2a_means) / len(t2a_means)
        print(
            f"  {world_type:16s}: T1_pos={t1_pos:3d}/{CALIB_WORLDS} "
            f"| T2a_pos={t2a_pos:3d}/{CALIB_WORLDS} | T2a_neg={t2a_neg:3d}/{CALIB_WORLDS} "
            f"| mean_d_order={mean_d:+.4f}"
        )


def fmt_stat(name: str, s: dict, extra: str = "") -> str:
    return (
        f"  {name:24s}: {s['eq_date']:+.4f} [{s['ci_lo']:+.4f}, {s['ci_hi']:+.4f}] "
        f"(p_flip={s['p_flip']:.4f}, LODO=[{s['lodo_lo']:+.4f}, {s['lodo_hi']:+.4f}], "
        f"dates={s['pos_dates']}+/{s['neg_dates']}-/{s['zero_dates']}0 of {s['n_dates']}, "
        f"ep={s['n_ep']}, eq_ep={s['eq_ep']:+.4f}){extra}"
    )


def print_report(label: str, load_stats: dict, res: dict, show_details: bool = False) -> None:
    print(f"\n=== {label} ===")
    print(f"  Load stats: {load_stats}")
    print(f"  Total episodes: {res['n_episodes_total']} | Exclusions: {res['exclusions']}")
    print(
        fmt_stat(
            "Test 1 (switch)",
            res["t1"],
            f" | M_first={res['t1_m_first']:.4f}, M_prev={res['t1_m_prev']:.4f}",
        )
    )
    print(
        fmt_stat(
            "Test 2a (first-last)",
            res["t2a"],
            f" | M_first={res['t2a_m_first']:.4f}, M_last={res['t2a_m_last']:.4f}",
        )
    )
    print(
        fmt_stat(
            "Test 2b (fwd-bwd)",
            res["t2b"],
            f" | M_fwd={res['t2b_m_fwd']:.4f}, M_bwd={res['t2b_m_bwd']:.4f}",
        )
    )
    print(fmt_stat("Test 2c (k_first!=k_last)", res["t2c_diff"]))
    print(fmt_stat("Test 2c (switch eps)", res["t2c_switch"]))
    print(f"  VERDICT: {res['verdict']}")

    if show_details:
        print("\n  Per-date breakdown (Test 1 switch | Test 2a first-last | Test 2b fwd-bwd):")
        all_dates = sorted(
            set(res["t1"]["per_date"]) | set(res["t2a"]["per_date"]) | set(res["t2b"]["per_date"])
        )
        for d in all_dates:
            t1_d = res["t1"]["per_date"].get(d)
            t2a_d = res["t2a"]["per_date"].get(d)
            t2b_d = res["t2b"]["per_date"].get(d)
            s1 = f"{t1_d[1]:+.4f} (n={t1_d[0]:2d})" if t1_d else "   n/a      "
            s2a = f"{t2a_d[1]:+.4f} (n={t2a_d[0]:2d})" if t2a_d else "   n/a      "
            s2b = f"{t2b_d[1]:+.4f} (n={t2b_d[0]:2d})" if t2b_d else "   n/a      "
            print(f"    {d}: T1={s1} | T2a={s2a} | T2b={s2b}")

        # Show counterexamples / largest episodes where K_first != K_last
        diffs = [r for r in res["t2a_rows"] if r["k_first"] != r["k_last"]]
        diffs.sort(key=lambda r: r["delta"])
        print(f"\n  Informative episodes with K_first != K_last ({len(diffs)} total):")
        print("    Most negative (K_last > K_first):")
        for r in diffs[:5]:
            print(
                f"      {r['date']} {r['rec']} (A={r['caller_a']}, nA={r['n_a']}, nO={r['n_other']}): "
                f"first={r['k_first']} ({r['m_first']:.2f}) vs last={r['k_last']} ({r['m_last']:.2f}), delta={r['delta']:+.2f}"
            )
        print("    Most positive (K_first > K_last):")
        for r in diffs[-5:][::-1]:
            print(
                f"      {r['date']} {r['rec']} (A={r['caller_a']}, nA={r['n_a']}, nO={r['n_other']}): "
                f"first={r['k_first']} ({r['m_first']:.2f}) vs last={r['k_last']} ({r['m_last']:.2f}), delta={r['delta']:+.2f}"
            )


def main() -> int:
    ap = argparse.ArgumentParser(description="T-2334 Episode-opener leadership vs shared setting")
    ap.add_argument("--s01", type=Path, required=True, help="Path to S01 sperm-whale-dialogues.csv")
    ap.add_argument("--s19a", type=Path, required=True, help="Path to S19A retag.csv")
    ap.add_argument("--s04", type=Path, default=None, help="Optional directory of 27 S04 .xls files")
    ap.add_argument("--calibrate", action="store_true", help="Run 200-world synthetic calibration on S01 timetable")
    ap.add_argument("--details", action="store_true", help="Print per-date tables and counterexamples")
    args = ap.parse_args()

    s19a_calls, tag_to_date, s19a_stats = load_s19a(args.s19a)
    s01_calls, s01_stats = load_s01(args.s01, tag_to_date)

    if args.calibrate:
        run_synthetic_calibration(s01_calls)

    # Primary: S01
    res_s01 = evaluate_corpus(s01_calls, gap_sec=60.0)
    print_report("PRIMARY: S01 Dominica dialogues (ratio 1.5, gap >= 60s)", s01_stats, res_s01, show_details=args.details)

    # Parallel: S19A
    res_s19a = evaluate_corpus(s19a_calls, gap_sec=60.0)
    print_report("PARALLEL: S19A Retagged deployment (ratio 1.5, gap >= 60s)", s19a_stats, res_s19a, show_details=args.details)

    # Sensitivities
    res_s19a_guy = evaluate_corpus(s19a_calls, gap_sec=60.0, use_guy_type=True)
    print_report("SENSITIVITY: S19A guy_coda_type (gap >= 60s)", s19a_stats, res_s19a_guy)

    res_s19a_focal = evaluate_corpus(s19a_calls, gap_sec=60.0, require_tracked_focal=True)
    print_report("SENSITIVITY: S19A tracked-wearer (Focal==1 in prev & cur)", s19a_stats, res_s19a_focal)

    res_s01_300 = evaluate_corpus(s01_calls, gap_sec=300.0)
    print_report("SENSITIVITY: S01 stricter gap >= 300s", s01_stats, res_s01_300)

    s01_r13, s01_r13_stats = load_s01(args.s01, tag_to_date, ratio_thresh=1.3)
    res_s01_r13 = evaluate_corpus(s01_r13, gap_sec=60.0)
    print_report("SENSITIVITY: S01 ratio_thresh = 1.3", s01_r13_stats, res_s01_r13)

    s01_co, s01_co_stats = load_s01(args.s01, tag_to_date, click_only=True)
    res_s01_co = evaluate_corpus(s01_co, gap_sec=60.0)
    print_report("SENSITIVITY: S01 click-count-only kind", s01_co_stats, res_s01_co)

    if args.s04 is not None:
        s04_calls, s04_stats = load_s04(args.s04)
        res_s04 = evaluate_corpus(s04_calls, gap_sec=60.0)
        print_report("SENSITIVITY: S04 May 2018 (separate year, 2 dates)", s04_stats, res_s04, show_details=args.details)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
