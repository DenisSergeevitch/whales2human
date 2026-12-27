"""Read-only data-hygiene pre-screen for S19A, S02, S01, S782M, and S03 coda tables.

Standard library only (Python 3.11+). Never modifies input files or writes to git.
Catches recurring corpus pitfalls observed in past whales2human reviews:
- S19A: Hebrew month strings in Date (e.g. '31-מרץ-2015' on sw090a vs '31-03-2015'
  on sw090b) that silently break raw-Date cross-tag duplicate screens (#1290).
- S02: malformed dates, '#N/A' clan_name or coda_type, short/non-finite ICIs, and
  within-(date, clan, nclicks) near-duplicates (#1291, #1377).
- S01: missing REC/TsTo/Whale fields, short/non-finite ICIs, duplicates, and
  unclassified NOISE/-NOISE/i types when a coda-type column is present (#1815).
- S782M: contaminated codas (codacontam != clean), invalid dates, nclicks > 10
  truncated by ICI1..ICI9, short/non-finite ICIs, duration mismatches, and
  within-(date, loc, nclicks) near-duplicates (#2124).
- S03: invalid YYYYMMDD dates, intermediate ICI holes, short/non-finite ICIs,
  codadur vs sum(ICI) mismatches, unclassified autovbycoda ('?'), and
  within-(date, nclicks) near-duplicates.

Usage:
    python3 -I tools/check_corpus_hygiene.py --corpus s19a      "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --verify-sha
    python3 -I tools/check_corpus_hygiene.py --corpus s02       "$D/S02/pacific_coda_data.csv" --verify-sha
    python3 -I tools/check_corpus_hygiene.py --corpus s01       "$D/S01/sperm-whale-dialogues.csv" --verify-sha
    python3 -I tools/check_corpus_hygiene.py --corpus s01-codas "$D/S01/DominicaCodas.csv" --verify-sha
    python3 -I tools/check_corpus_hygiene.py --corpus s782m     "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" --verify-sha
    python3 -I tools/check_corpus_hygiene.py --corpus s03       "$D/S03/codasp.galapagos.20260423.csv" --verify-sha
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

KNOWN_SHAS = {
    "s19a": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "s02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "s01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "s01-codas": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "s782m": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "s03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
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

ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MIN_GAP_S = 0.015
DUP_TOL_S = 0.002
# From 24 June 1992 to 28 April 1993 some S02 gaps were timed in steps of 12.5 ms and written down to 5 ms (T-3399).
# Different calls often look equal there, so a near-duplicate among them need not be a copy.
COARSE_FROM, COARSE_TO, COARSE_GRID_S, COARSE_SLACK_S = "1992-06-01", "1993-04-30", 0.005, 0.000051
UNCLASSIFIED_TYPES = frozenset({"noise", "-noise", "i", "na", "#n/a", ""})


def is_unclassified_type(val: str | None) -> bool:
    ct = (val or "").strip().lower()
    return ct in UNCLASSIFIED_TYPES or ct.endswith("-noise")


def is_valid_iso_date(val: str) -> bool:
    if not ISO_DATE_RE.match(val):
        return False
    try:
        datetime.date.fromisoformat(val)
        return True
    except ValueError:
        return False


def parse_float(val: str | None) -> float | None:
    s = (val or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def normalize_s19a_date(raw_date: str) -> tuple[str, bool]:
    """Normalize Hebrew month names in S19A Date strings; returns (normalized, had_non_ascii)."""
    s = (raw_date or "").strip()
    had_non_ascii = any(ord(ch) > 127 for ch in s)
    norm = s
    for heb, num in HEBREW_MONTHS.items():
        if heb in norm:
            norm = norm.replace(heb, num)
    return norm, had_non_ascii


def normalize_s19a_tag_day(tag: str) -> str:
    """Strip trailing deployment letter from S19A tag (e.g. sw090a -> sw090)."""
    t = (tag or "").strip()
    return t[:-1] if len(t) >= 2 and t[-1].isalpha() else t


def extract_icis(row: dict[str, str], nclicks: int) -> list[float] | None:
    if nclicks < 2:
        return None
    gaps: list[float] = []
    for k in range(1, nclicks):
        v = parse_float(row.get(f"ICI{k}"))
        if v is None or v < MIN_GAP_S:
            return None
        gaps.append(v)
    return gaps


def on_coarse_steps(date: str, gaps: list[float]) -> bool:
    if not COARSE_FROM <= date <= COARSE_TO:
        return False
    return all(abs(g - COARSE_GRID_S * round(g / COARSE_GRID_S)) < COARSE_SLACK_S for g in gaps)


def count_cross_tag_dups(rows: list[tuple[str, str, int, list[float]]], tol: float = DUP_TOL_S) -> tuple[int, int]:
    """Return (flagged_row_count, pair_count) for cross-tag ICI matches within the same group key."""
    by_group: dict[tuple[str, int], list[tuple[int, str, list[float]]]] = defaultdict(list)
    for idx, (gkey, tag, nc, gaps) in enumerate(rows):
        by_group[(gkey, nc)].append((idx, tag, gaps))

    flagged: set[int] = set()
    pairs = 0
    for items in by_group.values():
        n = len(items)
        for i in range(n):
            idx_i, tag_i, g_i = items[i]
            for j in range(i + 1, n):
                idx_j, tag_j, g_j = items[j]
                if tag_i == tag_j:
                    continue
                if max(abs(a - b) for a, b in zip(g_i, g_j)) <= tol:
                    flagged.add(idx_i)
                    flagged.add(idx_j)
                    pairs += 1
    return len(flagged), pairs


def audit_s19a(path: Path) -> dict:
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = set(reader.fieldnames or [])
        required = {"Tag", "Date", "nClicks", "ICI1"}
        missing = sorted(required - fields)
        if missing:
            raise ValueError(f"S19A missing required columns: {missing}")

        total = 0
        non_ascii_dates = 0
        non_ascii_examples: set[str] = set()
        bad_ici = 0
        unclassified_type = 0
        by_tag_day_rows: list[tuple[str, str, int, list[float]]] = []
        by_raw_date_rows: list[tuple[str, str, int, list[float]]] = []

        for r in reader:
            total += 1
            tag = (r.get("Tag") or "").strip()
            raw_date = (r.get("Date") or "").strip()
            _norm_date, is_non_ascii = normalize_s19a_date(raw_date)
            if is_non_ascii:
                non_ascii_dates += 1
                if len(non_ascii_examples) < 5:
                    non_ascii_examples.add(f"{tag}:{raw_date}")
            if is_unclassified_type(r.get("guy_coda_type")):
                unclassified_type += 1
            nc_f = parse_float(r.get("nClicks"))
            if nc_f is None or int(nc_f) != nc_f or int(nc_f) < 2:
                bad_ici += 1
                continue
            nc = int(nc_f)
            gaps = extract_icis(r, nc)
            if gaps is None:
                bad_ici += 1
                continue
            by_tag_day_rows.append((normalize_s19a_tag_day(tag), tag, nc, gaps))
            by_raw_date_rows.append((raw_date, tag, nc, gaps))

    td_rows, td_pairs = count_cross_tag_dups(by_tag_day_rows)
    rd_rows, rd_pairs = count_cross_tag_dups(by_raw_date_rows)
    return {
        "corpus": "s19a",
        "rows": total,
        "valid_ici_rows": len(by_tag_day_rows),
        "bad_or_short_ici_rows": bad_ici,
        "non_ascii_date_rows": non_ascii_dates,
        "non_ascii_date_examples": sorted(non_ascii_examples),
        "unclassified_type_rows": unclassified_type,
        "cross_tag_dup_rows_by_tag_day": td_rows,
        "cross_tag_dup_pairs_by_tag_day": td_pairs,
        "cross_tag_dup_rows_by_raw_date": rd_rows,
        "cross_tag_dup_pairs_by_raw_date": rd_pairs,
        "cross_tag_dup_rows_missed_by_raw_date": td_rows - rd_rows,
    }


def audit_s02(path: Path) -> dict:
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = set(reader.fieldnames or [])
        required = {"clan_name", "coda_type", "date", "nclicks", "ICI1"}
        missing = sorted(required - fields)
        if missing:
            raise ValueError(f"S02 missing required columns: {missing}")

        total = 0
        bad_date = 0
        missing_clan = 0
        missing_type = 0
        bad_ici = 0
        dups = 0
        coarse = 0
        coarse_dups = 0
        seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)

        for r in reader:
            total += 1
            clan = (r.get("clan_name") or "").strip()
            ctype = (r.get("coda_type") or "").strip()
            date = (r.get("date") or "").strip()
            date_ok = is_valid_iso_date(date)
            if not clan or clan.lower() in {"#n/a", "na"}:
                missing_clan += 1
            if is_unclassified_type(ctype):
                missing_type += 1
            if not date_ok:
                bad_date += 1
            nc_f = parse_float(r.get("nclicks"))
            if nc_f is None or int(nc_f) != nc_f or int(nc_f) < 2:
                bad_ici += 1
                continue
            nc = int(nc_f)
            gaps = extract_icis(r, nc)
            if gaps is None:
                bad_ici += 1
                continue
            on_steps = date_ok and on_coarse_steps(date, gaps)
            coarse += on_steps
            if clan and clan.lower() not in {"#n/a", "na"} and date_ok:
                key = (date, clan, nc)
                if any(max(abs(a - b) for a, b in zip(gaps, prev)) <= DUP_TOL_S for prev in seen[key]):
                    dups += 1
                    coarse_dups += on_steps
                else:
                    seen[key].append(gaps)

    return {
        "corpus": "s02",
        "rows": total,
        "bad_date_rows": bad_date,
        "missing_or_na_clan_rows": missing_clan,
        "missing_or_unclassified_type_rows": missing_type,
        "bad_or_short_ici_rows": bad_ici,
        "near_dup_rows_within_date_clan_nclicks": dups,
        "coarse_step_rows_1992_1993": coarse,
        "near_dup_rows_on_coarse_steps": coarse_dups,
    }


def audit_s01(path: Path) -> dict:
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = set(reader.fieldnames or [])
        required = {"REC", "nClicks", "ICI1", "TsTo", "Whale"}
        missing = sorted(required - fields)
        if missing:
            raise ValueError(f"S01 missing required columns: {missing}")

        type_col = next((c for c in ("CodaType", "codaType", "coda_type") if c in fields), None)
        total = 0
        missing_rec = 0
        missing_tsto = 0
        missing_whale = 0
        bad_ici = 0
        unclassified_type = 0
        dups = 0
        seen: dict[tuple[str, int], list[list[float]]] = defaultdict(list)

        for r in reader:
            total += 1
            rec = (r.get("REC") or "").strip()
            if not rec:
                missing_rec += 1
            if parse_float(r.get("TsTo")) is None:
                missing_tsto += 1
            whale = (r.get("Whale") or "").strip()
            if not whale or whale.lower() in {"na", "#n/a"}:
                missing_whale += 1
            if type_col is not None and is_unclassified_type(r.get(type_col)):
                unclassified_type += 1
            nc_f = parse_float(r.get("nClicks"))
            if nc_f is None or int(nc_f) != nc_f or int(nc_f) < 2:
                bad_ici += 1
                continue
            nc = int(nc_f)
            gaps = extract_icis(r, nc)
            if gaps is None:
                bad_ici += 1
                continue
            key = (rec, nc)
            if any(max(abs(a - b) for a, b in zip(gaps, prev)) <= DUP_TOL_S for prev in seen[key]):
                dups += 1
            else:
                seen[key].append(gaps)

    return {
        "corpus": "s01",
        "rows": total,
        "missing_rec_rows": missing_rec,
        "missing_tsto_rows": missing_tsto,
        "missing_whale_rows": missing_whale,
        "bad_or_short_ici_rows": bad_ici,
        "type_column_checked": type_col,
        "unclassified_type_rows": unclassified_type,
        "near_dup_rows_within_rec_nclicks": dups,
    }


SLASH_DMY_RE = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})$")
DASH_DMY_RE = re.compile(r"^(\d{1,2})-(\d{1,2})-(\d{4})$")


def classify_s01_codas_date(val: str) -> tuple[str | None, bool]:
    """Return (format_label, is_valid_calendar_date) for S01 DominicaCodas Date strings."""
    s = val.strip()
    if not s:
        return None, False
    if ISO_DATE_RE.match(s):
        return "yyyy-mm-dd", is_valid_iso_date(s)
    m = SLASH_DMY_RE.match(s)
    if m:
        try:
            datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
            return "dd/mm/yyyy", True
        except ValueError:
            return "dd/mm/yyyy", False
    m = DASH_DMY_RE.match(s)
    if m:
        try:
            datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
            return "dd-mm-yyyy", True
        except ValueError:
            return "dd-mm-yyyy", False
    return "other", False


def audit_s01_codas(path: Path) -> dict:
    """Audit S01 DominicaCodas.csv (codaNUM2018, Date, nClicks, ICI1.., CodaType)."""
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = set(reader.fieldnames or [])
        required = {"codaNUM2018", "Date", "nClicks", "ICI1", "CodaType"}
        missing = sorted(required - fields)
        if missing:
            raise ValueError(f"S01-codas missing required columns: {missing}")

        total = 0
        missing_date = 0
        bad_date = 0
        date_formats: dict[str, int] = defaultdict(int)
        noise_suffix = 0
        unclassified_type = 0
        bad_ici = 0

        for r in reader:
            total += 1
            raw_date = (r.get("Date") or "").strip()
            if not raw_date:
                missing_date += 1
            else:
                fmt, ok = classify_s01_codas_date(raw_date)
                if ok and fmt is not None:
                    date_formats[fmt] += 1
                else:
                    bad_date += 1
            ct = (r.get("CodaType") or "").strip().lower()
            if ct.endswith("-noise"):
                noise_suffix += 1
            if is_unclassified_type(ct):
                unclassified_type += 1
            nc_f = parse_float(r.get("nClicks"))
            if nc_f is None or int(nc_f) != nc_f or int(nc_f) < 2:
                bad_ici += 1
                continue
            if extract_icis(r, int(nc_f)) is None:
                bad_ici += 1

    return {
        "corpus": "s01-codas",
        "rows": total,
        "missing_date_rows": missing_date,
        "bad_date_rows": bad_date,
        "date_formats": dict(sorted(date_formats.items())),
        "mixed_date_formats": len(date_formats) > 1,
        "noise_suffix_rows": noise_suffix,
        "unclassified_type_rows": unclassified_type,
        "bad_or_short_ici_rows": bad_ici,
    }


SLASH_MDY_RE = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})$")
COMPACT_YMD_RE = re.compile(r"^(\d{4})(\d{2})(\d{2})$")
DUR_TOL_S = 0.005


def is_valid_mdy_or_iso_date(val: str) -> bool:
    s = val.strip()
    if not s:
        return False
    if is_valid_iso_date(s):
        return True
    m = SLASH_MDY_RE.match(s)
    if m:
        try:
            datetime.date(int(m.group(3)), int(m.group(1)), int(m.group(2)))
            return True
        except ValueError:
            return False
    return False


def is_valid_compact_ymd(val: str) -> bool:
    m = COMPACT_YMD_RE.match(val.strip())
    if not m:
        return False
    try:
        datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        return True
    except ValueError:
        return False


def audit_s782m(path: Path) -> dict:
    """Audit S782M Mediterranean coda table (data_MedSpermWhales_AnalysedCodas.csv)."""
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = set(reader.fieldnames or [])
        required = {"loc", "nclicks", "duration", "ICI1", "date", "codacontam"}
        missing = sorted(required - fields)
        if missing:
            raise ValueError(f"S782M missing required columns: {missing}")

        total = 0
        contaminated = 0
        bad_date = 0
        missing_loc = 0
        nclicks_gt_10 = 0
        bad_ici = 0
        dur_mismatch = 0
        dups = 0
        seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)

        for r in reader:
            total += 1
            contam = (r.get("codacontam") or "").strip().lower()
            if contam != "clean":
                contaminated += 1
            loc = (r.get("loc") or "").strip()
            if not loc:
                missing_loc += 1
            date = (r.get("date") or "").strip()
            date_ok = is_valid_mdy_or_iso_date(date)
            if not date_ok:
                bad_date += 1

            nc_f = parse_float(r.get("nclicks"))
            if nc_f is None or int(nc_f) != nc_f or int(nc_f) < 2:
                bad_ici += 1
                continue
            nc = int(nc_f)
            if nc > 10:
                nclicks_gt_10 += 1
            gaps = extract_icis(r, nc)
            if gaps is None:
                bad_ici += 1
                continue
            dur = parse_float(r.get("duration"))
            if dur is None or abs(sum(gaps) - dur) > DUR_TOL_S:
                dur_mismatch += 1
            if loc and date_ok:
                key = (date, loc, nc)
                if any(max(abs(a - b) for a, b in zip(gaps, prev)) <= DUP_TOL_S for prev in seen[key]):
                    dups += 1
                else:
                    seen[key].append(gaps)

    return {
        "corpus": "s782m",
        "rows": total,
        "contaminated_rows": contaminated,
        "missing_loc_rows": missing_loc,
        "bad_date_rows": bad_date,
        "nclicks_gt_10_rows": nclicks_gt_10,
        "bad_or_short_ici_rows": bad_ici,
        "duration_mismatch_rows": dur_mismatch,
        "near_dup_rows_within_date_loc_nclicks": dups,
    }


def audit_s03(path: Path) -> dict:
    """Audit S03 Galapagos 2023 coda table (codasp.galapagos.20260423.csv)."""
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = set(reader.fieldnames or [])
        required = {"codanum", "date", "codadur", "autovbycoda", "ICI1"}
        missing = sorted(required - fields)
        if missing:
            raise ValueError(f"S03 missing required columns: {missing}")

        ici_cols = sorted(
            (int(c[3:]), c) for c in fields if c.startswith("ICI") and c[3:].isdigit()
        )

        total = 0
        bad_date = 0
        ici_hole_rows = 0
        bad_ici = 0
        dur_mismatch = 0
        unclassified_autov = 0
        dups = 0
        seen: dict[tuple[str, int], list[list[float]]] = defaultdict(list)

        for r in reader:
            total += 1
            date = (r.get("date") or "").strip()
            date_ok = is_valid_compact_ymd(date)
            if not date_ok:
                bad_date += 1
            av = (r.get("autovbycoda") or "").strip().lower()
            if av in {"", "?", "na", "#n/a"}:
                unclassified_autov += 1

            non_empty_ks: list[int] = []
            raw_vals: list[str] = []
            for k, col in ici_cols:
                s = (r.get(col) or "").strip()
                if s != "":
                    non_empty_ks.append(k)
                    raw_vals.append(s)
            if not non_empty_ks:
                bad_ici += 1
                continue
            if non_empty_ks != list(range(1, len(non_empty_ks) + 1)):
                ici_hole_rows += 1
                bad_ici += 1
                continue

            gaps: list[float] = []
            ok_gaps = True
            for s in raw_vals:
                v = parse_float(s)
                if v is None or v < MIN_GAP_S:
                    ok_gaps = False
                    break
                gaps.append(v)
            if not ok_gaps:
                bad_ici += 1
                continue

            dur = parse_float(r.get("codadur"))
            if dur is None or abs(sum(gaps) - dur) > DUR_TOL_S:
                dur_mismatch += 1

            if date_ok:
                nc = len(gaps) + 1
                key = (date, nc)
                if any(max(abs(a - b) for a, b in zip(gaps, prev)) <= DUP_TOL_S for prev in seen[key]):
                    dups += 1
                else:
                    seen[key].append(gaps)

    return {
        "corpus": "s03",
        "rows": total,
        "bad_date_rows": bad_date,
        "ici_hole_rows": ici_hole_rows,
        "bad_or_short_ici_rows": bad_ici,
        "duration_mismatch_rows": dur_mismatch,
        "unclassified_autovbycoda_rows": unclassified_autov,
        "near_dup_rows_within_date_nclicks": dups,
    }


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Read-only corpus hygiene pre-screen for S19A, S02, S01, S782M, and S03 coda tables."
    )
    ap.add_argument("--corpus", choices=("s19a", "s02", "s01", "s01-codas", "s782m", "s03"), required=True)
    ap.add_argument("csv_path", type=Path)
    ap.add_argument("--verify-sha", action="store_true", help="Fail if file SHA-256 does not match the pinned corpus hash.")
    ap.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = ap.parse_args()

    if not args.csv_path.is_file():
        print(f"CORPUS AUDIT ERROR: file not found: {args.csv_path}", file=sys.stderr)
        return 1

    sha = hashlib.sha256(args.csv_path.read_bytes()).hexdigest()
    expected = KNOWN_SHAS[args.corpus]
    if args.verify_sha and sha != expected:
        print(f"CORPUS AUDIT ERROR: SHA-256 mismatch for {args.corpus}: got {sha}, expected {expected}", file=sys.stderr)
        return 1

    try:
        if args.corpus == "s19a":
            report = audit_s19a(args.csv_path)
        elif args.corpus == "s02":
            report = audit_s02(args.csv_path)
        elif args.corpus == "s01-codas":
            report = audit_s01_codas(args.csv_path)
        elif args.corpus == "s782m":
            report = audit_s782m(args.csv_path)
        elif args.corpus == "s03":
            report = audit_s03(args.csv_path)
        else:
            report = audit_s01(args.csv_path)
    except (OSError, UnicodeDecodeError, csv.Error, ValueError) as exc:
        print(f"CORPUS AUDIT ERROR: {exc}", file=sys.stderr)
        return 1

    report["sha256"] = sha
    report["sha256_matches_pinned"] = sha == expected

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"CORPUS AUDIT OK ({args.corpus.upper()}): {report['rows']} rows, sha_pinned={report['sha256_matches_pinned']}")
        for k, v in report.items():
            if k in {"corpus", "rows", "sha256", "sha256_matches_pinned"}:
                continue
            print(f"  {k}: {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
