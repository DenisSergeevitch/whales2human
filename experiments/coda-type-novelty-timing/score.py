#!/usr/bin/env python3
"""Score first-occurrence / switch-in vs. repeated coda-type timing across oceans.

Standard-library only (Python 3.11+). Implements the frozen pre-registration plan in
experiments/coda-type-novelty-timing/plan.md.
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
import sys
from collections import defaultdict
from pathlib import Path

S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S782M_SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"

S19A_FILENAME = "dswp-2014-2016-retagged-maor-2025.csv"
S782M_FILENAME = "data_MedSpermWhales_AnalysedCodas.csv"

BAD_TYPE_TOKENS = {"", "NA", "N/A", "#N/A", "UNK", "UNKNOWN", "NOISE", "UNCLASSIFIED"}
HEBREW_MONTHS = {"מרץ": 3, "מאי": 5}

# T-3340 33 second-row duplicate codanums in S782M (sensitivity check)
T3340_SECOND_CODANUMS = frozenset({
    *range(135, 149),
    278, 279,
    1029, 1030, *range(1032, 1039),
    2976,
    3090, 3091, 3092, 3095, 3096,
    5917, 6101,
})

BOUT_GAP_S = 10.0
SINGLE_TAG_DUP_TIME_S = 1.0
SINGLE_TAG_DUP_ICI_S = 0.002

SEED = 20261228
BOOT_B = 2000
PERM_P = 2000
DET_EPS = 1e-12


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


def parse_s19a_date(raw: str | None) -> str | None:
    s = (raw or "").strip()
    if not s:
        return None
    parts = s.replace("/", "-").split("-")
    if len(parts) != 3:
        return None
    try:
        day = int(parts[0])
        m_str = parts[1].strip()
        if m_str in HEBREW_MONTHS:
            month = HEBREW_MONTHS[m_str]
        else:
            month = int(m_str)
        year = int(parts[2])
        return datetime.date(year, month, day).isoformat()
    except (ValueError, TypeError):
        return None


def parse_s782m_date(row: dict[str, str]) -> str | None:
    try:
        y = int(float((row.get("year") or "").strip()))
        m = int(float((row.get("month") or "").strip()))
        d = int(float((row.get("day") or "").strip()))
        return datetime.date(y, m, d).isoformat()
    except (ValueError, TypeError):
        return None


def load_coda_pairs_second_lines(coda_pairs_csv: Path, table: str = "S19A") -> set[int]:
    """Return 1-based file line numbers to exclude per tools/coda-pairs.csv."""
    second_lines: set[int] = set()
    with coda_pairs_csv.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("table") or "").strip() != table:
                continue
            line = int(r["line"])
            other_line = int(r["other_line"])
            ct = int(r["click_twice"]) if (r.get("click_twice") or "").strip() else 0
            second_lines.add(ct if ct else max(line, other_line))
    return second_lines


def load_coda_pairs_dual_focal_lines(
    s19a_path: Path, coda_pairs_csv: Path, table: str = "S19A"
) -> tuple[set[int], int]:
    """Return all 1-based line numbers from pairs where BOTH rows have Focal == 1."""
    focal_lines: set[int] = set()
    with s19a_path.open("r", encoding="utf-8-sig", newline="") as f:
        for line_no, r in enumerate(csv.DictReader(f), start=2):
            if parse_float(r.get("Focal")) == 1.0:
                focal_lines.add(line_no)

    dual_lines: set[int] = set()
    n_pairs = 0
    with coda_pairs_csv.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("table") or "").strip() != table:
                continue
            l1 = int(r["line"])
            l2 = int(r["other_line"])
            if l1 in focal_lines and l2 in focal_lines:
                n_pairs += 1
                dual_lines.add(l1)
                dual_lines.add(l2)
    return dual_lines, n_pairs


def load_s19a(
    path: Path, coda_pairs_csv: Path, drop_both_dual_focal: bool = False
) -> tuple[list[dict], dict[str, int]]:
    actual_sha = sha256_file(path)
    if actual_sha != S19A_SHA:
        raise ValueError(f"S19A SHA-256 mismatch: {actual_sha} != {S19A_SHA}")

    coda_pairs_drop = load_coda_pairs_second_lines(coda_pairs_csv, "S19A")
    counts: dict[str, int] = defaultdict(int)
    if drop_both_dual_focal:
        dual_lines, n_dual_pairs = load_coda_pairs_dual_focal_lines(path, coda_pairs_csv, "S19A")
        counts["n_dual_focal_pairs"] = n_dual_pairs
        coda_pairs_drop = coda_pairs_drop | dual_lines
    candidates: list[dict] = []

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for line_no, r in enumerate(csv.DictReader(f), start=2):
            counts["total_rows"] += 1
            focal = parse_float(r.get("Focal"))
            if focal != 1.0:
                counts["drop_non_focal"] += 1
                continue
            if line_no in coda_pairs_drop:
                counts["drop_coda_pairs_multitag"] += 1
                continue
            date_iso = parse_s19a_date(r.get("Date"))
            if date_iso is None:
                counts["drop_bad_date"] += 1
                continue
            tag = (r.get("Tag") or "").strip()
            if not tag:
                counts["drop_missing_tag"] += 1
                continue
            tsto = parse_float(r.get("TsTo"))
            if tsto is None:
                counts["drop_bad_tsto"] += 1
                continue
            nc_f = parse_float(r.get("nClicks"))
            if nc_f is None or int(nc_f) < 3 or int(nc_f) > 41:
                counts["drop_bad_nclicks"] += 1
                continue
            nc = int(nc_f)
            ctype = (r.get("guy_coda_type") or "").strip()
            if ctype.upper() in BAD_TYPE_TOKENS:
                counts["drop_bad_type"] += 1
                continue
            icis: list[float] = []
            ok = True
            for k in range(1, nc):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v <= 0.0:
                    ok = False
                    break
                icis.append(v)
            if not ok:
                counts["drop_bad_ici"] += 1
                continue
            dur = sum(icis)
            if dur <= 0.0:
                counts["drop_bad_ici"] += 1
                continue
            rel = tuple(v / dur for v in icis)
            candidates.append({
                "line": line_no,
                "date": date_iso,
                "seq_unit": tag,
                "tsto": tsto,
                "nclicks": nc,
                "coda_type": ctype,
                "icis": tuple(icis),
                "dur": dur,
                "ln_dur": math.log(dur),
                "rel": rel,
            })

    # Group by (date, tag), sort by (tsto, line), apply single-tag duplicate check
    by_dt: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in candidates:
        by_dt[(row["date"], row["seq_unit"])].append(row)

    kept_rows: list[dict] = []
    n_bouts = 0
    for key in sorted(by_dt):
        seq = sorted(by_dt[key], key=lambda x: (x["tsto"], x["line"]))
        deduped: list[dict] = []
        for row in seq:
            is_dup = False
            # Check backwards against recent kept rows within SINGLE_TAG_DUP_TIME_S
            for prev in reversed(deduped):
                if row["tsto"] - prev["tsto"] > SINGLE_TAG_DUP_TIME_S:
                    break
                if prev["nclicks"] == row["nclicks"] and all(
                    abs(a - b) <= SINGLE_TAG_DUP_ICI_S
                    for a, b in zip(prev["icis"], row["icis"])
                ):
                    is_dup = True
                    break
            if is_dup:
                counts["drop_single_tag_dup"] += 1
                continue
            deduped.append(row)

        # Segment bouts (TsTo gap <= 10.0 s) and label token classes
        bout_idx = -1
        pos = 0
        prev_tsto = None
        prev_type = None
        for row in deduped:
            if prev_tsto is None or (row["tsto"] - prev_tsto) > BOUT_GAP_S:
                bout_idx += 1
                n_bouts += 1
                pos = 0
                prev_type = None
            else:
                pos += 1
            row["bout_id"] = bout_idx
            row["pos"] = pos
            row["is_first"] = (pos == 0)
            row["is_switch_in_within"] = (pos >= 1 and row["coda_type"] != prev_type)
            row["is_novel_all"] = (pos == 0 or row["coda_type"] != prev_type)
            row["is_repeat"] = (pos >= 1 and row["coda_type"] == prev_type)
            prev_tsto = row["tsto"]
            prev_type = row["coda_type"]
            kept_rows.append(row)

    counts["kept_rows"] = len(kept_rows)
    counts["n_bouts"] = n_bouts
    counts["n_dates"] = len({r["date"] for r in kept_rows})
    counts["n_tags"] = len({r["seq_unit"] for r in kept_rows})
    return kept_rows, dict(counts)


def load_s782m(
    path: Path,
    loc_filter: str | None = None,
    min_codamax: float | None = None,
    drop_t3340: bool = False,
) -> tuple[list[dict], dict[str, int]]:
    actual_sha = sha256_file(path)
    if actual_sha != S782M_SHA:
        raise ValueError(f"S782M SHA-256 mismatch: {actual_sha} != {S782M_SHA}")

    counts: dict[str, int] = defaultdict(int)
    candidates: list[dict] = []

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for line_no, r in enumerate(csv.DictReader(f), start=2):
            counts["total_rows"] += 1
            contam = (r.get("codacontam") or "").strip().lower()
            if contam != "clean":
                counts["drop_contam"] += 1
                continue
            date_iso = parse_s782m_date(r)
            if date_iso is None:
                counts["drop_bad_date"] += 1
                continue
            loc = (r.get("loc") or "").strip().upper()
            if loc not in {"BAL", "HEL"}:
                counts["drop_bad_loc"] += 1
                continue
            if loc_filter is not None and loc != loc_filter:
                counts["drop_loc_filter"] += 1
                continue
            codamax = parse_float(r.get("codamax"))
            if min_codamax is not None:
                if codamax is None or codamax < min_codamax:
                    counts["drop_codamax"] += 1
                    continue
            file_id = (r.get("file") or "").strip()
            if not file_id:
                counts["drop_missing_file"] += 1
                continue
            codanum_f = parse_float(r.get("codanum"))
            if codanum_f is None:
                counts["drop_bad_codanum"] += 1
                continue
            codanum = int(codanum_f)
            if drop_t3340 and codanum in T3340_SECOND_CODANUMS:
                counts["drop_t3340_dup"] += 1
                continue
            nc_f = parse_float(r.get("nclicks"))
            if nc_f is None or int(nc_f) < 3 or int(nc_f) > 10:
                counts["drop_bad_nclicks"] += 1
                continue
            nc = int(nc_f)
            ctype = (r.get("codatype") or "").strip()
            if ctype.upper() in BAD_TYPE_TOKENS:
                counts["drop_bad_type"] += 1
                continue
            icis: list[float] = []
            ok = True
            for k in range(1, nc):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v <= 0.0:
                    ok = False
                    break
                icis.append(v)
            if not ok:
                counts["drop_bad_ici"] += 1
                continue
            dur = sum(icis)
            if dur <= 0.0:
                counts["drop_bad_ici"] += 1
                continue
            rel = tuple(v / dur for v in icis)
            candidates.append({
                "line": line_no,
                "date": date_iso,
                "seq_unit": f"{loc}:{file_id}",
                "loc": loc,
                "file": file_id,
                "codanum": codanum,
                "codamax": codamax,
                "nclicks": nc,
                "coda_type": ctype,
                "icis": tuple(icis),
                "dur": dur,
                "ln_dur": math.log(dur),
                "rel": rel,
            })

    # Group by (date, seq_unit), sort by (codanum, line), drop exact duplicates
    by_df: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in candidates:
        by_df[(row["date"], row["seq_unit"])].append(row)

    kept_rows: list[dict] = []
    n_files = 0
    for key in sorted(by_df):
        seq = sorted(by_df[key], key=lambda x: (x["codanum"], x["line"]))
        seen_exact: set[tuple[int, tuple[int, ...]]] = set()
        deduped: list[dict] = []
        for row in seq:
            sig = (row["nclicks"], tuple(round(v * 1_000_000) for v in row["icis"]))
            if sig in seen_exact:
                counts["drop_exact_dup"] += 1
                continue
            seen_exact.add(sig)
            deduped.append(row)

        if not deduped:
            continue
        n_files += 1
        prev_type = None
        for pos, row in enumerate(deduped):
            row["pos"] = pos
            row["is_first"] = (pos == 0)
            row["is_switch_in_within"] = (pos >= 1 and row["coda_type"] != prev_type)
            row["is_novel_all"] = (pos == 0 or row["coda_type"] != prev_type)
            row["is_repeat"] = (pos >= 1 and row["coda_type"] == prev_type)
            prev_type = row["coda_type"]
            kept_rows.append(row)

    counts["kept_rows"] = len(kept_rows)
    counts["n_files"] = n_files
    counts["n_dates"] = len({r["date"] for r in kept_rows})
    return kept_rows, dict(counts)


def deterministic_seed(tag: str) -> int:
    digest = hashlib.sha256(f"{SEED}:{tag}".encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def percentile(sorted_vals: list[float], q: float) -> float:
    n = len(sorted_vals)
    if n == 0:
        return float("nan")
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def build_strata(
    rows: list[dict],
    contrast: str,
    outcome: str,
    centroid_mode: str = "contrast_specific",
) -> list[dict]:
    """Build matched strata for a given contrast and outcome.

    contrast in {"A1_switch_in_within", "A2_novel_all", "A3_first_in_bout"}
    outcome in {"tempo", "rhythm_dev"}
    centroid_mode in {"contrast_specific", "full_stratum"}:
      - "contrast_specific": compute r_bar over tokens retained in the contrast
        (matches the originally scored results; excludes pos == 0 in A1).
      - "full_stratum": compute r_bar over all kept tokens in
        (Date, Tag/File, CodaType, nClicks) before contrast filtering
        (matches plan.md line 16 literally).
    """
    if centroid_mode not in {"contrast_specific", "full_stratum"}:
        raise ValueError(f"Unknown centroid_mode: {centroid_mode}")

    full_centroids: dict[tuple, list[float]] = {}
    if outcome == "rhythm_dev" and centroid_mode == "full_stratum":
        full_by_s: dict[tuple, list[dict]] = defaultdict(list)
        for r in rows:
            full_by_s[(r["date"], r["seq_unit"], r["coda_type"], r["nclicks"])].append(r)
        for skey, rs in full_by_s.items():
            dim = len(rs[0]["rel"])
            n_all = len(rs)
            full_centroids[skey] = [
                sum(r["rel"][j] for r in rs) / n_all
                for j in range(dim)
            ]

    grouped: dict[tuple, list[tuple[int, dict]]] = defaultdict(list)
    for r in rows:
        if contrast == "A1_switch_in_within":
            if r["is_switch_in_within"]:
                grp = 1
            elif r["is_repeat"]:
                grp = 0
            else:
                continue
        elif contrast == "A2_novel_all":
            if r["is_novel_all"]:
                grp = 1
            elif r["is_repeat"]:
                grp = 0
            else:
                continue
        elif contrast == "A3_first_in_bout":
            if r["is_first"]:
                grp = 1
            elif r["is_repeat"]:
                grp = 0
            else:
                continue
        else:
            raise ValueError(f"Unknown contrast: {contrast}")

        if outcome == "tempo":
            skey = (r["date"], r["seq_unit"], r["coda_type"])
        elif outcome == "rhythm_dev":
            skey = (r["date"], r["seq_unit"], r["coda_type"], r["nclicks"])
        else:
            raise ValueError(f"Unknown outcome: {outcome}")
        grouped[skey].append((grp, r))

    strata: list[dict] = []
    for skey in sorted(grouped):
        items = grouped[skey]
        n1 = sum(1 for g, _ in items if g == 1)
        n0 = len(items) - n1
        if n1 < 1 or n0 < 1:
            continue
        if outcome == "rhythm_dev" and (n1 + n0) < 3:
            continue

        if outcome == "tempo":
            ys = [r["ln_dur"] for _, r in items]
        else:
            dim = len(items[0][1]["rel"])
            if centroid_mode == "full_stratum":
                centroid = full_centroids[skey]
            else:
                n_tot = len(items)
                centroid = [
                    sum(r["rel"][j] for _, r in items) / n_tot
                    for j in range(dim)
                ]
            ys = [
                math.sqrt(sum((r["rel"][j] - centroid[j]) ** 2 for j in range(dim)))
                for _, r in items
            ]

        gs = [g for g, _ in items]
        log_ps = [math.log1p(r["pos"]) for _, r in items]
        lin_ps = [float(r["pos"]) for _, r in items]

        n_tot = len(items)
        mean_y = sum(ys) / n_tot
        mean_lp = sum(log_ps) / n_tot
        mean_linp = sum(lin_ps) / n_tot

        y_tilde = [y - mean_y for y in ys]
        lp_tilde = [p - mean_lp for p in log_ps]
        linp_tilde = [p - mean_linp for p in lin_ps]

        w = (n1 * n0) / n_tot
        sum_y1 = sum(y for g, y in zip(gs, ys) if g == 1)
        sum_y0 = sum(y for g, y in zip(gs, ys) if g == 0)
        diff = (sum_y1 / n1) - (sum_y0 / n0)

        s_iy = sum(yt for g, yt in zip(gs, y_tilde) if g == 1)
        s_ig = sum(pt for g, pt in zip(gs, lp_tilde) if g == 1)
        s_gg = sum(pt * pt for pt in lp_tilde)
        s_gy = sum(pt * yt for pt, yt in zip(lp_tilde, y_tilde))

        s_ig_lin = sum(pt for g, pt in zip(gs, linp_tilde) if g == 1)
        s_gg_lin = sum(pt * pt for pt in linp_tilde)
        s_gy_lin = sum(pt * yt for pt, yt in zip(linp_tilde, y_tilde))

        strata.append({
            "key": skey,
            "date": skey[0],
            "coda_type": skey[2],
            "n1": n1,
            "n0": n0,
            "n": n_tot,
            "w": w,
            "diff": diff,
            "y_tilde": y_tilde,
            "lp_tilde": lp_tilde,
            "s_iy": s_iy,
            "s_ig": s_ig,
            "s_gg": s_gg,
            "s_gy": s_gy,
            "s_ig_lin": s_ig_lin,
            "s_gg_lin": s_gg_lin,
            "s_gy_lin": s_gy_lin,
        })
    return strata


def solve_2x2(a11: float, a12: float, a22: float, b1: float, b2: float) -> tuple[float | None, float | None]:
    det = a11 * a22 - a12 * a12
    if det <= DET_EPS:
        return None, None
    beta1 = (a22 * b1 - a12 * b2) / det
    beta2 = (a11 * b2 - a12 * b1) / det
    return beta1, beta2


def score_cell(
    rows: list[dict],
    dataset_key: str,
    contrast: str,
    outcome: str,
    boot_b: int = BOOT_B,
    perm_p: int = PERM_P,
    centroid_mode: str = "contrast_specific",
) -> dict:
    strata = build_strata(rows, contrast, outcome, centroid_mode=centroid_mode)
    if not strata:
        return {
            "n_dates": 0,
            "n_strata": 0,
            "n_novel": 0,
            "n_repeat": 0,
            "n_tokens": 0,
            "empty": True,
        }

    # Aggregate sufficient stats by date
    by_date: dict[str, dict[str, float]] = {}
    for s in strata:
        d = s["date"]
        if d not in by_date:
            by_date[d] = {
                "w": 0.0,
                "wd": 0.0,
                "s_iy": 0.0,
                "s_ig": 0.0,
                "s_gg": 0.0,
                "s_gy": 0.0,
                "s_ig_lin": 0.0,
                "s_gg_lin": 0.0,
                "s_gy_lin": 0.0,
            }
        agg = by_date[d]
        agg["w"] += s["w"]
        agg["wd"] += s["w"] * s["diff"]
        agg["s_iy"] += s["s_iy"]
        agg["s_ig"] += s["s_ig"]
        agg["s_gg"] += s["s_gg"]
        agg["s_gy"] += s["s_gy"]
        agg["s_ig_lin"] += s["s_ig_lin"]
        agg["s_gg_lin"] += s["s_gg_lin"]
        agg["s_gy_lin"] += s["s_gy_lin"]

    dates_sorted = sorted(by_date)
    date_list = [by_date[d] for d in dates_sorted]
    n_dates = len(dates_sorted)

    tot_w = sum(a["w"] for a in date_list)
    tot_wd = sum(a["wd"] for a in date_list)
    cmh_obs = tot_wd / tot_w

    date_cmhs = [a["wd"] / a["w"] for a in date_list]
    eq_date_obs = sum(date_cmhs) / n_dates

    tot_siy = sum(a["s_iy"] for a in date_list)
    tot_sig = sum(a["s_ig"] for a in date_list)
    tot_sgg = sum(a["s_gg"] for a in date_list)
    tot_sgy = sum(a["s_gy"] for a in date_list)
    beta_log, beta_pos_log = solve_2x2(tot_w, tot_sig, tot_sgg, tot_siy, tot_sgy)

    tot_sig_lin = sum(a["s_ig_lin"] for a in date_list)
    tot_sgg_lin = sum(a["s_gg_lin"] for a in date_list)
    tot_sgy_lin = sum(a["s_gy_lin"] for a in date_list)
    beta_lin, beta_pos_lin = solve_2x2(tot_w, tot_sig_lin, tot_sgg_lin, tot_siy, tot_sgy_lin)

    # LODO sensitivity
    lodo_cmh: list[float] = []
    lodo_beta_log: list[float] = []
    if n_dates >= 2:
        for i in range(n_dates):
            a = date_list[i]
            w_l = tot_w - a["w"]
            wd_l = tot_wd - a["wd"]
            if w_l > 0:
                lodo_cmh.append(wd_l / w_l)
            b_l, _ = solve_2x2(
                tot_w - a["w"],
                tot_sig - a["s_ig"],
                tot_sgg - a["s_gg"],
                tot_siy - a["s_iy"],
                tot_sgy - a["s_gy"],
            )
            if b_l is not None:
                lodo_beta_log.append(b_l)

    seed_prefix = (
        f"{dataset_key}:{contrast}:{outcome}"
        if centroid_mode == "contrast_specific"
        else f"{dataset_key}:{contrast}:{outcome}:{centroid_mode}"
    )

    # Date-cluster bootstrap (refitting CMH, eq-date, and log-pos OLS on every draw)
    rng_boot = random.Random(deterministic_seed(f"{seed_prefix}:boot"))
    boot_cmh: list[float] = []
    boot_eq: list[float] = []
    boot_beta_log: list[float] = []
    for _ in range(boot_b):
        bw = 0.0
        bwd = 0.0
        beq_sum = 0.0
        bsiy = 0.0
        bsig = 0.0
        bsgg = 0.0
        bsgy = 0.0
        for _ in range(n_dates):
            idx = rng_boot.randrange(n_dates)
            a = date_list[idx]
            bw += a["w"]
            bwd += a["wd"]
            beq_sum += date_cmhs[idx]
            bsiy += a["s_iy"]
            bsig += a["s_ig"]
            bsgg += a["s_gg"]
            bsgy += a["s_gy"]
        boot_cmh.append(bwd / bw)
        boot_eq.append(beq_sum / n_dates)
        bb, _ = solve_2x2(bw, bsig, bsgg, bsiy, bsgy)
        if bb is not None:
            boot_beta_log.append(bb)

    boot_cmh.sort()
    boot_eq.sort()
    boot_beta_log.sort()

    cmh_ci = [percentile(boot_cmh, 0.025), percentile(boot_cmh, 0.975)]
    eq_ci = [percentile(boot_eq, 0.025), percentile(boot_eq, 0.975)]
    beta_log_ci = (
        [percentile(boot_beta_log, 0.025), percentile(boot_beta_log, 0.975)]
        if boot_beta_log
        else None
    )

    # Within-stratum permutation test (preserving n1, n0, y_tilde, lp_tilde)
    rng_perm = random.Random(deterministic_seed(f"{seed_prefix}:perm"))
    abs_cmh_obs = abs(cmh_obs)
    abs_beta_obs = abs(beta_log) if beta_log is not None else None
    ge_cmh = 0
    ge_beta = 0
    valid_beta_perms = 0

    # Pre-extract tuples for fast inner loop
    perm_strata = [
        (s["n"], s["n1"], s["y_tilde"], s["lp_tilde"])
        for s in strata
    ]
    for _ in range(perm_p):
        p_siy = 0.0
        p_sig = 0.0
        for n_tot, n1, yt, pt in perm_strata:
            # Sample n1 indices without replacement
            if n1 <= n_tot - n1:
                chosen = rng_perm.sample(range(n_tot), n1)
                for idx in chosen:
                    p_siy += yt[idx]
                    p_sig += pt[idx]
            else:
                # Complement sampling: sum(yt) == 0, sum(pt) == 0
                excluded = rng_perm.sample(range(n_tot), n_tot - n1)
                for idx in excluded:
                    p_siy -= yt[idx]
                    p_sig -= pt[idx]
        p_cmh = p_siy / tot_w
        if abs(p_cmh) >= abs_cmh_obs - 1e-15:
            ge_cmh += 1
        if abs_beta_obs is not None:
            pb, _ = solve_2x2(tot_w, p_sig, tot_sgg, p_siy, tot_sgy)
            if pb is not None:
                valid_beta_perms += 1
                if abs(pb) >= abs_beta_obs - 1e-15:
                    ge_beta += 1

    perm_p_cmh = (1 + ge_cmh) / (perm_p + 1)
    perm_p_beta = (
        (1 + ge_beta) / (valid_beta_perms + 1)
        if (abs_beta_obs is not None and valid_beta_perms > 0)
        else None
    )

    # Per-type heterogeneity (>= 2 dates and >= 10 matched tokens)
    by_type: dict[str, list[dict]] = defaultdict(list)
    for s in strata:
        by_type[s["coda_type"]].append(s)
    per_type: list[dict] = []
    for ctype in sorted(by_type):
        ts = by_type[ctype]
        tdates = len({s["date"] for s in ts})
        tn1 = sum(s["n1"] for s in ts)
        tn0 = sum(s["n0"] for s in ts)
        if tdates >= 2 and (tn1 + tn0) >= 10:
            tw = sum(s["w"] for s in ts)
            twd = sum(s["w"] * s["diff"] for s in ts)
            per_type.append({
                "coda_type": ctype,
                "n_dates": tdates,
                "n_strata": len(ts),
                "n_novel": tn1,
                "n_repeat": tn0,
                "n_tokens": tn1 + tn0,
                "cmh": twd / tw,
            })
    per_type.sort(key=lambda x: (-x["n_tokens"], x["coda_type"]))
    n_same_sign = sum(
        1 for t in per_type
        if (t["cmh"] > 0 and cmh_obs > 0) or (t["cmh"] < 0 and cmh_obs < 0)
    )

    def lodo_stable(vals: list[float], obs: float | None) -> bool | None:
        if not vals or obs is None or obs == 0.0:
            return None
        if obs > 0:
            return min(vals) > 0.0
        return max(vals) < 0.0

    return {
        "empty": False,
        "n_dates": n_dates,
        "n_strata": len(strata),
        "n_novel": sum(s["n1"] for s in strata),
        "n_repeat": sum(s["n0"] for s in strata),
        "n_tokens": sum(s["n"] for s in strata),
        "cmh": {
            "estimate": cmh_obs,
            "ci95": cmh_ci,
            "perm_p": perm_p_cmh,
            "lodo_range": [min(lodo_cmh), max(lodo_cmh)] if lodo_cmh else None,
            "lodo_sign_stable": lodo_stable(lodo_cmh, cmh_obs),
        },
        "eq_date": {
            "estimate": eq_date_obs,
            "ci95": eq_ci,
        },
        "pos_ols_log": {
            "beta_novel": beta_log,
            "beta_pos": beta_pos_log,
            "ci95": beta_log_ci,
            "perm_p": perm_p_beta,
            "lodo_range": [min(lodo_beta_log), max(lodo_beta_log)] if lodo_beta_log else None,
            "lodo_sign_stable": lodo_stable(lodo_beta_log, beta_log),
        },
        "pos_ols_lin": {
            "beta_novel": beta_lin,
            "beta_pos": beta_pos_lin,
        },
        "per_type": {
            "n_types_tested": len(per_type),
            "n_same_sign": n_same_sign,
            "frac_same_sign": (n_same_sign / len(per_type)) if per_type else None,
            "types": per_type,
        },
    }


def ci_excludes_zero(ci: list[float] | None, sign: int) -> bool:
    if ci is None:
        return False
    if sign > 0:
        return ci[0] > 0.0
    if sign < 0:
        return ci[1] < 0.0
    return False


def evaluate_outcome_decision(results: dict, outcome: str) -> dict:
    s19 = results["S19A"]["A1_switch_in_within"][outcome]
    s78 = results["S782M_ALL"]["A1_switch_in_within"][outcome]
    c80 = results["S782M_CODAMAX80"]["A1_switch_in_within"][outcome]
    bal = results["S782M_BAL"]["A1_switch_in_within"][outcome]
    hel = results["S782M_HEL"]["A1_switch_in_within"][outcome]

    if s19.get("empty") or s78.get("empty"):
        return {"supported": False, "reason": "empty_primary"}

    e1 = s19["cmh"]["estimate"]
    e2 = s78["cmh"]["estimate"]
    same_sign = (e1 > 0 and e2 > 0) or (e1 < 0 and e2 < 0)
    sign = 1 if (same_sign and e1 > 0) else (-1 if same_sign else 0)

    c1_same_sign = same_sign
    c2_boot_and_perm = (
        same_sign
        and ci_excludes_zero(s19["cmh"]["ci95"], sign)
        and ci_excludes_zero(s78["cmh"]["ci95"], sign)
        and s19["cmh"]["perm_p"] < 0.01
        and s78["cmh"]["perm_p"] < 0.01
    )
    b1 = s19["pos_ols_log"]["beta_novel"]
    b2 = s78["pos_ols_log"]["beta_novel"]
    c3_pos_guard = (
        same_sign
        and b1 is not None
        and b2 is not None
        and ((b1 > 0 and sign > 0) or (b1 < 0 and sign < 0))
        and ((b2 > 0 and sign > 0) or (b2 < 0 and sign < 0))
        and ci_excludes_zero(s19["pos_ols_log"]["ci95"], sign)
        and ci_excludes_zero(s78["pos_ols_log"]["ci95"], sign)
    )
    c4_lodo = (
        same_sign
        and bool(s19["cmh"]["lodo_sign_stable"])
        and bool(s78["cmh"]["lodo_sign_stable"])
    )
    c5_med_sub = (
        same_sign
        and not c80.get("empty")
        and ci_excludes_zero(c80["cmh"]["ci95"], sign)
        and not (not bal.get("empty") and ci_excludes_zero(bal["cmh"]["ci95"], -sign))
        and not (not hel.get("empty") and ci_excludes_zero(hel["cmh"]["ci95"], -sign))
    )

    supported = c1_same_sign and c2_boot_and_perm and c3_pos_guard and c4_lodo and c5_med_sub
    return {
        "supported": supported,
        "sign": sign,
        "c1_same_sign": c1_same_sign,
        "c2_boot_and_perm": c2_boot_and_perm,
        "c3_pos_guard": c3_pos_guard,
        "c4_lodo": c4_lodo,
        "c5_med_sub": c5_med_sub,
    }


def run_self_test() -> None:
    """Synthetic sanity test verifying exact recovery of a planted tempo & rhythm effect."""
    rng = random.Random(12345)
    rows: list[dict] = []
    planted_tempo = 0.08
    for d_idx in range(12):
        date = f"2020-01-{d_idx + 1:02d}"
        for pos in range(40):
            ctype = "4R" if (pos % 4 != 0) else "5R"
            prev_type = None if pos == 0 else ("4R" if ((pos - 1) % 4 != 0) else "5R")
            is_first = (pos == 0)
            is_sw = (pos >= 1 and ctype != prev_type)
            is_rep = (pos >= 1 and ctype == prev_type)
            base_ln = math.log(1.0) + (planted_tempo if is_sw else 0.0) + rng.gauss(0.0, 0.02)
            dur = math.exp(base_ln)
            noise = 0.04 if is_sw else 0.005
            raw_r = [0.33 + rng.gauss(0.0, noise), 0.33 + rng.gauss(0.0, noise), 0.34]
            s_r = sum(raw_r)
            rel = tuple(v / s_r for v in raw_r)
            rows.append({
                "date": date,
                "seq_unit": f"tag{d_idx}",
                "coda_type": ctype,
                "nclicks": 4,
                "pos": pos,
                "ln_dur": base_ln,
                "dur": dur,
                "rel": rel,
                "is_first": is_first,
                "is_switch_in_within": is_sw,
                "is_novel_all": is_first or is_sw,
                "is_repeat": is_rep,
            })
    res_t = score_cell(rows, "SYN", "A1_switch_in_within", "tempo", boot_b=200, perm_p=200)
    res_r = score_cell(rows, "SYN", "A1_switch_in_within", "rhythm_dev", boot_b=200, perm_p=200)
    res_r_full = score_cell(
        rows, "SYN", "A1_switch_in_within", "rhythm_dev", boot_b=200, perm_p=200, centroid_mode="full_stratum"
    )
    assert abs(res_t["cmh"]["estimate"] - planted_tempo) < 0.015, res_t["cmh"]
    assert res_t["cmh"]["perm_p"] < 0.02, res_t["cmh"]
    assert res_r["cmh"]["estimate"] > 0.01, res_r["cmh"]
    assert res_r["cmh"]["perm_p"] < 0.02, res_r["cmh"]
    assert res_r_full["cmh"]["estimate"] > 0.01, res_r_full["cmh"]
    assert res_r_full["cmh"]["perm_p"] < 0.02, res_r_full["cmh"]
    print("SELF_TEST_PASS")


def resolve_inputs(args: argparse.Namespace) -> tuple[Path, Path, Path]:
    repo_root = Path(__file__).resolve().parents[2]
    coda_pairs_csv = repo_root / "tools" / "coda-pairs.csv"
    if args.data_dir:
        base = Path(args.data_dir)
    elif os.environ.get("WHALES2HUMAN_INPUTS"):
        base = Path(os.environ["WHALES2HUMAN_INPUTS"])
    else:
        base = Path.home() / "whales2human-inputs"

    s19a = Path(args.s19a) if args.s19a else (base / "S19A" / S19A_FILENAME)
    s782m = Path(args.s782m) if args.s782m else (base / "S782M" / S782M_FILENAME)
    return s19a, s782m, coda_pairs_csv


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", help="Directory containing S19A/ and S782M/ subdirectories")
    ap.add_argument("--s19a", help="Direct path to S19A CSV")
    ap.add_argument("--s782m", help="Direct path to S782M CSV")
    ap.add_argument(
        "--json-out",
        default=str(Path(__file__).resolve().with_name("results.json")),
        help="Path to write results JSON",
    )
    ap.add_argument("--self-test", action="store_true", help="Run synthetic sanity test and exit")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    s19a_path, s782m_path, coda_pairs_csv = resolve_inputs(args)

    s19a_rows, s19a_counts = load_s19a(s19a_path, coda_pairs_csv)
    s782m_all, s782m_all_counts = load_s782m(s782m_path)
    s782m_bal, s782m_bal_counts = load_s782m(s782m_path, loc_filter="BAL")
    s782m_hel, s782m_hel_counts = load_s782m(s782m_path, loc_filter="HEL")
    s782m_c80, s782m_c80_counts = load_s782m(s782m_path, min_codamax=0.80)
    s782m_t3340, s782m_t3340_counts = load_s782m(s782m_path, drop_t3340=True)

    datasets = {
        "S19A": (s19a_rows, s19a_counts),
        "S782M_ALL": (s782m_all, s782m_all_counts),
        "S782M_BAL": (s782m_bal, s782m_bal_counts),
        "S782M_HEL": (s782m_hel, s782m_hel_counts),
        "S782M_CODAMAX80": (s782m_c80, s782m_c80_counts),
        "S782M_T3340": (s782m_t3340, s782m_t3340_counts),
    }

    contrasts = ("A1_switch_in_within", "A2_novel_all", "A3_first_in_bout")
    outcomes = ("tempo", "rhythm_dev")

    scored: dict[str, dict] = {}
    counts_out: dict[str, dict[str, int]] = {}
    for dkey, (drows, dcounts) in datasets.items():
        counts_out[dkey] = dcounts
        scored[dkey] = {}
        for contrast in contrasts:
            scored[dkey][contrast] = {}
            for outcome in outcomes:
                scored[dkey][contrast][outcome] = score_cell(
                    drows, dkey, contrast, outcome, centroid_mode="contrast_specific"
                )

    dec_tempo = evaluate_outcome_decision(scored, "tempo")
    dec_rhythm = evaluate_outcome_decision(scored, "rhythm_dev")
    if dec_tempo["supported"] or dec_rhythm["supported"]:
        verdict = "SUPPORTED_CROSS_OCEAN"
        destination = "theories/current/coda-type-novelty-timing.md"
    else:
        verdict = "HETEROGENEOUS_OR_NULL"
        destination = "theories/failed/coda-type-novelty-timing.md"

    # Post-hoc sensitivity 1: Full-stratum centroid (matching plan.md line 16 literally)
    full_stratum_scored: dict[str, dict] = {}
    for dkey, (drows, _) in datasets.items():
        full_stratum_scored[dkey] = {}
        for contrast in contrasts:
            full_stratum_scored[dkey][contrast] = {
                "rhythm_dev": score_cell(
                    drows, dkey, contrast, "rhythm_dev", centroid_mode="full_stratum"
                )
            }
    dec_rhythm_full = evaluate_outcome_decision(full_stratum_scored, "rhythm_dev")
    gate_keys = (
        "c1_same_sign",
        "c2_boot_and_perm",
        "c3_pos_guard",
        "c4_lodo",
        "c5_med_sub",
        "supported",
    )
    full_stratum_gates_changed = [
        k for k in gate_keys if dec_rhythm_full[k] != dec_rhythm[k]
    ]
    full_stratum_verdict = (
        "SUPPORTED_CROSS_OCEAN"
        if (dec_tempo["supported"] or dec_rhythm_full["supported"])
        else "HETEROGENEOUS_OR_NULL"
    )

    # Post-hoc sensitivity 2: Drop both rows of the 51 S19A coda-pairs.csv pairs where both rows have Focal == 1
    s19a_db_rows, s19a_db_counts = load_s19a(
        s19a_path, coda_pairs_csv, drop_both_dual_focal=True
    )
    db_contrast_specific: dict[str, dict] = {}
    db_full_stratum: dict[str, dict] = {}
    for contrast in contrasts:
        db_contrast_specific[contrast] = {}
        for outcome in outcomes:
            db_contrast_specific[contrast][outcome] = score_cell(
                s19a_db_rows,
                "S19A_DROP_BOTH",
                contrast,
                outcome,
                centroid_mode="contrast_specific",
            )
        db_full_stratum[contrast] = {
            "rhythm_dev": score_cell(
                s19a_db_rows,
                "S19A_DROP_BOTH",
                contrast,
                "rhythm_dev",
                centroid_mode="full_stratum",
            )
        }

    scored_with_db_cs = dict(scored)
    scored_with_db_cs["S19A"] = db_contrast_specific
    dec_db_tempo = evaluate_outcome_decision(scored_with_db_cs, "tempo")
    dec_db_rhythm_cs = evaluate_outcome_decision(scored_with_db_cs, "rhythm_dev")

    scored_with_db_fs = dict(full_stratum_scored)
    scored_with_db_fs["S19A"] = db_full_stratum
    dec_db_rhythm_fs = evaluate_outcome_decision(scored_with_db_fs, "rhythm_dev")

    output = {
        "meta": {
            "experiment": "coda-type-novelty-timing",
            "seed": SEED,
            "boot_b": BOOT_B,
            "perm_p": PERM_P,
            "bout_gap_s": BOUT_GAP_S,
            "primary_centroid_definition": "contrast_specific",
            "sha256": {
                "S19A": S19A_SHA,
                "S782M": S782M_SHA,
            },
        },
        "counts": counts_out,
        "results": scored,
        "decision": {
            "verdict": verdict,
            "destination": destination,
            "tempo": dec_tempo,
            "rhythm_dev": dec_rhythm,
        },
        "post_hoc_sensitivities": {
            "full_stratum_centroid": {
                "description": (
                    "Post-hoc sensitivity matching plan.md line 16 literally: compute r_bar "
                    "across all kept tokens in (Date, Tag/File, CodaType, nClicks) before "
                    "filtering to the contrast (A1 still excludes pos == 0 tokens from the comparison)."
                ),
                "results": full_stratum_scored,
                "decision": {
                    "verdict": full_stratum_verdict,
                    "rhythm_dev": dec_rhythm_full,
                    "gates_changed": full_stratum_gates_changed,
                },
            },
            "s19a_drop_both_dual_focal": {
                "description": (
                    "Post-hoc sensitivity on provisional S19A focal/caller labels: drop both "
                    "rows of the 51 tools/coda-pairs.csv pairs where both rows have Focal == 1."
                ),
                "counts": s19a_db_counts,
                "contrast_specific": db_contrast_specific,
                "full_stratum": db_full_stratum,
                "decision_contrast_specific": {
                    "verdict": (
                        "SUPPORTED_CROSS_OCEAN"
                        if (dec_db_tempo["supported"] or dec_db_rhythm_cs["supported"])
                        else "HETEROGENEOUS_OR_NULL"
                    ),
                    "tempo": dec_db_tempo,
                    "rhythm_dev": dec_db_rhythm_cs,
                },
                "decision_full_stratum": {
                    "verdict": (
                        "SUPPORTED_CROSS_OCEAN"
                        if (dec_db_tempo["supported"] or dec_db_rhythm_fs["supported"])
                        else "HETEROGENEOUS_OR_NULL"
                    ),
                    "rhythm_dev": dec_db_rhythm_fs,
                },
            },
        },
    }

    out_path = Path(args.json_out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(f"verdict: {verdict}")
    print(f"destination: {destination}")
    for dkey in ("S19A", "S782M_ALL", "S782M_BAL", "S782M_HEL", "S782M_CODAMAX80", "S782M_T3340"):
        t = scored[dkey]["A1_switch_in_within"]["tempo"]
        r = scored[dkey]["A1_switch_in_within"]["rhythm_dev"]
        rf = full_stratum_scored[dkey]["A1_switch_in_within"]["rhythm_dev"]
        print(
            f"{dkey:16s} A1 tempo={t['cmh']['estimate']:+.5f} "
            f"[{t['cmh']['ci95'][0]:+.5f}, {t['cmh']['ci95'][1]:+.5f}] p={t['cmh']['perm_p']:.4f} "
            f"pos_beta={t['pos_ols_log']['beta_novel']:+.5f} | "
            f"rhythm(cs)={r['cmh']['estimate']:+.5f} "
            f"[{r['cmh']['ci95'][0]:+.5f}, {r['cmh']['ci95'][1]:+.5f}] p={r['cmh']['perm_p']:.4f} | "
            f"rhythm(fs)={rf['cmh']['estimate']:+.5f} "
            f"[{rf['cmh']['ci95'][0]:+.5f}, {rf['cmh']['ci95'][1]:+.5f}] p={rf['cmh']['perm_p']:.4f}"
        )
    db_cs = db_contrast_specific["A1_switch_in_within"]["rhythm_dev"]
    db_fs = db_full_stratum["A1_switch_in_within"]["rhythm_dev"]
    print(
        f"S19A_DROP_BOTH   kept={s19a_db_counts['kept_rows']} (pairs={s19a_db_counts['n_dual_focal_pairs']}) | "
        f"rhythm(cs)={db_cs['cmh']['estimate']:+.5f} [{db_cs['cmh']['ci95'][0]:+.5f}, {db_cs['cmh']['ci95'][1]:+.5f}] p={db_cs['cmh']['perm_p']:.4f} | "
        f"rhythm(fs)={db_fs['cmh']['estimate']:+.5f} [{db_fs['cmh']['ci95'][0]:+.5f}, {db_fs['cmh']['ci95'][1]:+.5f}] p={db_fs['cmh']['perm_p']:.4f}"
    )
    print(f"full_stratum_gates_changed: {full_stratum_gates_changed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
