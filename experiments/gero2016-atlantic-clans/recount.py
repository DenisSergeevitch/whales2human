#!/usr/bin/env python3
"""Independent verifier for experiments/gero2016-atlantic-clans/summary.txt.

Pure Python 3.11+ standard library only (zero shared project imports with analyze.py;
both scripts rely only on standard library modules). Reads XLSX via streaming
ET.iterparse, computes Modules B and C2 via direct pointwise LODO, and uses the
same collapsed cluster-cross-product LODO algebra in Module C1 across Besag-Clifford
chains. Verifies SHA-256 of plan.md, manifest.csv, and all four unique external
input files strictly before parsing, rebuilds 100% of summary.txt lines from
scratch, rejects non-finite tokens symmetrically on both sides while preserving NA,
and fails closed on any mismatch.

Usage:
    python3 -O -I -B experiments/gero2016-atlantic-clans/recount.py --self-test
    WHALES_DATA_DIR=<dir> python3 -O -I -B experiments/gero2016-atlantic-clans/recount.py
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import io
import itertools
import math
import os
import random
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXPECTED_PLAN_SHA = "be9665424cb1386832a4af0d2249c2a9a5f34648c0025f5193b47e3384f7a0ed"
EXPECTED_MANIFEST_SHA = "b03a9f936854b82755501a5cf69f731c9dd0f940acfb19225c576fd6b2f52d93"

EPS = 1e-12
GAP_FLOOR = 0.015
CLICKS_LO, CLICKS_HI = 4, 10
THRESH_R = 0.3302
THRESH_R2 = 0.0493
THRESH_P = 0.05
BOOT_DRAWS = 2000
PERM_DRAWS = 1999

CLAN_BY_UNIT = {
    "1": "EC1", "2": "EC1", "3": "EC1", "4": "EC1", "5": "EC1",
    "6": "EC1", "7": "EC1", "8": "EC1", "9": "EC1",
    "10": "EC2", "11": "EC2",
}
EXPECTED_S01_MAP = {
    "1": ("EC1", "A"), "2": ("EC1", "D"), "3": ("EC1", "F"),
    "4": ("EC1", "J"), "5": ("EC1", "N"), "6": ("EC1", "R"),
    "7": ("EC1", "T"), "8": ("EC1", "U"), "9": ("EC1", "V"),
    "10": ("EC2", "P"), "11": ("EC2", "K"),
}
NOISE_SET = frozenset({"", "noise", "699", "na", "#n/a", "nan", "unk", "unknown", "?"})
REG_SET = frozenset({"3r", "4r1", "4r2", "5r1", "5r2", "5r3", "7r", "9r", "10r"})
BANDS_LIN = {
    "left": (math.exp(-0.12), math.exp(0.12)),
    "middle": (math.exp(0.20), math.exp(0.44)),
    "right": (math.exp(0.52), math.exp(0.76)),
}
BAND_SEEDS = {"left": 20270112, "middle": 20270113, "right": 20270114}
EXPECTED_HDR = ["input_id", "source_id", "filename", "url", "license", "bytes", "md5", "sha256", "role"]
EXPECTED_IDS = frozenset({"GERO2016", "S01_DC", "S01_DLG", "S28V"})
EXPECTED_GERO_N = 4930
BAD_NONFINITE = frozenset({"nan", "+nan", "-nan", "inf", "+inf", "-inf", "infinity", "+infinity", "-infinity"})
MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def dot_prod(a, b):
    return math.sumprod(a, b) if hasattr(math, "sumprod") else math.fsum(x * y for x, y in zip(a, b))


def check(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def check_digest(filepath: Path, want_sha: str, want_size: int | None = None,
                 want_md5: str | None = None, tag: str = "") -> bytes:
    if not filepath.is_file():
        raise FileNotFoundError(f"Required file missing ({tag or filepath.name}): {filepath.name}")
    blob = filepath.read_bytes()
    if want_size is not None and len(blob) != want_size:
        raise ValueError(f"Size mismatch for {tag or filepath.name}: {len(blob)} != {want_size}")
    got_sha = hashlib.sha256(blob).hexdigest()
    if got_sha != want_sha:
        raise ValueError(f"SHA-256 mismatch for {tag or filepath.name}: {got_sha} != {want_sha}")
    if want_md5 and want_md5 != "NA":
        got_md5 = hashlib.md5(blob).hexdigest()
        if got_md5 != want_md5:
            raise ValueError(f"MD5 mismatch for {tag or filepath.name}: {got_md5} != {want_md5}")
    return blob


def to_finite(text: str | None, allow_empty: bool = False) -> float | None:
    s = (text or "").strip()
    if not s:
        if allow_empty:
            return None
        raise ValueError("Blank numeric field not allowed")
    low = s.lower()
    if low in {"nan", "+nan", "-nan", "inf", "+inf", "-inf", "infinity", "+infinity", "-infinity"}:
        raise ValueError(f"Rejected non-finite input token: {s!r}")
    x = float(s)
    if not math.isfinite(x):
        raise ValueError(f"Rejected non-finite float: {s!r}")
    return x


def render_num(x: float | None, decimals: int = 6) -> str:
    if x is None:
        return "NA"
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError(f"Rejected non-finite output value: {x!r}")
    txt = f"{x:.{decimals}f}"
    if txt.startswith("-") and float(txt) == 0.0:
        txt = txt[1:]
    if "nan" in txt.lower() or "inf" in txt.lower() or "e" in txt.lower():
        raise ValueError(f"Rejected malformed output string: {txt!r}")
    return txt


def validate_lines_finite(lines: list[str], tag: str) -> None:
    """Symmetrically reject NaN/+inf/-inf/overflow tokens while strictly preserving NA."""
    for lineno, line in enumerate(lines, 1):
        check("\r" not in line, f"CR byte in {tag} line {lineno}")
        for tok in line.split():
            rhs = tok.split("=", 1)[-1]
            for piece in rhs.split(","):
                if piece == "NA":
                    continue
                if piece.lower() in BAD_NONFINITE:
                    raise ValueError(f"Non-finite token {piece!r} rejected in {tag} line {lineno}: {line}")
                try:
                    num = float(piece)
                except ValueError:
                    continue
                if not math.isfinite(num):
                    raise ValueError(f"Non-finite numeric value {piece!r} rejected in {tag} line {lineno}: {line}")


def compare_summary_lines(actual_lines: list[str], rebuilt_lines: list[str]) -> tuple[int, list[str]]:
    """Validate BOTH sides symmetrically before comparing line-for-line."""
    validate_lines_finite(actual_lines, "summary.txt")
    validate_lines_finite(rebuilt_lines, "recount output")
    diffs: list[str] = []
    for lineno, (a, b) in enumerate(itertools.zip_longest(actual_lines, rebuilt_lines), 1):
        if a != b:
            diffs.append(f"MISMATCH line {lineno}:\n  summary : {a!r}\n  recount : {b!r}")
    return len(diffs), diffs


def parse_manifest_bytes(mraw: bytes, cache_dir: Path) -> dict[str, tuple[dict[str, str], bytes]]:
    if b"\r" in mraw:
        raise ValueError("manifest.csv contains CR bytes")
    raw_lines = mraw.decode("utf-8").splitlines()
    check(len(raw_lines) == 5, f"Expected 1 header + 4 manifest lines, got {len(raw_lines)}")
    reader = csv.reader(io.StringIO(mraw.decode("utf-8")))
    header = next(reader, [])
    check(header == EXPECTED_HDR, f"Unexpected manifest header: {header}")
    rows = list(reader)
    check(len(rows) == 4, f"Expected exactly 4 manifest rows, got {len(rows)}")
    out: dict[str, tuple[dict[str, str], bytes]] = {}
    for row in rows:
        check(len(row) == len(EXPECTED_HDR), f"Malformed manifest row: {row}")
        meta = {k: v.strip() for k, v in zip(EXPECTED_HDR, row)}
        iid = meta["input_id"]
        check(iid in EXPECTED_IDS, f"Unexpected manifest input_id: {iid!r}")
        check(iid not in out, f"Duplicate manifest input_id: {iid!r}")
        blob = check_digest(
            cache_dir / meta["filename"],
            meta["sha256"],
            int(meta["bytes"]),
            meta["md5"],
            tag=iid,
        )
        out[iid] = (meta, blob)
    check(set(out) == EXPECTED_IDS, f"Missing expected manifest IDs: {sorted(EXPECTED_IDS - set(out))}")
    return out


def load_verified_inputs(cache_dir: Path) -> dict[str, tuple[dict[str, str], bytes]]:
    # Hash plan.md and manifest.csv strictly before parsing manifest.csv
    check_digest(ROOT / "plan.md", EXPECTED_PLAN_SHA, tag="plan.md")
    mraw = check_digest(ROOT / "manifest.csv", EXPECTED_MANIFEST_SHA, tag="manifest.csv")
    return parse_manifest_bytes(mraw, cache_dir)


def col_letters_to_zero_idx(cell_ref: str) -> int:
    n = 0
    for ch in cell_ref:
        if ch.isalpha():
            n = n * 26 + (ord(ch.upper()) - 64)
        else:
            break
    check(n > 0, f"Malformed cell ref: {cell_ref!r}")
    return n - 1


def stream_xlsx_sheet(blob: bytes, target_sheet: str) -> list[list[str]]:
    """Independent streaming XML reader via ET.iterparse."""
    with zipfile.ZipFile(io.BytesIO(blob)) as zf:
        rid_to_path: dict[str, str] = {}
        for _, el in ET.iterparse(io.BytesIO(zf.read("xl/_rels/workbook.xml.rels")), events=("end",)):
            if el.tag.endswith("Relationship"):
                rid_to_path[el.attrib["Id"]] = el.attrib["Target"]

        sheet_target: str | None = None
        rid_attr = f"{{{REL_NS}}}id"
        for _, el in ET.iterparse(io.BytesIO(zf.read("xl/workbook.xml")), events=("end",)):
            if el.tag == f"{{{MAIN_NS}}}sheet" and el.attrib.get("name") == target_sheet:
                sheet_target = rid_to_path[el.attrib[rid_attr]].lstrip("/")
                if not sheet_target.startswith("xl/"):
                    sheet_target = "xl/" + sheet_target
                break
        check(sheet_target is not None, f"Worksheet missing: {target_sheet!r}")

        shared: list[str] = []
        t_tag = f"{{{MAIN_NS}}}t"
        si_tag = f"{{{MAIN_NS}}}si"
        if "xl/sharedStrings.xml" in zf.namelist():
            for _, el in ET.iterparse(io.BytesIO(zf.read("xl/sharedStrings.xml")), events=("end",)):
                if el.tag == si_tag:
                    shared.append("".join(node.text or "" for node in el.iter(t_tag)))
                    el.clear()

        row_tag = f"{{{MAIN_NS}}}row"
        c_tag = f"{{{MAIN_NS}}}c"
        v_tag = f"{{{MAIN_NS}}}v"
        is_tag = f"{{{MAIN_NS}}}is"
        table: list[list[str]] = []
        for _, el in ET.iterparse(io.BytesIO(zf.read(sheet_target)), events=("end",)):
            if el.tag != row_tag:
                continue
            buf: dict[int, str] = {}
            cur = 0
            for c in el:
                if c.tag != c_tag:
                    continue
                ref = c.attrib.get("r", "")
                ci = col_letters_to_zero_idx(ref) if ref else cur
                cur = ci + 1
                kind = c.attrib.get("t", "")
                if kind == "s":
                    v = c.find(v_tag)
                    buf[ci] = shared[int(v.text)] if (v is not None and v.text is not None) else ""
                elif kind == "inlineStr":
                    ins = c.find(is_tag)
                    buf[ci] = "".join(n.text or "" for n in ins.iter(t_tag)) if ins is not None else ""
                else:
                    v = c.find(v_tag)
                    buf[ci] = v.text if (v is not None and v.text is not None) else ""
            w = max(buf) + 1 if buf else 0
            table.append([buf.get(k, "") for k in range(w)])
            el.clear()
        return table


def valid_label(lbl: str) -> bool:
    s = lbl.strip().lower()
    return s not in NOISE_SET and "noise" not in s


def parse_dmy(s: str) -> str:
    txt = s.strip().replace("/", "-")
    parts = txt.split("-")
    check(len(parts) == 3, f"Bad date: {s!r}")
    return datetime.date(int(parts[2]), int(parts[1]), int(parts[0])).isoformat()


def read_gero(blob: bytes, strict_intake: bool = True) -> tuple[list[dict], dict[str, int | str]]:
    grid = stream_xlsx_sheet(blob, "ICI data")
    check(len(grid) > 1, "Empty GERO2016 table")
    hdr = [h.strip() for h in grid[0]]
    want_hdr = ["codaNUM", "ICI1", "ICI2", "ICI3", "ICI4", "ICI5", "ICI6", "ICI7", "ICI8", "ICI9", "typeName", "Unit"]
    check(hdr[:12] == want_hdr, f"Bad GERO2016 header: {hdr}")

    rows: list[dict] = []
    ids: set[int] = set()
    flags = Counter()
    flags["max_ici_columns"] = 9
    flags["structural_max_clicks"] = 10

    for line_i, raw in enumerate(grid[1:], 1):
        row = raw + [""] * max(0, 12 - len(raw))
        cid_val = to_finite(row[0])
        check(cid_val is not None and cid_val == int(cid_val) and int(cid_val) >= 1, f"Invalid codaNUM {row[0]!r}")
        cid = int(cid_val)
        check(cid not in ids, f"Duplicate codaNUM {cid}")
        ids.add(cid)

        g9 = [to_finite(row[k]) for k in range(1, 10)]
        tpieces = row[10].strip().split(None, 1)
        check(len(tpieces) == 2 and tpieces[0].isdigit(), f"Bad typeName {row[10]!r}")
        n_declared = int(tpieces[0])
        tlabel = tpieces[1].strip()
        unit = row[11].strip()
        check(unit in CLAN_BY_UNIT, f"Bad unit {unit!r}")

        neg = any(v < 0.0 for v in g9)
        if neg:
            flags["negative_ici_rows"] += 1
        zero_seen = False
        int_zero = False
        active: list[float] = []
        for v in g9:
            if v == 0.0:
                zero_seen = True
            elif v > 0.0:
                if zero_seen:
                    int_zero = True
                active.append(v)
        if int_zero:
            flags["interior_zero_rows"] += 1
        if any(0.0 < v < GAP_FLOOR for v in active):
            flags["sub_15ms_rows"] += 1
        nc = len(active) + 1
        if nc != n_declared:
            flags["nclicks_typename_mismatch_rows"] += 1
        flags["native_date_missing_rows"] += 1

        if not neg and not int_zero and len(active) >= 2:
            m = math.fsum(active) / len(active)
            if m > EPS:
                sd = math.sqrt(math.fsum((v - m) * (v - m) for v in active) / len(active))
                if sd / m < 0.05:
                    flags["cv_pop_lt_5pct_rows"] += 1
                    flags[f"cv_pop_lt_5pct_{CLAN_BY_UNIT[unit]}"] += 1
                    if tlabel.lower() in REG_SET:
                        flags["cv_pop_lt_5pct_regular_type"] += 1
                    else:
                        flags["cv_pop_lt_5pct_nonregular_type"] += 1
            if min(active) > 0.0 and max(active) >= 2.6 * min(active):
                flags["max_ge_2p6_min_rows"] += 1

        rows.append({
            "idx": line_i,
            "id": cid,
            "unit": unit,
            "clan_default": CLAN_BY_UNIT[unit],
            "type_label": tlabel,
            "gaps": active,
            "r6": tuple(round(v, 6) for v in active),
            "nc": nc,
            "neg": neg,
            "int_zero": int_zero,
        })

    if strict_intake:
        check(len(rows) == EXPECTED_GERO_N, f"Expected {EXPECTED_GERO_N} GERO2016 rows, got {len(rows)}")
        check(ids == set(range(1, EXPECTED_GERO_N + 1)), "GERO2016 codaNUM must be exact 1..4930")

    seen_u: dict[tuple, int] = {}
    seen_all: set[tuple] = set()
    near_u: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    dup_pairs: list[str] = []
    for r in rows:
        ku = (r["unit"], r["nc"], r["r6"])
        if ku in seen_u:
            flags["internal_exact_dup_within_unit"] += 1
            dup_pairs.append(f"{seen_u[ku]}/{r['id']}:U{r['unit']}")
        else:
            seen_u[ku] = r["id"]
        ka = (r["nc"], r["r6"])
        if ka in seen_all:
            flags["internal_exact_dup_across_units"] += 1
        else:
            seen_all.add(ka)
        bucket = near_u[(r["unit"], r["nc"])]
        if any(max(abs(a - b) for a, b in zip(r["gaps"], prev)) < 0.002 for prev in bucket):
            flags["internal_near_copy_2ms_within_unit"] += 1
        else:
            bucket.append(r["gaps"])

    flags["internal_exact_dup_cross_unit_only"] = (
        flags["internal_exact_dup_across_units"] - flags["internal_exact_dup_within_unit"]
    )
    flags["internal_exact_dup_pairs"] = ",".join(dup_pairs) if dup_pairs else "NONE"
    flags["total_rows"] = len(rows)
    return rows, dict(flags)


def read_s01_dc(blob: bytes) -> list[dict]:
    rdr = csv.reader(io.StringIO(blob.decode("utf-8-sig")))
    hdr = next(rdr)
    col = {h: i for i, h in enumerate(hdr)}
    out: list[dict] = []
    for lno, row in enumerate(rdr, 2):
        cid = int(row[col["codaNUM2018"]].strip())
        iso = parse_dmy(row[col["Date"]])
        nc_col = int(float(row[col["nClicks"]].strip()))
        gaps: list[float] = []
        for k in range(1, min(nc_col, 10)):
            v = to_finite(row[col[f"ICI{k}"]], allow_empty=True)
            if v is not None and v > 0.0:
                gaps.append(v)
        out.append({
            "ref_key": ("S01_DC", lno),
            "ref_idx": lno,
            "id": cid,
            "date": iso,
            "year": int(iso[:4]),
            "nc": len(gaps) + 1,
            "gaps": gaps,
            "r6": tuple(round(v, 6) for v in gaps),
            "ctype": row[col["CodaType"]].strip(),
            "clan": row[col["Clan"]].strip(),
            "unit": row[col["Unit"]].strip(),
        })
    return out


def read_s01_dlg(blob: bytes) -> list[dict]:
    rdr = csv.reader(io.StringIO(blob.decode("utf-8-sig")))
    hdr = next(rdr)
    col = {h: i for i, h in enumerate(hdr)}
    out: list[dict] = []
    for lno, row in enumerate(rdr, 2):
        nc_col = int(float(row[col["nClicks"]].strip()))
        gaps: list[float] = []
        for k in range(1, nc_col):
            cname = f"ICI{k}"
            if cname in col:
                v = to_finite(row[col[cname]], allow_empty=True)
                if v is not None and v > 0.0:
                    gaps.append(v)
        out.append({
            "ref_key": ("S01_DLG", lno),
            "ref_idx": lno,
            "nc": len(gaps) + 1,
            "gaps": gaps,
            "r6": tuple(round(v, 6) for v in gaps),
        })
    return out


def read_s28v(blob: bytes) -> tuple[list[dict], list[dict]]:
    full_grid = stream_xlsx_sheet(blob, "FULL")
    fhdr = [h.strip() for h in full_grid[0]]
    p_sgu = fhdr.index("SGUnit")
    p_yr = fhdr.index("Year")
    p_loc = fhdr.index("LocName")
    p_ici1 = fhdr.index("ICI1")

    full: list[dict] = []
    for idx, row in enumerate(full_grid[1:], 2):
        gaps: list[float] = []
        for k in range(40):
            j = p_ici1 + k
            s = row[j].strip() if j < len(row) else ""
            if not s or s.lower() in {"na", "#n/a"}:
                continue
            v = to_finite(s)
            if v > 0.0:
                gaps.append(v)
        full.append({
            "ref_key": ("S28V_FULL", idx),
            "ref_idx": idx,
            "sg_unit": row[p_sgu].strip() if p_sgu < len(row) else "",
            "year": row[p_yr].strip() if p_yr < len(row) else "",
            "loc": row[p_loc].strip() if p_loc < len(row) else "",
            "nc": len(gaps) + 1,
            "gaps": gaps,
            "r6": tuple(round(v, 6) for v in gaps),
        })

    l25_grid = stream_xlsx_sheet(blob, "less 25")
    l25: list[dict] = []
    for idx, row in enumerate(l25_grid, 1):
        gaps = []
        for k in range(40):
            j = 13 + k
            s = row[j].strip() if j < len(row) else ""
            if not s or s.lower() in {"na", "#n/a"}:
                continue
            v = to_finite(s)
            if v > 0.0:
                gaps.append(v)
        l25.append({
            "ref_key": ("S28V_L25", idx),
            "ref_idx": idx,
            "sg_unit": row[2].strip() if 2 < len(row) else "",
            "year": row[5].strip() if 5 < len(row) else "",
            "loc": row[8].strip() if 8 < len(row) else "",
            "nc": len(gaps) + 1,
            "gaps": gaps,
            "r6": tuple(round(v, 6) for v in gaps),
        })
    return full, l25


def greedy_exact_match(src: list[dict], ref: list[dict]) -> tuple[dict[int, dict], int]:
    buckets: dict[tuple, list[dict]] = defaultdict(list)
    for item in ref:
        buckets[(item["nc"], item["r6"])].append(item)
    pos: dict[tuple, int] = defaultdict(int)
    pairs: dict[int, dict] = {}
    in_set = 0
    for r in src:
        key = (r["nc"], r["r6"])
        if key in buckets:
            in_set += 1
            p = pos[key]
            if p < len(buckets[key]):
                pairs[r["id"]] = buckets[key][p]
                pos[key] = p + 1
    return pairs, in_set


def greedy_tol_match(src: list[dict], ref: list[dict], tol: float) -> dict[int, dict]:
    if not src or not ref:
        return {}
    tol_eff = tol + EPS
    grid: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for item in ref:
        if not item["gaps"]:
            continue
        grid[(item["nc"], int(math.floor(item["gaps"][0] / tol_eff)))].append(item)
    edges: list[tuple[float, int, tuple, int, dict]] = []
    for r in src:
        if not r["gaps"]:
            continue
        b0 = int(math.floor(r["gaps"][0] / tol_eff))
        for db in (-1, 0, 1):
            for item in grid.get((r["nc"], b0 + db), ()):
                d = max(abs(a - b) for a, b in zip(r["gaps"], item["gaps"]))
                if d <= tol_eff:
                    tie_id = item.get("id", item["ref_idx"])
                    edges.append((d, tie_id, item["ref_key"], r["id"], item))
    edges.sort(key=lambda t: (t[0], t[1], t[2], t[3]))
    taken_s: set[int] = set()
    taken_r: set[tuple] = set()
    res: dict[int, dict] = {}
    for _, _, rkey, sid, item in edges:
        if sid in taken_s or rkey in taken_r:
            continue
        taken_s.add(sid)
        taken_r.add(rkey)
        res[sid] = item
    return res


def exact_and_residual(src: list[dict], ref: list[dict]) -> tuple[dict[int, dict], int, dict[int, dict], dict[int, dict]]:
    mp, sp = greedy_exact_match(src, ref)
    used1 = {v["ref_key"] for v in mp.values()}
    rem1 = [r for r in src if r["id"] not in mp]
    r1 = greedy_tol_match(rem1, [x for x in ref if x["ref_key"] not in used1], 1e-4)
    used2 = used1 | {v["ref_key"] for v in r1.values()}
    rem2 = [r for r in rem1 if r["id"] not in r1]
    r2 = greedy_tol_match(rem2, [x for x in ref if x["ref_key"] not in used2], 2e-3)
    return mp, sp, r1, r2


def lin_pct(sorted_data: list[float], p: float) -> float:
    check(len(sorted_data) > 0, "Empty percentile list")
    x = p * (len(sorted_data) - 1)
    i = int(x)
    j = min(i + 1, len(sorted_data) - 1)
    return sorted_data[i] + (sorted_data[j] - sorted_data[i]) * (x - i)


def safe_r(sxx: float, syy: float, sxy: float) -> float | None:
    if sxx <= EPS or syy <= EPS:
        return None
    return sxy / math.sqrt(sxx * syy)


def boot_interval(rows_vec: list[tuple[float, ...]], fn, seed: int) -> tuple[float | None, float | None, int]:
    if not rows_vec:
        return None, None, 0
    rng = random.Random(seed)
    m = len(rows_vec)
    d = len(rows_vec[0])
    vals: list[float] = []
    for _ in range(BOOT_DRAWS):
        tot = [0.0] * d
        for _ in range(m):
            pick = rows_vec[rng.randrange(m)]
            for k in range(d):
                tot[k] += pick[k]
        out = fn(tot)
        if out is not None:
            vals.append(out)
    if not vals:
        return None, None, 0
    vals.sort()
    return lin_pct(vals, 0.025), lin_pct(vals, 0.975), len(vals)


def perm_test(cells: dict[tuple, list[tuple[float, float]]], obs_r: float, seed: int) -> float | None:
    centered: list[tuple[list[float], list[float]]] = []
    for key in sorted(cells):
        pts = cells[key]
        if len(pts) < 2:
            continue
        mx = math.fsum(u for u, _ in pts) / len(pts)
        my = math.fsum(v for _, v in pts) / len(pts)
        centered.append(([u - mx for u, _ in pts], [v - my for _, v in pts]))
    sxx = math.fsum(dot_prod(a, a) for a, _ in centered)
    syy = math.fsum(dot_prod(b, b) for _, b in centered)
    if sxx <= EPS or syy <= EPS:
        return None
    den = math.sqrt(sxx * syy)
    rng = random.Random(seed)
    ge = 0
    cut = abs(obs_r) - EPS
    for _ in range(PERM_DRAWS):
        sxy = 0.0
        for a, b in centered:
            cp = b[:]
            rng.shuffle(cp)
            sxy += dot_prod(a, cp)
        if abs(sxy / den) >= cut:
            ge += 1
    return (1 + ge) / (PERM_DRAWS + 1)


def direct_lodo_mod_b(pts: list[tuple[str, int, float, float]]) -> tuple[float | None, dict[str, tuple[float, float]], int, int]:
    """Independent pointwise LODO SSE calculation with explicit zero-variance skip rule."""
    by_cl: dict[str, list[tuple[int, float, float]]] = defaultdict(list)
    for cl, n, x, y in pts:
        by_cl[cl].append((n, x, y))
    clusters = sorted(by_cl)
    per_cl: dict[str, tuple[float, float]] = {}
    scored = 0
    skipped = 0
    for held in clusters:
        train_cells: dict[tuple[str, int], list[tuple[float, float]]] = defaultdict(list)
        train_by_n: dict[int, list[tuple[float, float]]] = defaultdict(list)
        for cl, items in by_cl.items():
            if cl == held:
                continue
            for n, x, y in items:
                train_cells[(cl, n)].append((x, y))
                train_by_n[n].append((x, y))
        sxx = 0.0
        sxy = 0.0
        for vals in train_cells.values():
            if len(vals) < 2:
                continue
            mx = math.fsum(u for u, _ in vals) / len(vals)
            my = math.fsum(v for _, v in vals) / len(vals)
            sxx += math.fsum((u - mx) ** 2 for u, _ in vals)
            sxy += math.fsum((u - mx) * (v - my) for u, v in vals)
        if sxx <= EPS:
            skipped += 1
            continue
        slope = sxy / sxx
        means_n = {
            n: (math.fsum(u for u, _ in v) / len(v), math.fsum(y for _, y in v) / len(v))
            for n, v in train_by_n.items() if len(v) >= 2
        }
        e0 = 0.0
        e1 = 0.0
        cnt = 0
        for n, x, y in by_cl[held]:
            if n not in means_n:
                continue
            ax, ay = means_n[n]
            e0 += (y - ay) ** 2
            e1 += (y - (ay + slope * (x - ax))) ** 2
            cnt += 1
        if cnt > 0:
            per_cl[held] = (e0, e1)
            scored += cnt
    t0 = math.fsum(v[0] for v in per_cl.values())
    t1 = math.fsum(v[1] for v in per_cl.values())
    r2 = (1.0 - t1 / t0) if (scored > 0 and t0 > EPS) else None
    return r2, per_cl, scored, skipped


def direct_lodo_uncond(pts: list[tuple[str, float, float]]) -> tuple[float | None, int]:
    """Independent pointwise unconditioned LODO with explicit zero-variance skip rule."""
    by_cl: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for cl, x, y in pts:
        by_cl[cl].append((x, y))
    e0 = 0.0
    e1 = 0.0
    scored = 0
    skipped = 0
    for held in sorted(by_cl):
        tr_all: list[tuple[float, float]] = []
        sxx = 0.0
        sxy = 0.0
        for cl, items in by_cl.items():
            if cl == held:
                continue
            tr_all.extend(items)
            if len(items) >= 2:
                mx = math.fsum(u for u, _ in items) / len(items)
                my = math.fsum(v for _, v in items) / len(items)
                sxx += math.fsum((u - mx) ** 2 for u, _ in items)
                sxy += math.fsum((u - mx) * (v - my) for u, v in items)
        if len(tr_all) < 2 or sxx <= EPS:
            skipped += 1
            continue
        slope = sxy / sxx
        ax = math.fsum(u for u, _ in tr_all) / len(tr_all)
        ay = math.fsum(v for _, v in tr_all) / len(tr_all)
        for x, y in by_cl[held]:
            e0 += (y - ay) ** 2
            e1 += (y - (ay + slope * (x - ax))) ** 2
            scored += 1
    return ((1.0 - e1 / e0) if (scored > 0 and e0 > EPS) else None), skipped


def score_mod_b(label: str, source_rows: list[dict], get_cluster, spent: bool) -> tuple[dict, list[str]]:
    seen: set[tuple] = set()
    kept: list[tuple[str, int, list[float]]] = []
    drop_inelig = 0
    drop_dup = 0
    for r in source_rows:
        cl = get_cluster(r)
        if cl is None or r["int_zero"] or r["neg"] or not (CLICKS_LO <= r["nc"] <= CLICKS_HI) or any(v < GAP_FLOOR for v in r["gaps"]):
            drop_inelig += 1
            continue
        k = (cl, r["nc"], r["r6"])
        if k in seen:
            drop_dup += 1
            continue
        seen.add(k)
        kept.append((cl, r["nc"], r["gaps"]))

    def compute_block(items: list[tuple[str, int, list[float]]]) -> dict:
        pts_b = [(cl, n, math.log(g[0]), math.log(math.fsum(g[1:]))) for cl, n, g in items]
        cells: dict[tuple[str, int], list[tuple[float, float]]] = defaultdict(list)
        for cl, n, x, y in pts_b:
            cells[(cl, n)].append((x, y))
        cl_m: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
        for (cl, _), v in cells.items():
            if len(v) < 2:
                continue
            mx = math.fsum(u for u, _ in v) / len(v)
            my = math.fsum(y for _, y in v) / len(v)
            dx = [u - mx for u, _ in v]
            dy = [y - my for _, y in v]
            t = cl_m[cl]
            t[0] += dot_prod(dx, dx)
            t[1] += dot_prod(dy, dy)
            t[2] += dot_prod(dx, dy)
            t[3] += len(v)
        scls = sorted(cl_m)
        ucls = [c for c in scls if cl_m[c][0] > EPS]
        codas_u = sum(int(cl_m[c][3]) for c in ucls)
        sxx = math.fsum(cl_m[c][0] for c in scls)
        syy = math.fsum(cl_m[c][1] for c in scls)
        sxy = math.fsum(cl_m[c][2] for c in scls)
        r_val = safe_r(sxx, syy, sxy)
        beta = (sxy / sxx) if (sxx > EPS and syy > EPS) else None
        r2_val, per_cl_lodo, sc_n, sk_n = direct_lodo_mod_b(pts_b)

        # Unconditioned
        pts_u = [(cl, x, y) for cl, _, x, y in pts_b]
        u_map: dict[str, list[tuple[float, float]]] = defaultdict(list)
        n_map: dict[str, list[tuple[float, float]]] = defaultdict(list)
        for cl, n, x, y in pts_b:
            u_map[cl].append((x, y))
            n_map[cl].append((x, math.log(n - 1)))
        u_vecs: list[tuple[float, float, float]] = []
        usxx = usyy = usxy = 0.0
        for cl in sorted(u_map):
            v = u_map[cl]
            if len(v) < 2:
                continue
            mx = math.fsum(a for a, _ in v) / len(v)
            my = math.fsum(b for _, b in v) / len(v)
            dx = [a - mx for a, _ in v]
            dy = [b - my for _, b in v]
            xx, yy, xy = dot_prod(dx, dx), dot_prod(dy, dy), dot_prod(dx, dy)
            u_vecs.append((xx, yy, xy))
            usxx += xx
            usyy += yy
            usxy += xy
        r_unc = safe_r(usxx, usyy, usxy)
        r2_unc, u_sk = direct_lodo_uncond(pts_u)

        nsxx = nsyy = nsxy = 0.0
        for v in n_map.values():
            if len(v) < 2:
                continue
            mx = math.fsum(a for a, _ in v) / len(v)
            my = math.fsum(b for _, b in v) / len(v)
            dx = [a - mx for a, _ in v]
            dy = [b - my for _, b in v]
            nsxx += dot_prod(dx, dx)
            nsyy += dot_prod(dy, dy)
            nsxy += dot_prod(dx, dy)
        r_xn = safe_r(nsxx, nsyy, nsxy)

        size_qual = len(ucls) >= 8 and codas_u >= 300
        qual = size_qual and r_val is not None and r2_val is not None
        bar = "CANNOT_TELL" if not qual else ("PASS" if (r_val >= THRESH_R and r2_val >= THRESH_R2) else "FAIL")
        return {
            "n_rows": len(items),
            "n_cl_tot": len({cl for cl, _, _ in items}),
            "n_cl_u": len(ucls),
            "codas_u": codas_u,
            "r": r_val,
            "beta": beta,
            "r2": r2_val,
            "lodo_scored": sc_n,
            "lodo_skipped": sk_n,
            "r_unc": r_unc,
            "r2_unc": r2_unc,
            "u_skipped": u_sk,
            "r_xn": r_xn,
            "size_qual": size_qual,
            "qual": qual,
            "bar": bar,
            "cells": cells,
            "r_vecs": [(cl_m[c][0], cl_m[c][1], cl_m[c][2]) for c in scls],
            "r2_vecs": [per_cl_lodo[c] for c in sorted(per_cl_lodo)],
            "u_vecs": u_vecs,
        }

    blk = compute_block(kept)
    r_lo, r_hi, r_vd = boot_interval(blk["r_vecs"], lambda a: safe_r(a[0], a[1], a[2]), 20270102)
    r2_lo, r2_hi, r2_vd = boot_interval(blk["r2_vecs"], lambda a: (1.0 - a[1] / a[0]) if a[0] > EPS else None, 20270102)
    ru_lo, ru_hi, ru_vd = boot_interval(blk["u_vecs"], lambda a: safe_r(a[0], a[1], a[2]), 20270102)
    p_val = perm_test(blk["cells"], blk["r"], 20270103) if blk["r"] is not None else None

    if kept:
        cc = Counter(r[0] for r in kept)
        big = min(cc, key=lambda c: (-cc[c], c))
        big_n = cc[big]
        sub = compute_block([r for r in kept if r[0] != big])
    else:
        big, big_n = "NA", 0
        sub = {"r": None, "r2": None, "bar": "CANNOT_TELL"}

    verdict = "NO_NOVEL_DATA" if len(source_rows) == 0 else (f"DESCRIPTIVE_CONTROL_SPENT_S01_{blk['bar']}" if spent else blk["bar"])
    out = [
        f"modB.{label}.intake raw={len(source_rows)} drop_inelig={drop_inelig} drop_dup={drop_dup} "
        f"kept={blk['n_rows']} clusters_total={blk['n_cl_tot']} "
        f"usable_clusters={blk['n_cl_u']} codas_usable={blk['codas_u']}",
        f"modB.{label}.primary r={render_num(blk['r'])} r_ci95={render_num(r_lo)},{render_num(r_hi)} "
        f"r_boot_valid={r_vd} beta={render_num(blk['beta'])} p_perm={render_num(p_val)} "
        f"r2_lodo={render_num(blk['r2'])} r2_ci95={render_num(r2_lo)},{render_num(r2_hi)} "
        f"r2_boot_valid={r2_vd} lodo_scored={blk['lodo_scored']} "
        f"lodo_skipped_zero_var={blk['lodo_skipped']}",
        f"modB.{label}.uncond r_uncond={render_num(blk['r_unc'])} "
        f"r_uncond_ci95={render_num(ru_lo)},{render_num(ru_hi)} ru_boot_valid={ru_vd} "
        f"r2_uncond={render_num(blk['r2_unc'])} u_skipped_zero_var={blk['u_skipped']} "
        f"r_x_ln_nminus1={render_num(blk['r_xn'])}",
        f"modB.{label}.drop_largest cluster={big} dropped={big_n} "
        f"r={render_num(sub['r'])} r2_lodo={render_num(sub['r2'])} status={sub['bar']}",
        f"modB.{label}.verdict {verdict}",
    ]
    return blk, out


def band_label(g: list[float]) -> str:
    ratio = (g[0] + g[1]) / (g[2] + g[3])
    for name in ("left", "middle", "right"):
        lo, hi = BANDS_LIN[name]
        if lo <= ratio < hi:
            return name
    return "outside"


def run_bc_band(band: str, rows: list[tuple[str, int, list[float]]], sweeps: int, n_null: int,
                seed: int, cut: tuple[float, bool] | None = None) -> dict:
    """Independent Besag-Clifford runner following plan.md Section 5.1."""
    ordered = sorted(rows, key=lambda t: (t[0], t[1]))
    lo, hi = BANDS_LIN[band]
    n = len(ordered)
    g0 = [t[2][0] for t in ordered]
    g1 = [t[2][1] for t in ordered]
    g23 = [t[2][2] + t[2][3] for t in ordered]
    xs = [math.log(v) for v in g0]
    ys = [math.log(a + b) for a, b in zip(g1, g23)]

    cl_map: dict[str, list[int]] = defaultdict(list)
    for i, t in enumerate(ordered):
        cl_map[t[0]].append(i)
    cls = sorted(cl_map)
    mems = [cl_map[c] for c in cls]
    m_sz = [len(v) for v in mems]
    mxs = [math.fsum(xs[i] for i in v) / len(v) for v in mems]
    mys = [math.fsum(ys[i] for i in v) / len(v) for v in mems]
    dx = [0.0] * n
    sxx = []
    syy = []
    for c_i, v in enumerate(mems):
        sxx_c = 0.0
        syy_c = 0.0
        for i in v:
            dxi = xs[i] - mxs[c_i]
            dyi = ys[i] - mys[c_i]
            dx[i] = dxi
            sxx_c += dxi * dxi
            syy_c += dyi * dyi
        sxx.append(sxx_c if len(v) >= 2 else 0.0)
        syy.append(syy_c)

    # Check every observed coda is admissible
    for i in range(n):
        s12 = g0[i] + g1[i]
        r = s12 / g23[i]
        ok = lo <= r < hi
        if ok and cut is not None:
            med, is_hi = cut
            dur = s12 + g23[i]
            ok = (dur > med) if is_hi else (dur <= med)
        check(ok, f"Band check failed at idx {i} in {band}")

    tot_n = sum(m_sz)
    tot_sx = math.fsum(a * b for a, b in zip(m_sz, mxs))
    tot_sy = math.fsum(a * b for a, b in zip(m_sz, mys))
    tot_sxx = math.fsum(sxx)
    tot_syy_p = math.fsum(syy[d] for d in range(len(cls)) if m_sz[d] >= 2)
    r_den = math.sqrt(tot_sxx * tot_syy_p) if (tot_sxx > EPS and tot_syy_p > EPS) else 0.0

    active_d = []
    tr_sxx = []
    e0 = []
    shift = []
    coeff = []
    skipped = 0
    scored = 0
    for d in range(len(cls)):
        trn = tot_n - m_sz[d]
        ts = tot_sxx - sxx[d]
        if trn < 2 or ts <= EPS:
            active_d.append(False)
            tr_sxx.append(0.0)
            e0.append(0.0)
            shift.append(0.0)
            coeff.append(0.0)
            skipped += 1
        else:
            ax = (tot_sx - m_sz[d] * mxs[d]) / trn
            ay = (tot_sy - m_sz[d] * mys[d]) / trn
            m = m_sz[d]
            active_d.append(True)
            tr_sxx.append(ts)
            e0.append(syy[d] + m * (mys[d] - ay) ** 2)
            shift.append(m * (mys[d] - ay) * (mxs[d] - ax))
            coeff.append(sxx[d] + m * (mxs[d] - ax) ** 2)
            scored += m
    tot_e0 = math.fsum(e0)

    def eval_perm(st: list[int]) -> tuple[float | None, float | None, list[float]]:
        cr = [0.0] * len(cls)
        tcr = 0.0
        for d, v in enumerate(mems):
            if len(v) < 2:
                continue
            s = math.fsum(dx[i] * ys[st[i]] for i in v)
            cr[d] = s
            tcr += s
        e1_v = [0.0] * len(cls)
        te1 = 0.0
        for d in range(len(cls)):
            if not active_d[d]:
                continue
            b = (tcr - cr[d]) / tr_sxx[d]
            val = e0[d] - 2.0 * b * (cr[d] + shift[d]) + b * b * coeff[d]
            e1_v[d] = val
            te1 += val
        return ((1.0 - te1 / tot_e0) if tot_e0 > EPS else None), ((tcr / r_den) if r_den > EPS else None), e1_v

    obs_r2, obs_r, obs_e1 = eval_perm(list(range(n)))
    used_cl = [d for d in range(len(cls)) if sxx[d] > EPS]
    info = {
        "n": n,
        "clusters": cls,
        "sizes": m_sz,
        "usable_cl": len(used_cl),
        "usable_co": sum(m_sz[d] for d in used_cl),
        "lodo_scored": scored,
        "lodo_skipped": skipped,
        "tot_e0": tot_e0,
        "active_d": active_d,
        "e0": e0,
        "r2": obs_r2,
        "r": obs_r,
        "obs_e1": obs_e1,
    }
    if n_null == 0 or tot_e0 <= EPS:
        return info

    multi = [v for v in mems if len(v) >= 2]
    rng = random.Random(seed)
    rand = rng.random
    shuf = rng.shuffle

    def do_sweeps(st: list[int], count: int) -> tuple[int, int]:
        mk = 0
        of = 0
        if cut is None:
            for _ in range(count):
                for v in multi:
                    arr = v[:]
                    shuf(arr)
                    it = iter(arr)
                    for i, j in zip(it, it):
                        if rand() < 0.5:
                            of += 1
                            ti, tj = st[i], st[j]
                            if lo <= (g0[i] + g1[tj]) / g23[tj] < hi and lo <= (g0[j] + g1[ti]) / g23[ti] < hi:
                                st[i], st[j] = tj, ti
                                mk += 1
        else:
            med, is_hi = cut
            for _ in range(count):
                for v in multi:
                    arr = v[:]
                    shuf(arr)
                    it = iter(arr)
                    for i, j in zip(it, it):
                        if rand() < 0.5:
                            of += 1
                            ti, tj = st[i], st[j]
                            a1, b1 = g0[i] + g1[tj], g23[tj]
                            if lo <= a1 / b1 < hi and ((a1 + b1 > med) if is_hi else (a1 + b1 <= med)):
                                a2, b2 = g0[j] + g1[ti], g23[ti]
                                if lo <= a2 / b2 < hi and ((a2 + b2 > med) if is_hi else (a2 + b2 <= med)):
                                    st[i], st[j] = tj, ti
                                    mk += 1
        return mk, of

    z = list(range(n))
    do_sweeps(z, sweeps)
    nr2s: list[float] = []
    nrs: list[float] = []
    act_d = [d for d in range(len(cls)) if active_d[d]]
    chain_e1_act: list[list[float]] = []
    mk_t = of_t = 0
    for _ in range(n_null):
        st = z[:]
        mk, of = do_sweeps(st, sweeps)
        mk_t += mk
        of_t += of
        r2c, rc, e1c = eval_perm(st)
        nr2s.append(r2c)
        if rc is not None:
            nrs.append(rc)
        chain_e1_act.append([e1c[d] for d in act_d])

    nr2s.sort()
    nrs.sort()
    med_r2 = lin_pct(nr2s, 0.50)
    info.update({
        "p_bc": (1 + sum(1 for v in nr2s if v >= obs_r2 - EPS)) / (n_null + 1),
        "null_r2_med": med_r2,
        "null_r2_p95": lin_pct(nr2s, 0.95),
        "r2_excess": obs_r2 - med_r2,
        "null_r_med": lin_pct(nrs, 0.50) if nrs else None,
        "swaps_made": mk_t,
        "swaps_offered": of_t,
        "swap_rate": (mk_t / of_t) if of_t > 0 else 0.0,
        "e0_act": [e0[d] for d in act_d],
        "obs_e1_act": [obs_e1[d] for d in act_d],
        "chain_e1_act": chain_e1_act,
    })
    return info


def boot_median_excess(e0_act: list[float], obs_e1_act: list[float],
                       chain_e1_act: list[list[float]], seed: int) -> tuple[float | None, float | None, int]:
    """Cluster-bootstrap 95% CI strictly aligned to point estimand r2_obs - median(null_r2)."""
    m = len(e0_act)
    if m == 0 or not chain_e1_act:
        return None, None, 0
    rng = random.Random(seed)
    nc = len(chain_e1_act)
    mlo = (nc - 1) // 2
    mhi = nc // 2
    vals: list[float] = []
    for _ in range(BOOT_DRAWS):
        w = [0.0] * m
        for _ in range(m):
            w[rng.randrange(m)] += 1.0
        e0s = dot_prod(w, e0_act)
        if e0s <= EPS:
            continue
        obs_s = dot_prod(w, obs_e1_act)
        ns = sorted(dot_prod(w, row) for row in chain_e1_act)
        med_e1 = (ns[mlo] + ns[mhi]) / 2.0
        vals.append((med_e1 - obs_s) / e0s)
    if not vals:
        return None, None, 0
    vals.sort()
    return lin_pct(vals, 0.025), lin_pct(vals, 0.975), len(vals)


def score_mod_c1(label: str, source_rows: list[dict], get_cluster, spent: bool) -> tuple[dict, list[str]]:
    def select5(near2: bool) -> list[tuple[str, int, str, list[float]]]:
        seen: set[tuple] = set()
        kept_nc: dict[str, list[list[float]]] = defaultdict(list)
        res = []
        for r in source_rows:
            cl = get_cluster(r)
            if cl is None or r["int_zero"] or r["neg"] or r["nc"] != 5 or any(v <= GAP_FLOOR for v in r["gaps"]):
                continue
            ek = (cl, r["r6"])
            if ek in seen:
                continue
            seen.add(ek)
            if near2:
                if any(max(abs(a - b) for a, b in zip(r["gaps"], prev)) < 0.002 for prev in kept_nc[cl]):
                    continue
                kept_nc[cl].append(r["gaps"])
            res.append((cl, r["id"], band_label(r["gaps"]), r["gaps"]))
        return res

    r5 = select5(False)
    r5_nc = select5(True)
    bc = Counter(t[2] for t in r5)
    bc_nc = Counter(t[2] for t in r5_nc)
    out = [
        f"modC1.{label}.counts total5={len(r5)} left={bc['left']} middle={bc['middle']} "
        f"right={bc['right']} outside={bc['outside']} "
        f"near2ms_total5={len(r5_nc)} near2ms_left={bc_nc['left']} "
        f"near2ms_middle={bc_nc['middle']} near2ms_right={bc_nc['right']}"
    ]

    # band_alone decomposition
    pts5 = [(cl, bd, math.log(g[0]), math.log(math.fsum(g[1:]))) for cl, _, bd, g in r5]
    cls5 = sorted({t[0] for t in pts5})
    if len(cls5) >= 2:
        sse = Counter()
        for held in cls5:
            tr = [t for t in pts5 if t[0] != held]
            te = [t for t in pts5 if t[0] == held]
            for tag, gfn in (("one", lambda t: ""), ("band", lambda t: t[1])):
                grps = defaultdict(list)
                cells = defaultdict(list)
                for t in tr:
                    grps[gfn(t)].append(t)
                    cells[(t[0], gfn(t))].append(t)
                means = {k: (math.fsum(x[2] for x in v) / len(v), math.fsum(x[3] for x in v) / len(v)) for k, v in grps.items()}
                sxx = sxy = 0.0
                for v in cells.values():
                    if len(v) < 2:
                        continue
                    mx = math.fsum(x[2] for x in v) / len(v)
                    my = math.fsum(x[3] for x in v) / len(v)
                    sxx += math.fsum((x[2] - mx) ** 2 for x in v)
                    sxy += math.fsum((x[2] - mx) * (x[3] - my) for x in v)
                if sxx <= EPS:
                    continue
                b = sxy / sxx
                for t in te:
                    gk = gfn(t)
                    if gk not in means:
                        continue
                    mx, my = means[gk]
                    sse[tag] += (t[3] - my) ** 2
                    sse[tag + "+g"] += (t[3] - my - b * (t[2] - mx)) ** 2
        if sse["one"] > EPS and sse["band"] > EPS:
            ba = (1.0 - sse["band"] / sse["one"], 1.0 - sse["one+g"] / sse["one"],
                  1.0 - sse["band+g"] / sse["one"], 1.0 - sse["band+g"] / sse["band"])
        else:
            ba = (None, None, None, None)
    else:
        ba = (None, None, None, None)
    out.append(
        f"modC1.{label}.band_alone band_mean={render_num(ba[0])} first_gap={render_num(ba[1])} "
        f"band_mean_plus_first_gap={render_num(ba[2])} first_gap_over_band_mean={render_num(ba[3])}"
    )

    summary_map: dict[str, dict] = {}
    meta_by_id = {r["id"]: (r.get("clan", r.get("clan_default", "")), r["type_label"]) for r in source_rows}
    for bname in ("left", "middle", "right"):
        brows = [(t[0], t[1], t[3]) for t in r5 if t[2] == bname]
        if not brows:
            out.append(f"modC1.{label}.{bname}.status NO_DATA total_clusters=0 usable_clusters=0 codas_usable=0")
            summary_map[bname] = {"size_qual": False, "qualifies": False}
            continue
        pre = run_bc_band(bname, brows, 0, 0, 0)
        tot_cl = len(pre["clusters"])
        size_qual = pre["usable_cl"] >= 8 and pre["usable_co"] >= 100
        if not (size_qual and pre["tot_e0"] > EPS):
            out.append(
                f"modC1.{label}.{bname}.status TOO_FEW rows={pre['n']} total_clusters={tot_cl} "
                f"usable_clusters={pre['usable_cl']} codas_usable={pre['usable_co']} "
                f"lodo_skipped_zero_var={pre['lodo_skipped']}"
            )
            if label == "DOMINICA_OVERLAP_EC2" and bname == "left":
                comp = Counter(meta_by_id[t[1]][1] for t in brows)
                comp_s = ",".join(f"{k}:{v}" for k, v in sorted(comp.items(), key=lambda kv: (-kv[1], kv[0])))
                out.append(f"modC1.{label}.{bname}.composition {comp_s}")
            summary_map[bname] = {"size_qual": size_qual, "qualifies": False}
            continue

        sd = BAND_SEEDS[bname]
        res = run_bc_band(bname, brows, 50, 999, sd)
        bvecs = list(zip(res["e0_act"], res["obs_e1_act"]))
        r2_lo, r2_hi, _ = boot_interval(bvecs, lambda a: (1.0 - a[1] / a[0]) if a[0] > EPS else None, 20270115)
        ex_lo, ex_hi, _ = boot_median_excess(res["e0_act"], res["obs_e1_act"], res["chain_e1_act"], 20270115)

        s200 = run_bc_band(bname, brows, 200, 499, sd + 1000)

        bidx = min(range(len(res["clusters"])), key=lambda d: (-res["sizes"][d], res["clusters"][d]))
        big_cl, big_n = res["clusters"][bidx], res["sizes"][bidx]
        less_rows = [t for t in brows if t[0] != big_cl]
        pre_less = run_bc_band(bname, less_rows, 0, 0, 0)
        less = run_bc_band(bname, less_rows, 50, 999, sd) if (pre_less["tot_e0"] > EPS and pre_less["usable_cl"] >= 2) else {
            "r2": None, "null_r2_med": None, "r2_excess": None, "p_bc": None
        }

        brows_nc = [(t[0], t[1], t[3]) for t in r5_nc if t[2] == bname]
        if brows_nc:
            pre_nc = run_bc_band(bname, brows_nc, 0, 0, 0)
            nc_res = run_bc_band(bname, brows_nc, 50, 999, sd + 4000) if (pre_nc["tot_e0"] > EPS and pre_nc["usable_cl"] >= 2) else {
                "r2": None, "null_r2_med": None, "r2_excess": None, "p_bc": None
            }
        else:
            nc_res = {"r2": None, "null_r2_med": None, "r2_excess": None, "p_bc": None}

        durs = sorted((t[2][0] + t[2][1]) + (t[2][2] + t[2][3]) for t in brows)
        med = (durs[(len(durs) - 1) // 2] + durs[len(durs) // 2]) / 2.0

        p5649 = res["p_bc"] <= THRESH_P and res["r2"] >= THRESH_R2
        pex = res["p_bc"] <= THRESH_P and res["r2_excess"] >= THRESH_R2
        st_lbl = "DESCRIPTIVE_CONTROL_SPENT_S01" if spent else ("HOLDS" if pex else "FAIL_OR_WEAK")
        out.append(
            f"modC1.{label}.{bname}.main rows={res['n']} total_clusters={tot_cl} "
            f"usable_clusters={res['usable_cl']} codas_usable={res['usable_co']} "
            f"lodo_scored={res['lodo_scored']} lodo_skipped_zero_var={res['lodo_skipped']} "
            f"r2={render_num(res['r2'])} r2_ci95={render_num(r2_lo)},{render_num(r2_hi)} "
            f"null_r2_med={render_num(res['null_r2_med'])} null_r2_p95={render_num(res['null_r2_p95'])} "
            f"r2_excess={render_num(res['r2_excess'])} excess_ci95={render_num(ex_lo)},{render_num(ex_hi)} "
            f"r={render_num(res['r'])} null_r_med={render_num(res['null_r_med'])} "
            f"p_bc={render_num(res['p_bc'])} swaps_made={res['swaps_made']} swaps_offered={res['swaps_offered']} "
            f"swap_rate={render_num(res['swap_rate'])} "
            f"pass_5649={str(p5649).lower()} pass_excess={str(pex).lower()} status={st_lbl}"
        )
        out.append(
            f"modC1.{label}.{bname}.sens200 null_r2_med={render_num(s200['null_r2_med'])} "
            f"r2_excess={render_num(s200['r2_excess'])} p_bc={render_num(s200['p_bc'])} "
            f"swaps_made={s200['swaps_made']} swaps_offered={s200['swaps_offered']} "
            f"swap_rate={render_num(s200['swap_rate'])}"
        )
        out.append(
            f"modC1.{label}.{bname}.drop_largest cluster={big_cl} dropped={big_n} "
            f"r2={render_num(less['r2'])} null_r2_med={render_num(less['null_r2_med'])} "
            f"r2_excess={render_num(less['r2_excess'])} p_bc={render_num(less['p_bc'])}"
        )
        out.append(
            f"modC1.{label}.{bname}.near2ms rows={len(brows_nc)} "
            f"r2={render_num(nc_res['r2'])} null_r2_med={render_num(nc_res['null_r2_med'])} "
            f"r2_excess={render_num(nc_res['r2_excess'])} p_bc={render_num(nc_res['p_bc'])}"
        )
        for hname, is_hi, off in (("lower_half", False, 2000), ("upper_half", True, 3000)):
            hrows = [t for t in brows if (((t[2][0] + t[2][1]) + (t[2][2] + t[2][3])) > med) == is_hi]
            if len(hrows) >= 4:
                hpre = run_bc_band(bname, hrows, 0, 0, 0, cut=(med, is_hi))
                if hpre["usable_cl"] >= 2 and hpre["tot_e0"] > EPS:
                    hr = run_bc_band(bname, hrows, 50, 999, sd + off, cut=(med, is_hi))
                    out.append(
                        f"modC1.{label}.{bname}.{hname} med_dur={render_num(med)} rows={hr['n']} "
                        f"total_clusters={len(hr['clusters'])} usable_clusters={hr['usable_cl']} "
                        f"r2={render_num(hr['r2'])} null_r2_med={render_num(hr['null_r2_med'])} "
                        f"r2_excess={render_num(hr['r2_excess'])} r={render_num(hr['r'])} p_bc={render_num(hr['p_bc'])}"
                    )
                else:
                    out.append(
                        f"modC1.{label}.{bname}.{hname} med_dur={render_num(med)} rows={len(hrows)} "
                        f"total_clusters={len(hpre['clusters'])} usable_clusters={hpre['usable_cl']} "
                        f"r2=NA null_r2_med=NA r2_excess=NA r=NA p_bc=NA"
                    )
            else:
                out.append(
                    f"modC1.{label}.{bname}.{hname} med_dur={render_num(med)} rows={len(hrows)} "
                    f"total_clusters={len({t[0] for t in hrows})} usable_clusters=0 "
                    f"r2=NA null_r2_med=NA r2_excess=NA r=NA p_bc=NA"
                )
            if label == "DOMINICA_OVERLAP_ALL" and bname == "left" and hname == "upper_half":
                ucomp = Counter(f"{meta_by_id[t[1]][0]}:{meta_by_id[t[1]][1]}" for t in hrows)
                ucomp_s = ",".join(f"{k}:{v}" for k, v in sorted(ucomp.items(), key=lambda kv: (-kv[1], kv[0])))
                out.append(f"modC1.{label}.{bname}.{hname}.composition {ucomp_s}")
        summary_map[bname] = {"size_qual": size_qual, "qualifies": True, "pass_5649": p5649, "pass_excess": pex}
    return summary_map, out


def eval_c2_direct(items: list[tuple[str, str, float, float]]) -> dict:
    """Direct pointwise LODO and within-(cluster, type) stats for Module C2."""
    cells: dict[tuple[str, str], list[tuple[float, float]]] = defaultdict(list)
    by_cl_pts: dict[str, list[tuple[str, float, float]]] = defaultdict(list)
    for cl, tk, x, y in items:
        cells[(cl, tk)].append((x, y))
        by_cl_pts[cl].append((tk, x, y))
    cl_m: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
    for (cl, _), pts in cells.items():
        if len(pts) < 2:
            continue
        mx = math.fsum(u for u, _ in pts) / len(pts)
        my = math.fsum(v for _, v in pts) / len(pts)
        dx = [u - mx for u, _ in pts]
        dy = [v - my for _, v in pts]
        t = cl_m[cl]
        t[0] += dot_prod(dx, dx)
        t[1] += dot_prod(dy, dy)
        t[2] += dot_prod(dx, dy)
        t[3] += len(pts)
    scls = sorted(cl_m)
    ucls = [c for c in scls if cl_m[c][0] > EPS]
    codas_u = sum(int(cl_m[c][3]) for c in ucls)
    sxx = math.fsum(cl_m[c][0] for c in scls)
    syy = math.fsum(cl_m[c][1] for c in scls)
    sxy = math.fsum(cl_m[c][2] for c in scls)
    r_v = safe_r(sxx, syy, sxy)
    b_v = (sxy / sxx) if (sxx > EPS and syy > EPS) else None

    e0 = e1 = 0.0
    sc = sk = 0
    for held in sorted(by_cl_pts):
        tr_cells: dict[tuple[str, str], list[tuple[float, float]]] = defaultdict(list)
        tr_by_t: dict[str, list[tuple[float, float]]] = defaultdict(list)
        for cl, plist in by_cl_pts.items():
            if cl == held:
                continue
            for tk, x, y in plist:
                tr_cells[(cl, tk)].append((x, y))
                tr_by_t[tk].append((x, y))
        tsxx = tsxy = 0.0
        for pts in tr_cells.values():
            if len(pts) < 2:
                continue
            mx = math.fsum(u for u, _ in pts) / len(pts)
            my = math.fsum(v for _, v in pts) / len(pts)
            tsxx += math.fsum((u - mx) ** 2 for u, _ in pts)
            tsxy += math.fsum((u - mx) * (v - my) for u, v in pts)
        if tsxx <= EPS:
            sk += 1
            continue
        sl = tsxy / tsxx
        means_t = {
            tk: (math.fsum(u for u, _ in v) / len(v), math.fsum(y for _, y in v) / len(v))
            for tk, v in tr_by_t.items() if len(v) >= 2
        }
        for tk, x, y in by_cl_pts[held]:
            if tk not in means_t:
                continue
            ax, ay = means_t[tk]
            e0 += (y - ay) ** 2
            e1 += (y - (ay + sl * (x - ax))) ** 2
            sc += 1
    r2_v = (1.0 - e1 / e0) if (sc > 0 and e0 > EPS) else None
    lo, hi, _ = boot_interval([(cl_m[c][0], cl_m[c][1], cl_m[c][2]) for c in scls], lambda a: safe_r(a[0], a[1], a[2]), 20270116)
    pv = perm_test(cells, r_v, 20270117) if r_v is not None else None
    return {
        "rows": len(items), "tot_cl": len(by_cl_pts), "u_cl": len(ucls), "u_co": codas_u,
        "r": r_v, "lo": lo, "hi": hi, "beta": b_v, "p": pv,
        "r2": r2_v, "sc": sc, "sk": sk,
    }


def score_mod_c2(label: str, source_rows: list[dict], get_cluster, field: str, per_type: bool) -> list[str]:
    seen: set[tuple] = set()
    kept: list[tuple[str, str, float, float]] = []
    dropped_noise = 0
    for r in source_rows:
        cl = get_cluster(r)
        if cl is None or r["int_zero"] or r["neg"] or not (CLICKS_LO <= r["nc"] <= CLICKS_HI) or any(v < GAP_FLOOR for v in r["gaps"]):
            continue
        k = (cl, r["nc"], r["r6"])
        if k in seen:
            continue
        seen.add(k)
        lbl = (r.get(field) or "").strip()
        if not valid_label(lbl):
            dropped_noise += 1
            continue
        kept.append((cl, f"{r['nc']}:{lbl.lower()}", math.log(r["gaps"][0]), math.log(math.fsum(r["gaps"][1:]))))

    pooled = eval_c2_direct(kept)
    out = [
        f"modC2.{label}.{field}.pooled rows={pooled['rows']} drop_noise={dropped_noise} "
        f"total_clusters={pooled['tot_cl']} usable_clusters={pooled['u_cl']} codas_usable={pooled['u_co']} "
        f"r={render_num(pooled['r'])} r_ci95={render_num(pooled['lo'])},{render_num(pooled['hi'])} "
        f"beta={render_num(pooled['beta'])} p_perm={render_num(pooled['p'])} "
        f"r2_lodo={render_num(pooled['r2'])} lodo_scored={pooled['sc']} "
        f"lodo_skipped_zero_var={pooled['sk']}"
    ]
    if per_type:
        by_t: dict[str, list] = defaultdict(list)
        for item in kept:
            by_t[item[1]].append(item)
        for tk in sorted(by_t):
            sub = eval_c2_direct(by_t[tk])
            if sub["u_cl"] >= 8 and sub["u_co"] >= 100:
                out.append(
                    f"modC2.{label}.{field}.type.{tk} rows={sub['rows']} "
                    f"total_clusters={sub['tot_cl']} usable_clusters={sub['u_cl']} codas_usable={sub['u_co']} "
                    f"r={render_num(sub['r'])} r_ci95={render_num(sub['lo'])},{render_num(sub['hi'])} "
                    f"p_perm={render_num(sub['p'])} r2_lodo={render_num(sub['r2'])}"
                )
    return out


def score_mod_c2_common(label: str, source_rows: list[dict], get_cluster) -> list[str]:
    """Compare Gero typeName vs S01 CodaType on the exact same named and LODO-scorable rows."""
    seen: set[tuple] = set()
    common: list[tuple[str, int, str, str, float, float]] = []
    for r in source_rows:
        cl = get_cluster(r)
        if cl is None or r["int_zero"] or r["neg"] or not (CLICKS_LO <= r["nc"] <= CLICKS_HI) or any(v < GAP_FLOOR for v in r["gaps"]):
            continue
        k = (cl, r["nc"], r["r6"])
        if k in seen:
            continue
        seen.add(k)
        gl = (r.get("type_label") or "").strip()
        sl = (r.get("s01_coda_type") or "").strip()
        if valid_label(gl) and valid_label(sl):
            common.append((cl, r["id"], f"{r['nc']}:{gl.lower()}", f"{r['nc']}:{sl.lower()}",
                           math.log(r["gaps"][0]), math.log(math.fsum(r["gaps"][1:]))))
    if not common:
        return [
            f"modC2.{label}.common_named rows=0 gero_r=NA gero_r2=NA s01_r=NA s01_r2=NA",
            f"modC2.{label}.common_lodo_scored rows=0 excl_count=0 excl_ids=NONE "
            f"total_clusters=0 usable_clusters=0 gero_r=NA gero_r2=NA s01_r=NA s01_r2=NA delta_r=NA delta_r2=NA",
        ]
    eg_all = eval_c2_direct([(c, g, x, y) for c, _, g, _, x, y in common])
    es_all = eval_c2_direct([(c, s, x, y) for c, _, _, s, x, y in common])

    def cl_sxx_by_scheme(items: list[tuple], t_idx: int) -> dict[str, float]:
        cells: dict[tuple[str, str], list[float]] = defaultdict(list)
        for it in items:
            cells[(it[0], it[t_idx])].append(it[4])
        res_sxx: dict[str, float] = defaultdict(float)
        for (cl, _), xs in cells.items():
            if len(xs) < 2:
                continue
            mx = math.fsum(xs) / len(xs)
            res_sxx[cl] += math.fsum((u - mx) ** 2 for u in xs)
        return res_sxx

    cur = list(common)
    while cur:
        gt = Counter(g for _, _, g, _, _, _ in cur)
        gc = Counter((c, g) for c, _, g, _, _, _ in cur)
        st = Counter(s for _, _, _, s, _, _ in cur)
        sc = Counter((c, s) for c, _, _, s, _, _ in cur)
        gsxx = cl_sxx_by_scheme(cur, 2)
        ssxx = cl_sxx_by_scheme(cur, 3)
        cls_all = {it[0] for it in cur}
        cls_ok = {
            c for c in cls_all
            if (math.fsum(v for cl, v in gsxx.items() if cl != c) > EPS)
            and (math.fsum(v for cl, v in ssxx.items() if cl != c) > EPS)
        }
        nxt = [
            it for it in cur
            if (it[0] in cls_ok)
            and (gt[it[2]] - gc[(it[0], it[2])] >= 2)
            and (st[it[3]] - sc[(it[0], it[3])] >= 2)
        ]
        if len(nxt) == len(cur):
            break
        cur = nxt

    kept_ids = {it[1] for it in cur}
    excl = sorted(it[1] for it in common if it[1] not in kept_ids)
    excl_str = ",".join(str(x) for x in excl[:10]) if excl else "NONE"
    if len(excl) > 10:
        excl_str += f",+{len(excl) - 10}_more"

    if not cur:
        return [
            f"modC2.{label}.common_named rows={len(common)} "
            f"gero_scored={eg_all['sc']} gero_r={render_num(eg_all['r'])} gero_r2={render_num(eg_all['r2'])} "
            f"s01_scored={es_all['sc']} s01_r={render_num(es_all['r'])} s01_r2={render_num(es_all['r2'])}",
            f"modC2.{label}.common_lodo_scored rows=0 excl_count={len(excl)} excl_ids={excl_str} "
            f"total_clusters=0 usable_clusters=0 gero_r=NA gero_r2=NA s01_r=NA s01_r2=NA delta_r=NA delta_r2=NA",
        ]

    eg_eq = eval_c2_direct([(c, g, x, y) for c, _, g, _, x, y in cur])
    es_eq = eval_c2_direct([(c, s, x, y) for c, _, _, s, x, y in cur])
    check(eg_eq["sc"] == es_eq["sc"] == len(cur), "Common LODO intersection count mismatch")
    dr = (es_eq["r"] - eg_eq["r"]) if (es_eq["r"] is not None and eg_eq["r"] is not None) else None
    dr2 = (es_eq["r2"] - eg_eq["r2"]) if (es_eq["r2"] is not None and eg_eq["r2"] is not None) else None
    return [
        f"modC2.{label}.common_named rows={len(common)} "
        f"gero_scored={eg_all['sc']} gero_r={render_num(eg_all['r'])} gero_r2={render_num(eg_all['r2'])} "
        f"s01_scored={es_all['sc']} s01_r={render_num(es_all['r'])} s01_r2={render_num(es_all['r2'])}",
        f"modC2.{label}.common_lodo_scored rows={len(cur)} excl_count={len(excl)} excl_ids={excl_str} "
        f"total_clusters={eg_eq['tot_cl']} usable_clusters={eg_eq['u_cl']} "
        f"gero_r={render_num(eg_eq['r'])} gero_r2={render_num(eg_eq['r2'])} "
        f"s01_r={render_num(es_eq['r'])} s01_r2={render_num(es_eq['r2'])} "
        f"delta_r={render_num(dr)} delta_r2={render_num(dr2)}",
    ]


def w01_inspect(gaps: list[float]) -> tuple[bool, bool, bool, float | None, int | None, float | None, bool | None]:
    """Return (ge9_valid15, mean_le60, eligible, pace, trig_click, trig_el, within2)."""
    nc = len(gaps) + 1
    if nc < 9 or any(v < GAP_FLOOR for v in gaps[:8]):
        return False, False, False, None, None, None, None
    mean_ok = (math.fsum(gaps[:8]) / 8.0) <= 0.060 + EPS
    if gaps[0] > 0.230 + EPS or gaps[1] > 0.230 + EPS:
        return True, mean_ok, False, None, None, None, None
    if gaps[0] >= 0.100 - EPS or gaps[1] >= 0.100 - EPS:
        win = sorted(gaps[1:7] if gaps[0] >= gaps[1] else gaps[2:8])
    else:
        win = sorted(gaps[0:6])
    pace = (win[2] + win[3]) / 2.0
    if not (0.030 - EPS <= pace <= 0.060 + EPS):
        return True, mean_ok, False, pace, None, None, None
    for idx in range(7, len(gaps)):
        if gaps[idx] >= 0.100 - EPS:
            tc = idx + 2
            return True, mean_ok, True, pace, tc, math.fsum(gaps[: idx + 1]), (nc - tc) <= 2
    return True, mean_ok, True, pace, None, None, None


def run_mod_a(gero: list[dict], flags: dict[str, int | str], s01_dc: list[dict],
              s01_dlg: list[dict], s28_full: list[dict], s28_l25: list[dict]) -> tuple[dict, list[str]]:
    out = [
        f"modA.gero_rows {flags['total_rows']}",
        f"modA.max_ici_columns {flags['max_ici_columns']}",
        f"modA.structural_max_clicks {flags['structural_max_clicks']}",
        "modA.max_min_filter_applied false",
    ]
    for k in (
        "negative_ici_rows", "interior_zero_rows", "sub_15ms_rows",
        "nclicks_typename_mismatch_rows", "native_date_missing_rows",
        "cv_pop_lt_5pct_rows", "cv_pop_lt_5pct_EC1", "cv_pop_lt_5pct_EC2",
        "cv_pop_lt_5pct_regular_type", "cv_pop_lt_5pct_nonregular_type",
        "max_ge_2p6_min_rows",
        "internal_exact_dup_within_unit", "internal_exact_dup_across_units",
        "internal_exact_dup_cross_unit_only",
        "internal_near_copy_2ms_within_unit",
    ):
        out.append(f"modA.anomaly.{k} {flags.get(k, 0)}")
    out.append(f"modA.anomaly.internal_exact_dup_pairs {flags.get('internal_exact_dup_pairs', 'NONE')}")

    s01_id = {r["id"]: r for r in s01_dc}
    d_pres = d_nm = d_ub = d_e9 = d_e6 = d_e4 = 0
    max_d = 0.0
    direct: dict[int, dict] = {}
    for r in gero:
        ref = s01_id.get(r["id"])
        if ref is None:
            continue
        d_pres += 1
        if ref["nc"] == r["nc"]:
            d_nm += 1
            if r["unit"] in EXPECTED_S01_MAP and (ref["clan"], ref["unit"]) == EXPECTED_S01_MAP[r["unit"]]:
                d_ub += 1
            md = max(abs(a - b) for a, b in zip(r["gaps"], ref["gaps"])) if r["gaps"] else 0.0
            if md > max_d:
                max_d = md
            if md <= 1e-9:
                d_e9 += 1
            if md <= 1e-6:
                d_e6 += 1
            if md <= 1e-4:
                d_e4 += 1
                direct[r["id"]] = ref
    out.append(
        f"modA.direct_id_vs_s01 present={d_pres} n_match={d_nm} "
        f"unit_bijection={d_ub} le_1e9={d_e9} le_1e6={d_e6} le_1e4={d_e4} "
        f"max_abs_diff={render_num(max_d, 9)}"
    )

    s01_pre = [r for r in s01_dc if r["year"] <= 2012]
    s01_post = [r for r in s01_dc if r["year"] >= 2014]
    s28_all = s28_full + s28_l25
    mp_pre, sp_pre = greedy_exact_match(gero, s01_pre)
    mp_post, sp_post = greedy_exact_match(gero, s01_post)
    mp_all, sp_all, res_s01_1, res_s01_2 = exact_and_residual(gero, s01_dc)
    mp_dlg, sp_dlg, res_dlg_1, res_dlg_2 = exact_and_residual(gero, s01_dlg)
    mp_28f, sp_28f = greedy_exact_match(gero, s28_full)
    mp_28l, sp_28l = greedy_exact_match(gero, s28_l25)
    mp_28a, sp_28a, res_28_1, res_28_2 = exact_and_residual(gero, s28_all)
    mp_un, sp_un, res_un_1, res_un_2 = exact_and_residual(gero, s01_dc + s01_dlg + s28_all)

    out.extend([
        f"modA.match_exact.s01_2005_2012 multiset={len(mp_pre)} set={sp_pre}",
        f"modA.match_exact.s01_2014_2016 multiset={len(mp_post)} set={sp_post}",
        f"modA.match_exact.s01_all multiset={len(mp_all)} set={sp_all}",
        f"modA.match_exact.s01_dialogues multiset={len(mp_dlg)} set={sp_dlg}",
        f"modA.match_exact.s28v_full multiset={len(mp_28f)} set={sp_28f}",
        f"modA.match_exact.s28v_less25 multiset={len(mp_28l)} set={sp_28l}",
        f"modA.match_exact.s28v_all multiset={len(mp_28a)} set={sp_28a}",
        f"modA.match_exact.union_s01_s28v multiset={len(mp_un)} set={sp_un}",
        f"modA.match_residual.s01_all tol_1e4={len(res_s01_1)} tol_2e3={len(res_s01_2)}",
        f"modA.match_residual.s01_dialogues tol_1e4={len(res_dlg_1)} tol_2e3={len(res_dlg_2)}",
        f"modA.match_residual.s28v_all tol_1e4={len(res_28_1)} tol_2e3={len(res_28_2)}",
        f"modA.match_residual.union_s01_s28v tol_1e4={len(res_un_1)} tol_2e3={len(res_un_2)}",
    ])

    loc_c = Counter(v["loc"] or "BLANK" for v in mp_28a.values())
    yr_c = Counter(v["year"] or "BLANK" for v in mp_28a.values())
    for loc, cnt in sorted(loc_c.items()):
        out.append(f"modA.s28v_matched_loc.{loc} {cnt}")
    for yr, cnt in sorted(yr_c.items()):
        out.append(f"modA.s28v_matched_year.{yr} {cnt}")

    # Strictly 1-to-1 S01_DC assignment: reserve direct pairs FIRST, then remaining exact, then <= 1e-4 s
    s01_map: dict[int, dict] = dict(direct)
    used_s01_keys: set[tuple] = {v["ref_key"] for v in direct.values()}
    ambig = 0

    rem_s01 = [r for r in gero if r["id"] not in s01_map]
    free_s01 = sorted(
        (x for x in s01_dc if x["ref_key"] not in used_s01_keys),
        key=lambda x: (x["id"], x["ref_key"]),
    )
    ex_s01, _ = greedy_exact_match(rem_s01, free_s01)
    for cid, ref in ex_s01.items():
        s01_map[cid] = ref
        used_s01_keys.add(ref["ref_key"])
        ambig += 1
    rem_s01_2 = [r for r in rem_s01 if r["id"] not in ex_s01]
    res_s01_fb = greedy_tol_match(rem_s01_2, [x for x in free_s01 if x["ref_key"] not in used_s01_keys], 1e-4)
    for cid, ref in res_s01_fb.items():
        s01_map[cid] = ref
        used_s01_keys.add(ref["ref_key"])
        ambig += 1
    check(len(used_s01_keys) == len(s01_map), "Non-injective S01_DC assignment")

    by_u = defaultdict(list)
    for r in gero:
        by_u[r["unit"]].append(r)
    ver_u: dict[str, tuple[str, str]] = {}
    for u in sorted(by_u, key=lambda x: (0, int(x)) if x.isdigit() else (1, x)):
        items = by_u[u]
        cc = Counter((s01_map[r["id"]]["clan"], s01_map[r["id"]]["unit"]) for r in items if r["id"] in s01_map)
        top_cu, top_n = cc.most_common(1)[0] if cc else (("NA", "NA"), 0)
        frac = top_n / len(items)
        ok = frac >= 0.90
        if ok:
            ver_u[u] = top_cu
        out.append(
            f"modA.unit.{u} rows={len(items)} s01_clan={top_cu[0]} s01_unit={top_cu[1]} "
            f"s01_matched={top_n} frac={render_num(frac)} verified_dominica={str(ok).lower()}"
        )

    # Strict 1-to-1 fallback within 1e-4 s against S01_DLG and S28V (reserving S01-matched S28V copies first)
    unm_s01 = [r for r in gero if r["id"] not in s01_map]
    dlg_ex, _, dlg_r1, _ = exact_and_residual(unm_s01, s01_dlg)
    dlg_fb: dict[int, dict] = dict(dlg_ex)
    dlg_fb.update(dlg_r1)

    still_unm = [r for r in unm_s01 if r["id"] not in dlg_fb]
    s28_fb: dict[int, dict] = {}
    if still_unm and s28_all:
        s28_dom = [x for x in s28_all if x["loc"] in {"DOM", "CAR", ""} and x["sg_unit"] != ""]
        used_s28: set[tuple] = set()
        # Reserve S28V copies already corresponding to S01-matched rows so one S01/S28V coda cannot match two Gero copies
        s01_matched_rows = [r for r in gero if r["id"] in s01_map]
        if s01_matched_rows:
            for u in sorted(ver_u, key=lambda x: (0, int(x)) if x.isdigit() else (1, x)):
                tg = ver_u[u][1]
                ur_m = [r for r in s01_matched_rows if r["unit"] == u]
                if not ur_m:
                    continue
                pool = [x for x in s28_dom if x["sg_unit"] == tg and x["ref_key"] not in used_s28]
                ex_m, _ = greedy_exact_match(ur_m, pool)
                used_s28.update(v["ref_key"] for v in ex_m.values())
                rem_m = [r for r in ur_m if r["id"] not in ex_m]
                r1_m = greedy_tol_match(rem_m, [x for x in pool if x["ref_key"] not in used_s28], 1e-4)
                used_s28.update(v["ref_key"] for v in r1_m.values())
            nv_m = [r for r in s01_matched_rows if r["unit"] not in ver_u]
            if nv_m:
                pool = [x for x in s28_dom if x["ref_key"] not in used_s28]
                ex_m, _ = greedy_exact_match(nv_m, pool)
                used_s28.update(v["ref_key"] for v in ex_m.values())
                rem_m = [r for r in nv_m if r["id"] not in ex_m]
                r1_m = greedy_tol_match(rem_m, [x for x in pool if x["ref_key"] not in used_s28], 1e-4)
                used_s28.update(v["ref_key"] for v in r1_m.values())

        for u in sorted(ver_u, key=lambda x: (0, int(x)) if x.isdigit() else (1, x)):
            tg = ver_u[u][1]
            ur = [r for r in still_unm if r["unit"] == u]
            if not ur:
                continue
            pool = [x for x in s28_dom if x["sg_unit"] == tg and x["ref_key"] not in used_s28]
            ex_u, _ = greedy_exact_match(ur, pool)
            for cid, ref in ex_u.items():
                s28_fb[cid] = ref
                used_s28.add(ref["ref_key"])
            rem_u = [r for r in ur if r["id"] not in ex_u]
            r1_u = greedy_tol_match(rem_u, [x for x in pool if x["ref_key"] not in used_s28], 1e-4)
            for cid, ref in r1_u.items():
                s28_fb[cid] = ref
                used_s28.add(ref["ref_key"])
        nv = [r for r in still_unm if r["unit"] not in ver_u]
        if nv:
            pool = [x for x in s28_dom if x["ref_key"] not in used_s28]
            ex_nv, _ = greedy_exact_match(nv, pool)
            for cid, ref in ex_nv.items():
                s28_fb[cid] = ref
                used_s28.add(ref["ref_key"])
            rem_nv = [r for r in nv if r["id"] not in ex_nv]
            r1_nv = greedy_tol_match(rem_nv, [x for x in pool if x["ref_key"] not in used_s28], 1e-4)
            for cid, ref in r1_nv.items():
                s28_fb[cid] = ref
                used_s28.add(ref["ref_key"])

    dom_ov: list[dict] = []
    dom_un: list[dict] = []
    non_dom: list[dict] = []
    for r in gero:
        cid = r["id"]
        s01_r = s01_map.get(cid)
        dlg_r = dlg_fb.get(cid)
        s28_r = s28_fb.get(cid)
        matched = (s01_r is not None) or (dlg_r is not None) or (s28_r is not None)
        rec = dict(r)
        if s01_r is not None:
            rec["date"] = s01_r["date"]
            rec["clan"] = s01_r["clan"]
            rec["s01_coda_type"] = s01_r["ctype"]
            rec["s01_id"] = s01_r["id"]
        else:
            rec["date"] = r.get("date")
            rec["clan"] = r.get("clan", r["clan_default"])
            rec["s01_coda_type"] = ""
            rec["s01_id"] = None
        if r["unit"] in ver_u:
            (dom_ov if matched else dom_un).append(rec)
        else:
            (dom_ov if matched else non_dom).append(rec)

    out.append(f"modA.partition.DOMINICA_OVERLAP {len(dom_ov)}")
    out.append(f"modA.partition.DOMINICA_NEW_OR_UNMATCHED {len(dom_un)}")
    out.append(f"modA.partition.NON_DOMINICA_NOVEL {len(non_dom)}")
    out.append(f"modA.ambiguous_date_matches {ambig}")
    out.append(f"modA.inherited_s01_dates {len({r['date'] for r in dom_ov if r['date']})}")

    verdict_a = (
        "COMPLETE_OVERLAP_WITH_S01_2005_2012" if (not non_dom and not dom_un)
        else ("PARTIAL_OVERLAP_WITH_RESIDUAL" if not non_dom else "CONTAINS_NOVEL_NON_DOMINICA_COHORTS")
    )
    out.append(f"modA.verdict {verdict_a}")

    paired = [r for r in dom_ov if r["s01_id"] is not None]
    ex_ci = both_n = both_n_diff = g_n2s = g_s2n = ch_named = 0
    drift = Counter()
    for r in paired:
        gl, sl = r["type_label"], r["s01_coda_type"]
        gn, sn = not valid_label(gl), not valid_label(sl)
        same_ci = gl.lower() == sl.lower()
        if same_ci:
            ex_ci += 1
        else:
            drift[(f"{r['nc']}:{gl}", sl)] += 1
        if gn and sn:
            both_n += 1
            if not same_ci:
                both_n_diff += 1
        elif gn and not sn:
            g_n2s += 1
        elif not gn and sn:
            g_s2n += 1
        elif not same_ci:
            ch_named += 1
    tot_diff = len(paired) - ex_ci
    check(tot_diff == ch_named + g_s2n + g_n2s + both_n_diff, "Type drift 4-way partition mismatch")
    out.append(
        f"modA.type_drift paired={len(paired)} exact_ci_match={ex_ci} total_diff={tot_diff} "
        f"exact_ci_rate={render_num(ex_ci / len(paired) if paired else None)} "
        f"both_noise={both_n} both_noise_diff_string={both_n_diff} "
        f"gero_noise_to_s01_named={g_n2s} "
        f"gero_named_to_s01_noise={g_s2n} named_to_other_named={ch_named}"
    )
    for rk, ((gt, st), cnt) in enumerate(drift.most_common(12), 1):
        out.append(f"modA.type_drift_top.{rk} gero={gt} s01={st} count={cnt}")
    return {"verdict_a": verdict_a, "dom_ov": dom_ov, "dom_un": dom_un, "non_dom": non_dom}, out


def run_novel_branch(non_dom: list[dict]) -> tuple[str, str, list[str]]:
    out: list[str] = []
    cl_fn = lambda r: r["date"] or f"U{r['unit']}"
    b_nov, lb = score_mod_b("NON_DOMINICA_NOVEL", non_dom, cl_fn, False)
    out.extend(lb)
    if non_dom:
        for clan in sorted({r.get("clan", r.get("clan_default", "UNK")) for r in non_dom}):
            sub = [r for r in non_dom if r.get("clan", r.get("clan_default", "UNK")) == clan]
            _, lbc = score_mod_b(f"NON_DOMINICA_NOVEL_CLAN_{clan}", sub, cl_fn, False)
            out.extend(lbc)
        for u in sorted({r["unit"] for r in non_dom}, key=lambda x: (0, int(x)) if x.isdigit() else (1, x)):
            sub = [r for r in non_dom if r["unit"] == u]
            _, lbu = score_mod_b(f"NON_DOMINICA_NOVEL_UNIT_{u}", sub, cl_fn, False)
            out.extend(lbu)

    c1_nov, lc = score_mod_c1("NON_DOMINICA_NOVEL", non_dom, cl_fn, False)
    out.extend(lc)
    if non_dom:
        for clan in sorted({r.get("clan", r.get("clan_default", "UNK")) for r in non_dom}):
            sub = [r for r in non_dom if r.get("clan", r.get("clan_default", "UNK")) == clan]
            _, lcc = score_mod_c1(f"NON_DOMINICA_NOVEL_CLAN_{clan}", sub, cl_fn, False)
            out.extend(lcc)

    if not non_dom:
        return "NO_NOVEL_TRANSFER_SAMPLE", "NONE", out

    any_sq = any(v.get("size_qual") for v in c1_nov.values())
    q_bands = [b for b in ("left", "middle", "right") if c1_nov.get(b, {}).get("qualifies")]
    any_p = any(c1_nov[b].get("pass_5649") and c1_nov[b].get("pass_excess") for b in q_bands)
    band_tags = ",".join(
        f"{b}={'HOLDS' if (c1_nov[b].get('pass_5649') and c1_nov[b].get('pass_excess')) else 'FAIL_OR_WEAK'}"
        for b in q_bands
    ) or "NONE"
    if not b_nov["size_qual"] and not any_sq:
        tr_v = "UNDERPOWERED_NOVEL_SAMPLE"
    elif b_nov["bar"] == "PASS" and any_p:
        tr_v = "CLEAN_TRANSFER_PASS"
    else:
        tr_v = "CLEAN_TRANSFER_MIXED_OR_FAIL"
    return tr_v, band_tags, out


def run_mod_d(parts: dict[str, list[dict]], max_cols: int) -> tuple[str, list[str]]:
    out: list[str] = []
    smax = max_cols + 1
    n_ge12 = sum(1 for arr in parts.values() for r in arr if not r["int_zero"] and r["nc"] >= 12)
    out.append(
        f"modD.schema max_ici_columns={max_cols} structural_max_clicks={smax} "
        f"rows_ge12_clicks={n_ge12} miss_algebraically_possible={str(smax >= 12).lower()}"
    )
    nov_mfc = nov_mdates = 0
    for pname in ("NON_DOMINICA_NOVEL", "DOMINICA_NEW_OR_UNMATCHED", "DOMINICA_OVERLAP"):
        rows_p = parts[pname]
        ge9 = g9v = ml60 = trig = hits = misses = 0
        elig = []
        for r in rows_p:
            if r["int_zero"] or r["neg"]:
                continue
            if r["nc"] >= 9:
                ge9 += 1
            v15, m60, is_el, pace, tc, tel, w2 = w01_inspect(r["gaps"])
            g9v += int(v15)
            ml60 += int(m60)
            if is_el:
                elig.append((r, pace, tc, tel, w2))
                if tc is not None:
                    trig += 1
                    if w2:
                        hits += 1
                    else:
                        misses += 1
        by_d = defaultdict(list)
        for i, item in enumerate(elig):
            if item[0]["date"] is not None:
                by_d[item[0]["date"]].append((i, *item))
        mfc = mhits = 0
        mexp = 0.0
        day_stats: dict[str, list[float]] = {}
        for day, arr in sorted(by_d.items()):
            dfc = dhits = 0
            dexp = 0.0
            for i, rec, pace, tc, tel, w2 in arr:
                if tc is None:
                    continue
                peers = []
                for j, prec, ppace, _, _, _ in arr:
                    if j == i or prec["nc"] < tc:
                        continue
                    if any(prec["gaps"][k] >= 0.100 - EPS for k in range(7, tc - 1)):
                        continue
                    pel = math.fsum(prec["gaps"][: tc - 1])
                    if abs(pel - tel) <= 0.100 + EPS and abs(ppace - pace) <= 0.010 + EPS:
                        peers.append((abs(pel - tel) + 4.0 * abs(ppace - pace), j, (prec["nc"] - tc) <= 2))
                if peers:
                    peers.sort(key=lambda t: (t[0], t[1]))
                    top = peers[:3]
                    dfc += 1
                    dhits += int(bool(w2))
                    dexp += sum(int(p[2]) for p in top) / len(top)
            if dfc > 0:
                day_stats[day] = [float(dfc), float(dhits), dexp]
                mfc += dfc
                mhits += dhits
                mexp += dexp
        if pname == "NON_DOMINICA_NOVEL":
            nov_mfc, nov_mdates = mfc, len(day_stats)
        m_ex = (mhits - mexp) if mfc > 0 else None
        m_er = ((mhits - mexp) / mfc) if mfc > 0 else None
        dvecs = [tuple(day_stats[d]) for d in sorted(day_stats)]
        ex_lo, ex_hi, _ = boot_interval(dvecs, lambda a: (a[1] - a[2]), 20270118)
        er_lo, er_hi, _ = boot_interval(dvecs, lambda a: ((a[1] - a[2]) / a[0]) if a[0] > EPS else None, 20270118)
        out.append(
            f"modD.{pname} rows={len(rows_p)} ge9={ge9} ge9_valid15={g9v} "
            f"mean_pace_le60ms={ml60} w01_eligible={len(elig)} triggers={trig} "
            f"hits={hits} misses={misses} matched_forecasts={mfc} "
            f"matched_hits={mhits} matched_peer_exp={render_num(mexp)} "
            f"matched_dates={len(day_stats)} matched_excess={render_num(m_ex)} "
            f"matched_excess_ci95={render_num(ex_lo)},{render_num(ex_hi)} "
            f"matched_excess_rate={render_num(m_er)} "
            f"matched_excess_rate_ci95={render_num(er_lo)},{render_num(er_hi)}"
        )

    verdict_d = (
        "STRUCTURALLY_INELIGIBLE_10_CLICK_CAP" if (smax <= 10 or n_ge12 == 0)
        else ("UNDERPOWERED" if (nov_mfc < 20 or nov_mdates < 4) else "EVALUABLE")
    )
    out.append(f"modD.verdict {verdict_d}")
    return verdict_d, out


def rebuild_all_lines(cache_dir: Path) -> list[str]:
    inputs = load_verified_inputs(cache_dir)
    gero, flags = read_gero(inputs["GERO2016"][1], strict_intake=True)
    s01_dc = read_s01_dc(inputs["S01_DC"][1])
    s01_dlg = read_s01_dlg(inputs["S01_DLG"][1])
    s28_full, s28_l25 = read_s28v(inputs["S28V"][1])

    out = [
        f"meta.plan_sha256 {EXPECTED_PLAN_SHA}",
        f"meta.manifest_sha256 {EXPECTED_MANIFEST_SHA}",
        f"meta.gero2016_sha256 {inputs['GERO2016'][0]['sha256']}",
        f"meta.s01_dc_sha256 {inputs['S01_DC'][0]['sha256']}",
        f"meta.s01_dlg_sha256 {inputs['S01_DLG'][0]['sha256']}",
        f"meta.s28v_sha256 {inputs['S28V'][0]['sha256']}",
    ]

    ma, lines_a = run_mod_a(gero, flags, s01_dc, s01_dlg, s28_full, s28_l25)
    out.extend(lines_a)
    dom_ov, dom_un, non_dom = ma["dom_ov"], ma["dom_un"], ma["non_dom"]

    tr_v, band_tags, lines_nov = run_novel_branch(non_dom)
    out.extend(lines_nov)

    _, lb2 = score_mod_b("DOMINICA_NEW_OR_UNMATCHED", dom_un, lambda r: r["date"] or f"U{r['unit']}", False)
    _, lb3 = score_mod_b("DOMINICA_OVERLAP_ALL", dom_ov, lambda r: r["date"], True)
    _, lb4 = score_mod_b("DOMINICA_OVERLAP_EC1", [r for r in dom_ov if r["clan"] == "EC1"], lambda r: r["date"], True)
    _, lb5 = score_mod_b("DOMINICA_OVERLAP_EC2", [r for r in dom_ov if r["clan"] == "EC2"], lambda r: r["date"], True)
    _, lb6 = score_mod_b("DOMINICA_OVERLAP_NATIVE_UNIT", dom_ov, lambda r: f"U{r['unit']}", True)
    for blk in (lb2, lb3, lb4, lb5, lb6):
        out.extend(blk)

    _, lc2 = score_mod_c1("DOMINICA_OVERLAP_ALL", dom_ov, lambda r: r["date"], True)
    _, lc3 = score_mod_c1("DOMINICA_OVERLAP_EC1", [r for r in dom_ov if r["clan"] == "EC1"], lambda r: r["date"], True)
    _, lc4 = score_mod_c1("DOMINICA_OVERLAP_EC2", [r for r in dom_ov if r["clan"] == "EC2"], lambda r: r["date"], True)
    for blk in (lc2, lc3, lc4):
        out.extend(blk)

    out.extend(score_mod_c2("NON_DOMINICA_NOVEL", non_dom, lambda r: r["date"] or f"U{r['unit']}", "type_label", True))
    out.extend(score_mod_c2("DOMINICA_OVERLAP_ALL", dom_ov, lambda r: r["date"], "type_label", True))
    out.extend(score_mod_c2("DOMINICA_OVERLAP_ALL", dom_ov, lambda r: r["date"], "s01_coda_type", False))
    out.extend(score_mod_c2_common("DOMINICA_OVERLAP_ALL", dom_ov, lambda r: r["date"]))
    out.extend(score_mod_c2("DOMINICA_OVERLAP_EC1", [r for r in dom_ov if r["clan"] == "EC1"], lambda r: r["date"], "type_label", False))
    out.extend(score_mod_c2("DOMINICA_OVERLAP_EC1", [r for r in dom_ov if r["clan"] == "EC1"], lambda r: r["date"], "s01_coda_type", False))
    out.extend(score_mod_c2_common("DOMINICA_OVERLAP_EC1", [r for r in dom_ov if r["clan"] == "EC1"], lambda r: r["date"]))
    out.extend(score_mod_c2("DOMINICA_OVERLAP_EC2", [r for r in dom_ov if r["clan"] == "EC2"], lambda r: r["date"], "type_label", False))
    out.extend(score_mod_c2("DOMINICA_OVERLAP_EC2", [r for r in dom_ov if r["clan"] == "EC2"], lambda r: r["date"], "s01_coda_type", False))
    out.extend(score_mod_c2_common("DOMINICA_OVERLAP_EC2", [r for r in dom_ov if r["clan"] == "EC2"], lambda r: r["date"]))

    verdict_d, lines_d = run_mod_d(
        {"NON_DOMINICA_NOVEL": non_dom, "DOMINICA_NEW_OR_UNMATCHED": dom_un, "DOMINICA_OVERLAP": dom_ov},
        int(flags["max_ici_columns"]),
    )
    out.extend(lines_d)

    out.append(f"overall.modA_verdict {ma['verdict_a']}")
    out.append(f"overall.clean_transfer_verdict {tr_v}")
    out.append(f"overall.clean_transfer_c1_band_verdicts {band_tags}")
    out.append(f"overall.modD_w01_verdict {verdict_d}")
    validate_lines_finite(out, "recount output")
    return out


def self_test() -> None:
    # 1. Fail-closed digest verification on tampered bytes
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "tamper.txt"
        p.write_bytes(b"abc")
        failed = False
        try:
            check_digest(p, "f" * 64, tag="tamper")
        except ValueError:
            failed = True
        check(failed, "Tampered SHA-256 was not rejected")

    # 2. Symmetrical non-finite rejection + NA preservation + sumprod fallback
    for s in ("NaN", "inf", "-inf", "+inf"):
        bad = False
        try:
            to_finite(s)
        except ValueError:
            bad = True
        check(bad, f"Non-finite input {s!r} was not rejected")
    for v in (float("nan"), float("inf"), float("-inf")):
        bad = False
        try:
            render_num(v)
        except ValueError:
            bad = True
        check(bad, f"Non-finite output {v!r} was not rejected")
    check(render_num(None) == "NA", "NA not preserved")
    check(abs(dot_prod([2.0, -1.0], [3.0, 5.0]) - 1.0) < 1e-12, "dot_prod failed")

    # 3. Independent streaming XLSX reader test
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("xl/workbook.xml", f'<workbook xmlns="{MAIN_NS}" xmlns:r="{REL_NS}"><sheets><sheet name="S" sheetId="1" r:id="r1"/></sheets></workbook>')
        zf.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" Target="worksheets/s1.xml"/></Relationships>')
        zf.writestr("xl/sharedStrings.xml", f'<sst xmlns="{MAIN_NS}"><si><t>ok</t></si></sst>')
        zf.writestr("xl/worksheets/s1.xml", f'<worksheet xmlns="{MAIN_NS}"><sheetData><row r="1"><c r="A1" t="s"><v>0</v></c><c r="C1"><v>3.5</v></c></row></sheetData></worksheet>')
    tbl = stream_xlsx_sheet(buf.getvalue(), "S")
    check(tbl == [["ok", "", "3.5"]], f"Streaming XLSX failed: {tbl}")

    # 4. Pointwise LODO zero-variance skip check
    pts = [
        ("D1", 5, math.log(0.1), math.log(0.3)),
        ("D1", 5, math.log(0.3), math.log(0.9)),
        ("D2", 5, math.log(0.2), math.log(0.4)),
        ("D2", 5, math.log(0.2), math.log(0.6)),
        ("D3", 5, math.log(0.2), math.log(0.5)),
        ("D3", 5, math.log(0.2), math.log(0.7)),
    ]
    r2, _, sc, sk = direct_lodo_mod_b(pts)
    check(sk == 1 and sc == 4 and r2 is not None, f"Zero-variance skip failed: r2={r2}, sc={sc}, sk={sk}")

    # 5. Besag-Clifford band check + odd-median cut
    rng = random.Random(7)
    rows = []
    k = 1
    for c in range(5):
        have = 0
        while have < 11:
            g = [0.2 * math.exp(rng.gauss(0, 0.15)), 0.2 * math.exp(rng.gauss(0, 0.15)),
                 0.2 * math.exp(rng.gauss(0, 0.15)), 0.2 * math.exp(rng.gauss(0, 0.15))]
            if band_label(g) == "left":
                rows.append((f"C{c}", k, g))
                k += 1
                have += 1
    res = run_bc_band("left", rows, 10, 19, 101)
    check(0.0 < res["p_bc"] <= 1.0, f"BC p out of range: {res}")
    durs = sorted((t[2][0] + t[2][1]) + (t[2][2] + t[2][3]) for t in rows)
    med = durs[len(durs) // 2]
    lo_r = [t for t in rows if ((t[2][0] + t[2][1]) + (t[2][2] + t[2][3])) <= med]
    hi_r = [t for t in rows if ((t[2][0] + t[2][1]) + (t[2][2] + t[2][3])) > med]
    _ = run_bc_band("left", lo_r, 5, 9, 102, cut=(med, False))
    _ = run_bc_band("left", hi_r, 5, 9, 103, cut=(med, True))

    # 6. W01 10-click cap hit vs 14-click miss
    _, _, el10, _, tc10, _, w10 = w01_inspect([0.04, 0.04, 0.04, 0.04, 0.04, 0.04, 0.05, 0.11, 0.05])
    _, _, el14, _, tc14, _, w14 = w01_inspect([0.04, 0.04, 0.04, 0.04, 0.04, 0.04, 0.05, 0.11, 0.05, 0.05, 0.05, 0.05, 0.05])
    check(el10 and tc10 == 9 and w10 is True, "W01 10-click hit check failed")
    check(el14 and tc14 == 9 and w14 is False, "W01 14-click miss check failed")

    # 7. Adversarial counterexample tests (Blockers 4, 5, 6, 7)
    # 7a. Blocker 7: symmetrical NaN/+inf/-inf rejection on BOTH sides (even identical), NA preserved
    n_diff_ok, _ = compare_summary_lines(["k x=NA y=1.000000"], ["k x=NA y=1.000000"])
    check(n_diff_ok == 0, "NA preservation in compare_summary_lines failed")
    for bad_pair in (
        (["k x=NaN"], ["k x=NaN"]),
        (["k x=+inf"], ["k x=+inf"]),
        (["k x=-inf"], ["k x=-inf"]),
        (["k x=1.0,nan"], ["k x=1.0,nan"]),
        (["k x=1e500"], ["k x=1e500"]),
        (["k x=NaN"], ["k x=1.0"]),
        (["k x=1.0"], ["k x=-inf"]),
    ):
        rej = False
        try:
            compare_summary_lines(bad_pair[0], bad_pair[1])
        except ValueError:
            rej = True
        check(rej, f"Symmetrical non-finite rejection failed on {bad_pair!r}")

    # 7b. Blocker 7: strict manifest pre-pass (exact 4 unique expected IDs)
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        rmap = {}
        for iid, fn in (("GERO2016", "g.xlsx"), ("S01_DC", "dc.csv"), ("S01_DLG", "dlg.csv"), ("S28V", "s28.xlsx")):
            b = iid.encode()
            (tdir / fn).write_bytes(b)
            rmap[iid] = f"{iid},S,{fn},https://example.org,CC0,{len(b)},NA,{hashlib.sha256(b).hexdigest()},role"
        hdr = ",".join(EXPECTED_HDR)
        ok_m = "\n".join([hdr, rmap["GERO2016"], rmap["S01_DC"], rmap["S01_DLG"], rmap["S28V"]]) + "\n"
        check(len(parse_manifest_bytes(ok_m.encode(), tdir)) == 4, "Valid 4-row manifest failed")
        for label_m, bad_m in (
            ("5th dup", ok_m + rmap["GERO2016"] + "\n"),
            ("replace 4th with 1st", "\n".join([hdr, rmap["GERO2016"], rmap["S01_DC"], rmap["S01_DLG"], rmap["GERO2016"]]) + "\n"),
            ("unknown ID", "\n".join([hdr, rmap["GERO2016"], rmap["S01_DC"], rmap["S01_DLG"], rmap["S28V"].replace("S28V", "FAKE", 1)]) + "\n"),
        ):
            rej = False
            try:
                parse_manifest_bytes(bad_m.encode(), tdir)
            except (RuntimeError, ValueError):
                rej = True
            check(rej, f"Manifest bypass ({label_m}) not rejected")

    # 7c. Blocker 7: strict GERO2016 intake rejects single-row codaNUM=9999
    buf9 = io.BytesIO()
    with zipfile.ZipFile(buf9, "w") as zf:
        zf.writestr("xl/workbook.xml", f'<workbook xmlns="{MAIN_NS}" xmlns:r="{REL_NS}"><sheets><sheet name="ICI data" sheetId="1" r:id="r1"/></sheets></workbook>')
        zf.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" Target="worksheets/s1.xml"/></Relationships>')
        zf.writestr("xl/worksheets/s1.xml", f'<worksheet xmlns="{MAIN_NS}"><sheetData><row r="1">'
                    + "".join(f'<c t="inlineStr"><is><t>{h}</t></is></c>' for h in ["codaNUM", "ICI1", "ICI2", "ICI3", "ICI4", "ICI5", "ICI6", "ICI7", "ICI8", "ICI9", "typeName", "Unit"])
                    + '</row><row r="2"><c><v>9999</v></c><c><v>0.2</v></c><c><v>0.2</v></c><c><v>0.2</v></c><c><v>0.2</v></c><c><v>0</v></c><c><v>0</v></c><c><v>0</v></c><c><v>0</v></c><c><v>0</v></c><c t="inlineStr"><is><t>5   5R1</t></is></c><c><v>1</v></c></row></sheetData></worksheet>')
    rej9 = False
    try:
        read_gero(buf9.getvalue(), strict_intake=True)
    except RuntimeError:
        rej9 = True
    check(rej9, "Incomplete GERO2016 with codaNUM=9999 was not rejected")

    # 7d. Blocker 4A & 4B: strict 1-to-1 reservation + S28V SGUnit & 0.00005 s tolerance
    def mk_r(cid, u, g, date=None, clan="EC1"):
        return {"idx": cid, "id": cid, "unit": u, "clan_default": clan, "clan": clan,
                "type_label": "5R1", "gaps": g, "r6": tuple(round(v, 6) for v in g),
                "nc": len(g) + 1, "neg": False, "int_zero": False, "date": date}

    g2 = [mk_r(1, "1", [0.2, 0.2, 0.2, 0.2]), mk_r(2, "1", [0.2, 0.2, 0.2, 0.2])]
    s1 = [{"ref_key": ("S01_DC", 2), "ref_idx": 2, "id": 2, "date": "2010-01-01", "year": 2010,
           "nc": 5, "gaps": [0.2, 0.2, 0.2, 0.2], "r6": (0.2, 0.2, 0.2, 0.2),
           "ctype": "5R1", "clan": "EC1", "unit": "A"}]
    s28_dup = [{"ref_key": ("S28V_FULL", 1), "ref_idx": 1, "sg_unit": "A", "year": "2010", "loc": "DOM",
                "nc": 5, "gaps": [0.2, 0.2, 0.2, 0.2], "r6": (0.2, 0.2, 0.2, 0.2)}]
    ma4a, _ = run_mod_a(g2, {"total_rows": 2, "max_ici_columns": 9, "structural_max_clicks": 10}, s1, [], s28_dup, [])
    check(len(ma4a["dom_ov"]) == 1 and len(ma4a["non_dom"]) == 1 and ma4a["verdict_a"] != "COMPLETE_OVERLAP_WITH_S01_2005_2012",
          f"Blocker 4A direct/S28V reuse not blocked: {ma4a['verdict_a']} ov={len(ma4a['dom_ov'])}")

    g10 = [mk_r(i, "1", [0.2 + 0.01 * i, 0.2, 0.2, 0.2]) for i in range(1, 11)]
    s9 = [{"ref_key": ("S01_DC", i), "ref_idx": i, "id": i, "date": "2010-01-01", "year": 2010,
           "nc": 5, "gaps": [0.2 + 0.01 * i, 0.2, 0.2, 0.2],
           "r6": tuple(round(v, 6) for v in [0.2 + 0.01 * i, 0.2, 0.2, 0.2]),
           "ctype": "5R1", "clan": "EC1", "unit": "A"} for i in range(1, 10)]
    s28_bad = [{"ref_key": ("S28V_FULL", 1), "ref_idx": 1, "sg_unit": "F", "year": "2010", "loc": "DOM",
                "nc": 5, "gaps": [0.30, 0.2, 0.2, 0.2], "r6": (0.3, 0.2, 0.2, 0.2)}]
    ma4b1, _ = run_mod_a(g10, {"total_rows": 10, "max_ici_columns": 9, "structural_max_clicks": 10}, s9, [], s28_bad, [])
    check(len(ma4b1["dom_ov"]) == 9 and len(ma4b1["dom_un"]) == 1, f"Blocker 4B foreign SGUnit accepted: {len(ma4b1['dom_ov'])}")
    s28_ok = [{"ref_key": ("S28V_FULL", 1), "ref_idx": 1, "sg_unit": "A", "year": "2010", "loc": "DOM",
               "nc": 5, "gaps": [0.30005, 0.2, 0.2, 0.2], "r6": (0.30005, 0.2, 0.2, 0.2)}]
    ma4b2, _ = run_mod_a(g10, {"total_rows": 10, "max_ici_columns": 9, "structural_max_clicks": 10}, s9, [], s28_ok, [])
    check(len(ma4b2["dom_ov"]) == 10 and len(ma4b2["dom_un"]) == 0, f"Blocker 4B 0.00005s matching SGUnit lost: {len(ma4b2['dom_ov'])}")

    # 7e. Blocker 5: Syy==0 (8 novel units x 40 varying g1, g2=g3=0.1) -> beta=NA, CLEAN_TRANSFER_MIXED_OR_FAIL + per-clan/unit
    syy0 = []
    cid_s = 1
    for u in range(1, 9):
        for k in range(40):
            syy0.append(mk_r(cid_s, str(u), [0.10 + 0.005 * k, 0.10, 0.10], clan="NOV1" if u <= 4 else "NOV2"))
            cid_s += 1
    tv5, _, lv5 = run_novel_branch(syy0)
    check(tv5 == "CLEAN_TRANSFER_MIXED_OR_FAIL", f"Blocker 5 Syy==0 verdict wrong: {tv5}")
    check(any("modB.NON_DOMINICA_NOVEL.primary" in ln and "beta=NA" in ln and "r=NA" in ln for ln in lv5), "Blocker 5 beta not NA")
    check(any("modB.NON_DOMINICA_NOVEL_CLAN_NOV1.intake" in ln for ln in lv5)
          and any("modB.NON_DOMINICA_NOVEL_UNIT_1.intake" in ln for ln in lv5), "Blocker 5 per-clan/unit missing")

    # 7f. Blocker 6: 4 novel dates x (5 forecasts [40ms*7, 110ms] + 1 control [40ms*11]) -> dates preserved, EVALUABLE, excess=20, CI=[20,20]
    w_raw = []
    cid_w = 1
    for d in range(1, 5):
        day = f"2025-05-0{d}"
        for _ in range(5):
            w_raw.append(mk_r(cid_w, "99", [0.040] * 7 + [0.110], date=day, clan="NOV"))
            cid_w += 1
        w_raw.append(mk_r(cid_w, "99", [0.040] * 11, date=day, clan="NOV"))
        cid_w += 1
    ma6, _ = run_mod_a(w_raw, {"total_rows": len(w_raw), "max_ici_columns": 11, "structural_max_clicks": 12}, [], [], [], [])
    check(len(ma6["non_dom"]) == 24 and all(r["date"] is not None for r in ma6["non_dom"]), "Blocker 6 dates erased")
    vd6, ld6 = run_mod_d({"NON_DOMINICA_NOVEL": ma6["non_dom"], "DOMINICA_NEW_OR_UNMATCHED": [], "DOMINICA_OVERLAP": []}, 11)
    check(vd6 == "EVALUABLE", f"Blocker 6 verdict wrong: {vd6}")
    check(any(
        "modD.NON_DOMINICA_NOVEL " in ln and "matched_forecasts=20 " in ln and "matched_dates=4 " in ln
        and "matched_excess=20.000000 " in ln and "matched_excess_ci95=20.000000,20.000000 " in ln
        for ln in ld6
    ), f"Blocker 6 matched excess/CI wrong: {ld6}")

    # 7g. C4 item 2: inclusive <= 2 ms float boundary (0.091-0.089 and 0.4483-0.4463)
    gb = [mk_r(1902, "1", [0.091, 0.2, 0.2, 0.2]), mk_r(1962, "1", [0.4483, 0.2, 0.2, 0.2])]
    rb = [
        {"ref_key": ("S01_DLG", 2751), "ref_idx": 2751, "nc": 5, "gaps": [0.089, 0.2, 0.2, 0.2], "r6": (0.089, 0.2, 0.2, 0.2)},
        {"ref_key": ("S01_DLG", 1435), "ref_idx": 1435, "nc": 5, "gaps": [0.4463, 0.2, 0.2, 0.2], "r6": (0.4463, 0.2, 0.2, 0.2)},
    ]
    res_b = greedy_tol_match(gb, rb, 2e-3)
    check(set(res_b) == {1902, 1962}, f"C4 inclusive <= 2 ms boundary failed: {res_b}")

    # 7h. C4 item 3: real 4-row counterexample (codaNUM 13, 14, 243, 244) with zero-var held-out fold + empty intersection
    def mk_c2r(cid, day, g, gl="5R1", sl="5R1"):
        r = mk_r(cid, "1", g, date=day)
        r["type_label"] = gl
        r["s01_coda_type"] = sl
        return r

    sub4 = [
        mk_c2r(13, "2008-03-25", [0.062, 0.084, 0.063, 0.086]),
        mk_c2r(14, "2008-03-25", [0.062, 0.063, 0.062, 0.083]),
        mk_c2r(243, "2010-03-26", [0.081, 0.084, 0.088, 0.116]),
        mk_c2r(244, "2010-03-26", [0.073, 0.076, 0.085, 0.116]),
    ]
    c2_4 = score_mod_c2_common("TEST4", sub4, lambda r: r["date"])
    check("gero_scored=2 " in c2_4[0] and "s01_scored=2 " in c2_4[0], f"C4 sub4 common_named failed: {c2_4[0]}")
    check("rows=0 excl_count=4 excl_ids=13,14,243,244 " in c2_4[1] and "delta_r2=NA" in c2_4[1],
          f"C4 sub4 common_lodo_scored empty stabilization failed: {c2_4[1]}")
    sub0 = [mk_c2r(1, "2008-01-01", [0.1, 0.2, 0.2, 0.2], "5R1", "5R1"), mk_c2r(2, "2008-01-02", [0.2, 0.2, 0.2, 0.2], "5R2", "5R2")]
    c2_0 = score_mod_c2_common("TEST0", sub0, lambda r: r["date"])
    check("gero_scored=0 " in c2_0[0] and "rows=0 excl_count=2 " in c2_0[1] and "delta_r2=NA" in c2_0[1],
          f"C4 empty common_lodo_scored failed: {c2_0}")

    print("recount.py self-test PASS (all synthetic and adversarial checks verified under -O)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-dir", type=Path, default=None, help="External data directory (or set WHALES_DATA_DIR)")
    ap.add_argument("--self-test", action="store_true", help="Run offline self-tests")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return 0

    data_dir = args.data_dir or (Path(os.environ["WHALES_DATA_DIR"]) if os.environ.get("WHALES_DATA_DIR") else None)
    if data_dir is None:
        sys.exit("Set WHALES_DATA_DIR or pass --data-dir")

    summary_path = ROOT / "summary.txt"
    if not summary_path.is_file():
        sys.exit("Missing summary.txt")
    raw_summary = summary_path.read_bytes()
    if b"\r" in raw_summary:
        sys.exit("summary.txt contains CR bytes")
    actual_lines = raw_summary.decode("utf-8").splitlines()
    rebuilt_lines = rebuild_all_lines(data_dir)

    mismatches, diff_msgs = compare_summary_lines(actual_lines, rebuilt_lines)
    for msg in diff_msgs:
        print(msg, file=sys.stderr)
    total = max(len(actual_lines), len(rebuilt_lines))
    pct = 100.0 if total == len(actual_lines) == len(rebuilt_lines) else 0.0
    print(f"Checked {len(actual_lines)}/{total} lines ({pct:.0f}%), 0 skipped, {mismatches} mismatches")
    return 1 if mismatches else 0


if __name__ == "__main__":
    raise SystemExit(main())
