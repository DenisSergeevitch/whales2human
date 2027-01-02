#!/usr/bin/env python3
"""Score pre-registered bout-level Menzerath-Altmann compression experiment.

Standard-library only. Verifies pinned SHA-256 digests before analysis and
writes deterministic results to experiments/bout-menzerath-compression/results.json.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
import os
import random
import sys
from pathlib import Path
from typing import Any

PINNED_SHA256 = {
    "S19A": (
        "S19A/dswp-2014-2016-retagged-maor-2025.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    ),
    "S01": (
        "S01/sperm-whale-dialogues.csv",
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    ),
    "S782M": (
        "S782M/data_MedSpermWhales_AnalysedCodas.csv",
        "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    ),
    "S03": (
        "S03/codasp.galapagos.20260423.csv",
        "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    ),
}

HEBREW_MONTHS = {
    "מרץ": "03",
    "מאי": "05",
}

BOOT_DRAWS = 4000
BOOT_SEED = 20261226
PERM_DRAWS = 4000
PERM_SEED = 20261227
ICI_MIN_SEC = 0.015
DUR_TOL_SEC = 0.005
CROSS_TAG_TOL_SEC = 0.002


def resolve_data_dir(cli_dir: str | None) -> Path:
    candidates: list[Path] = []
    if cli_dir:
        candidates.append(Path(cli_dir))
    env_dir = os.environ.get("WHALES_DATA_DIR")
    if env_dir:
        candidates.append(Path(env_dir))
    candidates.extend(
        [
            Path("whales2human-inputs"),
            Path("../whales2human-inputs"),
            Path("../../whales2human-inputs"),
        ]
    )
    for cand in candidates:
        if (cand / PINNED_SHA256["S19A"][0]).is_file():
            return cand
    raise FileNotFoundError(
        "Could not locate external input datasets. Pass --data-dir or set WHALES_DATA_DIR."
    )


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(data_dir: Path) -> dict[str, str]:
    verified: dict[str, str] = {}
    for key, (rel_path, expected) in PINNED_SHA256.items():
        full = data_dir / rel_path
        if not full.is_file():
            raise FileNotFoundError(f"Missing input file for {key}: {rel_path}")
        actual = sha256_file(full)
        if actual != expected:
            raise ValueError(
                f"SHA-256 mismatch for {key} ({rel_path}): expected {expected}, got {actual}"
            )
        verified[key] = actual
    return verified


def parse_float(val: str | None) -> float | None:
    if val is None:
        return None
    s = val.strip()
    if not s or s.upper() in {"NA", "#N/A", "NAN"}:
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def normalize_s19a_date(raw: str) -> str:
    parts = raw.strip().split("-")
    if len(parts) != 3:
        raise ValueError(f"Unexpected S19A date format: {raw!r}")
    day, month, year = parts
    month = HEBREW_MONTHS.get(month, month)
    return f"{int(year):04d}-{int(month):02d}-{int(day):02d}"


def normalize_mdy_date(raw: str) -> str:
    parts = raw.strip().split("/")
    if len(parts) != 3:
        raise ValueError(f"Unexpected M/D/YYYY date format: {raw!r}")
    month, day, year = parts
    return f"{int(year):04d}-{int(month):02d}-{int(day):02d}"


def extract_active_icis(
    row: dict[str, str], n_clicks: int, max_ici_col: int
) -> list[float] | None:
    if n_clicks < 2 or (n_clicks - 1) > max_ici_col:
        return None
    icis: list[float] = []
    for idx in range(1, n_clicks):
        v = parse_float(row.get(f"ICI{idx}"))
        if v is None or v < ICI_MIN_SEC:
            return None
        icis.append(v)
    return icis


def load_s19a(path: Path) -> tuple[list[dict[str, Any]], dict[str, str], dict[str, int]]:
    rows: list[dict[str, Any]] = []
    tag_to_date: dict[str, str] = {}
    counts = collections.Counter()
    with path.open(newline="", encoding="utf-8-sig") as f:
        for orig_idx, raw in enumerate(csv.DictReader(f)):
            counts["raw_rows"] += 1
            tag = raw["Tag"].strip()
            iso_date = normalize_s19a_date(raw["Date"])
            tag_to_date[tag] = iso_date

            n_clicks_f = parse_float(raw.get("nClicks"))
            dur = parse_float(raw.get("Duration"))
            tsto = parse_float(raw.get("TsTo"))
            if n_clicks_f is None or dur is None or tsto is None or dur <= 0:
                counts["dropped_invalid_core"] += 1
                continue
            n_clicks = int(round(n_clicks_f))
            icis = extract_active_icis(raw, n_clicks, 40)
            if icis is None:
                counts["dropped_ici_hygiene"] += 1
                continue
            if abs(sum(icis) - dur) > DUR_TOL_SEC:
                counts["dropped_dur_mismatch"] += 1
                continue

            focal_str = raw.get("Focal", "").strip()
            is_focal = focal_str in {"1", "1.0"}
            rows.append(
                {
                    "orig_idx": orig_idx,
                    "tag": tag,
                    "tag_day": tag[:-1],
                    "date": iso_date,
                    "tsto": tsto,
                    "duration": dur,
                    "mean_ici": dur / (n_clicks - 1),
                    "n_clicks": n_clicks,
                    "icis": icis,
                    "is_focal": is_focal,
                    "focal_raw": focal_str,
                    "guy_type": raw.get("guy_coda_type", "").strip(),
                    "dt_type": raw.get("decision_tree_coda_type", "").strip(),
                    "native_bout": raw.get("Bout", "").strip(),
                    "unit": raw.get("Unit", "").strip(),
                    "name": raw.get("Name", "").strip(),
                }
            )
            counts["valid_rows"] += 1
            if is_focal:
                counts["valid_focal_rows"] += 1
    return rows, tag_to_date, dict(counts)


def flag_s19a_cross_tag_dups(focal_rows: list[dict[str, Any]]) -> set[int]:
    by_tag_day: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for r in focal_rows:
        by_tag_day[r["tag_day"]].append(r)
    flagged: set[int] = set()
    for grp in by_tag_day.values():
        n = len(grp)
        for i in range(n):
            ri = grp[i]
            for j in range(i + 1, n):
                rj = grp[j]
                if ri["tag"] == rj["tag"] or ri["n_clicks"] != rj["n_clicks"]:
                    continue
                if all(
                    abs(a - b) <= CROSS_TAG_TOL_SEC
                    for a, b in zip(ri["icis"], rj["icis"])
                ):
                    flagged.add(ri["orig_idx"])
                    flagged.add(rj["orig_idx"])
    return flagged


def load_s01(
    path: Path, tag_to_date: dict[str, str]
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    rows: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    counts = collections.Counter()
    with path.open(newline="", encoding="utf-8-sig") as f:
        for orig_idx, raw in enumerate(csv.DictReader(f)):
            counts["raw_rows"] += 1
            rec = raw["REC"].strip()
            tag = rec[:6]
            if tag not in tag_to_date:
                counts["dropped_unmapped_tag"] += 1
                continue
            whale = raw.get("Whale", "").strip()
            if whale != "1":
                counts["non_focal_rows"] += 1
                continue
            n_clicks_f = parse_float(raw.get("nClicks"))
            dur = parse_float(raw.get("Duration"))
            tsto = parse_float(raw.get("TsTo"))
            if n_clicks_f is None or dur is None or tsto is None or dur <= 0:
                counts["dropped_invalid_core"] += 1
                continue
            n_clicks = int(round(n_clicks_f))
            icis = extract_active_icis(raw, n_clicks, 28)
            if icis is None:
                counts["dropped_ici_hygiene"] += 1
                continue
            if abs(sum(icis) - dur) > DUR_TOL_SEC:
                counts["dropped_dur_mismatch"] += 1
                continue

            key = (tag, round(tsto, 6), n_clicks, tuple(round(v, 6) for v in icis))
            if key in seen:
                counts["dropped_exact_dup"] += 1
                continue
            seen.add(key)

            rows.append(
                {
                    "orig_idx": orig_idx,
                    "tag": tag,
                    "rec": rec,
                    "date": tag_to_date[tag],
                    "tsto": tsto,
                    "duration": dur,
                    "mean_ici": dur / (n_clicks - 1),
                    "n_clicks": n_clicks,
                    "icis": icis,
                }
            )
            counts["valid_focal_rows"] += 1
    return rows, dict(counts)


def load_s782m(path: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, int]]:
    clean_dedup: list[dict[str, Any]] = []
    clean_all: list[dict[str, Any]] = []
    seen_raw: set[tuple[Any, ...]] = set()
    seen_clean: set[tuple[Any, ...]] = set()
    counts = collections.Counter()
    with path.open(newline="", encoding="utf-8-sig") as f:
        for orig_idx, raw in enumerate(csv.DictReader(f)):
            counts["raw_rows"] += 1
            iso_date = normalize_mdy_date(raw["date"])
            loc = raw["loc"].strip()
            n_clicks_f = parse_float(raw.get("nclicks"))
            dur = parse_float(raw.get("duration"))
            if n_clicks_f is None or dur is None or dur <= 0:
                counts["dropped_invalid_core"] += 1
                continue
            n_clicks = int(round(n_clicks_f))
            raw_icis = [parse_float(raw.get(f"ICI{idx}")) for idx in range(1, n_clicks)]
            if all(v is not None for v in raw_icis):
                raw_key = (
                    iso_date,
                    loc,
                    n_clicks,
                    tuple(round(v, 6) for v in raw_icis if v is not None),
                )
                if raw_key in seen_raw:
                    counts["raw_exact_dups"] += 1
                else:
                    seen_raw.add(raw_key)

            contam = raw.get("codacontam", "").strip().lower()
            if contam != "clean":
                counts["dropped_contam"] += 1
                continue

            icis = extract_active_icis(raw, n_clicks, 9)
            if icis is None:
                counts["dropped_ici_hygiene"] += 1
                continue
            if abs(sum(icis) - dur) > DUR_TOL_SEC:
                counts["dropped_dur_mismatch"] += 1
                continue

            codamax = parse_float(raw.get("codamax"))
            rec_obj = {
                "orig_idx": orig_idx,
                "date": iso_date,
                "loc": loc,
                "file": raw.get("file", "").strip(),
                "grpvar": raw.get("grpvar", "").strip(),
                "codatype": raw.get("codatype", "").strip(),
                "codamax": codamax if codamax is not None else -1.0,
                "duration": dur,
                "mean_ici": dur / (n_clicks - 1),
                "n_clicks": n_clicks,
            }
            clean_all.append(rec_obj)
            counts["clean_valid_rows"] += 1

            clean_key = (iso_date, loc, n_clicks, tuple(round(v, 6) for v in icis))
            if clean_key in seen_clean:
                counts["clean_exact_dups_removed"] += 1
                continue
            seen_clean.add(clean_key)
            clean_dedup.append(rec_obj)
            counts["clean_dedup_rows"] += 1
    return clean_dedup, clean_all, dict(counts)


def audit_s03(path: Path) -> dict[str, Any]:
    counts = collections.Counter()
    dates: set[str] = set()
    with path.open(newline="", encoding="utf-8-sig") as f:
        for raw in csv.DictReader(f):
            counts["raw_rows"] += 1
            d = raw.get("date", "").strip()
            if d:
                dates.add(d)
            dur = parse_float(raw.get("codadur"))
            icis: list[float] = []
            for idx in range(1, 26):
                v = parse_float(raw.get(f"ICI{idx}"))
                if v is None:
                    break
                icis.append(v)
            if (
                dur is not None
                and dur > 0
                and len(icis) >= 1
                and all(v >= ICI_MIN_SEC for v in icis)
                and abs(sum(icis) - dur) <= DUR_TOL_SEC
            ):
                counts["valid_rows"] += 1
    return {
        "status": "INELIGIBLE_NO_TIMESTAMPS_OR_RECORDING_ID",
        "raw_rows": counts["raw_rows"],
        "valid_rows": counts["valid_rows"],
        "n_dates": len(dates),
        "reason": (
            "S03 contains only date and codanum with no within-recording timestamps "
            "and no recording/file/bout identifier; any day-level count is constant "
            "within date and identically zeroed by within-date demeaning."
        ),
    }


def segment_time_bouts(
    rows: list[dict[str, Any]],
    group_field: str,
    t_bout: float,
    gap_mode: str = "offset",
    min_len: int = 2,
) -> list[dict[str, Any]]:
    by_group: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for r in rows:
        by_group[r[group_field]].append(r)

    out: list[dict[str, Any]] = []
    for gkey in sorted(by_group.keys()):
        grp = sorted(by_group[gkey], key=lambda r: (r["tsto"], r["orig_idx"]))
        bouts: list[list[dict[str, Any]]] = []
        cur: list[dict[str, Any]] = []
        for r in grp:
            if not cur:
                cur = [r]
            else:
                prev = cur[-1]
                if gap_mode == "offset":
                    gap = r["tsto"] - (prev["tsto"] + prev["duration"])
                elif gap_mode == "onset":
                    gap = r["tsto"] - prev["tsto"]
                else:
                    raise ValueError(f"Unknown gap_mode: {gap_mode}")
                if gap <= t_bout:
                    cur.append(r)
                else:
                    bouts.append(cur)
                    cur = [r]
        if cur:
            bouts.append(cur)

        for b_idx, bout in enumerate(bouts):
            L = len(bout)
            if L < min_len:
                continue
            bid = f"{gkey}::b{b_idx}"
            for pos_idx, r in enumerate(bout):
                rec = dict(r)
                rec["bout_id"] = bid
                rec["bout_len"] = L
                rec["order"] = pos_idx + 1
                rec["pos_norm"] = (pos_idx / (L - 1) - 0.5) if L > 1 else 0.0
                out.append(rec)
    return out


def segment_grouped_bouts(
    rows: list[dict[str, Any]],
    key_fn,
    min_len: int = 2,
) -> list[dict[str, Any]]:
    by_key: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for r in rows:
        by_key[key_fn(r)].append(r)
    out: list[dict[str, Any]] = []
    for bid in sorted(by_key.keys()):
        grp = by_key[bid]
        L = len(grp)
        if L < min_len:
            continue
        for pos_idx, r in enumerate(grp):
            rec = dict(r)
            rec["bout_id"] = bid
            rec["bout_len"] = L
            rec["pos_norm"] = (pos_idx / (L - 1) - 0.5) if L > 1 else 0.0
            out.append(rec)
    return out


def percentile(sorted_vals: list[float], p: float) -> float:
    n = len(sorted_vals)
    if n == 0:
        return float("nan")
    pos = p * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def fit_within_date_type(
    rows: list[dict[str, Any]],
    type_field: str,
    outcome_field: str = "duration",
    run_inference: bool = True,
    include_pos_control: bool = False,
) -> dict[str, Any]:
    strata: dict[tuple[str, str], list[dict[str, Any]]] = collections.defaultdict(list)
    for r in rows:
        tval = str(r[type_field]).strip()
        if not tval:
            continue
        strata[(r["date"], tval)].append(r)

    sxx_by_date: dict[str, float] = collections.defaultdict(float)
    sxy_by_date: dict[str, float] = collections.defaultdict(float)
    eligible_rows_by_date: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    n_strata = 0
    n_codas = 0
    bout_ids: set[str] = set()
    bout_lens: list[int] = []

    # For optional position control
    dx_all: list[float] = []
    dz_all: list[float] = []
    dy_all: list[float] = []

    for (d, tval), srows in sorted(strata.items()):
        if len(srows) < 2:
            continue
        xs = [math.log(r["bout_len"]) for r in srows]
        ys = [math.log(r[outcome_field]) for r in srows]
        xbar = sum(xs) / len(xs)
        ybar = sum(ys) / len(ys)
        dxs = [x - xbar for x in xs]
        dys = [y - ybar for y in ys]
        sxx = sum(dx * dx for dx in dxs)
        if sxx <= 1e-12:
            continue
        sxy = sum(dx * dy for dx, dy in zip(dxs, dys))
        sxx_by_date[d] += sxx
        sxy_by_date[d] += sxy
        n_strata += 1
        n_codas += len(srows)

        if include_pos_control:
            zs = [r["pos_norm"] for r in srows]
            zbar = sum(zs) / len(zs)
            dzs = [z - zbar for z in zs]
            dx_all.extend(dxs)
            dz_all.extend(dzs)
            dy_all.extend(dys)

        for r, dy in zip(srows, dys):
            bout_ids.add(r["bout_id"])
            eligible_rows_by_date[d].append(
                {
                    "type": tval,
                    "bout_id": r["bout_id"],
                    "bout_len": r["bout_len"],
                    "dy": dy,
                }
            )

    eligible_dates = sorted(d for d, v in sxx_by_date.items() if v > 1e-12)
    if not eligible_dates:
        return {
            "n_codas": 0,
            "n_bouts": 0,
            "n_strata": 0,
            "n_dates": 0,
            "beta_pooled": None,
            "beta_eq_date": None,
        }

    # Unique bout lengths among eligible rows
    seen_b: dict[str, int] = {}
    for d in eligible_dates:
        for r in eligible_rows_by_date[d]:
            seen_b[r["bout_id"]] = r["bout_len"]
    bout_lens = sorted(seen_b.values())

    tot_sxx = sum(sxx_by_date[d] for d in eligible_dates)
    tot_sxy = sum(sxy_by_date[d] for d in eligible_dates)
    beta_pooled = tot_sxy / tot_sxx
    date_betas = {d: sxy_by_date[d] / sxx_by_date[d] for d in eligible_dates}
    beta_eq_date = sum(date_betas.values()) / len(eligible_dates)

    res: dict[str, Any] = {
        "n_codas": n_codas,
        "n_bouts": len(seen_b),
        "n_strata": n_strata,
        "n_dates": len(eligible_dates),
        "median_bout_len": percentile([float(v) for v in bout_lens], 0.5),
        "max_bout_len": max(bout_lens),
        "beta_pooled": round(beta_pooled, 6),
        "beta_eq_date": round(beta_eq_date, 6),
        "n_dates_neg": sum(1 for v in date_betas.values() if v < 0),
        "n_dates_pos": sum(1 for v in date_betas.values() if v > 0),
    }

    if include_pos_control and dx_all:
        sxx = sum(a * a for a in dx_all)
        szz = sum(a * a for a in dz_all)
        sxz = sum(a * b for a, b in zip(dx_all, dz_all))
        sxy = sum(a * b for a, b in zip(dx_all, dy_all))
        szy = sum(a * b for a, b in zip(dz_all, dy_all))
        det = sxx * szz - sxz * sxz
        if abs(det) > 1e-12:
            beta_L_ctrl = (szz * sxy - sxz * szy) / det
            beta_pos_ctrl = (-sxz * sxy + sxx * szy) / det
            res["pos_controlled"] = {
                "beta_len_given_pos": round(beta_L_ctrl, 6),
                "beta_pos_given_len": round(beta_pos_ctrl, 6),
            }

    if not run_inference:
        return res

    # Date-cluster bootstrap (refitting OLS from scratch on each draw)
    D = len(eligible_dates)
    sxx_list = [sxx_by_date[d] for d in eligible_dates]
    sxy_list = [sxy_by_date[d] for d in eligible_dates]
    db_list = [date_betas[d] for d in eligible_dates]
    rng_boot = random.Random(BOOT_SEED)
    boot_p: list[float] = []
    boot_e: list[float] = []
    for _ in range(BOOT_DRAWS):
        num = 0.0
        den = 0.0
        esum = 0.0
        for _ in range(D):
            idx = rng_boot.randrange(D)
            num += sxy_list[idx]
            den += sxx_list[idx]
            esum += db_list[idx]
        boot_p.append(num / den)
        boot_e.append(esum / D)
    boot_p.sort()
    boot_e.sort()
    res["boot_ci95_pooled"] = [
        round(percentile(boot_p, 0.025), 6),
        round(percentile(boot_p, 0.975), 6),
    ]
    res["boot_ci95_eq_date"] = [
        round(percentile(boot_e, 0.025), 6),
        round(percentile(boot_e, 0.975), 6),
    ]

    # Within-date bout-label permutation (preserving bout clusters)
    # Pre-index per date
    date_perm_structs = []
    for d in eligible_dates:
        drows = eligible_rows_by_date[d]
        b_sorted = sorted(set(r["bout_id"] for r in drows))
        b_to_idx = {b: i for i, b in enumerate(b_sorted)}
        b_log_lens = [math.log(seen_b[b]) for b in b_sorted]
        by_type: dict[str, list[tuple[int, float]]] = collections.defaultdict(list)
        for r in drows:
            by_type[r["type"]].append((b_to_idx[r["bout_id"]], r["dy"]))
        type_groups = [by_type[t] for t in sorted(by_type.keys())]
        date_perm_structs.append((b_log_lens, type_groups))

    rng_perm = random.Random(PERM_SEED)
    ge_p = 0
    ge_e = 0
    abs_bp = abs(beta_pooled)
    abs_be = abs(beta_eq_date)
    for _ in range(PERM_DRAWS):
        tot_p_sxx = 0.0
        tot_p_sxy = 0.0
        eq_sum = 0.0
        eq_n = 0
        for b_log_lens, type_groups in date_perm_structs:
            perm_x = list(b_log_lens)
            rng_perm.shuffle(perm_x)
            d_sxx = 0.0
            d_sxy = 0.0
            for grp in type_groups:
                m = len(grp)
                xsum = 0.0
                for b_idx, _ in grp:
                    xsum += perm_x[b_idx]
                xbar = xsum / m
                sxx = 0.0
                sxy = 0.0
                for b_idx, dy in grp:
                    dx = perm_x[b_idx] - xbar
                    sxx += dx * dx
                    sxy += dx * dy
                if sxx > 1e-12:
                    d_sxx += sxx
                    d_sxy += sxy
            if d_sxx > 1e-12:
                tot_p_sxx += d_sxx
                tot_p_sxy += d_sxy
                eq_sum += d_sxy / d_sxx
                eq_n += 1
        if tot_p_sxx > 1e-12:
            bp_perm = tot_p_sxy / tot_p_sxx
            if abs(bp_perm) >= abs_bp - 1e-15:
                ge_p += 1
        if eq_n > 0:
            be_perm = eq_sum / eq_n
            if abs(be_perm) >= abs_be - 1e-15:
                ge_e += 1

    res["perm_p_pooled"] = round((1 + ge_p) / (PERM_DRAWS + 1), 6)
    res["perm_p_eq_date"] = round((1 + ge_e) / (PERM_DRAWS + 1), 6)

    # LODO sensitivity
    if D >= 2:
        lodo_p: list[tuple[str, float]] = []
        lodo_e: list[tuple[str, float]] = []
        for drop_d in eligible_dates:
            rem_sxx = tot_sxx - sxx_by_date[drop_d]
            rem_sxy = tot_sxy - sxy_by_date[drop_d]
            lodo_p.append((drop_d, rem_sxy / rem_sxx))
            rem_e = (sum(date_betas.values()) - date_betas[drop_d]) / (D - 1)
            lodo_e.append((drop_d, rem_e))
        min_p = min(lodo_p, key=lambda kv: kv[1])
        max_p = max(lodo_p, key=lambda kv: kv[1])
        min_e = min(lodo_e, key=lambda kv: kv[1])
        max_e = max(lodo_e, key=lambda kv: kv[1])
        res["lodo_pooled"] = {
            "min": round(min_p[1], 6),
            "min_drop_date": min_p[0],
            "max": round(max_p[1], 6),
            "max_drop_date": max_p[0],
            "all_same_sign": (
                (min_p[1] < 0 and max_p[1] < 0) or (min_p[1] > 0 and max_p[1] > 0)
            ),
        }
        res["lodo_eq_date"] = {
            "min": round(min_e[1], 6),
            "min_drop_date": min_e[0],
            "max": round(max_e[1], 6),
            "max_drop_date": max_e[0],
            "all_same_sign": (
                (min_e[1] < 0 and max_e[1] < 0) or (min_e[1] > 0 and max_e[1] > 0)
            ),
        }

    return res


def order_control(rows: list[dict[str, Any]]) -> dict[str, float]:
    """Added after scoring. Can pos_norm see a drift that follows the order of a coda in its bout?"""
    strata: dict[tuple[str, str], list[dict[str, Any]]] = collections.defaultdict(list)
    for r in rows:
        if r["guy_type"]:
            strata[(r["date"], r["guy_type"])].append(r)
    cols = {
        "len": lambda r: math.log(r["bout_len"]),
        "pos": lambda r: r["pos_norm"],
        "order": lambda r: math.log(r["order"]),
        "real": lambda r: math.log(r["duration"]),
        "drift": lambda r: -0.05 * math.log(r["order"]),
    }
    dev: dict[str, list[float]] = {k: [] for k in cols}
    for srows in strata.values():
        if len({r["bout_len"] for r in srows}) < 2:
            continue
        for k, fn in cols.items():
            vals = [fn(r) for r in srows]
            mean = sum(vals) / len(vals)
            dev[k].extend(v - mean for v in vals)

    def dot(a: str, b: str) -> float:
        return sum(x * y for x, y in zip(dev[a], dev[b]))

    def slope(y: str, ctrl: str) -> float:
        det = dot("len", "len") * dot(ctrl, ctrl) - dot("len", ctrl) ** 2
        return (dot(ctrl, ctrl) * dot("len", y) - dot("len", ctrl) * dot(ctrl, y)) / det

    res = {
        "r_pos_norm_with_len": dot("len", "pos") / math.sqrt(dot("len", "len") * dot("pos", "pos")),
        "r_ln_order_with_len": dot("len", "order") / math.sqrt(dot("len", "len") * dot("order", "order")),
        "real_given_ln_order": slope("real", "order"),
        "drift_only_raw": dot("len", "drift") / dot("len", "len"),
        "drift_only_given_pos_norm": slope("drift", "pos"),
        "drift_only_given_ln_order": slope("drift", "order"),
    }
    return {k: round(v, 6) + 0.0 for k, v in res.items()}


def by_tag(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Added after scoring. Groups are (tag, type). Limits resample dates, p shuffles bout lengths within a date or within a tag."""
    grouped = [dict(r, tag_type=f"{r['tag']}|{r['guy_type']}" if r["guy_type"] else "") for r in rows]
    res = fit_within_date_type(grouped, "tag_type")
    res["perm_p_pooled_within_tag"] = fit_within_date_type(
        [dict(r, date=r["tag"]) for r in rows], "guy_type"
    )["perm_p_pooled"]
    return res


