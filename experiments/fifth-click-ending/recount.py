#!/usr/bin/env python3
"""Independent from-scratch recount for fifth-click coda ending forecast.

Written completely independently of experiments/fifth-click-ending/run.py:
  - Zero imports from run.py and zero NumPy dependency (pure Python 3.11+ stdlib).
  - Event-driven SAX XML parser (xml.sax) for XLSX workbook/rels/sharedStrings/sheet.
  - Custom state-machine CSV field scanner (no csv.DictReader).
  - Direct integer string-scaling parser to nanoseconds (no decimal.Decimal).
  - Explicit adjacency-list Breadth-First Search (collections.deque) for connected
    components (no UnionFind).
  - Exact rational arithmetic (fractions.Fraction) for per-call k-NN probabilities,
    call squared errors, group Brier scores, Equal-Group / Equal-Ocean Brier scores,
    and full-refit leave-one-group-out (L1O) scores, using coordinate-sorted
    branch-and-bound L1 k-NN with exact tie-shelf accounting.
  - Independent SplitMix64 replay of the 4,000-draw adaptive/paired bootstrap,
    per-ocean bootstrap CIs, 24 test-order permutations, 200 structural decoy
    derangements, native grid counts, 12 millisecond-quantization checks, and
    frozen decision rule against results.json.

Usage:
    python3 -I recount.py DATA_DIR RESULTS_JSON
"""
from __future__ import annotations

import bisect
from collections import defaultdict, deque
from fractions import Fraction
import hashlib
import heapq
import itertools
import json
from pathlib import Path
import sys
import xml.sax
import xml.sax.handler
import zipfile

PINNED_SHA256 = {
    "rsos211737_si_002.xlsx": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
    "s782m_codas.csv": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "codasp.galapagos.20260423.csv": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
}

MIN_PREFIX_NS = 15_000_000
SHARE_DENOM = 1_000_000_000
GROUP_FLOOR = 5
K_MAIN = 25
K_STAR_THRESHOLD = Fraction(15, 1000)  # 0.015 exact

