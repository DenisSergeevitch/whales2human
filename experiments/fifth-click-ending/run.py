#!/usr/bin/env python3
"""Stage 2 Pattern & Measurement Audit: Fifth-click coda termination forecast.

Tests whether the full chronological order of the first four inter-click gap
shares (g1/s, g2/s, g3/s, g4/s) at click five improves out-of-group Brier
forecasts of immediate call termination (nClicks == 5 vs nClicks >= 6) beyond
the strongest simple baseline (including g4/s alone and sorted shares), across
three zero-overlap ocean panels:
  - CAR: Eastern Caribbean 2018-2020 (S28V, Vachon et al. 2022, CC BY 4.0)
  - MED: Mediterranean clean codas (S782M, Hersh et al. 2026, CC BY-SA 4.0)
  - GAL: 2023 Galapagos codas (S03, Begus 2026)

Modes:
  --self-test           Run offline synthetic & exactness unit tests.
  --design DATA_DIR     Strictly blind design, unit/sign consistency, group
                        support, CI half-width, and planted-effect power check.
                        Randomizes outcome associations within groups immediately
                        on load and NEVER computes any real cue-outcome score.
  --score DATA_DIR      Run frozen out-of-group benchmark, baselines, 4,000-draw
                        group bootstrap, 124 full-refit leave-one-group-out
                        deletions, 200 structural decoy derangements, precision
                        and millisecond quantization checks, and sensitivities.

Standard library only (optional int64 NumPy acceleration verified bit-identical
to the pure-stdlib integer k-NN solver in --self-test).
"""
from __future__ import annotations

import argparse
import bisect
import csv
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_EVEN
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile

try:
    import numpy as _np
except ImportError:
    _np = None

# ---------------------------------------------------------------------------
# Frozen constants & pinned input SHA-256 digests
# ---------------------------------------------------------------------------
EXPECTED_SHA256 = {
    "rsos211737_si_002.xlsx": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
    "s782m_codas.csv": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "codasp.galapagos.20260423.csv": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
}

NS_PER_SEC = 1_000_000_000          # 1e9 nanoseconds per second
MIN_GAP_NS = 15_000_000             # 15 ms physical minimum inter-click interval
SUB_MS_NS = 1_000_000               # 1 ms diagnostic threshold
DUP_TOL_NS = 2_000_000              # 2 ms near-copy sensitivity threshold
W04_SLOW_NS = 220_000_000           # 220 ms W04 slow-opening sensitivity threshold
SHARE_SCALE = 1_000_000_000         # 1e9 integer nanounits of prefix span share

MIN_GROUP_CALLS = 5                 # Retained evaluation component support floor
K_NEIGHBORS = 25                    # Primary k-NN neighbor count (calibrated in blind --design)
K_SENSITIVITIES = (15, 35)          # Neighbor-count sensitivity checks
K_STAR = 0.015                      # Minimum meaningful Equal-Group Brier gain (1.5 pp)

B_BOOT = 4000                       # Group bootstrap resamples
M_DECOY = 200                       # Cross-group structural decoy derangements
DESIGN_REPS = 30                    # Blind Monte Carlo worlds per design scenario

DESIGN_SEED = 2026122500
BOOT_SEED = 2026122501
DECOY_SEED = 2026122502

SIMPLE_BASELINES = (
    "LAST_SHARE",
    "FIRST_SHARE",
    "MAX_SHARE",
    "SORT_SHARE",
    "RAW_SORT",
    "SPAN",
    "RAW_LAST",
    "RAW_FIRST",
    "PREVALENCE",
)

ALL_PRIMARY_REPS = (
    "ORD_SHARE",
    *SIMPLE_BASELINES,
    "RAW_ORD",
    "EDGE_SHARES",
    "SORT3_PLUS_LAST",
)

OCEANS = ("CAR", "GAL", "MED")
MASK64 = 0xFFFFFFFFFFFFFFFF