def dates_with_two_tags(rows: list[dict[str, Any]]) -> int:
    tags: dict[str, set[str]] = collections.defaultdict(set)
    for r in rows:
        tags[r["date"]].add(r["tag"])
    return sum(len(v) > 1 for v in tags.values())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=None, help="Directory with S01/S19A/S782M/S03")
    parser.add_argument(
        "--out",
        default="experiments/bout-menzerath-compression/results.json",
        help="Output JSON path",
    )
    args = parser.parse_args()

    data_dir = resolve_data_dir(args.data_dir)
    verified_sha = verify_inputs(data_dir)

    s19a_all, tag_to_date, s19a_counts = load_s19a(data_dir / PINNED_SHA256["S19A"][0])
    s19a_focal = [r for r in s19a_all if r["is_focal"]]
    dup_ids = flag_s19a_cross_tag_dups(s19a_focal)
    s19a_focal_dedup = [r for r in s19a_focal if r["orig_idx"] not in dup_ids]
    s19a_counts["cross_tag_dup_rows_dropped"] = len(dup_ids)
    s19a_counts["valid_focal_dedup_rows"] = len(s19a_focal_dedup)

    s01_focal, s01_counts = load_s01(data_dir / PINNED_SHA256["S01"][0], tag_to_date)
    s782m_dedup, s782m_all_clean, s782m_counts = load_s782m(
        data_dir / PINNED_SHA256["S782M"][0]
    )
    s03_audit = audit_s03(data_dir / PINNED_SHA256["S03"][0])

    # Primary S19A focal (T_bout = 10 s, L >= 2, within-(Date, guy_coda_type))
    s19a_b10 = segment_time_bouts(s19a_focal, "tag", t_bout=10.0, gap_mode="offset", min_len=2)
    s19a_b5 = segment_time_bouts(s19a_focal, "tag", t_bout=5.0, gap_mode="offset", min_len=2)
    s19a_b20 = segment_time_bouts(s19a_focal, "tag", t_bout=20.0, gap_mode="offset", min_len=2)
    s19a_b10_onset = segment_time_bouts(s19a_focal, "tag", t_bout=10.0, gap_mode="onset", min_len=2)
    s19a_b10_min1 = segment_time_bouts(s19a_focal, "tag", t_bout=10.0, gap_mode="offset", min_len=1)
    s19a_native = segment_grouped_bouts(
        s19a_focal, key_fn=lambda r: f"{r['tag']}::nb{r['native_bout']}", min_len=2
    )
    s19a_dedup_b10 = segment_time_bouts(
        s19a_focal_dedup, "tag", t_bout=10.0, gap_mode="offset", min_len=2
    )
    s19a_all_b10 = segment_time_bouts(s19a_all, "tag", t_bout=10.0, gap_mode="offset", min_len=2)

    primary_s19a = fit_within_date_type(
        s19a_b10, "guy_type", outcome_field="duration", run_inference=True, include_pos_control=True
    )
    primary_s19a_ici = fit_within_date_type(
        s19a_b10, "guy_type", outcome_field="mean_ici", run_inference=True, include_pos_control=False
    )

    sensitivities_s19a = {
        "T_bout_5s": fit_within_date_type(s19a_b5, "guy_type", "duration", True),
        "T_bout_20s": fit_within_date_type(s19a_b20, "guy_type", "duration", True),
        "onset_gap_10s": fit_within_date_type(s19a_b10_onset, "guy_type", "duration", True),
        "min_bout_len_1": fit_within_date_type(s19a_b10_min1, "guy_type", "duration", True),
        "native_bout_col": fit_within_date_type(s19a_native, "guy_type", "duration", True),
        "cross_tag_dedup": fit_within_date_type(s19a_dedup_b10, "guy_type", "duration", True),
        "decision_tree_type": fit_within_date_type(s19a_b10, "dt_type", "duration", True),
        "nClicks_stratum": fit_within_date_type(s19a_b10, "n_clicks", "duration", True),
        "all_whales_10s": fit_within_date_type(s19a_all_b10, "guy_type", "duration", True),
    }

    # Per-type heterogeneity in S19A primary (>= 20 eligible codas & >= 3 eligible dates)
    per_type_s19a: dict[str, Any] = {}
    all_types = sorted(set(r["guy_type"] for r in s19a_b10 if r["guy_type"]))
    for ctype in all_types:
        sub = [r for r in s19a_b10 if r["guy_type"] == ctype]
        fit = fit_within_date_type(sub, "guy_type", "duration", run_inference=False)
        if fit["n_codas"] >= 20 and fit["n_dates"] >= 3:
            per_type_s19a[ctype] = fit

    # Per-unit heterogeneity in S19A primary
    per_unit_s19a: dict[str, Any] = {}
    all_units = sorted(set(r["unit"] for r in s19a_b10 if r["unit"]))
    for unit in all_units:
        sub = [r for r in s19a_b10 if r["unit"] == unit]
        fit = fit_within_date_type(sub, "guy_type", "duration", run_inference=False)
        if fit["n_codas"] >= 20 and fit["n_dates"] >= 2:
            per_unit_s19a[unit] = fit

    # Overlapping S01 focal check
    s01_b10 = segment_time_bouts(s01_focal, "tag", t_bout=10.0, gap_mode="offset", min_len=2)
    s01_b5 = segment_time_bouts(s01_focal, "tag", t_bout=5.0, gap_mode="offset", min_len=2)
    s01_b20 = segment_time_bouts(s01_focal, "tag", t_bout=20.0, gap_mode="offset", min_len=2)
    s01_rec_b10 = segment_time_bouts(s01_focal, "rec", t_bout=10.0, gap_mode="offset", min_len=2)
    s01_results = {
        "primary_10s_nClicks": fit_within_date_type(s01_b10, "n_clicks", "duration", True),
        "T_bout_5s_nClicks": fit_within_date_type(s01_b5, "n_clicks", "duration", True),
        "T_bout_20s_nClicks": fit_within_date_type(s01_b20, "n_clicks", "duration", True),
        "within_REC_10s_nClicks": fit_within_date_type(s01_rec_b10, "n_clicks", "duration", True),
    }

    # Secondary S782M coarse file-count proxy
    s782m_file = segment_grouped_bouts(
        s782m_dedup, key_fn=lambda r: f"{r['date']}::{r['loc']}::{r['file']}", min_len=2
    )
    s782m_file_allclean = segment_grouped_bouts(
        s782m_all_clean, key_fn=lambda r: f"{r['date']}::{r['loc']}::{r['file']}", min_len=2
    )
    s782m_file_conf = segment_grouped_bouts(
        [r for r in s782m_dedup if r["codamax"] >= 0.80],
        key_fn=lambda r: f"{r['date']}::{r['loc']}::{r['file']}",
        min_len=2,
    )
    s782m_bal = [r for r in s782m_file if r["loc"] == "BAL"]
    s782m_hel = [r for r in s782m_file if r["loc"] == "HEL"]

    s782m_primary = fit_within_date_type(s782m_file, "codatype", "duration", True)
    s782m_results = {
        "primary_file_codatype": s782m_primary,
        "primary_file_mean_ici": fit_within_date_type(s782m_file, "codatype", "mean_ici", True),
        "file_nClicks": fit_within_date_type(s782m_file, "n_clicks", "duration", True),
        "file_codamax_ge_080": fit_within_date_type(s782m_file_conf, "codatype", "duration", True),
        "file_without_dedup": fit_within_date_type(
            s782m_file_allclean, "codatype", "duration", True
        ),
        "BAL_file_codatype": fit_within_date_type(s782m_bal, "codatype", "duration", True),
        "HEL_file_codatype": fit_within_date_type(s782m_hel, "codatype", "duration", True),
    }

    # Pre-registered verdict logic
    s19_bp = primary_s19a["beta_pooled"]
    s19_ci = primary_s19a["boot_ci95_pooled"]
    s19_p = primary_s19a["perm_p_pooled"]
    s19_be = primary_s19a["beta_eq_date"]
    s19_lodo_ok = primary_s19a["lodo_pooled"]["all_same_sign"]
    s19_b5_bp = sensitivities_s19a["T_bout_5s"]["beta_pooled"]
    s19_b20_bp = sensitivities_s19a["T_bout_20s"]["beta_pooled"]
    s19_dd_bp = sensitivities_s19a["cross_tag_dedup"]["beta_pooled"]

    s78_bp = s782m_primary["beta_pooled"]
    s78_ci = s782m_primary["boot_ci95_pooled"]
    s78_p = s782m_primary["perm_p_pooled"]

    s19_neg_clear = (
        s19_bp <= -0.02
        and s19_ci[1] < 0.0
        and s19_p < 0.05
        and s19_be < 0.0
        and s19_b5_bp < 0.0
        and s19_b20_bp < 0.0
        and s19_dd_bp < 0.0
        and s19_lodo_ok
    )
    s19_pos_clear = (
        s19_bp >= 0.02
        and s19_ci[0] > 0.0
        and s19_p < 0.05
        and s19_be > 0.0
        and s19_b5_bp > 0.0
        and s19_b20_bp > 0.0
        and s19_dd_bp > 0.0
        and s19_lodo_ok
    )
    s78_neg_clear = s78_bp < 0.0 and s78_ci[1] < 0.0 and s78_p < 0.05

    if s19_neg_clear and s78_neg_clear:
        verdict = "SUPPORTED_CROSS_OCEAN"
        destination = "theories/current/bout-menzerath-compression.md"
    elif s19_pos_clear:
        verdict = "REVERSED"
        destination = "theories/failed/bout-menzerath-compression.md"
    else:
        verdict = "HETEROGENEOUS_OR_NULL"
        destination = "theories/failed/bout-menzerath-compression.md"

    # Added after scoring. Nothing below enters the verdict.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
    import coda_pairs  # the register of codas that two tags recorded, tools/coda-pairs.md

    partners = coda_pairs.other("S19A")
    focal_lines = {r["orig_idx"] + 2 for r in s19a_focal}
    in_register = {n for n in focal_lines if partners.get(n, set()) & focal_lines}
    added = {
        "order_control": order_control(s19a_b10),
        "dates_with_two_or_more_tags": {
            "all_valid_rows": dates_with_two_tags(s19a_all),
            "focal_rows": dates_with_two_tags(s19a_focal),
            "primary_bouts": dates_with_two_tags(s19a_b10),
        },
        "by_tag_10s": by_tag(s19a_b10),
        "by_tag_20s": by_tag(s19a_b20),
        "only_1+1+3": fit_within_date_type([r for r in s19a_b10 if r["guy_type"] == "1+1+3"], "guy_type"),
        "without_1+1+3": fit_within_date_type([r for r in s19a_b10 if r["guy_type"] != "1+1+3"], "guy_type"),
        "register_rows": len(in_register),
        "register_rows_also_in_2ms_rule": len(in_register & {i + 2 for i in dup_ids}),
        "register_dedup": fit_within_date_type(
            segment_time_bouts([r for r in s19a_focal if r["orig_idx"] + 2 not in in_register], "tag", 10.0),
            "guy_type",
        ),
        "units_below_the_cut": {
            u: fit_within_date_type([r for r in s19a_b10 if r["unit"] == u], "guy_type", run_inference=False)
            for u in all_units
            if u not in per_unit_s19a
        },
    }

    output = {
        "experiment": "bout-menzerath-compression",
        "frozen_plan_commit": "c25ccc132",
        "seeds": {"bootstrap": BOOT_SEED, "permutation": PERM_SEED},
        "draws": {"bootstrap": BOOT_DRAWS, "permutation": PERM_DRAWS},
        "verified_sha256": verified_sha,
        "hygiene_counts": {
            "S19A": s19a_counts,
            "S01": s01_counts,
            "S782M": s782m_counts,
            "S03": s03_audit,
        },
        "verdict": verdict,
        "destination": destination,
        "decision_checks": {
            "s19a_neg_clear": s19_neg_clear,
            "s19a_pos_clear": s19_pos_clear,
            "s782m_neg_clear": s78_neg_clear,
        },
        "S19A_primary_duration": primary_s19a,
        "S19A_primary_mean_ici": primary_s19a_ici,
        "S19A_sensitivities": sensitivities_s19a,
        "S19A_per_type": per_type_s19a,
        "S19A_per_unit": per_unit_s19a,
        "S01_overlap_check": s01_results,
        "S782M_coarse_file_proxy": s782m_results,
        "added_after_scoring": added,
    }

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(output, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} | verdict={verdict} | destination={destination}")


if __name__ == "__main__":
    main()