SIMPLE_POOL = (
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
PRIMARY_REPS = (
    "ORD_SHARE",
    *SIMPLE_POOL,
    "RAW_ORD",
    "EDGE_SHARES",
    "SORT3_PLUS_LAST",
)
OCEAN_KEYS = ("CAR", "GAL", "MED")


# ---------------------------------------------------------------------------
# 1. Independent string-to-nanosecond integer parser & half-even rounder
# ---------------------------------------------------------------------------
def div_round_half_even(num: int, den: int) -> int:
    """Exact integer round-half-to-even of num / den for den > 0."""
    q, r = divmod(num, den)
    two_r = r * 2
    if two_r > den or (two_r == den and (q & 1) == 1):
        q += 1
    return q


def parse_seconds_ns_int(token: str) -> int | None:
    """Convert decimal/scientific seconds string to integer ns without Decimal/float."""
    s = token.strip()
    if not s or s.upper() == "NA":
        return None
    sign = 1
    if s[0] == "-":
        sign = -1
        s = s[1:]
    elif s[0] == "+":
        s = s[1:]

    exp = 0
    if "e" in s or "E" in s:
        base_part, exp_part = s.lower().split("e", 1)
        exp = int(exp_part)
    else:
        base_part = s

    if "." in base_part:
        whole, frac = base_part.split(".", 1)
    else:
        whole, frac = base_part, ""

    digits_str = (whole + frac).lstrip("0")
    if not digits_str:
        return 0
    mantissa = int(digits_str)
    power10 = 9 + exp - len(frac)
    if power10 >= 0:
        ns = mantissa * (10 ** power10)
    else:
        ns = div_round_half_even(mantissa, 10 ** (-power10))
    return sign * ns


# ---------------------------------------------------------------------------
# 2. Independent CSV line scanner & SAX XLSX reader
# ---------------------------------------------------------------------------
def parse_csv_line(line: str) -> list[str]:
    fields: list[str] = []
    buf: list[str] = []
    in_quotes = False
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if in_quotes:
            if ch == '"':
                if i + 1 < n and line[i + 1] == '"':
                    buf.append('"')
                    i += 2
                    continue
                in_quotes = False
            else:
                buf.append(ch)
        else:
            if ch == '"':
                in_quotes = True
            elif ch == ",":
                fields.append("".join(buf))
                buf.clear()
            else:
                buf.append(ch)
        i += 1
    fields.append("".join(buf))
    return fields


def read_csv_positional(path: Path) -> tuple[dict[str, int], list[tuple[int, list[str]]]]:
    raw_lines = path.read_text(encoding="utf-8").splitlines()
    if not raw_lines:
        raise ValueError(f"Empty CSV: {path}")
    hdr = parse_csv_line(raw_lines[0])
    col_map = {name.strip(): idx for idx, name in enumerate(hdr)}
    records: list[tuple[int, list[str]]] = []
    for line_no, raw in enumerate(raw_lines[1:], 2):
        if not raw.strip():
            continue
        records.append((line_no, parse_csv_line(raw)))
    return col_map, records


class _SaxWorkbookHandler(xml.sax.handler.ContentHandler):
    def __init__(self, wanted_sheet: str) -> None:
        super().__init__()
        self.wanted_sheet = wanted_sheet
        self.rid: str | None = None

    def startElement(self, name: str, attrs) -> None:
        local = name.split(":")[-1]
        if local == "sheet" and attrs.get("name") == self.wanted_sheet:
            for k in attrs.getNames():
                if k.endswith(":id") or k == "r:id":
                    self.rid = attrs.getValue(k)


class _SaxRelsHandler(xml.sax.handler.ContentHandler):
    def __init__(self) -> None:
        super().__init__()
        self.targets: dict[str, str] = {}

    def startElement(self, name: str, attrs) -> None:
        local = name.split(":")[-1]
        if local == "Relationship" and "Id" in attrs and "Target" in attrs:
            self.targets[attrs.getValue("Id")] = attrs.getValue("Target").lstrip("/")


class _SaxSharedStringsHandler(xml.sax.handler.ContentHandler):
    def __init__(self) -> None:
        super().__init__()
        self.strings: list[str] = []
        self._in_si = False
        self._in_t = False
        self._chunks: list[str] = []

    def startElement(self, name: str, attrs) -> None:
        local = name.split(":")[-1]
        if local == "si":
            self._in_si = True
            self._chunks = []
        elif self._in_si and local == "t":
            self._in_t = True

    def characters(self, content: str) -> None:
        if self._in_t:
            self._chunks.append(content)

    def endElement(self, name: str) -> None:
        local = name.split(":")[-1]
        if local == "t":
            self._in_t = False
        elif local == "si":
            self._in_si = False
            self.strings.append("".join(self._chunks))


class _SaxSheetHandler(xml.sax.handler.ContentHandler):
    def __init__(self, sst: list[str]) -> None:
        super().__init__()
        self.sst = sst
        self.rows: list[dict[int, str]] = []
        self._cur_row: dict[int, str] = {}
        self._col_idx = -1
        self._cell_type = ""
        self._in_v = False
        self._v_buf: list[str] = []

    @staticmethod
    def _ref_to_col(ref: str) -> int:
        acc = 0
        for ch in ref:
            if "A" <= ch <= "Z":
                acc = acc * 26 + (ord(ch) - 64)
            else:
                break
        return acc - 1

    def startElement(self, name: str, attrs) -> None:
        local = name.split(":")[-1]
        if local == "row":
            self._cur_row = {}
        elif local == "c":
            self._col_idx = self._ref_to_col(attrs.getValue("r"))
            self._cell_type = attrs.getValue("t") if "t" in attrs else ""
            self._v_buf = []
        elif local == "v":
            self._in_v = True

    def characters(self, content: str) -> None:
        if self._in_v:
            self._v_buf.append(content)

    def endElement(self, name: str) -> None:
        local = name.split(":")[-1]
        if local == "v":
            self._in_v = False
            raw_v = "".join(self._v_buf)
            if self._cell_type == "s":
                self._cur_row[self._col_idx] = self.sst[int(raw_v)]
            else:
                self._cur_row[self._col_idx] = raw_v
        elif local == "row":
            self.rows.append(self._cur_row)


def read_xlsx_sax(path: Path, sheet_name: str) -> tuple[dict[str, int], list[tuple[int, dict[int, str]]]]:
    with zipfile.ZipFile(path) as zf:
        wb_h = _SaxWorkbookHandler(sheet_name)
        xml.sax.parseString(zf.read("xl/workbook.xml"), wb_h)
        if wb_h.rid is None:
            raise ValueError(f"Missing sheet {sheet_name}")

        rel_h = _SaxRelsHandler()
        xml.sax.parseString(zf.read("xl/_rels/workbook.xml.rels"), rel_h)
        target = rel_h.targets[wb_h.rid]
        if not target.startswith("xl/"):
            target = f"xl/{target}"

        sst: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            ss_h = _SaxSharedStringsHandler()
            xml.sax.parseString(zf.read("xl/sharedStrings.xml"), ss_h)
            sst = ss_h.strings

        sh_h = _SaxSheetHandler(sst)
        xml.sax.parseString(zf.read(target), sh_h)

    if not sh_h.rows:
        return {}, []
    hdr_row = sh_h.rows[0]
    col_map = {val.strip(): cidx for cidx, val in hdr_row.items() if val.strip()}
    data_rows = [(idx + 2, rdict) for idx, rdict in enumerate(sh_h.rows[1:])]
    return col_map, data_rows


# ---------------------------------------------------------------------------
# 3. Independent BFS graph components & dataset reconstruction
# ---------------------------------------------------------------------------
def bfs_component_labels(adj: dict[str, set[str]]) -> dict[str, int]:
    comp_of: dict[str, int] = {}
    cid = 0
    for node in sorted(adj):
        if node in comp_of:
            continue
        cid += 1
        q = deque([node])
        comp_of[node] = cid
        while q:
            cur = q.popleft()
            for nxt in adj[cur]:
                if nxt not in comp_of:
                    comp_of[nxt] = cid
                    q.append(nxt)
    return comp_of


def verify_sha256_all(data_dir: Path) -> None:
    for fname, want in PINNED_SHA256.items():
        p = data_dir / fname
        got = hashlib.sha256(p.read_bytes()).hexdigest()
        if got != want:
            raise AssertionError(f"Checksum mismatch on {fname}: {got} != {want}")


def load_primary_cohort_independent(data_dir: Path) -> list[dict]:
    verify_sha256_all(data_dir)

    # 1. CAR (S28V 2018-2020)
    c_map, c_rows = read_xlsx_sax(data_dir / "rsos211737_si_002.xlsx", "FULL")
    adj_car: dict[str, set[str]] = defaultdict(set)
    car_calls_raw: list[tuple[int, str, tuple[int, int, int, int], int]] = []

    idx_nc = c_map["NumClicks"]
    idx_yr, idx_mo, idx_dy = c_map["Year"], c_map["Month"], c_map["Day"]
    link_cols_car = [("R", c_map["REC"]), ("G", c_map["FVgrp"]), ("O", c_map["FVgvOLD"])]
    ici_cols_car = [c_map[f"ICI{k}"] for k in range(1, 41)]

    for rnum, rdict in c_rows:
        nc_s = rdict.get(idx_nc, "").strip()
        if not nc_s:
            continue
        yr = int(float(rdict[idx_yr]))
        mo = int(float(rdict[idx_mo]))
        dy = int(float(rdict[idx_dy]))
        if yr <= 2016:
            continue
        d_iso = f"{yr:04d}-{mo:02d}-{dy:02d}"
        d_node = f"D:{d_iso}"
        adj_car.setdefault(d_node, set())
        for prefix, cidx in link_cols_car:
            v = rdict.get(cidx, "").strip()
            if v and v not in ("NA", "UNK", "0", "0.0"):
                other = f"{prefix}:{v}"
                adj_car[d_node].add(other)
                adj_car[other].add(d_node)

        nclicks = int(float(nc_s))
        gaps: list[int] = []
        for cidx in ici_cols_car:
            raw_g = rdict.get(cidx, "").strip()
            if not raw_g or raw_g in ("0", "0.0", "NA"):
                continue
            g_ns = parse_seconds_ns_int(raw_g)
            if g_ns is not None and g_ns > 0:
                gaps.append(g_ns)
        if nclicks >= 5 and len(gaps) == nclicks - 1 and min(gaps[:4]) >= MIN_PREFIX_NS:
            car_calls_raw.append(
                (rnum, d_iso, (gaps[0], gaps[1], gaps[2], gaps[3]), 1 if nclicks == 5 else 0)
            )

    comp_car = bfs_component_labels(adj_car)

    # 2. MED (S782M clean)
    m_map, m_rows = read_csv_positional(data_dir / "s782m_codas.csv")
    adj_med: dict[str, set[str]] = defaultdict(set)
    med_calls_raw: list[tuple[int, str, tuple[int, int, int, int], int]] = []
    ici_cols_med = [m_map[f"ICI{k}"] for k in range(1, 10)]

    for rnum, fields in m_rows:
        yr = int(fields[m_map["year"]])
        mo = int(fields[m_map["month"]])
        dy = int(fields[m_map["day"]])
        d_iso = f"{yr:04d}-{mo:02d}-{dy:02d}"
        d_node = f"D:{d_iso}"
        adj_med.setdefault(d_node, set())
        for prefix, cname in (("F", "file"), ("G", "grpvar")):
            v = fields[m_map[cname]].strip()
            if v and v != "NA":
                other = f"{prefix}:{v}"
                adj_med[d_node].add(other)
                adj_med[other].add(d_node)

        if fields[m_map["codacontam"]].strip() != "clean":
            continue
        nclicks = int(fields[m_map["nclicks"]])
        gaps = []
        for cidx in ici_cols_med:
            raw_g = fields[cidx].strip()
            if not raw_g or raw_g in ("0", "0.0", "NA"):
                continue
            g_ns = parse_seconds_ns_int(raw_g)
            if g_ns is not None and g_ns > 0:
                gaps.append(g_ns)
        if nclicks >= 5 and len(gaps) == nclicks - 1 and min(gaps[:4]) >= MIN_PREFIX_NS:
            med_calls_raw.append(
                (rnum, d_iso, (gaps[0], gaps[1], gaps[2], gaps[3]), 1 if nclicks == 5 else 0)
            )

    comp_med = bfs_component_labels(adj_med)

    # 3. GAL (S03 2023)
    g_map, g_rows = read_csv_positional(data_dir / "codasp.galapagos.20260423.csv")
    gal_calls_raw: list[tuple[int, str, tuple[int, int, int, int], int]] = []
    ici_cols_gal = [g_map[f"ICI{k}"] for k in range(1, 23)]

    for rnum, fields in g_rows:
        rd = fields[g_map["date"]].strip()
        d_iso = f"{rd[:4]}-{rd[4:6]}-{rd[6:8]}" if (len(rd) == 8 and rd.isdigit()) else rd
        gaps = []
        empty_seen = False
        bad_hole = False
        for cidx in ici_cols_gal:
            raw_g = fields[cidx].strip() if cidx < len(fields) else ""
            if not raw_g or raw_g == "NA":
                empty_seen = True
                continue
            if empty_seen:
                bad_hole = True
            g_ns = parse_seconds_ns_int(raw_g)
            if g_ns is not None and g_ns > 0:
                gaps.append(g_ns)
        nclicks = len(gaps) + 1
        if not bad_hole and nclicks >= 5 and min(gaps[:4]) >= MIN_PREFIX_NS:
            gal_calls_raw.append(
                (rnum, d_iso, (gaps[0], gaps[1], gaps[2], gaps[3]), 1 if nclicks == 5 else 0)
            )

    def build_retained(
        ocean: str,
        items: list[tuple[int, str, tuple[int, int, int, int], int]],
        comp_lookup: dict[str, int] | None,
    ) -> list[dict]:
        buckets: dict[object, list[dict]] = defaultdict(list)
        for rnum, d_iso, g4, yv in items:
            cid = comp_lookup[f"D:{d_iso}"] if comp_lookup is not None else d_iso
            buckets[cid].append({"row": rnum, "date": d_iso, "g4": g4, "y": yv})
        groups_out: list[dict] = []
        taken: set[str] = set()
        for _, calls in sorted(
            buckets.items(),
            key=lambda kv: (min(c["date"] for c in kv[1]), min(c["row"] for c in kv[1])),
        ):
            dates = sorted({c["date"] for c in calls})
            gid = f"{ocean}/{dates[0]}"
            if gid in taken:
                gid = f"{ocean}/{dates[0]}_{min(c['row'] for c in calls)}"
            taken.add(gid)
            if len(calls) >= GROUP_FLOOR:
                groups_out.append(
                    {
                        "group_id": gid,
                        "ocean": ocean,
                        "dates": dates,
                        "calls": calls,
                    }
                )
        return groups_out

    retained = (
        build_retained("CAR", car_calls_raw, comp_car)
        + build_retained("GAL", gal_calls_raw, None)
        + build_retained("MED", med_calls_raw, comp_med)
    )
    retained.sort(key=lambda g: g["group_id"])
    return retained


# ---------------------------------------------------------------------------
# 4. Feature builders, quantization, and exact Fraction branch-and-bound k-NN
# ---------------------------------------------------------------------------
def shares_tuple(g4: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    tot = g4[0] + g4[1] + g4[2] + g4[3]
    half = tot // 2
    return (
        (g4[0] * SHARE_DENOM + half) // tot,
        (g4[1] * SHARE_DENOM + half) // tot,
        (g4[2] * SHARE_DENOM + half) // tot,
        (g4[3] * SHARE_DENOM + half) // tot,
    )


def feature_vec(g4: tuple[int, int, int, int], rep: str) -> tuple[int, ...]:
    q = shares_tuple(g4)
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
        return (sum(g4),)
    if rep == "RAW_LAST":
        return (g4[3],)
    if rep == "RAW_FIRST":
        return (g4[0],)
    if rep == "RAW_ORD":
        return g4
    if rep == "EDGE_SHARES":
        return (q[0], q[3])
    if rep == "SORT3_PLUS_LAST":
        a, b, c = sorted(q[:3])
        return (a, b, c, q[3])
    raise KeyError(rep)


def round_grid_even(val: int, step: int) -> int:
    return div_round_half_even(val, step) * step


def quant_gap_indep(g4: tuple[int, int, int, int], step: int) -> tuple[int, int, int, int]:
    return (
        max(step, round_grid_even(g4[0], step)),
        max(step, round_grid_even(g4[1], step)),
        max(step, round_grid_even(g4[2], step)),
        max(step, round_grid_even(g4[3], step)),
    )


def quant_click_cum(g4: tuple[int, int, int, int], step: int, off: int) -> tuple[int, int, int, int]:
    t0 = round_grid_even(off, step)
    t1 = round_grid_even(off + g4[0], step)
    t2 = round_grid_even(off + g4[0] + g4[1], step)
    t3 = round_grid_even(off + g4[0] + g4[1] + g4[2], step)
    t4 = round_grid_even(off + g4[0] + g4[1] + g4[2] + g4[3], step)
    return (max(1, t1 - t0), max(1, t2 - t1), max(1, t3 - t2), max(1, t4 - t3))


def _query_1d_prefix_exact(
    tr_x: list[int], pref_y: list[int], qx: int, k: int
) -> tuple[int, int]:
    """O(log N) exact 1-D L1 k-NN via sorted array + prefix y sums."""
    n = len(tr_x)
    k_eff = min(k, n)
    pos = bisect.bisect_left(tr_x, qx)
    left = pos - 1
    right = pos
    d_star = 0
    for _ in range(k_eff):
        dl = (qx - tr_x[left]) if left >= 0 else (1 << 62)
        dr = (tr_x[right] - qx) if right < n else (1 << 62)
        if dl <= dr:
            d_star = dl
            left -= 1
        else:
            d_star = dr
            right += 1
    if d_star == 0:
        lo_s = hi_s = pos
        lo_e = pos
        hi_e = bisect.bisect_right(tr_x, qx)
    else:
        lo_s = bisect.bisect_right(tr_x, qx - d_star)
        hi_s = bisect.bisect_left(tr_x, qx + d_star)
        lo_e = bisect.bisect_left(tr_x, qx - d_star)
        hi_e = bisect.bisect_right(tr_x, qx + d_star)
    n_lt = hi_s - lo_s
    pos_lt = pref_y[hi_s] - pref_y[lo_s]
    n_eq = (hi_e - lo_e) - n_lt
    pos_eq = (pref_y[hi_e] - pref_y[lo_e]) - pos_lt
    return pos_lt * n_eq + (k_eff - n_lt) * pos_eq, k_eff * n_eq


def _build_flat_index(raw_pts: list[tuple[tuple[int, ...], int, int]]) -> tuple:
    pts_sorted = sorted(raw_pts, key=lambda item: item[0][0])
    dim = len(pts_sorted[0][0])
    x0 = [p[0][0] for p in pts_sorted]
    y_arr = [p[1] for p in pts_sorted]
    g_arr = [p[2] for p in pts_sorted]
    if dim == 1:
        return dim, x0, [], [], [], y_arr, g_arr
    if dim == 2:
        x1 = [p[0][1] for p in pts_sorted]
        return dim, x0, x1, [], [], y_arr, g_arr
    x1 = [p[0][1] for p in pts_sorted]
    x2 = [p[0][2] for p in pts_sorted]
    x3 = [p[0][3] for p in pts_sorted]
    return dim, x0, x1, x2, x3, y_arr, g_arr


def _query_bnb_flat(
    index_tup: tuple,
    qx: tuple[int, ...],
    skip_g1: int,
    skip_g2: int,
    k: int,
    track_groups: bool,
) -> tuple[int, int, set[int] | None]:
    """Exact coordinate-0 branch-and-bound L1 k-NN over flat int lists."""
    dim, x0, x1, x2, x3, y_arr, g_arr = index_tup
    n = len(x0)
    q0 = qx[0]
    q1 = qx[1] if dim >= 2 else 0
    q2 = qx[2] if dim == 4 else 0
    q3 = qx[3] if dim == 4 else 0

    pos = bisect.bisect_left(x0, q0)
    left = pos - 1
    right = pos
    k_heap: list[int] = []
    vis_d: list[int] = []
    vis_y: list[int] = []
    vis_g: list[int] = []
    bound = 1 << 62
    inf = 1 << 62

    while True:
        dl = (q0 - x0[left]) if left >= 0 else inf
        dr = (x0[right] - q0) if right < n else inf
        if dl > bound and dr > bound:
            break
        if dl <= dr:
            idx = left
            left -= 1
            d = dl
        else:
            idx = right
            right += 1
            d = dr

        tg = g_arr[idx]
        if tg == skip_g1 or tg == skip_g2:
            continue

        if dim == 4:
            d += abs(q1 - x1[idx]) + abs(q2 - x2[idx]) + abs(q3 - x3[idx])
            if d > bound and len(k_heap) == k:
                continue
        elif dim == 2:
            d += abs(q1 - x1[idx])
            if d > bound and len(k_heap) == k:
                continue

        if len(k_heap) < k:
            vis_d.append(d)
            vis_y.append(y_arr[idx])
            if track_groups:
                vis_g.append(tg)
            heapq.heappush(k_heap, -d)
            if len(k_heap) == k:
                bound = -k_heap[0]
        elif d <= bound:
            vis_d.append(d)
            vis_y.append(y_arr[idx])
            if track_groups:
                vis_g.append(tg)
            if d < bound:
                heapq.heapreplace(k_heap, -d)
                bound = -k_heap[0]

    d_star = -k_heap[0] if len(k_heap) == k else max(vis_d)
    k_eff = min(k, len(k_heap))
    n_lt = pos_lt = n_eq = pos_eq = 0
    active_g: set[int] | None = set() if track_groups else None
    if track_groups and active_g is not None:
        for dv, yv, gv in zip(vis_d, vis_y, vis_g):
            if dv < d_star:
                n_lt += 1
                pos_lt += yv
                active_g.add(gv)
            elif dv == d_star:
                n_eq += 1
                pos_eq += yv
                active_g.add(gv)
    else:
        for dv, yv in zip(vis_d, vis_y):
            if dv < d_star:
                n_lt += 1
                pos_lt += yv
            elif dv == d_star:
                n_eq += 1
                pos_eq += yv
    rem = k_eff - n_lt
    return pos_lt * n_eq + rem * pos_eq, k_eff * n_eq, active_g


def score_ocean_exact_fraction(
    groups: list[dict],
    rep: str,
    *,
    k: int = K_MAIN,
    perm_order: tuple[int, int, int, int] | None = None,
    quant_fn=None,
    with_l1o: bool = False,
    use_float_acc: bool = False,
) -> tuple[list, tuple[int, int, int, int], dict[int, list]]:
    """Return group Briers (exact Fraction by default), cls counts, and L1O Briers."""
    n_g = len(groups)
    if rep == "PREVALENCE":
        g_pos = [sum(c["y"] for c in g["calls"]) for g in groups]
        g_cnt = [len(g["calls"]) for g in groups]
        tot_pos = sum(g_pos)
        tot_cnt = sum(g_cnt)
        briers = []
        tp2 = pos_tot = tn2 = neg_tot = 0
        for gi in range(n_g):
            p_tr = Fraction(tot_pos - g_pos[gi], tot_cnt - g_cnt[gi])
            b_val = (
                g_pos[gi] * (1 - p_tr) ** 2 + (g_cnt[gi] - g_pos[gi]) * (p_tr ** 2)
            ) / g_cnt[gi]
            briers.append(float(b_val) if use_float_acc else b_val)
            pos_tot += g_pos[gi]
            neg_tot += g_cnt[gi] - g_pos[gi]
            if p_tr > Fraction(1, 2):
                tp2 += 2 * g_pos[gi]
            elif p_tr == Fraction(1, 2):
                tp2 += g_pos[gi]
                tn2 += g_cnt[gi] - g_pos[gi]
            else:
                tn2 += 2 * (g_cnt[gi] - g_pos[gi])

        l1o_map: dict[int, list] = {}
        if with_l1o:
            for omit in range(n_g):
                rem_list = []
                for gi in range(n_g):
                    if gi == omit:
                        continue
                    p_tr = Fraction(
                        tot_pos - g_pos[omit] - g_pos[gi],
                        tot_cnt - g_cnt[omit] - g_cnt[gi],
                    )
                    b_val = (
                        g_pos[gi] * (1 - p_tr) ** 2
                        + (g_cnt[gi] - g_pos[gi]) * (p_tr ** 2)
                    ) / g_cnt[gi]
                    rem_list.append(b_val)
                l1o_map[omit] = rem_list
        return briers, (tp2, pos_tot, tn2, neg_tot), l1o_map

    raw_pts: list[tuple[tuple[int, ...], int, int]] = []
    group_queries: list[list[tuple[tuple[int, ...], int]]] = []
    for gi, g in enumerate(groups):
        q_list: list[tuple[tuple[int, ...], int]] = []
        for c in g["calls"]:
            g4 = quant_fn(c["g4"]) if quant_fn is not None else c["g4"]
            fx = feature_vec(g4, rep)
            if perm_order is not None:
                sh = shares_tuple(g4)
                qx = (sh[perm_order[0]], sh[perm_order[1]], sh[perm_order[2]], sh[perm_order[3]])
            else:
                qx = fx
            raw_pts.append((fx, c["y"], gi))
            q_list.append((qx, c["y"]))
        group_queries.append(q_list)

    dim = len(raw_pts[0][0])

    # Fast O(N log N) exact 1-D path when L1O is not requested
    if dim == 1 and not with_l1o:
        briers = []
        tp2 = pos_tot = tn2 = neg_tot = 0
        for gi, q_list in enumerate(group_queries):
            pairs = sorted((fx[0], yv) for fx, yv, gg in raw_pts if gg != gi)
            tr_x = [p[0] for p in pairs]
            pref_y = [0] * (len(pairs) + 1)
            acc_y = 0
            for idx_p, (_, yv) in enumerate(pairs, 1):
                acc_y += yv
                pref_y[idx_p] = acc_y

            sq_acc_f = 0.0
            sq_acc_fr = Fraction(0)
            for qx, yi in q_list:
                num, den = _query_1d_prefix_exact(tr_x, pref_y, qx[0], k)
                err_num = yi * den - num
                if use_float_acc:
                    e_f = err_num / den
                    sq_acc_f += e_f * e_f
                else:
                    sq_acc_fr += Fraction(err_num * err_num, den * den)
                cmp_val = 2 * num - den
                if yi == 1:
                    pos_tot += 1
                    tp2 += 2 if cmp_val > 0 else (1 if cmp_val == 0 else 0)
                else:
                    neg_tot += 1
                    tn2 += 2 if cmp_val < 0 else (1 if cmp_val == 0 else 0)
            briers.append(
                (sq_acc_f / len(q_list)) if use_float_acc else (sq_acc_fr / len(q_list))
            )
        return briers, (tp2, pos_tot, tn2, neg_tot), {}

    idx_tup = _build_flat_index(raw_pts)
    briers = []
    tp2 = pos_tot = tn2 = neg_tot = 0
    l1o_group_sums: dict[int, list[Fraction]] = (
        {omit: [Fraction(0) for _ in range(n_g)] for omit in range(n_g)}
        if with_l1o
        else {}
    )

    for gi, q_list in enumerate(group_queries):
        sq_acc_fr = Fraction(0)
        sq_acc_fl = 0.0
        deltas_by_omit: dict[int, Fraction] = defaultdict(Fraction)

        for qx, yi in q_list:
            num, den, active_g = _query_bnb_flat(
                idx_tup, qx, gi, -1, k, track_groups=with_l1o
            )
            err_num = yi * den - num
            if use_float_acc and not with_l1o:
                ef = err_num / den
                sq_acc_fl += ef * ef
            else:
                base_sq = Fraction(err_num * err_num, den * den)
                sq_acc_fr += base_sq

            cmp_val = 2 * num - den
            if yi == 1:
                pos_tot += 1
                tp2 += 2 if cmp_val > 0 else (1 if cmp_val == 0 else 0)
            else:
                neg_tot += 1
                tn2 += 2 if cmp_val < 0 else (1 if cmp_val == 0 else 0)

            if with_l1o and active_g is not None:
                for omit_g in active_g:
                    no, do, _ = _query_bnb_flat(
                        idx_tup, qx, gi, omit_g, k, track_groups=False
                    )
                    eo = yi * do - no
                    new_sq = Fraction(eo * eo, do * do)
                    if new_sq != base_sq:
                        deltas_by_omit[omit_g] += new_sq - base_sq

        m_calls = len(q_list)
        if use_float_acc and not with_l1o:
            briers.append(sq_acc_fl / m_calls)
        else:
            b_group = sq_acc_fr / m_calls
            briers.append(b_group)
            if with_l1o:
                for omit_g in range(n_g):
                    if omit_g == gi:
                        continue
                    if omit_g in deltas_by_omit:
                        l1o_group_sums[omit_g][gi] = (
                            sq_acc_fr + deltas_by_omit[omit_g]
                        ) / m_calls
                    else:
                        l1o_group_sums[omit_g][gi] = b_group

    l1o_out: dict[int, list] = {}
    if with_l1o:
        for omit_g in range(n_g):
            l1o_out[omit_g] = [
                l1o_group_sums[omit_g][gi] for gi in range(n_g) if gi != omit_g
            ]
    return briers, (tp2, pos_tot, tn2, neg_tot), l1o_out


# ---------------------------------------------------------------------------
# 5. Exact pre-indexed neighbor buffer for fast 200-decoy replay (with exact fallback!)
# ---------------------------------------------------------------------------
def _prebuild_ocean_decoy_cache(groups: list[dict], rep: str, buf_k: int = 160) -> dict:
    """Precompute top-buf_k nearest non-same-group neighbors per call once per ocean/rep.

    In any decoy draw with group truncation lengths m[0..G-1], a call's exact k=25
    neighbors are determined directly from its pre-sorted buffer whenever >= k
    buffer entries with dist < d_cap satisfy local_idx < m[g_nb]; otherwise an
    exact full scan over the surviving calls is executed (zero approximation).
    """
    n_g = len(groups)
    feats_by_g = [[feature_vec(c["g4"], rep) for c in g["calls"]] for g in groups]
    dim = len(feats_by_g[0][0])
    if dim == 1:
        # 1-D uses O(log N) prefix sum directly per draw; store sorted global tuples
        flat_1d = sorted(
            (feats_by_g[gi][ci][0], gi, ci)
            for gi in range(n_g)
            for ci in range(len(feats_by_g[gi]))
        )
        return {"dim": 1, "flat_1d": flat_1d, "feats_by_g": feats_by_g}

    # Build coordinate-0 sorted flat structure storing (x0..x3, gi, ci)
    pts = sorted(
        (feats_by_g[gi][ci], gi, ci)
        for gi in range(n_g)
        for ci in range(len(feats_by_g[gi]))
    )
    x0 = [p[0][0] for p in pts]
    x1 = [p[0][1] for p in pts]
    x2 = [p[0][2] for p in pts]
    x3 = [p[0][3] for p in pts]
    pg = [p[1] for p in pts]
    pc = [p[2] for p in pts]
    n_tot = len(x0)
    eff_buf = min(buf_k, n_tot - min(len(f) for f in feats_by_g))
    inf = 1 << 62

    caches_by_g: list[list[tuple[int, list[tuple[int, int, int]]]]] = []
    for gi in range(n_g):
        g_cache = []
        for qx in feats_by_g[gi]:
            q0, q1, q2, q3 = qx
            pos = bisect.bisect_left(x0, q0)
            left = pos - 1
            right = pos
            k_heap: list[int] = []
            cand: list[tuple[int, int, int]] = []
            bound = inf
            while True:
                dl = (q0 - x0[left]) if left >= 0 else inf
                dr = (x0[right] - q0) if right < n_tot else inf
                if dl > bound and dr > bound:
                    break
                if dl <= dr:
                    idx = left
                    left -= 1
                    d = dl
                else:
                    idx = right
                    right += 1
                    d = dr
                tg = pg[idx]
                if tg == gi:
                    continue
                d += abs(q1 - x1[idx]) + abs(q2 - x2[idx]) + abs(q3 - x3[idx])
                if len(k_heap) < eff_buf:
                    cand.append((d, tg, pc[idx]))
                    heapq.heappush(k_heap, -d)
                    if len(k_heap) == eff_buf:
                        bound = -k_heap[0]
                elif d <= bound:
                    cand.append((d, tg, pc[idx]))
                    if d < bound:
                        heapq.heapreplace(k_heap, -d)
                        bound = -k_heap[0]
            cand.sort(key=lambda t: t[0])
            d_cap = -k_heap[0] if len(k_heap) == eff_buf else (cand[-1][0] + 1)
            # Keep all entries with dist <= d_cap
            kept = [t for t in cand if t[0] <= d_cap]
            g_cache.append((d_cap, kept))
        caches_by_g.append(g_cache)

    return {
        "dim": 4,
        "feats_by_g": feats_by_g,
        "caches_by_g": caches_by_g,
        "x0": x0,
        "x1": x1,
        "x2": x2,
        "x3": x3,
        "pg": pg,
        "pc": pc,
    }


def _score_decoy_from_cache(
    cache: dict,
    m_lens: list[int],
    y_by_g: list[list[int]],
    k: int = K_MAIN,
) -> float:
    n_g = len(m_lens)
    if cache["dim"] == 1:
        flat_1d = cache["flat_1d"]
        feats_by_g = cache["feats_by_g"]
        # Filter active sorted points once for this ocean
        act = [(xv, gi, y_by_g[gi][ci]) for xv, gi, ci in flat_1d if ci < m_lens[gi]]
        b_sum = 0.0
        for gi in range(n_g):
            tr_x = [xv for xv, gg, _ in act if gg != gi]
            pref_y = [0] * (len(tr_x) + 1)
            acc = 0
            idx_p = 0
            for _, gg, yv in act:
                if gg != gi:
                    idx_p += 1
                    acc += yv
                    pref_y[idx_p] = acc
            sq = 0.0
            m_u = m_lens[gi]
            yg = y_by_g[gi]
            fg = feats_by_g[gi]
            for ci in range(m_u):
                num, den = _query_1d_prefix_exact(tr_x, pref_y, fg[ci][0], k)
                err = yg[ci] - (num / den)
                sq += err * err
            b_sum += sq / m_u
        return b_sum / n_g

    caches_by_g = cache["caches_by_g"]
    feats_by_g = cache["feats_by_g"]
    x0, x1, x2, x3, pg, pc = (
        cache["x0"],
        cache["x1"],
        cache["x2"],
        cache["x3"],
        cache["pg"],
        cache["pc"],
    )
    n_tot = len(x0)
    n_active_total = sum(m_lens)
    b_sum = 0.0

    for gi in range(n_g):
        m_u = m_lens[gi]
        k_eff = min(k, n_active_total - m_u)
        g_cache = caches_by_g[gi]
        yg = y_by_g[gi]
        sq = 0.0

        for ci in range(m_u):
            d_cap, cand = g_cache[ci]
            # Collect surviving neighbors strictly below d_cap
            surv_lt_cap: list[tuple[int, int]] = []
            for dv, tg, tc in cand:
                if dv >= d_cap:
                    break
                if tc < m_lens[tg]:
                    surv_lt_cap.append((dv, y_by_g[tg][tc]))
            if len(surv_lt_cap) >= k_eff:
                d_star = surv_lt_cap[k_eff - 1][0]
                n_lt = pos_lt = n_eq = pos_eq = 0
                for dv, yv in surv_lt_cap:
                    if dv < d_star:
                        n_lt += 1
                        pos_lt += yv
                    elif dv == d_star:
                        n_eq += 1
                        pos_eq += yv
                    else:
                        break
                num = pos_lt * n_eq + (k_eff - n_lt) * pos_eq
                den = k_eff * n_eq
            else:
                # Exact full branch-and-bound fallback on active subset
                q0, q1, q2, q3 = feats_by_g[gi][ci]
                pos = bisect.bisect_left(x0, q0)
                left = pos - 1
                right = pos
                k_heap: list[int] = []
                vis_d: list[int] = []
                vis_y: list[int] = []
                bound = 1 << 62
                inf = 1 << 62
                while True:
                    dl = (q0 - x0[left]) if left >= 0 else inf
                    dr = (x0[right] - q0) if right < n_tot else inf
                    if dl > bound and dr > bound:
                        break
                    if dl <= dr:
                        idx = left
                        left -= 1
                        d = dl
                    else:
                        idx = right
                        right += 1
                        d = dr
                    tg = pg[idx]
                    tc = pc[idx]
                    if tg == gi or tc >= m_lens[tg]:
                        continue
                    d += abs(q1 - x1[idx]) + abs(q2 - x2[idx]) + abs(q3 - x3[idx])
                    if len(k_heap) < k_eff:
                        vis_d.append(d)
                        vis_y.append(y_by_g[tg][tc])
                        heapq.heappush(k_heap, -d)
                        if len(k_heap) == k_eff:
                            bound = -k_heap[0]
                    elif d <= bound:
                        vis_d.append(d)
                        vis_y.append(y_by_g[tg][tc])
                        if d < bound:
                            heapq.heapreplace(k_heap, -d)
                            bound = -k_heap[0]
                d_star = -k_heap[0]
                n_lt = pos_lt = n_eq = pos_eq = 0
                for dv, yv in zip(vis_d, vis_y):
                    if dv < d_star:
                        n_lt += 1
                        pos_lt += yv
                    elif dv == d_star:
                        n_eq += 1
                        pos_eq += yv
                num = pos_lt * n_eq + (k_eff - n_lt) * pos_eq
                den = k_eff * n_eq

            err = yg[ci] - (num / den)
            sq += err * err
        b_sum += sq / m_u
    return b_sum / n_g


# ---------------------------------------------------------------------------
# 6. Independent SplitMix64 PRNG
# ---------------------------------------------------------------------------
class SplitMix64Recount:
    def __init__(self, seed: int) -> None:
        self.s = seed & 0xFFFFFFFFFFFFFFFF

    def u64(self) -> int:
        self.s = (self.s + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = ((self.s ^ (self.s >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        return (z ^ (z >> 31)) & 0xFFFFFFFFFFFFFFFF

    def below(self, n: int) -> int:
        cap = ((1 << 64) // n) * n
        v = self.u64()
        while v >= cap:
            v = self.u64()
        return v % n

    def derange(self, n: int) -> list[int]:
        while True:
            arr = list(range(n))
            for i in range(n - 1, 0, -1):
                j = self.below(i + 1)
                arr[i], arr[j] = arr[j], arr[i]
            if all(arr[i] != i for i in range(n)):
                return arr


def assert_close(label: str, got: float, want: float, tol: float = 1e-12) -> None:
    if abs(got - want) > tol:
        raise AssertionError(
            f"MISMATCH on {label}: got {got:.16f}, want {want:.16f} (diff={abs(got-want):.3e})"
        )


def evaluate_all_reps(
    retained: list[dict],
    reps: tuple[str, ...],
    *,
    quant_fn=None,
    with_l1o: bool = False,
    use_float_acc: bool = False,
) -> dict[str, dict]:
    by_o: dict[str, list[tuple[int, dict]]] = defaultdict(list)
    for idx, g in enumerate(retained):
        by_o[g["ocean"]].append((idx, g))
    n_tot_g = len(retained)
    out: dict[str, dict] = {}
    zero = 0.0 if use_float_acc else Fraction(0)

    for r in reps:
        g_briers: list = [zero] * n_tot_g
        o_briers: dict = {}
        o_bal: dict = {}
        o_l1o: dict = {}

        for o in OCEAN_KEYS:
            pairs = by_o[o]
            og = [p[1] for p in pairs]
            fb, (tp2, pos_n, tn2, neg_n), fl1o = score_ocean_exact_fraction(
                og, r, quant_fn=quant_fn, with_l1o=with_l1o, use_float_acc=use_float_acc
            )
            for loc_i, (glob_i, _) in enumerate(pairs):
                g_briers[glob_i] = fb[loc_i]
            o_briers[o] = sum(fb, zero) / len(fb)
            tpr = Fraction(tp2, 2 * pos_n)
            tnr = Fraction(tn2, 2 * neg_n)
            o_bal[o] = (tpr + tnr) / 2
            o_l1o[o] = fl1o

        l1o_global: list = []
        if with_l1o:
            l1o_global = [Fraction(0)] * n_tot_g
            tot_sum = sum(g_briers, Fraction(0))
            o_sums = {
                o: sum((g_briers[idx] for idx, _ in by_o[o]), Fraction(0))
                for o in OCEAN_KEYS
            }
            for o in OCEAN_KEYS:
                other = tot_sum - o_sums[o]
                for loc_i, (glob_i, _) in enumerate(by_o[o]):
                    l1o_global[glob_i] = (
                        other + sum(o_l1o[o][loc_i], Fraction(0))
                    ) / (n_tot_g - 1)

        out[r] = {
            "group_briers": g_briers,
            "eq_group_brier": sum(g_briers, zero) / n_tot_g,
            "ocean_briers": o_briers,
            "eq_ocean_brier": sum(o_briers.values(), zero) / 3,
            "ocean_bal_acc": o_bal,
            "eq_ocean_bal_acc": sum(o_bal.values(), Fraction(0)) / 3,
            "l1o_means": l1o_global,
        }
    return out


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: python3 -I recount.py DATA_DIR RESULTS_JSON", file=sys.stderr)
        return 2

    data_dir = Path(sys.argv[1]).resolve()
    res_json_path = Path(sys.argv[2]).resolve()
    ref = json.loads(res_json_path.read_text(encoding="utf-8"))

    retained = load_primary_cohort_independent(data_dir)
    n_groups = len(retained)
    n_calls = sum(len(g["calls"]) for g in retained)
    assert n_groups == ref["n_groups"] == 124, f"Group count {n_groups} != {ref['n_groups']}"
    assert n_calls == ref["n_calls"] == 8193, f"Call count {n_calls} != {ref['n_calls']}"

    # 1. Primary 13 representations + exact Fraction L1O refits
    exact_scores = evaluate_all_reps(retained, PRIMARY_REPS, with_l1o=True, use_float_acc=False)
    for r in PRIMARY_REPS:
        got_r = exact_scores[r]
        want_r = ref["representations"][r]
        assert_close(f"{r}.eq_group_brier", float(got_r["eq_group_brier"]), want_r["eq_group_brier"])
        assert_close(f"{r}.eq_ocean_brier", float(got_r["eq_ocean_brier"]), want_r["eq_ocean_brier"])
        assert_close(f"{r}.eq_ocean_bal_acc", float(got_r["eq_ocean_bal_acc"]), want_r["eq_ocean_bal_acc"])
        for o in OCEAN_KEYS:
            assert_close(f"{r}.{o}.brier", float(got_r["ocean_briers"][o]), want_r["ocean_briers"][o])
            assert_close(f"{r}.{o}.bal_acc", float(got_r["ocean_bal_acc"][o]), want_r["ocean_bal_acc"][o])

    # 2. Verify all 124 per-group rows & exact L1O ranges
    best_b = min(SIMPLE_POOL, key=lambda b: exact_scores[b]["eq_group_brier"])
    assert best_b == ref["primary_summary"]["best_simple_baseline"] == "RAW_SORT"
    obs_gain_frac = exact_scores[best_b]["eq_group_brier"] - exact_scores["ORD_SHARE"]["eq_group_brier"]
    assert_close("obs_gain", float(obs_gain_frac), ref["primary_summary"]["obs_gain_over_best_simple"])

    l1o_adapt: list[Fraction] = []
    l1o_fixed: list[Fraction] = []
    w_best = l_best = t_best = 0
    w_last = l_last = t_last = 0
    w_sort = l_sort = t_sort = 0

    for gi, g in enumerate(retained):
        pg = ref["per_group"][gi]
        assert g["group_id"] == pg["group_id"]
        assert len(g["calls"]) == pg["n_calls"]
        assert sum(c["y"] for c in g["calls"]) == pg["n_ends_at_5"]

        b_ord = exact_scores["ORD_SHARE"]["group_briers"][gi]
        b_bst = exact_scores[best_b]["group_briers"][gi]
        b_lst = exact_scores["LAST_SHARE"]["group_briers"][gi]
        b_srt = exact_scores["SORT_SHARE"]["group_briers"][gi]

        assert_close(f"group[{gi}].ord", float(b_ord), pg["ord_share_brier"])
        assert_close(f"group[{gi}].best", float(b_bst), pg["best_simple_brier"])
        assert_close(f"group[{gi}].last", float(b_lst), pg["last_share_brier"])
        assert_close(f"group[{gi}].sort", float(b_srt), pg["sort_share_brier"])

        if b_bst > b_ord:
            w_best += 1
        elif b_bst < b_ord:
            l_best += 1
        else:
            t_best += 1
        if b_lst > b_ord:
            w_last += 1
        elif b_lst < b_ord:
            l_last += 1
        else:
            t_last += 1
        if b_srt > b_ord:
            w_sort += 1
        elif b_srt < b_ord:
            l_sort += 1
        else:
            t_sort += 1

        ga = min(exact_scores[b]["l1o_means"][gi] for b in SIMPLE_POOL) - exact_scores["ORD_SHARE"]["l1o_means"][gi]
        gf = exact_scores[best_b]["l1o_means"][gi] - exact_scores["ORD_SHARE"]["l1o_means"][gi]
        l1o_adapt.append(ga)
        l1o_fixed.append(gf)
        assert_close(f"group[{gi}].l1o_adapt", float(ga), pg["l1o_refit_gain_adaptive"])
        assert_close(f"group[{gi}].l1o_fixed", float(gf), pg["l1o_refit_gain_vs_fixed"])

    assert [w_best, l_best, t_best] == ref["primary_summary"]["group_wins_losses_ties_vs_best"]
    assert [w_last, l_last, t_last] == ref["primary_summary"]["group_wins_losses_ties_vs_last_share"]
    assert [w_sort, l_sort, t_sort] == ref["primary_summary"]["group_wins_losses_ties_vs_sort_share"]
    assert_close("l1o_min", float(min(l1o_adapt)), ref["primary_summary"]["l1o_full_refit_adaptive_range"][0])
    assert_close("l1o_max", float(max(l1o_adapt)), ref["primary_summary"]["l1o_full_refit_adaptive_range"][1])

    # 3. 4,000-draw adaptive & paired bootstrap (SplitMix64 seed 2026122501)
    rng_boot = SplitMix64Recount(2026122501)
    ord_f = [float(x) for x in exact_scores["ORD_SHARE"]["group_briers"]]
    sim_f = {b: [float(x) for x in exact_scores[b]["group_briers"]] for b in SIMPLE_POOL}
    adapt_draws: list[float] = []
    pair_draws: list[float] = []
    for _ in range(4000):
        picks = [rng_boot.below(n_groups) for _ in range(n_groups)]
        mo = sum(ord_f[i] for i in picks) / n_groups
        mb = min(sum(sim_f[b][i] for i in picks) / n_groups for b in SIMPLE_POOL)
        mp = sum(sim_f[best_b][i] for i in picks) / n_groups
        adapt_draws.append(mb - mo)
        pair_draws.append(mp - mo)
    adapt_draws.sort()
    pair_draws.sort()
    assert_close("ci95_lo", adapt_draws[100], ref["primary_summary"]["ci95_adaptive"][0])
    assert_close("ci95_hi", adapt_draws[3899], ref["primary_summary"]["ci95_adaptive"][1])
    assert_close("ci95_pair_lo", pair_draws[100], ref["primary_summary"]["ci95_paired_vs_best"][0])
    assert_close("ci95_pair_hi", pair_draws[3899], ref["primary_summary"]["ci95_paired_vs_best"][1])

    # 4. All 24 test-time permutations + reversal (exact Fraction)
    by_o = {o: [(i, g) for i, g in enumerate(retained) if g["ocean"] == o] for o in OCEAN_KEYS}
    perm_sum_24 = Fraction(0)
    perm_sum_6 = Fraction(0)
    for perm in itertools.permutations(range(4)):
        code = "".join(str(x) for x in perm)
        gb_vec = [Fraction(0)] * n_groups
        for o in OCEAN_KEYS:
            fb, _, _ = score_ocean_exact_fraction(
                [p[1] for p in by_o[o]], "ORD_SHARE", perm_order=perm
            )
            for loc_i, (glob_i, _) in enumerate(by_o[o]):
                gb_vec[glob_i] = fb[loc_i]
        m_perm = sum(gb_vec, Fraction(0)) / n_groups
        assert_close(f"perm[{code}]", float(m_perm), ref["permutation_and_reversal_controls"]["all_24_perm_briers"][code])
        perm_sum_24 += m_perm
        if perm[3] == 3:
            perm_sum_6 += m_perm
        if perm == (3, 2, 1, 0):
            assert_close("reversed", float(m_perm), ref["permutation_and_reversal_controls"]["reversed_test_eq_group_brier"])
    assert_close("perm24_mean", float(perm_sum_24 / 24), ref["permutation_and_reversal_controls"]["perm24_eq_group_brier"])
    assert_close("perm6_fix4", float(perm_sum_6 / 6), ref["permutation_and_reversal_controls"]["perm6_fix_q4_eq_group_brier"])

    # 5. Native grid counts & 12 quantization runs
    for o in OCEAN_KEYS:
        o_calls = [c for _, g in by_o[o] for c in g["calls"]]
        for gms in (1, 2, 5, 10):
            step = gms * 1_000_000
            cnt = sum(1 for c in o_calls if all((x % step) == 0 for x in c["g4"]))
            assert cnt == ref["precision_and_quantization_audit"]["native_grid_membership"][o][f"{gms}ms_all4_exact"]

    q_reps = ("ORD_SHARE", *SIMPLE_POOL)
    for gms in (1, 2, 5, 10):
        step = gms * 1_000_000
        q_specs = [
            (f"gap_round_{gms}ms", lambda g4, s=step: quant_gap_indep(g4, s)),
            (f"click_round_{gms}ms_off0", lambda g4, s=step: quant_click_cum(g4, s, 0)),
            (f"click_round_{gms}ms_off_half", lambda g4, s=step: quant_click_cum(g4, s, s // 2)),
        ]
        for q_name, q_fn in q_specs:
            q_res = evaluate_all_reps(retained, q_reps, quant_fn=q_fn, use_float_acc=True)
            q_best = min(SIMPLE_POOL, key=lambda b: q_res[b]["eq_group_brier"])
            q_ref = ref["precision_and_quantization_audit"]["quantized_benchmarks"][q_name]
            assert q_best == q_ref["best_simple"]
            assert_close(f"{q_name}.ord", float(q_res["ORD_SHARE"]["eq_group_brier"]), q_ref["ord_share_brier"])
            assert_close(f"{q_name}.best", float(q_res[q_best]["eq_group_brier"]), q_ref["best_simple_brier"])
            assert_close(
                f"{q_name}.gain",
                float(q_res[q_best]["eq_group_brier"] - q_res["ORD_SHARE"]["eq_group_brier"]),
                q_ref["gain_over_best_simple"],
            )

    # 6. 200 cross-group structural decoy derangements (seed 2026122502)
    decoy_reps_knn = tuple(r for r in q_reps if r != "PREVALENCE")
    ocean_groups = {o: [p[1] for p in by_o[o]] for o in OCEAN_KEYS}
    ocean_caches = {
        o: {r: _prebuild_ocean_decoy_cache(ocean_groups[o], r) for r in decoy_reps_knn}
        for o in OCEAN_KEYS
    }

    rng_dec = SplitMix64Recount(2026122502)
    dec_fixed: list[float] = []
    dec_adapt: list[float] = []
    dec_calls: list[int] = []
    for _ in range(200):
        c_sum = 0
        rep_ocean_sums: dict[str, float] = {r: 0.0 for r in q_reps}
        for o in OCEAN_KEYS:
            og = ocean_groups[o]
            n_og = len(og)
            perm = rng_dec.derange(n_og)
            m_lens = [min(len(og[u]["calls"]), len(og[perm[u]]["calls"])) for u in range(n_og)]
            y_by_g = [
                [og[perm[u]]["calls"][i]["y"] for i in range(m_lens[u])]
                for u in range(n_og)
            ]
            c_sum += sum(m_lens)
            for r in decoy_reps_knn:
                o_mean = _score_decoy_from_cache(ocean_caches[o][r], m_lens, y_by_g)
                rep_ocean_sums[r] += o_mean * n_og
            # PREVALENCE for ocean o
            g_pos = [sum(yv) for yv in y_by_g]
            tot_p = sum(g_pos)
            tot_n = sum(m_lens)
            prev_sum = 0.0
            for u in range(n_og):
                p_tr = (tot_p - g_pos[u]) / (tot_n - m_lens[u])
                prev_sum += (
                    g_pos[u] * (1.0 - p_tr) ** 2 + (m_lens[u] - g_pos[u]) * (p_tr ** 2)
                ) / m_lens[u]
            rep_ocean_sums["PREVALENCE"] += prev_sum

        bo = rep_ocean_sums["ORD_SHARE"] / n_groups
        bf = rep_ocean_sums[best_b] / n_groups
        ba = min(rep_ocean_sums[b] / n_groups for b in SIMPLE_POOL)
        dec_fixed.append(bf - bo)
        dec_adapt.append(ba - bo)
        dec_calls.append(c_sum)

    assert_close("decoy.calls_mean", sum(dec_calls) / 200, ref["structural_decoys"]["decoy_calls_mean"])
    assert min(dec_calls) == ref["structural_decoys"]["decoy_calls_min"]
    assert max(dec_calls) == ref["structural_decoys"]["decoy_calls_max"]
    assert_close("decoy.fixed_mean", sum(dec_fixed) / 200, ref["structural_decoys"]["vs_fixed_best_baseline"]["mean"])
    assert_close("decoy.adapt_mean", sum(dec_adapt) / 200, ref["structural_decoys"]["vs_adaptive_min_baseline"]["mean"])
    ge_cnt = sum(1 for x in dec_fixed if x >= float(obs_gain_frac))
    p_dec = (1 + ge_cnt) / 201
    assert_close("decoy.p", p_dec, ref["structural_decoys"]["vs_fixed_best_baseline"]["p_value"])

    # 7. Independent verdict check
    ci_hi_frac = Fraction.from_float(adapt_draws[3899])
    if ci_hi_frac < K_STAR_THRESHOLD:
        verdict = "REFUTED"
    elif adapt_draws[100] > 0.0 and p_dec < 0.025 and min(l1o_adapt) > 0:
        verdict = "CONFIRMED"
    else:
        verdict = "INCONCLUSIVE"
    assert verdict == ref["verdict"] == "REFUTED"

    print(
        f"PASS {n_calls} calls {n_groups} groups "
        f"ORD_SHARE={float(exact_scores['ORD_SHARE']['eq_group_brier']):.6f} "
        f"RAW_SORT={float(exact_scores['RAW_SORT']['eq_group_brier']):.6f} "
        f"gain={float(obs_gain_frac):+.6f} "
        f"CI95=[{adapt_draws[100]:+.6f},{adapt_draws[3899]:+.6f}] "
        f"L1O=[{float(min(l1o_adapt)):+.6f},{float(max(l1o_adapt)):+.6f}] "
        f"decoy_p={p_dec:.4f} {verdict}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