# ---------------------------------------------------------------------------
# Explicit 64-bit SplitMix64 PRNG (portable across languages/implementations)
# ---------------------------------------------------------------------------
class SplitMix64:
    """Deterministic 64-bit SplitMix64 PRNG with rejection-free rand_int."""

    __slots__ = ("state",)

    def __init__(self, seed: int) -> None:
        self.state = int(seed) & MASK64

    def next_u64(self) -> int:
        self.state = (self.state + 0x9E3779B97F4A7C15) & MASK64
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
        return (z ^ (z >> 31)) & MASK64

    def rand_int(self, n: int) -> int:
        if n <= 0:
            raise ValueError(f"n must be >= 1, got {n}")
        limit = ((1 << 64) // n) * n
        x = self.next_u64()
        while x >= limit:
            x = self.next_u64()
        return x % n

    def rand_unit(self) -> float:
        # 53-bit dyadic rational in [0, 1)
        return (self.next_u64() >> 11) * (1.0 / (1 << 53))

    def shuffle(self, arr: list) -> None:
        for i in range(len(arr) - 1, 0, -1):
            j = self.rand_int(i + 1)
            arr[i], arr[j] = arr[j], arr[i]

    def derangement(self, n: int) -> list[int]:
        if n < 2:
            raise ValueError("Derangement requires n >= 2")
        while True:
            perm = list(range(n))
            self.shuffle(perm)
            if all(perm[idx] != idx for idx in range(n)):
                return perm


# ---------------------------------------------------------------------------
# Exact decimal parsing, SHA-256 verification, and pure-stdlib XLSX reader
# ---------------------------------------------------------------------------
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(data_dir: Path) -> dict[str, dict[str, object]]:
    info: dict[str, dict[str, object]] = {}
    for fname, expected in EXPECTED_SHA256.items():
        fpath = data_dir / fname
        if not fpath.is_file():
            raise FileNotFoundError(f"Missing required external file: {fpath}")
        actual = sha256_file(fpath)
        if actual != expected:
            raise ValueError(
                f"SHA-256 mismatch for {fname}: expected {expected}, got {actual}"
            )
        info[fname] = {"bytes": fpath.stat().st_size, "sha256": actual}
    return info


def parse_sec_to_ns(raw: str) -> int | None:
    s = raw.strip()
    if not s or s.upper() == "NA":
        return None
    d = Decimal(s)
    if d <= 0:
        return None
    return int((d * Decimal(NS_PER_SEC)).to_integral_value(rounding=ROUND_HALF_EVEN))


def parse_any_sec_to_ns(raw: str) -> int | None:
    s = raw.strip()
    if not s or s.upper() == "NA":
        return None
    d = Decimal(s)
    return int((d * Decimal(NS_PER_SEC)).to_integral_value(rounding=ROUND_HALF_EVEN))


def _col_to_idx(cell_ref: str) -> int:
    idx = 0
    for ch in cell_ref:
        if "A" <= ch <= "Z":
            idx = idx * 26 + (ord(ch) - 64)
        elif "a" <= ch <= "z":
            idx = idx * 26 + (ord(ch) - 96)
        else:
            break
    return idx - 1


def read_xlsx_sheet_by_name(xlsx_path: Path, sheet_name: str) -> list[dict[str, str]]:
    ns_main = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    rel_attr = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    with zipfile.ZipFile(xlsx_path) as zf:
        wb = ET.fromstring(zf.read("xl/workbook.xml"))
        rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        rid_to_target = {
            el.attrib["Id"]: el.attrib["Target"].lstrip("/")
            for el in rels
            if "Id" in el.attrib and "Target" in el.attrib
        }
        target_xml = None
        for sh in wb.findall(".//m:sheet", ns_main):
            if sh.attrib.get("name") == sheet_name:
                rid = sh.attrib[rel_attr]
                t = rid_to_target[rid]
                target_xml = t if t.startswith("xl/") else f"xl/{t}"
                break
        if target_xml is None:
            raise ValueError(f"Sheet {sheet_name!r} not found in {xlsx_path.name}")

        sst: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            sroot = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in sroot.findall("m:si", ns_main):
                sst.append("".join(t.text or "" for t in si.findall(".//m:t", ns_main)))

        ws = ET.fromstring(zf.read(target_xml))
        rows_el = ws.findall(".//m:sheetData/m:row", ns_main)
        if not rows_el:
            return []

        header: list[str] = []
        for c in rows_el[0].findall("m:c", ns_main):
            cidx = _col_to_idx(c.attrib["r"])
            while len(header) <= cidx:
                header.append("")
            v = c.find("m:v", ns_main)
            if v is not None and v.text is not None:
                header[cidx] = sst[int(v.text)] if c.attrib.get("t") == "s" else v.text

        out: list[dict[str, str]] = []
        ncols = len(header)
        for r_el in rows_el[1:]:
            vals = [""] * ncols
            for c in r_el.findall("m:c", ns_main):
                cidx = _col_to_idx(c.attrib["r"])
                if cidx < ncols:
                    v = c.find("m:v", ns_main)
                    if v is not None and v.text is not None:
                        vals[cidx] = (
                            sst[int(v.text)] if c.attrib.get("t") == "s" else v.text
                        )
            out.append(dict(zip(header, vals)))
        return out


# ---------------------------------------------------------------------------
# Connected-component union-find & feature quantization helpers
# ---------------------------------------------------------------------------
class UnionFind:
    def __init__(self) -> None:
        self.parent: dict[str, str] = {}

    def find(self, x: str) -> str:
        p = self.parent.setdefault(x, x)
        while p != self.parent[p]:
            self.parent[p] = self.parent[self.parent[p]]
            p = self.parent[p]
        self.parent[x] = p
        return p

    def union(self, a: str, b: str) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            if ra < rb:
                self.parent[rb] = ra
            else:
                self.parent[ra] = rb


def compute_shares_ns(g4: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    s = g4[0] + g4[1] + g4[2] + g4[3]
    half = s >> 1
    return (
        (g4[0] * SHARE_SCALE + half) // s,
        (g4[1] * SHARE_SCALE + half) // s,
        (g4[2] * SHARE_SCALE + half) // s,
        (g4[3] * SHARE_SCALE + half) // s,
    )


def round_half_even_int(val: int, grid: int) -> int:
    q, r = divmod(val, grid)
    twice_r = r << 1
    if twice_r > grid or (twice_r == grid and (q & 1)):
        q += 1
    return q * grid


def quantize_gaps_independent(
    g4: tuple[int, int, int, int], grid_ns: int
) -> tuple[int, int, int, int]:
    return tuple(max(grid_ns, round_half_even_int(g, grid_ns)) for g in g4)  # type: ignore[return-value]


def quantize_gaps_click_times(
    g4: tuple[int, int, int, int], grid_ns: int, offset_ns: int = 0
) -> tuple[int, int, int, int]:
    t0 = round_half_even_int(offset_ns, grid_ns)
    t1 = round_half_even_int(offset_ns + g4[0], grid_ns)
    t2 = round_half_even_int(offset_ns + g4[0] + g4[1], grid_ns)
    t3 = round_half_even_int(offset_ns + g4[0] + g4[1] + g4[2], grid_ns)
    t4 = round_half_even_int(offset_ns + g4[0] + g4[1] + g4[2] + g4[3], grid_ns)
    return (
        max(1, t1 - t0),
        max(1, t2 - t1),
        max(1, t3 - t2),
        max(1, t4 - t3),
    )


def make_feature_tuple(
    g4: tuple[int, int, int, int], rep: str
) -> tuple[int, ...]:
    q = compute_shares_ns(g4)
    if rep == "ORD_SHARE":
        return q
    if rep == "LAST_SHARE":
        return (q[3],)
    if rep == "FIRST_SHARE":
        return (q[0],)
    if rep == "MAX_SHARE":
        return (max(q),)
    if rep == "SORT_SHARE":
        return tuple(sorted(q))
    if rep == "RAW_SORT":
        return tuple(sorted(g4))
    if rep == "SPAN":
        return (g4[0] + g4[1] + g4[2] + g4[3],)
    if rep == "RAW_LAST":
        return (g4[3],)
    if rep == "RAW_FIRST":
        return (g4[0],)
    if rep == "RAW_ORD":
        return g4
    if rep == "EDGE_SHARES":
        return (q[0], q[3])
    if rep == "SORT3_PLUS_LAST":
        s3 = sorted(q[:3])
        return (s3[0], s3[1], s3[2], q[3])
    if rep == "REVERSED":
        return (q[3], q[2], q[1], q[0])
    raise ValueError(f"Unknown representation: {rep}")


# ---------------------------------------------------------------------------
# Dataset loader + automated unit & sign consistency audit
# ---------------------------------------------------------------------------
def load_all_panels(
    data_dir: Path,
    *,
    blind_design_rng: SplitMix64 | None = None,
) -> tuple[dict[str, list[dict]], dict[str, object]]:
    """Load CAR (2018-2020), MED (clean), GAL (2023), plus sensitivity panels.

    When blind_design_rng is provided, outcome labels y within EVERY group are
    shuffled in place immediately before returning so zero real cue-outcome
    scores can ever be computed in --design mode.
    """
    audit: dict[str, object] = {}

    # --- 1. S28V (Eastern Caribbean) ---
    s28_rows = read_xlsx_sheet_by_name(data_dir / "rsos211737_si_002.xlsx", "FULL")
    uf_car = UnionFind()
    uf_hist = UnionFind()
    s28_parsed_1820: list[tuple[int, str, dict[str, str], int, list[int]]] = []
    s28_parsed_hist: list[tuple[int, str, dict[str, str], int, list[int]]] = []
    s28_unit = {
        "raw_rows": 0,
        "era_counts": Counter(),
        "negative_ici_cells": 0,
        "sub_1ms_rows": 0,
        "count_mismatch_rows": 0,
        "dur_vs_sum_gt_1ms_rows": 0,
        "dur_vs_sum_gt_10ms_rows": 0,
        "max_dur_diff_ms": 0.0,
        "short_lt5_1820": 0,
        "prefix_lt15ms_1820": 0,
    }
    for row_num, rec in enumerate(s28_rows, 2):
        if not rec.get("NumClicks"):
            continue
        s28_unit["raw_rows"] += 1
        yr = int(float(rec["Year"]))
        mo = int(float(rec["Month"]))
        dy = int(float(rec["Day"]))
        if not (1970 <= yr <= 2026 and 1 <= mo <= 12 and 1 <= dy <= 31):
            raise ValueError(f"S28V invalid date at row {row_num}: {yr}-{mo}-{dy}")
        date_iso = f"{yr:04d}-{mo:02d}-{dy:02d}"
        nclicks = int(float(rec["NumClicks"]))
        era = (
            "1981-1995"
            if yr <= 1995
            else ("2005-2016" if yr <= 2016 else "2018-2020")
        )
        s28_unit["era_counts"][era] += 1

        # Connect graph across ALL rows in the era (all click counts)
        if era == "2018-2020":
            dk = f"D:{date_iso}"
            uf_car.find(dk)
            for tag, col in (("R", "REC"), ("G", "FVgrp"), ("O", "FVgvOLD")):
                val = (rec.get(col) or "").strip()
                if val and val not in ("NA", "UNK", "0", "0.0"):
                    uf_car.union(dk, f"{tag}:{val}")
        elif era == "1981-1995":
            dk = f"D:{date_iso}"
            uf_hist.find(dk)
            for tag, col in (("R", "REC"), ("G", "FVgrp"), ("O", "FVgvOLD")):
                val = (rec.get(col) or "").strip()
                if val and val not in ("NA", "UNK", "0", "0.0"):
                    uf_hist.union(dk, f"{tag}:{val}")

        icis_ns: list[int] = []
        has_sub_ms = False
        for k in range(1, 41):
            raw_v = (rec.get(f"ICI{k}") or "").strip()
            if not raw_v or raw_v in ("0", "0.0", "NA"):
                continue
            val_ns = parse_any_sec_to_ns(raw_v)
            if val_ns is None or val_ns == 0:
                continue
            if val_ns < 0:
                s28_unit["negative_ici_cells"] += 1
                continue
            if val_ns < SUB_MS_NS:
                has_sub_ms = True
            icis_ns.append(val_ns)

        if has_sub_ms:
            s28_unit["sub_1ms_rows"] += 1
        if len(icis_ns) != nclicks - 1:
            s28_unit["count_mismatch_rows"] += 1

        dur_ns = parse_any_sec_to_ns(rec.get("TotalDur", ""))
        if dur_ns is not None and icis_ns:
            diff_ns = abs(sum(icis_ns) - dur_ns)
            diff_ms = diff_ns / 1_000_000.0
            if diff_ms > s28_unit["max_dur_diff_ms"]:
                s28_unit["max_dur_diff_ms"] = round(diff_ms, 4)
            if diff_ns > 1_000_000:
                s28_unit["dur_vs_sum_gt_1ms_rows"] += 1
            if diff_ns > 10_000_000:
                s28_unit["dur_vs_sum_gt_10ms_rows"] += 1

        if era == "2018-2020":
            if nclicks < 5:
                s28_unit["short_lt5_1820"] += 1
                continue
            if len(icis_ns) != nclicks - 1:
                continue
            if any(g < MIN_GAP_NS for g in icis_ns[:4]):
                s28_unit["prefix_lt15ms_1820"] += 1
                continue
            s28_parsed_1820.append((row_num, date_iso, rec, nclicks, icis_ns))
        elif era == "1981-1995":
            if nclicks >= 5 and len(icis_ns) == nclicks - 1 and all(
                g >= MIN_GAP_NS for g in icis_ns[:4]
            ):
                s28_parsed_hist.append((row_num, date_iso, rec, nclicks, icis_ns))

    if s28_unit["negative_ici_cells"] != 0:
        raise ValueError("S28V unit check failed: negative ICI encountered")
    s28_unit["era_counts"] = dict(s28_unit["era_counts"])
    audit["S28V"] = s28_unit

    # --- 2. S782M (Mediterranean) ---
    with (data_dir / "s782m_codas.csv").open(encoding="utf-8") as f:
        s782_rows = list(csv.DictReader(f))
    uf_med = UnionFind()
    s782_parsed_clean: list[tuple[int, str, dict[str, str], int, list[int]]] = []
    s782_parsed_all: list[tuple[int, str, dict[str, str], int, list[int]]] = []
    s782_unit = {
        "raw_rows": len(s782_rows),
        "contam_counts": Counter(),
        "negative_ici_cells": 0,
        "sub_1ms_rows": 0,
        "count_mismatch_rows": 0,
        "dur_vs_sum_gt_1ms_rows": 0,
        "dur_vs_sum_gt_10ms_rows": 0,
        "max_dur_diff_ms": 0.0,
        "short_lt5_clean": 0,
        "prefix_lt15ms_clean": 0,
    }
    for row_num, rec in enumerate(s782_rows, 2):
        yr = int(rec["year"])
        mo = int(rec["month"])
        dy = int(rec["day"])
        if not (1990 <= yr <= 2026 and 1 <= mo <= 12 and 1 <= dy <= 31):
            raise ValueError(f"S782M invalid date at row {row_num}: {yr}-{mo}-{dy}")
        date_iso = f"{yr:04d}-{mo:02d}-{dy:02d}"
        dk = f"D:{date_iso}"
        uf_med.find(dk)
        for tag, col in (("F", "file"), ("G", "grpvar")):
            val = (rec.get(col) or "").strip()
            if val and val != "NA":
                uf_med.union(dk, f"{tag}:{val}")

        contam = rec["codacontam"].strip()
        s782_unit["contam_counts"][contam] += 1
        nclicks = int(rec["nclicks"])
        icis_ns = []
        has_sub_ms = False
        for k in range(1, 10):
            raw_v = (rec.get(f"ICI{k}") or "").strip()
            if not raw_v or raw_v in ("0", "0.0", "NA"):
                continue
            val_ns = parse_any_sec_to_ns(raw_v)
            if val_ns is None or val_ns == 0:
                continue
            if val_ns < 0:
                s782_unit["negative_ici_cells"] += 1
                continue
            if val_ns < SUB_MS_NS:
                has_sub_ms = True
            icis_ns.append(val_ns)

        if has_sub_ms:
            s782_unit["sub_1ms_rows"] += 1
        if len(icis_ns) != nclicks - 1:
            s782_unit["count_mismatch_rows"] += 1

        dur_ns = parse_any_sec_to_ns(rec.get("duration", ""))
        if dur_ns is not None and icis_ns:
            diff_ns = abs(sum(icis_ns) - dur_ns)
            diff_ms = diff_ns / 1_000_000.0
            if diff_ms > s782_unit["max_dur_diff_ms"]:
                s782_unit["max_dur_diff_ms"] = round(diff_ms, 4)
            if diff_ns > 1_000_000:
                s782_unit["dur_vs_sum_gt_1ms_rows"] += 1
            if diff_ns > 10_000_000:
                s782_unit["dur_vs_sum_gt_10ms_rows"] += 1

        if nclicks >= 5 and len(icis_ns) == nclicks - 1 and all(
            g >= MIN_GAP_NS for g in icis_ns[:4]
        ):
            s782_parsed_all.append((row_num, date_iso, rec, nclicks, icis_ns))
            if contam == "clean":
                s782_parsed_clean.append((row_num, date_iso, rec, nclicks, icis_ns))
        elif contam == "clean":
            if nclicks < 5:
                s782_unit["short_lt5_clean"] += 1
            elif len(icis_ns) == nclicks - 1:
                s782_unit["prefix_lt15ms_clean"] += 1

    if s782_unit["negative_ici_cells"] != 0:
        raise ValueError("S782M unit check failed: negative ICI encountered")
    s782_unit["contam_counts"] = dict(s782_unit["contam_counts"])
    audit["S782M"] = s782_unit

    # --- 3. S03 (2023 Galapagos) ---
    with (data_dir / "codasp.galapagos.20260423.csv").open(encoding="utf-8") as f:
        s03_rows = list(csv.DictReader(f))
    s03_parsed: list[tuple[int, str, dict[str, str], int, list[int]]] = []
    s03_unit = {
        "raw_rows": len(s03_rows),
        "negative_ici_cells": 0,
        "sub_1ms_rows": 0,
        "interior_gap_hole_rows": 0,
        "dur_vs_sum_gt_1ms_rows": 0,
        "dur_vs_sum_gt_10ms_rows": 0,
        "max_dur_diff_ms": 0.0,
        "short_lt5": 0,
        "prefix_lt15ms": 0,
    }
    for row_num, rec in enumerate(s03_rows, 2):
        raw_d = rec["date"].strip()
        if len(raw_d) == 8 and raw_d.isdigit():
            date_iso = f"{raw_d[:4]}-{raw_d[4:6]}-{raw_d[6:8]}"
        else:
            date_iso = raw_d
        if not (len(date_iso) == 10 and date_iso[:4] == "2023"):
            raise ValueError(f"S03 invalid date at row {row_num}: {raw_d!r}")

        icis_ns = []
        seen_empty = False
        hole = False
        has_sub_ms = False
        for k in range(1, 23):
            raw_v = (rec.get(f"ICI{k}") or "").strip()
            if not raw_v or raw_v == "NA":
                seen_empty = True
                continue
            if seen_empty:
                hole = True
            val_ns = parse_any_sec_to_ns(raw_v)
            if val_ns is None or val_ns <= 0:
                s03_unit["negative_ici_cells"] += 1
                continue
            if val_ns < SUB_MS_NS:
                has_sub_ms = True
            icis_ns.append(val_ns)

        if hole:
            s03_unit["interior_gap_hole_rows"] += 1
        if has_sub_ms:
            s03_unit["sub_1ms_rows"] += 1

        dur_ns = parse_any_sec_to_ns(rec.get("codadur", ""))
        if dur_ns is not None and icis_ns:
            diff_ns = abs(sum(icis_ns) - dur_ns)
            diff_ms = diff_ns / 1_000_000.0
            if diff_ms > s03_unit["max_dur_diff_ms"]:
                s03_unit["max_dur_diff_ms"] = round(diff_ms, 4)
            if diff_ns > 1_000_000:
                s03_unit["dur_vs_sum_gt_1ms_rows"] += 1
            if diff_ns > 10_000_000:
                s03_unit["dur_vs_sum_gt_10ms_rows"] += 1

        nclicks = len(icis_ns) + 1
        if hole:
            continue
        if nclicks < 5:
            s03_unit["short_lt5"] += 1
            continue
        if any(g < MIN_GAP_NS for g in icis_ns[:4]):
            s03_unit["prefix_lt15ms"] += 1
            continue
        s03_parsed.append((row_num, date_iso, rec, nclicks, icis_ns))

    if s03_unit["negative_ici_cells"] != 0 or s03_unit["interior_gap_hole_rows"] != 0:
        raise ValueError("S03 unit check failed: negative ICI or interior gap hole")
    audit["S03"] = s03_unit

    def assemble_panel(
        ocean_tag: str,
        parsed_rows: list[tuple[int, str, dict[str, str], int, list[int]]],
        uf: UnionFind | None,
    ) -> list[dict]:
        raw_Bucket: dict[str, list[dict]] = defaultdict(list)
        for row_num, date_iso, _rec, nclicks, icis_ns in parsed_rows:
            root = uf.find(f"D:{date_iso}") if uf is not None else f"D:{date_iso}"
            raw_Bucket[root].append(
                {
                    "row": row_num,
                    "date": date_iso,
                    "g4": (icis_ns[0], icis_ns[1], icis_ns[2], icis_ns[3]),
                    "full_icis": tuple(icis_ns),
                    "y": 1 if nclicks == 5 else 0,
                }
            )
        # Canonical deterministic component naming
        named_groups: list[dict] = []
        used_ids: set[str] = set()
        for _root, calls in sorted(
            raw_Bucket.items(), key=lambda kv: (min(c["date"] for c in kv[1]), min(c["row"] for c in kv[1]))
        ):
            dates = sorted({c["date"] for c in calls})
            gid = f"{ocean_tag}/{dates[0]}"
            if gid in used_ids:
                gid = f"{ocean_tag}/{dates[0]}_{min(c['row'] for c in calls)}"
            used_ids.add(gid)
            if blind_design_rng is not None:
                ys = [c["y"] for c in calls]
                blind_design_rng.shuffle(ys)
                for c, y_shuf in zip(calls, ys):
                    c["y"] = y_shuf
                    c["full_icis"] = c["g4"]  # scrub post-click-5 lengths in blind mode
            named_groups.append(
                {
                    "group_id": gid,
                    "ocean": ocean_tag,
                    "min_date": dates[0],
                    "max_date": dates[-1],
                    "dates": dates,
                    "calls": calls,
                }
            )
        named_groups.sort(key=lambda g: g["group_id"])
        return named_groups

    panels = {
        "CAR": assemble_panel("CAR", s28_parsed_1820, uf_car),
        "MED": assemble_panel("MED", s782_parsed_clean, uf_med),
        "GAL": assemble_panel("GAL", s03_parsed, None),
        "CAR_HIST": assemble_panel("CAR_HIST", s28_parsed_hist, uf_hist),
        "MED_ALL": assemble_panel("MED", s782_parsed_all, uf_med),
    }

    # Verify strict zero cross-ocean date overlap on primary panels
    dates_car = {d for g in panels["CAR"] for d in g["dates"]}
    dates_med = {d for g in panels["MED"] for d in g["dates"]}
    dates_gal = {d for g in panels["GAL"] for d in g["dates"]}
    if (dates_car & dates_med) or (dates_car & dates_gal) or (dates_med & dates_gal):
        raise ValueError("Cross-ocean calendar date overlap detected!")
    audit["cross_ocean_date_overlap"] = 0
    return panels, audit


# ---------------------------------------------------------------------------
# Exact integer L1 k-NN with boundary-shelf tie splitting + exact L1O solver
# ---------------------------------------------------------------------------
def _knn_predict_from_sorted_1d(
    train_x_sorted: list[int],
    prefix_y: list[int],
    qx: int,
    k: int,
) -> tuple[int, int]:
    """O(log N) exact 1-D L1 k-NN returning rational (num, den) for p_hat."""
    n = len(train_x_sorted)
    k_eff = min(k, n)
    # Binary search on k-th distance radius via two-pointer window around bisect
    pos = bisect.bisect_left(train_x_sorted, qx)
    # Find k_eff nearest elements using outward merge from pos
    left = pos - 1
    right = pos
    count = 0
    d_star = 0
    while count < k_eff:
        dl = (qx - train_x_sorted[left]) if left >= 0 else (1 << 62)
        dr = (train_x_sorted[right] - qx) if right < n else (1 << 62)
        if dl <= dr:
            d_star = dl
            left -= 1
        else:
            d_star = dr
            right += 1
        count += 1

    # Strict neighbors: |x - qx| < d_star => (qx - d_star) < x < (qx + d_star)
    if d_star == 0:
        lo_strict = pos
        hi_strict = pos
        lo_le = bisect.bisect_left(train_x_sorted, qx)
        hi_le = bisect.bisect_right(train_x_sorted, qx)
    else:
        lo_strict = bisect.bisect_right(train_x_sorted, qx - d_star)
        hi_strict = bisect.bisect_left(train_x_sorted, qx + d_star)
        lo_le = bisect.bisect_left(train_x_sorted, qx - d_star)
        hi_le = bisect.bisect_right(train_x_sorted, qx + d_star)

    n_lt = hi_strict - lo_strict
    pos_lt = prefix_y[hi_strict] - prefix_y[lo_strict]
    n_le = hi_le - lo_le
    pos_le = prefix_y[hi_le] - prefix_y[lo_le]
    n_eq = n_le - n_lt
    pos_eq = pos_le - pos_lt

    rem = k_eff - n_lt
    num = pos_lt * n_eq + rem * pos_eq
    den = k_eff * n_eq
    return num, den


def _knn_predict_from_distances_stdlib(
    dists: list[int], train_y: list[int], k: int
) -> tuple[int, int]:
    n = len(dists)
    k_eff = min(k, n)
    d_star = sorted(dists)[k_eff - 1]
    n_lt = 0
    pos_lt = 0
    n_eq = 0
    pos_eq = 0
    for d, y in zip(dists, train_y):
        if d < d_star:
            n_lt += 1
            pos_lt += y
        elif d == d_star:
            n_eq += 1
            pos_eq += y
    rem = k_eff - n_lt
    return pos_lt * n_eq + rem * pos_eq, k_eff * n_eq


def score_ocean_logo(
    groups: list[dict],
    rep: str,
    *,
    k: int = K_NEIGHBORS,
    test_transform: str | None = None,
    quantizer=None,
    compute_l1o: bool = False,
    use_numpy: bool = True,
) -> tuple[list[float], list[tuple[int, int, int, int]], dict[int, list[float]]]:
    """Evaluate LOGO out-of-group Brier & balanced-acc counts on one ocean.

    Returns:
      group_briers: [B_0, ..., B_{G-1}]
      group_cls:    [(tp2, pos_n, tn2, neg_n), ...] where tp2/tn2 are doubled
                    credits (2 = hit, 1 = exact 0.5 tie, 0 = miss)
      l1o_briers:   {omitted_g_idx: [B_g for g != omitted_g_idx]} (exact full refit!)
    """
    n_groups = len(groups)
    if n_groups < 2:
        raise ValueError("Need >= 2 groups for LOGO evaluation")

    # Precompute integer feature tuples and labels per call
    all_x: list[tuple[int, ...]] = []
    all_x_test: list[tuple[int, ...]] = []
    all_y: list[int] = []
    all_g: list[int] = []
    group_slices: list[tuple[int, int]] = []

    for g_idx, g in enumerate(groups):
        start = len(all_y)
        for c in g["calls"]:
            g4 = quantizer(c["g4"]) if quantizer is not None else c["g4"]
            if rep == "PREVALENCE":
                fx = (0,)
                fx_t = (0,)
            else:
                fx = make_feature_tuple(g4, rep)
                if test_transform is None:
                    fx_t = fx
                elif test_transform.startswith("PERM:"):
                    perm_idx = tuple(int(ch) for ch in test_transform[5:])
                    q = compute_shares_ns(g4)
                    fx_t = tuple(q[p] for p in perm_idx)
                else:
                    raise ValueError(f"Unknown test_transform: {test_transform}")
            all_x.append(fx)
            all_x_test.append(fx_t)
            all_y.append(c["y"])
            all_g.append(g_idx)
        group_slices.append((start, len(all_y)))

    n_total = len(all_y)

    # Special case: PREVALENCE (0-feature constant training mean)
    if rep == "PREVALENCE":
        total_pos = sum(all_y)
        group_briers: list[float] = []
        group_cls: list[tuple[int, int, int, int]] = []
        for g_idx, (s_idx, e_idx) in enumerate(group_slices):
            n_g = e_idx - s_idx
            pos_g = sum(all_y[s_idx:e_idx])
            n_tr = n_total - n_g
            pos_tr = total_pos - pos_g
            num, den = pos_tr, n_tr
            p_hat = num / den
            sq0 = p_hat * p_hat
            sq1 = (1.0 - p_hat) * (1.0 - p_hat)
            b_g = (pos_g * sq1 + (n_g - pos_g) * sq0) / n_g
            group_briers.append(b_g)
            cmp = (2 * num) - den
            tp2 = pos_g * (2 if cmp > 0 else (1 if cmp == 0 else 0))
            tn2 = (n_g - pos_g) * (2 if cmp < 0 else (1 if cmp == 0 else 0))
            group_cls.append((tp2, pos_g, tn2, n_g - pos_g))

        l1o_briers: dict[int, list[float]] = {}
        if compute_l1o:
            for omit_idx in range(n_groups):
                os_idx, oe_idx = group_slices[omit_idx]
                n_omit = oe_idx - os_idx
                pos_omit = sum(all_y[os_idx:oe_idx])
                rem_b: list[float] = []
                for g_idx, (s_idx, e_idx) in enumerate(group_slices):
                    if g_idx == omit_idx:
                        continue
                    n_g = e_idx - s_idx
                    pos_g = sum(all_y[s_idx:e_idx])
                    n_tr = n_total - n_omit - n_g
                    pos_tr = total_pos - pos_omit - pos_g
                    p_hat = pos_tr / n_tr
                    b_g = (
                        pos_g * (1.0 - p_hat) ** 2 + (n_g - pos_g) * p_hat ** 2
                    ) / n_g
                    rem_b.append(b_g)
                l1o_briers[omit_idx] = rem_b
        return group_briers, group_cls, l1o_briers

    dim = len(all_x[0])

    # Fast exact 1-D path when not computing full L1O (uses O(N log N) bisect, bit-identical!)
    if dim == 1 and not compute_l1o:
        group_briers = []
        group_cls = []
        for g_idx, (s_idx, e_idx) in enumerate(group_slices):
            pairs = sorted(
                (all_x[j][0], all_y[j])
                for j in range(n_total)
                if not (s_idx <= j < e_idx)
            )
            tr_x = [p[0] for p in pairs]
            pref_y = [0] * (len(pairs) + 1)
            acc = 0
            for idx_p, (_, yv) in enumerate(pairs, 1):
                acc += yv
                pref_y[idx_p] = acc

            sq_sum = 0.0
            tp2 = pos_n = tn2 = neg_n = 0
            for i in range(s_idx, e_idx):
                num, den = _knn_predict_from_sorted_1d(tr_x, pref_y, all_x_test[i][0], k)
                yi = all_y[i]
                err = yi - (num / den)
                sq_sum += err * err
                cmp = 2 * num - den
                if yi == 1:
                    pos_n += 1
                    tp2 += 2 if cmp > 0 else (1 if cmp == 0 else 0)
                else:
                    neg_n += 1
                    tn2 += 2 if cmp < 0 else (1 if cmp == 0 else 0)
            group_briers.append(sq_sum / (e_idx - s_idx))
            group_cls.append((tp2, pos_n, tn2, neg_n))
        return group_briers, group_cls, {}

    # Int64 NumPy exact path (bit-identical integer distances!)
    if use_numpy and _np is not None:
        X_tr = _np.asarray(all_x, dtype=_np.int64)
        X_te = _np.asarray(all_x_test, dtype=_np.int64)
        Y_arr = _np.asarray(all_y, dtype=_np.int64)
        G_arr = _np.asarray(all_g, dtype=_np.int64)

        group_briers = [0.0] * n_groups
        group_cls = [(0, 0, 0, 0)] * n_groups
        l1o_call_sq: dict[int, list[float]] | None = (
            {o: [0.0] * n_total for o in range(n_groups)} if compute_l1o else None
        )

        BUF_M = min(96, max(k + 16, n_total // 2))
        for g_idx, (s_idx, e_idx) in enumerate(group_slices):
            train_mask = G_arr != g_idx
            tr_idx = _np.flatnonzero(train_mask)
            X_pool = X_tr[tr_idx]
            Y_pool = Y_arr[tr_idx]
            G_pool = G_arr[tr_idx]
            n_pool = len(tr_idx)
            k_eff = min(k, n_pool)

            Q = X_te[s_idx:e_idx]
            # Exact int64 L1 distance matrix (n_g x n_pool)
            D = _np.abs(Q[:, None, :] - X_pool[None, :, :]).sum(axis=2)
            d_stars = _np.partition(D, k_eff - 1, axis=1)[:, k_eff - 1 : k_eff]

            lt_mask = D < d_stars
            eq_mask = D == d_stars
            n_lt = lt_mask.sum(axis=1)
            pos_lt = (lt_mask * Y_pool[None, :]).sum(axis=1)
            n_eq = eq_mask.sum(axis=1)
            pos_eq = (eq_mask * Y_pool[None, :]).sum(axis=1)

            rem = k_eff - n_lt
            nums = pos_lt * n_eq + rem * pos_eq
            dens = k_eff * n_eq

            sq_sum = 0.0
            tp2 = pos_n = tn2 = neg_n = 0
            for local_i in range(e_idx - s_idx):
                num = int(nums[local_i])
                den = int(dens[local_i])
                yi = all_y[s_idx + local_i]
                err = yi - (num / den)
                sq_sum += err * err
                cmp = 2 * num - den
                if yi == 1:
                    pos_n += 1
                    tp2 += 2 if cmp > 0 else (1 if cmp == 0 else 0)
                else:
                    neg_n += 1
                    tn2 += 2 if cmp < 0 else (1 if cmp == 0 else 0)

            group_briers[g_idx] = sq_sum / (e_idx - s_idx)
            group_cls[g_idx] = (tp2, pos_n, tn2, neg_n)

            if compute_l1o and l1o_call_sq is not None:
                m_buf = min(BUF_M, n_pool)
                part_idx = _np.argpartition(D, m_buf - 1, axis=1)[:, :m_buf]
                for local_i in range(e_idx - s_idx):
                    global_i = s_idx + local_i
                    yi = all_y[global_i]
                    row_d = D[local_i]
                    cand_j = part_idx[local_i]
                    cand_pairs = sorted(
                        (int(row_d[j]), int(G_pool[j]), int(Y_pool[j])) for j in cand_j
                    )
                    d_cap = cand_pairs[-1][0]
                    for omit_g in range(n_groups):
                        if omit_g == g_idx:
                            continue
                        # Fast check: count strictly < d_cap after omitting omit_g
                        filt_lt_cap = [p for p in cand_pairs if p[1] != omit_g and p[0] < d_cap]
                        if len(filt_lt_cap) >= k:
                            d_st = filt_lt_cap[k - 1][0]
                            n_lt_o = 0
                            pos_lt_o = 0
                            n_eq_o = 0
                            pos_eq_o = 0
                            for dv, _, yv in filt_lt_cap:
                                if dv < d_st:
                                    n_lt_o += 1
                                    pos_lt_o += yv
                                elif dv == d_st:
                                    n_eq_o += 1
                                    pos_eq_o += yv
                            num_o = pos_lt_o * n_eq_o + (k - n_lt_o) * pos_eq_o
                            den_o = k * n_eq_o
                        else:
                            # Exact full-scan fallback when omitted group filled the top buffer
                            keep_mask = G_pool != omit_g
                            sub_d = row_d[keep_mask]
                            sub_y = Y_pool[keep_mask]
                            k_o = min(k, len(sub_d))
                            d_st = int(_np.partition(sub_d, k_o - 1)[k_o - 1])
                            lt_m = sub_d < d_st
                            eq_m = sub_d == d_st
                            n_lt_o = int(lt_m.sum())
                            pos_lt_o = int(sub_y[lt_m].sum())
                            n_eq_o = int(eq_m.sum())
                            pos_eq_o = int(sub_y[eq_m].sum())
                            num_o = pos_lt_o * n_eq_o + (k_o - n_lt_o) * pos_eq_o
                            den_o = k_o * n_eq_o
                        err_o = yi - (num_o / den_o)
                        l1o_call_sq[omit_g][global_i] = err_o * err_o

        l1o_briers = {}
        if compute_l1o and l1o_call_sq is not None:
            for omit_g in range(n_groups):
                sq_vec = l1o_call_sq[omit_g]
                rem_b = []
                for g_idx, (s_idx, e_idx) in enumerate(group_slices):
                    if g_idx == omit_g:
                        continue
                    rem_b.append(sum(sq_vec[s_idx:e_idx]) / (e_idx - s_idx))
                l1o_briers[omit_g] = rem_b
        return group_briers, group_cls, l1o_briers

    # Pure-stdlib fallback for arbitrary dimension (and L1O)
    group_briers = []
    group_cls = []
    l1o_briers = {o: [] for o in range(n_groups)} if compute_l1o else {}
    for g_idx, (s_idx, e_idx) in enumerate(group_slices):
        tr_indices = [j for j in range(n_total) if not (s_idx <= j < e_idx)]
        tr_x = [all_x[j] for j in tr_indices]
        tr_y = [all_y[j] for j in tr_indices]
        tr_g = [all_g[j] for j in tr_indices]

        sq_sum = 0.0
        tp2 = pos_n = tn2 = neg_n = 0
        omit_sums = {o: 0.0 for o in range(n_groups) if o != g_idx} if compute_l1o else {}

        for i in range(s_idx, e_idx):
            qx = all_x_test[i]
            yi = all_y[i]
            dists = [sum(abs(a - b) for a, b in zip(qx, tx)) for tx in tr_x]
            num, den = _knn_predict_from_distances_stdlib(dists, tr_y, k)
            err = yi - (num / den)
            sq_sum += err * err
            cmp = 2 * num - den
            if yi == 1:
                pos_n += 1
                tp2 += 2 if cmp > 0 else (1 if cmp == 0 else 0)
            else:
                neg_n += 1
                tn2 += 2 if cmp < 0 else (1 if cmp == 0 else 0)

            if compute_l1o:
                for omit_g in omit_sums:
                    sub_d = [d for d, gg in zip(dists, tr_g) if gg != omit_g]
                    sub_y = [yv for yv, gg in zip(tr_y, tr_g) if gg != omit_g]
                    no, do = _knn_predict_from_distances_stdlib(sub_d, sub_y, k)
                    eo = yi - (no / do)
                    omit_sums[omit_g] += eo * eo

        n_g = e_idx - s_idx
        group_briers.append(sq_sum / n_g)
        group_cls.append((tp2, pos_n, tn2, neg_n))
        if compute_l1o:
            for omit_g, s_val in omit_sums.items():
                l1o_briers[omit_g].append(s_val / n_g)

    return group_briers, group_cls, l1o_briers


# ---------------------------------------------------------------------------
# Multi-ocean benchmark aggregation, bootstrap, decoys, and decision rule
# ---------------------------------------------------------------------------
def filter_supported_groups(
    panels: dict[str, list[dict]], min_calls: int = MIN_GROUP_CALLS
) -> list[dict]:
    retained: list[dict] = []
    for o in OCEANS:
        for g in panels[o]:
            if len(g["calls"]) >= min_calls:
                retained.append(g)
    retained.sort(key=lambda g: g["group_id"])
    return retained


def evaluate_representations(
    retained_groups: list[dict],
    reps: tuple[str, ...],
    *,
    k: int = K_NEIGHBORS,
    quantizer=None,
    compute_l1o: bool = False,
    use_numpy: bool = True,
) -> dict[str, dict[str, object]]:
    by_ocean: dict[str, list[tuple[int, dict]]] = defaultdict(list)
    for global_idx, g in enumerate(retained_groups):
        by_ocean[g["ocean"]].append((global_idx, g))

    n_groups = len(retained_groups)
    results: dict[str, dict[str, object]] = {}

    for rep in reps:
        briers = [0.0] * n_groups
        cls_counts = [(0, 0, 0, 0)] * n_groups
        # Global L1O vector of length n_groups: mean equal-group Brier after omitting group g*
        l1o_means = [0.0] * n_groups if compute_l1o else []

        ocean_raw_briers: dict[str, list[float]] = {}
        ocean_l1o: dict[str, dict[int, list[float]]] = {}

        for o in OCEANS:
            items = by_ocean[o]
            o_groups = [it[1] for it in items]
            gb, gc, gl1o = score_ocean_logo(
                o_groups,
                rep,
                k=k,
                quantizer=quantizer,
                compute_l1o=compute_l1o,
                use_numpy=use_numpy,
            )
            ocean_raw_briers[o] = gb
            ocean_l1o[o] = gl1o
            for local_i, (global_idx, _) in enumerate(items):
                briers[global_idx] = gb[local_i]
                cls_counts[global_idx] = gc[local_i]

        if compute_l1o:
            total_sum = sum(briers)
            ocean_sums = {o: sum(ocean_raw_briers[o]) for o in OCEANS}
            for o in OCEANS:
                items = by_ocean[o]
                other_sum = total_sum - ocean_sums[o]
                for local_i, (global_idx, _) in enumerate(items):
                    new_o_sum = sum(ocean_l1o[o][local_i])
                    l1o_means[global_idx] = (other_sum + new_o_sum) / (n_groups - 1)

        # Equal-group Brier, equal-ocean Brier, and balanced accuracies
        eq_group_brier = sum(briers) / n_groups
        ocean_brier_means = {
            o: sum(ocean_raw_briers[o]) / len(ocean_raw_briers[o]) for o in OCEANS
        }
        eq_ocean_brier = sum(ocean_brier_means.values()) / len(OCEANS)

        ocean_bal_acc: dict[str, float] = {}
        for o in OCEANS:
            items = by_ocean[o]
            tp2 = sum(cls_counts[idx][0] for idx, _ in items)
            pos_n = sum(cls_counts[idx][1] for idx, _ in items)
            tn2 = sum(cls_counts[idx][2] for idx, _ in items)
            neg_n = sum(cls_counts[idx][3] for idx, _ in items)
            tpr = (tp2 / (2.0 * pos_n)) if pos_n else 0.0
            tnr = (tn2 / (2.0 * neg_n)) if neg_n else 0.0
            ocean_bal_acc[o] = 0.5 * (tpr + tnr)
        eq_ocean_bal_acc = sum(ocean_bal_acc.values()) / len(OCEANS)

        results[rep] = {
            "group_briers": briers,
            "cls_counts": cls_counts,
            "eq_group_brier": eq_group_brier,
            "eq_ocean_brier": eq_ocean_brier,
            "ocean_briers": ocean_brier_means,
            "ocean_bal_acc": ocean_bal_acc,
            "eq_ocean_bal_acc": eq_ocean_bal_acc,
            "l1o_means": l1o_means,
        }
    return results


def bootstrap_primary_gain(
    rep_scores: dict[str, dict[str, object]],
    *,
    b_boot: int = B_BOOT,
    seed: int = BOOT_SEED,
) -> dict[str, object]:
    ord_b: list[float] = rep_scores["ORD_SHARE"]["group_briers"]  # type: ignore[assignment]
    simple_b: dict[str, list[float]] = {
        b: rep_scores[b]["group_briers"]  # type: ignore[misc]
        for b in SIMPLE_BASELINES
    }
    n_groups = len(ord_b)
    best_b = min(SIMPLE_BASELINES, key=lambda b: sum(simple_b[b]) / n_groups)
    obs_gain = (sum(simple_b[best_b]) - sum(ord_b)) / n_groups

    rng = SplitMix64(seed)
    adapt_draws: list[float] = []
    paired_draws: list[float] = []

    for _ in range(b_boot):
        idxs = [rng.rand_int(n_groups) for _ in range(n_groups)]
        m_ord = sum(ord_b[i] for i in idxs) / n_groups
        m_best_draw = min(
            sum(simple_b[b][i] for i in idxs) / n_groups for b in SIMPLE_BASELINES
        )
        m_pair_draw = sum(simple_b[best_b][i] for i in idxs) / n_groups
        adapt_draws.append(m_best_draw - m_ord)
        paired_draws.append(m_pair_draw - m_ord)

    adapt_draws.sort()
    paired_draws.sort()
    lo_idx = int(0.025 * b_boot)         # 100 for 4000
    hi_idx = b_boot - 1 - lo_idx         # 3899 for 4000

    return {
        "best_simple_baseline": best_b,
        "obs_gain": obs_gain,
        "ci95_adaptive": [adapt_draws[lo_idx], adapt_draws[hi_idx]],
        "ci95_paired_vs_best": [paired_draws[lo_idx], paired_draws[hi_idx]],
        "half_width_adaptive": 0.5 * (adapt_draws[hi_idx] - adapt_draws[lo_idx]),
        "half_width_paired": 0.5 * (paired_draws[hi_idx] - paired_draws[lo_idx]),
    }


def exact_one_sided_sign_tail(wins: int, losses: int) -> float:
    n = wins + losses
    if n == 0:
        return 1.0
    # Exact sum_{j=wins}^n C(n, j) / 2^n using integer comb
    num = sum(math.comb(n, j) for j in range(wins, n + 1))
    return float(Decimal(num) / Decimal(1 << n))


def evaluate_permutation_controls(
    retained_groups: list[dict], *, k: int = K_NEIGHBORS, use_numpy: bool = True
) -> dict[str, object]:
    by_ocean: dict[str, list[tuple[int, dict]]] = defaultdict(list)
    for global_idx, g in enumerate(retained_groups):
        by_ocean[g["ocean"]].append((global_idx, g))
    n_groups = len(retained_groups)

    all_perms = list(itertools.permutations(range(4)))  # 24 permutations
    perm_means: dict[str, float] = {}
    perm24_group_acc = [0.0] * n_groups
    perm6_fix4_group_acc = [0.0] * n_groups
    rev_group_briers = [0.0] * n_groups

    for p_tup in all_perms:
        p_code = "".join(str(x) for x in p_tup)
        t_spec = f"PERM:{p_code}"
        gb_all = [0.0] * n_groups
        for o in OCEANS:
            items = by_ocean[o]
            o_groups = [it[1] for it in items]
            gb, _, _ = score_ocean_logo(
                o_groups,
                "ORD_SHARE",
                k=k,
                test_transform=t_spec,
                compute_l1o=False,
                use_numpy=use_numpy,
            )
            for local_i, (global_idx, _) in enumerate(items):
                gb_all[global_idx] = gb[local_i]
        perm_means[p_code] = sum(gb_all) / n_groups
        for idx in range(n_groups):
            perm24_group_acc[idx] += gb_all[idx] / 24.0
        if p_tup[3] == 3:
            for idx in range(n_groups):
                perm6_fix4_group_acc[idx] += gb_all[idx] / 6.0
        if p_tup == (3, 2, 1, 0):
            rev_group_briers = gb_all

    return {
        "perm24_eq_group_brier": sum(perm24_group_acc) / n_groups,
        "perm6_fix_q4_eq_group_brier": sum(perm6_fix4_group_acc) / n_groups,
        "reversed_test_eq_group_brier": sum(rev_group_briers) / n_groups,
        "all_24_perm_briers": perm_means,
    }


def run_structural_decoys(
    retained_groups: list[dict],
    best_simple_name: str,
    obs_gain: float,
    *,
    m_decoy: int = M_DECOY,
    seed: int = DECOY_SEED,
    k: int = K_NEIGHBORS,
    use_numpy: bool = True,
) -> dict[str, object]:
    by_ocean: dict[str, list[dict]] = defaultdict(list)
    for g in retained_groups:
        by_ocean[g["ocean"]].append(g)
    for o in OCEANS:
        by_ocean[o].sort(key=lambda g: g["group_id"])

    rng = SplitMix64(seed)
    gains_vs_best: list[float] = []
    gains_adaptive: list[float] = []
    call_counts: list[int] = []
    group_counts: list[int] = []

    reps_for_decoy = ("ORD_SHARE", *SIMPLE_BASELINES)

    for _ in range(m_decoy):
        decoy_groups: list[dict] = []
        total_calls = 0
        for o in OCEANS:
            og = by_ocean[o]
            perm = rng.derangement(len(og))
            for u_idx, v_idx in enumerate(perm):
                gu = og[u_idx]
                gv = og[v_idx]
                m = min(len(gu["calls"]), len(gv["calls"]))
                if m < MIN_GROUP_CALLS:
                    continue
                total_calls += m
                d_calls = [
                    {
                        "row": gu["calls"][i]["row"],
                        "date": gu["calls"][i]["date"],
                        "g4": gu["calls"][i]["g4"],
                        "y": gv["calls"][i]["y"],
                    }
                    for i in range(m)
                ]
                decoy_groups.append(
                    {
                        "group_id": gu["group_id"],
                        "ocean": o,
                        "min_date": gu["min_date"],
                        "max_date": gu["max_date"],
                        "dates": gu["dates"],
                        "calls": d_calls,
                    }
                )
        decoy_groups.sort(key=lambda g: g["group_id"])
        d_res = evaluate_representations(
            decoy_groups,
            reps_for_decoy,
            k=k,
            compute_l1o=False,
            use_numpy=use_numpy,
        )
        b_ord = float(d_res["ORD_SHARE"]["eq_group_brier"])
        b_fixed = float(d_res[best_simple_name]["eq_group_brier"])
        b_min_any = min(
            float(d_res[b]["eq_group_brier"]) for b in SIMPLE_BASELINES
        )
        gains_vs_best.append(b_fixed - b_ord)
        gains_adaptive.append(b_min_any - b_ord)
        call_counts.append(total_calls)
        group_counts.append(len(decoy_groups))

    def _stats(arr: list[float]) -> dict[str, float]:
        m_val = sum(arr) / len(arr)
        var = sum((x - m_val) ** 2 for x in arr) / (len(arr) - 1)
        ge = sum(1 for x in arr if x >= obs_gain)
        return {
            "mean": m_val,
            "sd": math.sqrt(var),
            "min": min(arr),
            "max": max(arr),
            "count_ge_obs": ge,
            "p_value": (1 + ge) / (len(arr) + 1),
        }

    return {
        "m_decoy": m_decoy,
        "decoy_groups_mean": sum(group_counts) / len(group_counts),
        "decoy_groups_min": min(group_counts),
        "decoy_calls_mean": sum(call_counts) / len(call_counts),
        "decoy_calls_min": min(call_counts),
        "decoy_calls_max": max(call_counts),
        "vs_fixed_best_baseline": _stats(gains_vs_best),
        "vs_adaptive_min_baseline": _stats(gains_adaptive),
    }


def decide_verdict(
    obs_gain: float,
    ci_lo: float,
    ci_hi: float,
    p_decoy: float,
    l1o_min_gain: float,
) -> str:
    """Exhaustive, mutually exclusive 3-state frozen decision rule."""
    if ci_hi < K_STAR:
        return "REFUTED"
    if ci_lo > 0.0 and p_decoy < 0.025 and l1o_min_gain > 0.0:
        return "CONFIRMED"
    return "INCONCLUSIVE"


def run_precision_and_quantization_audit(
    retained_groups: list[dict], *, k: int = K_NEIGHBORS, use_numpy: bool = True
) -> dict[str, object]:
    grids_ms = (1, 2, 5, 10)
    native_grid: dict[str, dict[str, object]] = {}
    for o in OCEANS:
        o_calls = [c for g in retained_groups if g["ocean"] == o for c in g["calls"]]
        grid_hits = {}
        for gms in grids_ms:
            gns = gms * 1_000_000
            cnt = sum(1 for c in o_calls if all((x % gns) == 0 for x in c["g4"]))
            grid_hits[f"{gms}ms_all4_exact"] = cnt
            grid_hits[f"{gms}ms_share"] = cnt / len(o_calls)
        native_grid[o] = {"n_calls": len(o_calls), **grid_hits}

    quant_runs: dict[str, dict[str, object]] = {}
    reps_q = ("ORD_SHARE", *SIMPLE_BASELINES)
    for gms in grids_ms:
        gns = gms * 1_000_000
        # 1. Independent gap rounding
        res_gap = evaluate_representations(
            retained_groups,
            reps_q,
            k=k,
            quantizer=lambda g4, g_step=gns: quantize_gaps_independent(g4, g_step),
            compute_l1o=False,
            use_numpy=use_numpy,
        )
        best_gap = min(
            SIMPLE_BASELINES,
            key=lambda b: float(res_gap[b]["eq_group_brier"]),
        )
        quant_runs[f"gap_round_{gms}ms"] = {
            "ord_share_brier": res_gap["ORD_SHARE"]["eq_group_brier"],
            "best_simple": best_gap,
            "best_simple_brier": res_gap[best_gap]["eq_group_brier"],
            "last_share_brier": res_gap["LAST_SHARE"]["eq_group_brier"],
            "sort_share_brier": res_gap["SORT_SHARE"]["eq_group_brier"],
            "gain_over_best_simple": (
                float(res_gap[best_gap]["eq_group_brier"])
                - float(res_gap["ORD_SHARE"]["eq_group_brier"])
            ),
        }
        # 2. Cumulative click-time rounding at offset 0 and offset grid/2
        for off_label, off_ns in (("off0", 0), ("off_half", gns // 2)):
            res_clk = evaluate_representations(
                retained_groups,
                reps_q,
                k=k,
                quantizer=lambda g4, g_step=gns, o_ns=off_ns: quantize_gaps_click_times(
                    g4, g_step, o_ns
                ),
                compute_l1o=False,
                use_numpy=use_numpy,
            )
            best_clk = min(
                SIMPLE_BASELINES,
                key=lambda b: float(res_clk[b]["eq_group_brier"]),
            )
            quant_runs[f"click_round_{gms}ms_{off_label}"] = {
                "ord_share_brier": res_clk["ORD_SHARE"]["eq_group_brier"],
                "best_simple": best_clk,
                "best_simple_brier": res_clk[best_clk]["eq_group_brier"],
                "last_share_brier": res_clk["LAST_SHARE"]["eq_group_brier"],
                "sort_share_brier": res_clk["SORT_SHARE"]["eq_group_brier"],
                "gain_over_best_simple": (
                    float(res_clk[best_clk]["eq_group_brier"])
                    - float(res_clk["ORD_SHARE"]["eq_group_brier"])
                ),
            }

    return {"native_grid_membership": native_grid, "quantized_benchmarks": quant_runs}


def _dedup_groups_2ms(groups: list[dict]) -> tuple[list[dict], int]:
    dropped = 0
    out: list[dict] = []
    for g in groups:
        by_date_kept: dict[str, list[tuple[int, ...]]] = defaultdict(list)
        kept_calls: list[dict] = []
        for c in g["calls"]:
            full = c["full_icis"]
            d = c["date"]
            is_dup = False
            for prev in by_date_kept[d]:
                if len(prev) == len(full) and all(
                    abs(a - b) < DUP_TOL_NS for a, b in zip(prev, full)
                ):
                    is_dup = True
                    break
            if is_dup:
                dropped += 1
            else:
                by_date_kept[d].append(full)
                kept_calls.append(c)
        if len(kept_calls) >= MIN_GROUP_CALLS:
            ng = dict(g)
            ng["calls"] = kept_calls
            out.append(ng)
    return out, dropped


def _exclude_w04_groups(groups: list[dict]) -> tuple[list[dict], int]:
    dropped = 0
    out: list[dict] = []
    for g in groups:
        kept_calls = []
        for c in g["calls"]:
            if c["g4"][0] >= W04_SLOW_NS and c["g4"][1] >= W04_SLOW_NS:
                dropped += 1
            else:
                kept_calls.append(c)
        if len(kept_calls) >= MIN_GROUP_CALLS:
            ng = dict(g)
            ng["calls"] = kept_calls
            out.append(ng)
    return out, dropped


def _score_causal_past_only(
    retained_groups: list[dict], reps: tuple[str, ...], k: int = K_NEIGHBORS
) -> dict[str, object]:
    by_ocean: dict[str, list[dict]] = defaultdict(list)
    for g in retained_groups:
        by_ocean[g["ocean"]].append(g)

    rep_briers: dict[str, list[float]] = {r: [] for r in reps}
    scored_group_ids: list[str] = []

    for o in OCEANS:
        og = sorted(by_ocean[o], key=lambda g: (g["min_date"], g["group_id"]))
        for g_idx, g in enumerate(og):
            earlier_calls = [
                c
                for prev_g in og[:g_idx]
                if prev_g["max_date"] < g["min_date"]
                for c in prev_g["calls"]
            ]
            if len(earlier_calls) < k:
                continue
            scored_group_ids.append(g["group_id"])
            for r in reps:
                if r == "PREVALENCE":
                    p_hat = sum(c["y"] for c in earlier_calls) / len(earlier_calls)
                    b_g = sum((c["y"] - p_hat) ** 2 for c in g["calls"]) / len(
                        g["calls"]
                    )
                else:
                    tr_x = [make_feature_tuple(c["g4"], r) for c in earlier_calls]
                    tr_y = [c["y"] for c in earlier_calls]
                    sq = 0.0
                    for c in g["calls"]:
                        qx = make_feature_tuple(c["g4"], r)
                        dists = [sum(abs(a - b) for a, b in zip(qx, tx)) for tx in tr_x]
                        num, den = _knn_predict_from_distances_stdlib(dists, tr_y, k)
                        err = c["y"] - (num / den)
                        sq += err * err
                    b_g = sq / len(g["calls"])
                rep_briers[r].append(b_g)

    means = {r: sum(v) / len(v) for r, v in rep_briers.items()}
    best_b = min(SIMPLE_BASELINES, key=lambda b: means[b])
    return {
        "n_scored_groups": len(scored_group_ids),
        "ord_share_brier": means["ORD_SHARE"],
        "best_simple": best_b,
        "best_simple_brier": means[best_b],
        "last_share_brier": means["LAST_SHARE"],
        "sort_share_brier": means["SORT_SHARE"],
        "gain_over_best_simple": means[best_b] - means["ORD_SHARE"],
    }


def _score_cross_ocean_transfer(
    retained_groups: list[dict], k: int = K_NEIGHBORS
) -> dict[str, dict[str, object]]:
    by_ocean: dict[str, list[dict]] = defaultdict(list)
    for g in retained_groups:
        by_ocean[g["ocean"]].append(g)

    reps = ("ORD_SHARE", "LAST_SHARE", "SORT_SHARE", "SPAN", "PREVALENCE")
    transfers: dict[str, dict[str, object]] = {}
    for src in OCEANS:
        src_calls = [c for g in by_ocean[src] for c in g["calls"]]
        src_y_arr = _np.asarray([c["y"] for c in src_calls], dtype=_np.int64) if _np is not None else None
        for dst in OCEANS:
            if src == dst:
                continue
            dst_groups = by_ocean[dst]
            rep_means: dict[str, float] = {}
            for r in reps:
                if r == "PREVALENCE":
                    p0 = sum(c["y"] for c in src_calls) / len(src_calls)
                    g_b = [
                        sum((c["y"] - p0) ** 2 for c in g["calls"]) / len(g["calls"])
                        for g in dst_groups
                    ]
                elif _np is not None and src_y_arr is not None:
                    X_tr = _np.asarray(
                        [make_feature_tuple(c["g4"], r) for c in src_calls],
                        dtype=_np.int64,
                    )
                    k_eff = min(k, len(src_calls))
                    g_b = []
                    for g in dst_groups:
                        Q = _np.asarray(
                            [make_feature_tuple(c["g4"], r) for c in g["calls"]],
                            dtype=_np.int64,
                        )
                        D = _np.abs(Q[:, None, :] - X_tr[None, :, :]).sum(axis=2)
                        d_st = _np.partition(D, k_eff - 1, axis=1)[:, k_eff - 1 : k_eff]
                        lt_m = D < d_st
                        eq_m = D == d_st
                        n_lt = lt_m.sum(axis=1)
                        pos_lt = (lt_m * src_y_arr[None, :]).sum(axis=1)
                        n_eq = eq_m.sum(axis=1)
                        pos_eq = (eq_m * src_y_arr[None, :]).sum(axis=1)
                        nums = pos_lt * n_eq + (k_eff - n_lt) * pos_eq
                        dens = k_eff * n_eq
                        sq = sum(
                            (g["calls"][i]["y"] - (int(nums[i]) / int(dens[i]))) ** 2
                            for i in range(len(g["calls"]))
                        )
                        g_b.append(sq / len(g["calls"]))
                else:
                    tr_x = [make_feature_tuple(c["g4"], r) for c in src_calls]
                    tr_y = [c["y"] for c in src_calls]
                    g_b = []
                    for g in dst_groups:
                        sq = 0.0
                        for c in g["calls"]:
                            qx = make_feature_tuple(c["g4"], r)
                            dists = [
                                sum(abs(a - b) for a, b in zip(qx, tx)) for tx in tr_x
                            ]
                            num, den = _knn_predict_from_distances_stdlib(dists, tr_y, k)
                            sq += (c["y"] - (num / den)) ** 2
                        g_b.append(sq / len(g["calls"]))
                rep_means[r] = sum(g_b) / len(g_b)
            best_s = min(("LAST_SHARE", "SORT_SHARE", "SPAN", "PREVALENCE"), key=lambda b: rep_means[b])
            transfers[f"{src}->{dst}"] = {
                "n_dst_groups": len(dst_groups),
                **rep_means,
                "best_simple": best_s,
                "gain_over_best_simple": rep_means[best_s] - rep_means["ORD_SHARE"],
            }
    return transfers


def run_robustness_sensitivities(
    panels: dict[str, list[dict]],
    retained_groups: list[dict],
    *,
    use_numpy: bool = True,
) -> dict[str, object]:
    reps_s = ("ORD_SHARE", *SIMPLE_BASELINES)
    out: dict[str, object] = {}

    def _summarize(res: dict[str, dict[str, object]], extra: dict | None = None) -> dict:
        best_b = min(
            SIMPLE_BASELINES, key=lambda b: float(res[b]["eq_group_brier"])
        )
        d = {
            "ord_share_brier": res["ORD_SHARE"]["eq_group_brier"],
            "best_simple": best_b,
            "best_simple_brier": res[best_b]["eq_group_brier"],
            "last_share_brier": res["LAST_SHARE"]["eq_group_brier"],
            "sort_share_brier": res["SORT_SHARE"]["eq_group_brier"],
            "gain_over_best_simple": (
                float(res[best_b]["eq_group_brier"])
                - float(res["ORD_SHARE"]["eq_group_brier"])
            ),
            "eq_ocean_gain": (
                float(res[best_b]["eq_ocean_brier"])
                - float(res["ORD_SHARE"]["eq_ocean_brier"])
            ),
        }
        if extra:
            d.update(extra)
        return d

    # 1. Neighbor count k in {7, 25}
    for kv in K_SENSITIVITIES:
        res_k = evaluate_representations(
            retained_groups, reps_s, k=kv, compute_l1o=False, use_numpy=use_numpy
        )
        out[f"k_{kv}"] = _summarize(res_k, {"n_groups": len(retained_groups)})

    # 2. 2 ms near-copy deduplication
    dedup_groups, n_dup_dropped = _dedup_groups_2ms(retained_groups)
    res_dedup = evaluate_representations(
        dedup_groups, reps_s, k=K_NEIGHBORS, compute_l1o=False, use_numpy=use_numpy
    )
    out["dedup_2ms"] = _summarize(
        res_dedup,
        {"n_groups": len(dedup_groups), "dropped_near_copies": n_dup_dropped},
    )

    # 3. Exclude W04 slow openings (g1 >= 220 ms and g2 >= 220 ms)
    now04_groups, n_w04_dropped = _exclude_w04_groups(retained_groups)
    res_now04 = evaluate_representations(
        now04_groups, reps_s, k=K_NEIGHBORS, compute_l1o=False, use_numpy=use_numpy
    )
    out["exclude_w04_openings"] = _summarize(
        res_now04,
        {"n_groups": len(now04_groups), "dropped_w04_calls": n_w04_dropped},
    )

    # 4. Strict causal past-only training
    out["causal_past_only"] = _score_causal_past_only(
        retained_groups, reps_s, k=K_NEIGHBORS
    )

    # 5. Unthresholded group floor (n_g >= 1, all 144 groups)
    all_144 = filter_supported_groups(panels, min_calls=1)
    res_144 = evaluate_representations(
        all_144, reps_s, k=K_NEIGHBORS, compute_l1o=False, use_numpy=use_numpy
    )
    out["unthresholded_min1"] = _summarize(res_144, {"n_groups": len(all_144)})

    # 6. Unfiltered S782M (clean + contam)
    panels_med_all = {
        "CAR": panels["CAR"],
        "MED": panels["MED_ALL"],
        "GAL": panels["GAL"],
    }
    med_all_groups = filter_supported_groups(panels_med_all, min_calls=MIN_GROUP_CALLS)
    res_med_all = evaluate_representations(
        med_all_groups, reps_s, k=K_NEIGHBORS, compute_l1o=False, use_numpy=use_numpy
    )
    out["med_include_contam"] = _summarize(
        res_med_all, {"n_groups": len(med_all_groups)}
    )

    # 7. Historical Watkins Caribbean S28V 1981-1995 standalone LOGO
    hist_groups = [
        g for g in panels["CAR_HIST"] if len(g["calls"]) >= MIN_GROUP_CALLS
    ]
    if len(hist_groups) >= 2:
        hist_b: dict[str, float] = {}
        for r in reps_s:
            gb, _, _ = score_ocean_logo(
                hist_groups, r, k=K_NEIGHBORS, compute_l1o=False, use_numpy=use_numpy
            )
            hist_b[r] = sum(gb) / len(gb)
        best_h = min(SIMPLE_BASELINES, key=lambda b: hist_b[b])
        out["car_historical_1981_1995"] = {
            "n_groups": len(hist_groups),
            "n_calls": sum(len(g["calls"]) for g in hist_groups),
            "ord_share_brier": hist_b["ORD_SHARE"],
            "best_simple": best_h,
            "best_simple_brier": hist_b[best_h],
            "last_share_brier": hist_b["LAST_SHARE"],
            "sort_share_brier": hist_b["SORT_SHARE"],
            "gain_over_best_simple": hist_b[best_h] - hist_b["ORD_SHARE"],
        }

    # 8. Cross-ocean zero-shot transfer
    out["cross_ocean_zero_shot"] = _score_cross_ocean_transfer(
        retained_groups, k=K_NEIGHBORS
    )
    return out


# ---------------------------------------------------------------------------
# Strictly blind --design mode (NEVER computes real cue-outcome scores!)
# ---------------------------------------------------------------------------
def run_blind_design(data_dir: Path) -> dict[str, object]:
    input_meta = verify_inputs(data_dir)
    rng = SplitMix64(DESIGN_SEED)
    # Outcomes y are shuffled within groups inside load_all_panels BEFORE returning!
    panels, unit_audit = load_all_panels(data_dir, blind_design_rng=rng)
    retained = filter_supported_groups(panels, min_calls=MIN_GROUP_CALLS)

    ocean_summary: dict[str, dict[str, object]] = {}
    for o in OCEANS:
        all_g = panels[o]
        ret_g = [g for g in retained if g["ocean"] == o]
        n_calls = sum(len(g["calls"]) for g in ret_g)
        n_pos = sum(c["y"] for g in ret_g for c in g["calls"])
        ocean_summary[o] = {
            "total_components": len(all_g),
            "retained_groups_ge5": len(ret_g),
            "retained_unique_dates": len({d for g in ret_g for d in g["dates"]}),
            "retained_calls": n_calls,
            "pos_ends_at_5": n_pos,
            "neg_continues_ge6": n_calls - n_pos,
            "pos_prevalence": round(n_pos / n_calls, 6),
            "max_group_call_share": round(
                max(len(g["calls"]) for g in ret_g) / n_calls, 6
            ),
        }

    total_groups = len(retained)
    total_calls = sum(len(g["calls"]) for g in retained)
    total_pos = sum(c["y"] for g in retained for c in g["calls"])
    ocean_prev = {
        o: float(ocean_summary[o]["pos_prevalence"]) for o in OCEANS
    }

    # Verify design gates (a) and (b)
    if total_groups < 10 or any(
        int(ocean_summary[o]["retained_groups_ge5"]) < 10 for o in OCEANS
    ):
        raise RuntimeError("Design check (a) failed: < 10 independent groups")
    if any(not (0.15 <= ocean_prev[o] <= 0.85) for o in OCEANS):
        raise RuntimeError("Design check (b) failed: degenerate outcome prevalence")

    # Blind Monte Carlo simulation across 4 scenarios (never uses real cue-y link!)
    reps_design = ("ORD_SHARE", *SIMPLE_BASELINES)

    def _simulate_scenario(mode: str, n_reps: int = DESIGN_REPS) -> dict[str, object]:
        half_widths_adapt: list[float] = []
        half_widths_pair: list[float] = []
        gains: list[float] = []
        verdicts: Counter[str] = Counter()

        for rep_idx in range(n_reps):
            sim_groups: list[dict] = []
            for g in retained:
                p0 = ocean_prev[g["ocean"]]
                if mode == "null_within_group_y_perm":
                    ys = [c["y"] for c in g["calls"]]
                    rng.shuffle(ys)
                    sim_calls = [
                        {
                            "row": c["row"],
                            "date": c["date"],
                            "g4": c["g4"],
                            "y": yv,
                        }
                        for c, yv in zip(g["calls"], ys)
                    ]
                else:
                    sim_calls = []
                    for c in g["calls"]:
                        g_list = list(c["g4"])
                        if mode == "null_sharp_order_invariant":
                            # Permute prefix order so true order effect is identically 0
                            rng.shuffle(g_list)
                            g4_now = (g_list[0], g_list[1], g_list[2], g_list[3])
                            q = compute_shares_ns(g4_now)
                            max_sh = max(q) / SHARE_SCALE
                            span_s = sum(g4_now) / NS_PER_SEC
                            p_prob = (
                                p0
                                + 0.42 * math.tanh(6.0 * (max_sh - 0.30))
                                - 0.12 * math.tanh((span_s - 0.80) / 0.35)
                            )
                        else:
                            # Pure interior-order witness: (a, d, b, c) vs (a, b, d, c)
                            # Identical q1, q4, max_share, SORT_SHARE, and SPAN!
                            gs = sorted(g_list)
                            amp = 0.24 if mode == "planted_half_K_star" else 0.42
                            spread_23 = (gs[3] - gs[1]) / sum(gs)
                            eff = amp * min(1.0, spread_23 / 0.08)
                            if rng.rand_int(2) == 0:
                                g4_now = (gs[0], gs[3], gs[1], gs[2])
                                p_prob = p0 + eff
                            else:
                                g4_now = (gs[0], gs[1], gs[3], gs[2])
                                p_prob = p0 - eff
                        p_prob = min(0.96, max(0.04, p_prob))
                        yv = 1 if rng.rand_unit() < p_prob else 0
                        sim_calls.append(
                            {
                                "row": c["row"],
                                "date": c["date"],
                                "g4": g4_now,
                                "y": yv,
                            }
                        )
                sim_groups.append(
                    {
                        "group_id": g["group_id"],
                        "ocean": g["ocean"],
                        "min_date": g["min_date"],
                        "max_date": g["max_date"],
                        "dates": g["dates"],
                        "calls": sim_calls,
                    }
                )

            res = evaluate_representations(
                sim_groups, reps_design, k=K_NEIGHBORS, compute_l1o=False
            )
            boot = bootstrap_primary_gain(
                res, b_boot=1000, seed=BOOT_SEED + 1000 + rep_idx
            )
            obs_g = float(boot["obs_gain"])
            ci_lo, ci_hi = boot["ci95_adaptive"]  # type: ignore[misc]
            hw_a = float(boot["half_width_adaptive"])
            hw_p = float(boot["half_width_paired"])
            half_widths_adapt.append(hw_a)
            half_widths_pair.append(hw_p)
            gains.append(obs_g)

            # Fast group-omission proxy + z-decoy check in Monte Carlo loop
            best_b = str(boot["best_simple_baseline"])
            ord_vec: list[float] = res["ORD_SHARE"]["group_briers"]  # type: ignore[assignment]
            best_vec: list[float] = res[best_b]["group_briers"]  # type: ignore[assignment]
            tot_diff = sum(b - a for a, b in zip(ord_vec, best_vec))
            l1o_min = min(
                (tot_diff - (best_vec[i] - ord_vec[i])) / (len(ord_vec) - 1)
                for i in range(len(ord_vec))
            )
            # Normal tail check approximating decoy p < 0.025 under null spread ~ hw_p/1.96
            se_est = max(1e-9, hw_p / 1.96)
            p_approx = 0.5 * math.erfc((obs_g / se_est) / math.sqrt(2.0))
            verdicts[decide_verdict(obs_g, ci_lo, ci_hi, p_approx, l1o_min)] += 1

        hw_sorted = sorted(half_widths_adapt)
        hwp_sorted = sorted(half_widths_pair)
        return {
            "n_replicates": n_reps,
            "mean_gain": round(sum(gains) / n_reps, 6),
            "median_ci95_half_width_adaptive": round(
                hw_sorted[n_reps // 2], 6
            ),
            "p90_ci95_half_width_adaptive": round(
                hw_sorted[int(0.9 * n_reps)], 6
            ),
            "max_ci95_half_width_adaptive": round(hw_sorted[-1], 6),
            "median_ci95_half_width_paired": round(
                hwp_sorted[n_reps // 2], 6
            ),
            "verdict_counts": dict(verdicts),
        }

    scen_y_perm = _simulate_scenario("null_within_group_y_perm")
    scen_sharp_null = _simulate_scenario("null_sharp_order_invariant")
    scen_half_k = _simulate_scenario("planted_half_K_star")
    scen_full_k = _simulate_scenario("planted_full_K_star")

    max_median_hw = max(
        float(scen_y_perm["median_ci95_half_width_adaptive"]),
        float(scen_sharp_null["median_ci95_half_width_adaptive"]),
    )
    power_gate_ok = max_median_hw < (0.5 * K_STAR)

    return {
        "mode": "blind_design",
        "real_outcome_scored": False,
        "frozen_parameters": {
            "min_gap_ms": MIN_GAP_NS // 1_000_000,
            "min_group_calls": MIN_GROUP_CALLS,
            "k_neighbors": K_NEIGHBORS,
            "k_star_brier": K_STAR,
            "half_k_star_bound": 0.5 * K_STAR,
            "bootstrap_draws": B_BOOT,
            "decoy_rotations": M_DECOY,
            "design_seed": DESIGN_SEED,
            "boot_seed": BOOT_SEED,
            "decoy_seed": DECOY_SEED,
        },
        "input_files": input_meta,
        "unit_and_sign_audit": unit_audit,
        "cohort_support": {
            "total_retained_groups": total_groups,
            "total_retained_calls": total_calls,
            "total_pos_ends_at_5": total_pos,
            "total_neg_continues_ge6": total_calls - total_pos,
            "pooled_pos_prevalence": round(total_pos / total_calls, 6),
            "equal_ocean_pos_prevalence": round(
                sum(ocean_prev.values()) / len(OCEANS), 6
            ),
            "each_group_weight": round(1.0 / total_groups, 6),
            "by_ocean": ocean_summary,
        },
        "blind_power_and_ci_calibration": {
            "null_within_group_y_perm": scen_y_perm,
            "null_sharp_order_invariant": scen_sharp_null,
            "planted_half_K_star": scen_half_k,
            "planted_full_K_star": scen_full_k,
            "max_null_median_ci95_half_width": max_median_hw,
            "half_width_ratio_to_K_star": round(max_median_hw / K_STAR, 4),
            "passes_half_K_star_gate": power_gate_ok,
        },
    }


# ---------------------------------------------------------------------------
# Frozen --score mode (run ONLY after plan commit is frozen!)
# ---------------------------------------------------------------------------
def run_full_score(data_dir: Path) -> dict[str, object]:
    input_meta = verify_inputs(data_dir)
    panels, unit_audit = load_all_panels(data_dir, blind_design_rng=None)
    retained = filter_supported_groups(panels, min_calls=MIN_GROUP_CALLS)
    n_groups = len(retained)

    rep_scores = evaluate_representations(
        retained, ALL_PRIMARY_REPS, k=K_NEIGHBORS, compute_l1o=True
    )
    boot = bootstrap_primary_gain(rep_scores, b_boot=B_BOOT, seed=BOOT_SEED)
    best_b = str(boot["best_simple_baseline"])
    obs_gain = float(boot["obs_gain"])
    ci_lo, ci_hi = boot["ci95_adaptive"]  # type: ignore[misc]

    # Exact full-refit L1O gains (ORD_SHARE vs adaptive best simple & vs fixed best_b)
    ord_l1o: list[float] = rep_scores["ORD_SHARE"]["l1o_means"]  # type: ignore[assignment]
    l1o_vs_fixed: list[float] = []
    l1o_vs_adaptive: list[float] = []
    per_group_rows: list[dict[str, object]] = []

    ord_gb: list[float] = rep_scores["ORD_SHARE"]["group_briers"]  # type: ignore[assignment]
    best_gb: list[float] = rep_scores[best_b]["group_briers"]  # type: ignore[assignment]
    last_gb: list[float] = rep_scores["LAST_SHARE"]["group_briers"]  # type: ignore[assignment]
    sort_gb: list[float] = rep_scores["SORT_SHARE"]["group_briers"]  # type: ignore[assignment]

    wins_vs_best = losses_vs_best = ties_vs_best = 0
    wins_vs_last = losses_vs_last = ties_vs_last = 0
    wins_vs_sort = losses_vs_sort = ties_vs_sort = 0

    for g_idx, g in enumerate(retained):
        g_fixed = float(rep_scores[best_b]["l1o_means"][g_idx]) - ord_l1o[g_idx]  # type: ignore[index]
        g_adapt = (
            min(
                float(rep_scores[b]["l1o_means"][g_idx])  # type: ignore[index]
                for b in SIMPLE_BASELINES
            )
            - ord_l1o[g_idx]
        )
        l1o_vs_fixed.append(g_fixed)
        l1o_vs_adaptive.append(g_adapt)

        diff_best = best_gb[g_idx] - ord_gb[g_idx]
        if diff_best > 1e-15:
            wins_vs_best += 1
        elif diff_best < -1e-15:
            losses_vs_best += 1
        else:
            ties_vs_best += 1

        diff_last = last_gb[g_idx] - ord_gb[g_idx]
        if diff_last > 1e-15:
            wins_vs_last += 1
        elif diff_last < -1e-15:
            losses_vs_last += 1
        else:
            ties_vs_last += 1

        diff_sort = sort_gb[g_idx] - ord_gb[g_idx]
        if diff_sort > 1e-15:
            wins_vs_sort += 1
        elif diff_sort < -1e-15:
            losses_vs_sort += 1
        else:
            ties_vs_sort += 1

        n_c = len(g["calls"])
        n_p = sum(c["y"] for c in g["calls"])
        per_group_rows.append(
            {
                "group_id": g["group_id"],
                "ocean": g["ocean"],
                "n_dates": len(g["dates"]),
                "n_calls": n_c,
                "n_ends_at_5": n_p,
                "n_continues_ge6": n_c - n_p,
                "ord_share_brier": ord_gb[g_idx],
                "best_simple_brier": best_gb[g_idx],
                "last_share_brier": last_gb[g_idx],
                "sort_share_brier": sort_gb[g_idx],
                "gain_vs_best_simple": diff_best,
                "l1o_refit_gain_adaptive": g_adapt,
                "l1o_refit_gain_vs_fixed": g_fixed,
            }
        )

    perm_ctrls = evaluate_permutation_controls(retained, k=K_NEIGHBORS)
    decoys = run_structural_decoys(
        retained, best_b, obs_gain, m_decoy=M_DECOY, seed=DECOY_SEED, k=K_NEIGHBORS
    )
    p_decoy_primary = float(decoys["vs_fixed_best_baseline"]["p_value"])  # type: ignore[index]
    l1o_min_adapt = min(l1o_vs_adaptive)

    verdict = decide_verdict(obs_gain, ci_lo, ci_hi, p_decoy_primary, l1o_min_adapt)

    # Per-ocean summary + paired 4,000-draw per-ocean bootstrap CIs
    per_ocean_boot: dict[str, dict[str, object]] = {}
    rng_ob = SplitMix64(BOOT_SEED + 77)
    for o in OCEANS:
        o_idxs = [i for i, g in enumerate(retained) if g["ocean"] == o]
        m_o = len(o_idxs)
        o_best_b = min(
            SIMPLE_BASELINES,
            key=lambda b: sum(rep_scores[b]["group_briers"][i] for i in o_idxs) / m_o,  # type: ignore[index]
        )
        o_obs = (
            sum(rep_scores[o_best_b]["group_briers"][i] - ord_gb[i] for i in o_idxs)  # type: ignore[index]
            / m_o
        )
        o_draws_adapt = []
        o_draws_last = []
        o_draws_sort = []
        for _ in range(B_BOOT):
            pick = [o_idxs[rng_ob.rand_int(m_o)] for _ in range(m_o)]
            mo_ord = sum(ord_gb[i] for i in pick) / m_o
            mo_min = min(
                sum(rep_scores[b]["group_briers"][i] for i in pick) / m_o  # type: ignore[index]
                for b in SIMPLE_BASELINES
            )
            o_draws_adapt.append(mo_min - mo_ord)
            o_draws_last.append((sum(last_gb[i] for i in pick) / m_o) - mo_ord)
            o_draws_sort.append((sum(sort_gb[i] for i in pick) / m_o) - mo_ord)
        o_draws_adapt.sort()
        o_draws_last.sort()
        o_draws_sort.sort()
        lo_i = int(0.025 * B_BOOT)
        hi_i = B_BOOT - 1 - lo_i
        per_ocean_boot[o] = {
            "n_groups": m_o,
            "n_calls": sum(len(retained[i]["calls"]) for i in o_idxs),
            "ocean_best_simple": o_best_b,
            "gain_vs_ocean_best_simple": o_obs,
            "ci95_adaptive": [o_draws_adapt[lo_i], o_draws_adapt[hi_i]],
            "gain_vs_last_share": (
                sum(last_gb[i] - ord_gb[i] for i in o_idxs) / m_o
            ),
            "ci95_vs_last_share": [o_draws_last[lo_i], o_draws_last[hi_i]],
            "gain_vs_sort_share": (
                sum(sort_gb[i] - ord_gb[i] for i in o_idxs) / m_o
            ),
            "ci95_vs_sort_share": [o_draws_sort[lo_i], o_draws_sort[hi_i]],
        }

    quant_audit = run_precision_and_quantization_audit(retained, k=K_NEIGHBORS)
    sensitivities = run_robustness_sensitivities(panels, retained)

    rep_table = {}
    for r in ALL_PRIMARY_REPS:
        rs = rep_scores[r]
        rep_table[r] = {
            "eq_group_brier": rs["eq_group_brier"],
            "eq_ocean_brier": rs["eq_ocean_brier"],
            "ocean_briers": rs["ocean_briers"],
            "eq_ocean_bal_acc": rs["eq_ocean_bal_acc"],
            "ocean_bal_acc": rs["ocean_bal_acc"],
        }

    return {
        "mode": "frozen_score",
        "verdict": verdict,
        "k_star_brier": K_STAR,
        "n_groups": n_groups,
        "n_calls": sum(len(g["calls"]) for g in retained),
        "input_files": input_meta,
        "unit_and_sign_audit": unit_audit,
        "primary_summary": {
            "ord_share_eq_group_brier": rep_scores["ORD_SHARE"]["eq_group_brier"],
            "best_simple_baseline": best_b,
            "best_simple_eq_group_brier": rep_scores[best_b]["eq_group_brier"],
            "obs_gain_over_best_simple": obs_gain,
            "ci95_adaptive": [ci_lo, ci_hi],
            "ci95_paired_vs_best": boot["ci95_paired_vs_best"],
            "gain_over_last_share": (
                float(rep_scores["LAST_SHARE"]["eq_group_brier"])
                - float(rep_scores["ORD_SHARE"]["eq_group_brier"])
            ),
            "gain_over_sort_share": (
                float(rep_scores["SORT_SHARE"]["eq_group_brier"])
                - float(rep_scores["ORD_SHARE"]["eq_group_brier"])
            ),
            "gain_over_raw_ord": (
                float(rep_scores["RAW_ORD"]["eq_group_brier"])
                - float(rep_scores["ORD_SHARE"]["eq_group_brier"])
            ),
            "gain_over_edge_shares": (
                float(rep_scores["EDGE_SHARES"]["eq_group_brier"])
                - float(rep_scores["ORD_SHARE"]["eq_group_brier"])
            ),
            "gain_over_sort3_plus_last": (
                float(rep_scores["SORT3_PLUS_LAST"]["eq_group_brier"])
                - float(rep_scores["ORD_SHARE"]["eq_group_brier"])
            ),
            "group_wins_losses_ties_vs_best": [
                wins_vs_best,
                losses_vs_best,
                ties_vs_best,
            ],
            "sign_tail_vs_best": exact_one_sided_sign_tail(
                wins_vs_best, losses_vs_best
            ),
            "group_wins_losses_ties_vs_last_share": [
                wins_vs_last,
                losses_vs_last,
                ties_vs_last,
            ],
            "sign_tail_vs_last_share": exact_one_sided_sign_tail(
                wins_vs_last, losses_vs_last
            ),
            "group_wins_losses_ties_vs_sort_share": [
                wins_vs_sort,
                losses_vs_sort,
                ties_vs_sort,
            ],
            "sign_tail_vs_sort_share": exact_one_sided_sign_tail(
                wins_vs_sort, losses_vs_sort
            ),
            "l1o_full_refit_adaptive_range": [
                min(l1o_vs_adaptive),
                max(l1o_vs_adaptive),
            ],
            "l1o_full_refit_vs_fixed_range": [
                min(l1o_vs_fixed),
                max(l1o_vs_fixed),
            ],
            "decoy_p_value_vs_fixed_best": p_decoy_primary,
            "decoy_p_value_adaptive": decoys["vs_adaptive_min_baseline"]["p_value"],  # type: ignore[index]
        },
        "representations": rep_table,
        "permutation_and_reversal_controls": perm_ctrls,
        "structural_decoys": decoys,
        "per_ocean_breakdown": per_ocean_boot,
        "precision_and_quantization_audit": quant_audit,
        "robustness_sensitivities": sensitivities,
        "per_group": per_group_rows,
    }


# ---------------------------------------------------------------------------
# Offline --self-test suite (zero external datasets needed)
# ---------------------------------------------------------------------------
def run_self_test() -> None:
    # 1. Verify SplitMix64 reference vectors
    rng = SplitMix64(0)
    v0 = rng.next_u64()
    v1 = rng.next_u64()
    assert v0 == 0xE220A8397B1DCDAF, f"SplitMix64(0) mismatch: {hex(v0)}"
    assert v1 == 0x6E789E6AA1B965F4, f"SplitMix64(0) step 2 mismatch: {hex(v1)}"
    d_perm = rng.derangement(12)
    assert sorted(d_perm) == list(range(12)) and all(
        d_perm[i] != i for i in range(12)
    )

    # 2. Verify exact agreement between NumPy int64 path, pure-stdlib path, and
    #    brute-force full L1O refits (including massive distance ties!)
    rng_syn = SplitMix64(42)
    syn_groups: list[dict] = []
    for g_idx in range(12):
        n_c = 28 if g_idx == 0 else (6 + (g_idx % 5))  # dominant group 0 to force buffer fallback too
        calls = []
        for c_idx in range(n_c):
            # Discrete quantized gaps to trigger exact shelf ties
            base = (1 + rng_syn.rand_int(6)) * 50_000_000
            if (c_idx + g_idx) % 2 == 0:
                # 1+1+3 early-long pattern -> ends at 5 (y=1)
                g4 = (base * 2, base * 2, base, base)
                yv = 1
            else:
                # Reversed 3+1+1 pattern (same sorted multiset!) -> continues (y=0)
                g4 = (base, base, base * 2, base * 2)
                yv = 0
            calls.append(
                {
                    "row": c_idx + 1,
                    "date": f"2023-01-{g_idx + 1:02d}",
                    "g4": g4,
                    "full_icis": g4,
                    "y": yv,
                }
            )
        syn_groups.append(
            {
                "group_id": f"CAR/2023-01-{g_idx + 1:02d}",
                "ocean": "CAR",
                "min_date": f"2023-01-{g_idx + 1:02d}",
                "max_date": f"2023-01-{g_idx + 1:02d}",
                "dates": [f"2023-01-{g_idx + 1:02d}"],
                "calls": calls,
            }
        )

    for rep_check in ("ORD_SHARE", "LAST_SHARE", "SORT_SHARE", "SPAN", "PREVALENCE"):
        gb_np, gc_np, l1o_np = score_ocean_logo(
            syn_groups, rep_check, k=7, compute_l1o=True, use_numpy=True
        )
        gb_py, gc_py, l1o_py = score_ocean_logo(
            syn_groups, rep_check, k=7, compute_l1o=True, use_numpy=False
        )
        assert gc_np == gc_py, f"Classification mismatch on {rep_check}"
        for a, b in zip(gb_np, gb_py):
            assert abs(a - b) < 1e-15, f"Brier mismatch on {rep_check}: {a} vs {b}"
        for omit_idx in range(len(syn_groups)):
            # Compare against brute-force refit from scratch with group removed!
            sub_groups = [g for idx, g in enumerate(syn_groups) if idx != omit_idx]
            gb_brute, _, _ = score_ocean_logo(
                sub_groups, rep_check, k=7, compute_l1o=False, use_numpy=False
            )
            for x1, x2, x3 in zip(l1o_np[omit_idx], l1o_py[omit_idx], gb_brute):
                assert abs(x1 - x3) < 1e-15 and abs(x2 - x3) < 1e-15, (
                    f"L1O refit mismatch on {rep_check} omit {omit_idx}: {x1}, {x2}, {x3}"
                )

        # Also test 1D fast bisect path
        if rep_check in ("LAST_SHARE", "SPAN"):
            gb_1d, gc_1d, _ = score_ocean_logo(
                syn_groups, rep_check, k=7, compute_l1o=False, use_numpy=False
            )
            assert gc_1d == gc_py
            for a, b in zip(gb_1d, gb_py):
                assert abs(a - b) < 1e-15, f"1D bisect mismatch on {rep_check}"

    # 3. Verify ORD_SHARE beats SORT_SHARE decisively on the 1+1+3 vs 3+1+1 synthetic fixture
    gb_ord, _, _ = score_ocean_logo(syn_groups, "ORD_SHARE", k=7, use_numpy=False)
    gb_srt, _, _ = score_ocean_logo(syn_groups, "SORT_SHARE", k=7, use_numpy=False)
    assert (sum(gb_srt) / len(gb_srt)) - (sum(gb_ord) / len(gb_ord)) > 0.20

    # 4. Verify decision-rule partition (K_STAR = 0.015)
    assert decide_verdict(0.002, -0.001, 0.008, 0.20, -0.001) == "REFUTED"
    assert decide_verdict(0.008, 0.003, 0.014, 0.005, 0.002) == "REFUTED"
    assert decide_verdict(0.020, 0.014, 0.026, 0.005, 0.012) == "CONFIRMED"
    assert decide_verdict(0.009, -0.002, 0.018, 0.10, -0.001) == "INCONCLUSIVE"
    assert decide_verdict(0.020, 0.014, 0.026, 0.15, 0.012) == "INCONCLUSIVE"

    print("SELF_TEST PASS: SplitMix64, int64/stdlib/1D-bisect k-NN, exact L1O refits, and synthetic recovery verified.")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Fifth-click coda ending forecast benchmark.")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true", help="Run offline synthetic unit tests.")
    mode.add_argument("--design", type=Path, metavar="DATA_DIR", help="Run strictly blind design, unit, and power check.")
    mode.add_argument("--score", type=Path, metavar="DATA_DIR", help="Run frozen out-of-group benchmark and controls.")
    ap.add_argument("--out", type=Path, default=None, help="Optional JSON output path.")
    args = ap.parse_args(argv)

    if args.self_test:
        run_self_test()
        return 0

    if args.design is not None:
        payload = run_blind_design(args.design.resolve())
    else:
        payload = run_full_score(args.score.resolve())

    rendered = json.dumps(payload, indent=2, sort_keys=False)
    if args.out is not None:
        args.out.write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
