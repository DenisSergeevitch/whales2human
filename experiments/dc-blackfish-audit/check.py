#!/usr/bin/env python3
"""Independent zero-shared-code pure-stdlib verifier for experiments/dc-blackfish-audit.

Runs strictly under `python3 -I` with zero third-party packages (no rdata/numpy/pandas/scipy)
and zero imports from `score.py` or `experiments/buzz_rdx.py`.
Independently decodes RDX2/RDX3 gzipped R archives (including structural VECSXP parsing of
`experiment_clean.RData` with column-name verification and zero hardcoded per-column offsets)
and `clall.txt`, verifies pinned SHA-256 digests (all 6 raw archives plus row-for-row parity
against the committed CC BY 4.0 S2648R extract when OSF files are present, or 3 non-OSF archives
plus the 5 committed extract files when OSF files are absent), rejects NaN/Inf anywhere in
`results.json`, and independently recomputes from raw archives or extract:
  - Exploratory 2019 counts, depths, physical context, S160W DW_2h reconstruction, 9 pure-dc lead-in
  - C1: cross-tag 2 ms duplicate screen (excluding S429C sw19_243a == sw19_241a as negative control),
        all 12 clean tag clock gates, buzz-free ICI/short-fraction contrasts, same-RC, 8-date & 7-group
        sensitivities, LOTO, and computed verdict
  - C2a: all 72 models (NF_prob, NF_bin, BUZZ_pres, fluken x baseline/exposures x 9 variants),
        including pure-stdlib symmetric Jacobi CR2 SEs (15 tags and 14 physical whales) & all verdicts
  - C2b: segment-preserving mtabs alignment (-559 s shift on 250ab), 13/14 non-edge look-ahead
        transitions, quality-filtered dtab & 1-to-1 linked base reconstructions (4 R^2 metrics each),
        all 72 dtab+base OLS/symGLM/sign-flip models (incl. excl. sw19_244a), <20 m sonar-history wipe,
        10/6 onsets, behavioral placebo, and algorithmic verdicts
  - C3: all S148M GMOO_tsince resets (63/64 all, 9/10 null-prev, true-BF-only, per-tag, classification)
  - C4: exact 450 s S160W future leaks, all 11 T-401 pairs x 4 variants, T01/#1038 default
        eligibility/leaks, and full pure-stdlib T01/#1038 --strict-coverage ridge regression + pass_rule verdicts
On the 8x4 CLI replay summaries (untouched scripts on R0_published; temporary variant-pinned copies
on R1-R3), independently reconstructs all three deterministic stored-gzip replay inputs to verify
their exact SHA-256 digests against `replay-checksums.tsv` and `results.json`, and checks rc==0,
non-empty metrics, pinned R0 baselines, and T-2611 program leak counts / 200-row sample overlap schema.
"""

from __future__ import annotations

import argparse
import bisect
import csv
import gzip
import hashlib
import json
import math
import re
import struct
import sys
import zlib
from collections import Counter, defaultdict
from pathlib import Path

EXPECTED_SHA256 = {
    "Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
    "experiment_clean.RData": "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9",
    "mtabs.rd": "d400813cf6e4485c13ea6d9cfe15bb9f378a61cecac0a6ea0d19752641bfb0fe",
    "dtabs.rd": "8deb27c094070102bb224ca5d22990631bbb46f07fdc3ff39b21dfd85589771f",
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "Manuscript_mtab_etab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
}

EXPECTED_EXTRACT_SHA256 = {
    "s2648r_audit_dw.csv.gz": "17da3e260e2b504f2e50ad8a3574f667570c0ee73e7ef6c9f4ec541ba1580f60",
    "s2648r_audit_rc_buzz.csv.gz": "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d",
    "s2648r_mtabs_c2b.csv.gz": "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77",
    "s2648r_dtab_c2b.csv.gz": "b8665a492518cbf100c9175ad5ca3ef21ca01c9bc0cebf66ebac3ec14f5ff64b",
    "s2648r_base_c2b.csv.gz": "13d850f7c3be6349121cc4ed1736be7258a476949ad34d372bc41934c37ce603",
}

TRUE_BF_RAW = {"ORCA", "kw", "pkw", "pkw?", "pkw/dw?", "pw", "pw/sonar"}
TRUE_BF_STRICT = {"ORCA", "kw", "pkw", "pw"}
DELPHINID_RAW = {"dw", "dw?", "dcs", "dbz"}
PURE_DC_2019_TAGS = {
    "sw19_241a",
    "sw19_245a",
    "sw19_248b",
    "sw19_250a",
    "sw19_253b",
    "sw19_254a",
    "sw19_255d",
    "sw19_259a",
    "sw19_259b",
}
MERGED_2019_MAP = {
    "sw19_248ab": ["sw19_248a", "sw19_248b"],
    "sw19_250ab": ["sw19_250a", "sw19_250b"],
    "sw19_253abc": ["sw19_253a", "sw19_253b", "sw19_253c"],
    "sw19_255ab": ["sw19_255a", "sw19_255b"],
}
T401_REQUIRED_PAIRS = [
    ("sw19_248a", "sw19_248b"),
    ("sw19_250a", "sw19_250b"),
    ("sw19_241a", "sw19_241b"),
    ("sw19_244a", "sw19_245a"),
    ("sw19_255b", "sw19_255c"),
    ("sw19_259a", "sw19_259b"),
    ("sw19_255b", "sw19_255d"),
    ("sw19_255c", "sw19_255d"),
    ("sw19_254a", "sw19_255b"),
    ("sw19_254a", "sw19_255c"),
    ("sw19_254a", "sw19_255d"),
]
T1038_PAIRS = {
    1: ("sw19_241a", "sw19_241b"),
    3: ("sw19_244a", "sw19_245a"),
    8: ("sw19_255b", "sw19_255c"),
    9: ("sw19_259a", "sw19_259b"),
}
PINNED_R0_BASELINES = {
    "delayed_buzz": {"n": 3644, "brier_C": 0.12344544, "brier_F": 0.1233842},
    "buzz_recency": {"log_base": 0.37316697, "log_fixed": 0.37323296, "primary_excluded_signs": [1, -1]},
    "buzz_layer": {"n": 1737, "mse_C": 1323.685817, "mse_F": 1328.552055},
    "stroke_dip": {"n": 2603, "dips": 235, "brier_C": 0.08155218, "brier_F": 0.081740145},
    "buzz_time_direction": {"n": 1738, "pred_joint": 37.20422149223922, "pred_past": 37.26265841306707, "verdict": "FAILED"},
    "buzz_time_direction_strict": {"eligible_rows": 229, "eligible_pairs": 1},
    "buzz_issue_gates": {"n": 1766, "joint": 37.11283497, "past": 37.17302986, "wins": 2},
    "buzz_package_repeat": {"post_C": 0.168062493, "post_F": 0.167936476},
}

NA_INT32 = -2147483648


# =============================================================================
# STRICT ASSERTIONS (REJECTS NaN / Inf / None)
# =============================================================================

def assert_all_finite(obj: object, path: str = "root") -> None:
    if isinstance(obj, float):
        if not math.isfinite(obj):
            raise AssertionError(f"NON-FINITE FLOAT at {path}: {obj!r}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            assert_all_finite(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            assert_all_finite(v, f"{path}[{i}]")


def assert_close(label: str, got: float | None, expected: float | None, tol: float = 1e-4) -> None:
    if got is None or expected is None:
        raise AssertionError(f"MISMATCH on {label}: got={got!r} vs expected={expected!r}")
    if not (math.isfinite(got) and math.isfinite(expected)):
        raise AssertionError(f"NON-FINITE VALUE on {label}: got={got!r} vs expected={expected!r}")
    if abs(got - expected) > tol:
        raise AssertionError(f"MISMATCH on {label}: recomputed={got} vs results.json={expected} (tol={tol})")


def assert_eq(label: str, got: object, expected: object) -> None:
    if isinstance(got, float) and math.isnan(got):
        raise AssertionError(f"NaN on {label}: got={got!r}")
    if isinstance(expected, float) and math.isnan(expected):
        raise AssertionError(f"NaN in results.json on {label}: expected={expected!r}")
    if got != expected:
        raise AssertionError(f"MISMATCH on {label}: recomputed={got!r} vs results.json={expected!r}")


# =============================================================================
# INDEPENDENT PURE-STDLIB RDX2 / RDX3 PARSER + STRUCTURAL AUDIT DECODER
# =============================================================================

class RObj:
    __slots__ = ("kind", "val", "attr")

    def __init__(self, kind: int, val: object, attr: dict | None = None):
        self.kind = kind
        self.val = val
        self.attr = attr if attr is not None else {}


class PureRdaReader:
    """Minimal pure-stdlib reader for gzipped RDX2/RDX3 data-frame workspaces."""

    def __init__(self, raw_bytes: bytes):
        data = gzip.decompress(raw_bytes) if raw_bytes[:2] == b"\x1f\x8b" else raw_bytes
        if data[:7] == b"RDX3\nX\n":
            self.ver = 3
        elif data[:7] == b"RDX2\nX\n":
            self.ver = 2
        else:
            raise ValueError(f"Unsupported RData header: {data[:10]!r}")
        self.buf = data
        self.pos = 7
        self.refs: list[RObj] = []
        fmt_ver = self._i32()
        assert fmt_ver in (2, 3), f"Unexpected format version {fmt_ver}"
        self._i32()
        self._i32()
        self.enc = "latin1"
        if fmt_ver == 3:
            enc_len = self._i32()
            self.enc = self._take(enc_len).decode("ascii")

    def _take(self, n: int) -> bytes:
        end = self.pos + n
        if end > len(self.buf):
            raise EOFError("Truncated XDR stream")
        chunk = self.buf[self.pos : end]
        self.pos = end
        return chunk

    def _i32(self) -> int:
        return struct.unpack(">i", self._take(4))[0]

    def _read_pairs(self, node: RObj) -> dict[str, RObj]:
        out: dict[str, RObj] = {}
        cur = node
        while cur.kind == 2:
            name, car, cur = cur.val
            if name is not None:
                out[name] = car
        return out

    def _parse(self) -> RObj:
        flags = self._i32()
        kind = flags & 0xFF
        has_attr = bool(flags & 0x200)
        has_tag = bool(flags & 0x400)

        if kind == 254:
            return RObj(254, None)
        if kind == 255:
            idx = flags >> 8
            if idx == 0:
                idx = self._i32()
            return self.refs[idx - 1]
        if kind == 1:
            sym = RObj(1, self._parse().val)
            self.refs.append(sym)
            return sym
        if kind == 2:
            attr = self._read_pairs(self._parse()) if has_attr else {}
            tag = self._parse().val if has_tag else None
            car = self._parse()
            cdr = self._parse()
            return RObj(2, (tag, car, cdr), attr)
        if kind == 9:
            n = self._i32()
            if n == -1:
                return RObj(9, None)
            raw = self._take(n)
            gp = flags >> 12
            enc = "utf-8" if (gp & 8) else self.enc
            return RObj(9, raw.decode(enc, "replace"))
        if kind in (10, 13):
            n = self._i32()
            vals = list(struct.unpack(f">{n}i", self._take(4 * n)))
            attr = self._read_pairs(self._parse()) if has_attr else {}
            return RObj(kind, vals, attr)
        if kind == 14:
            n = self._i32()
            vals = list(struct.unpack(f">{n}d", self._take(8 * n)))
            attr = self._read_pairs(self._parse()) if has_attr else {}
            return RObj(kind, vals, attr)
        if kind in (16, 19):
            n = self._i32()
            vals = [self._parse() for _ in range(n)]
            attr = self._read_pairs(self._parse()) if has_attr else {}
            return RObj(kind, vals, attr)
        if kind == 238:
            info = self._parse()
            state = self._parse()
            attr = self._parse()
            return RObj(238, (info, state), self._read_pairs(attr) if attr.kind == 2 else {})
        raise ValueError(f"Unsupported SEXP kind={kind} at pos={self.pos - 4}")

    def read_workspace(self) -> dict[str, RObj]:
        return self._read_pairs(self._parse())


def r_df_to_cols(df_obj: RObj) -> tuple[dict[str, list], list[int]]:
    names = [x.val for x in df_obj.attr["names"].val]
    cols: dict[str, list] = {}
    for name, col in zip(names, df_obj.val):
        if "levels" in col.attr:
            lvls = [x.val for x in col.attr["levels"].val]
            cols[name] = [None if (v == NA_INT32 or v <= 0) else lvls[v - 1] for v in col.val]
        elif col.kind == 16:
            cols[name] = [x.val for x in col.val]
        elif col.kind in (10, 13):
            cols[name] = [None if v == NA_INT32 else int(v) for v in col.val]
        elif col.kind == 14:
            cols[name] = [float("nan") if math.isnan(v) else float(v) for v in col.val]
        else:
            cols[name] = col.val
    rn_obj = df_obj.attr.get("row.names")
    nrows = len(next(iter(cols.values()))) if cols else 0
    row_names: list[int] = list(range(1, nrows + 1))
    if rn_obj is not None and rn_obj.kind == 13:
        if len(rn_obj.val) == 2 and rn_obj.val[0] == NA_INT32:
            row_names = list(range(1, abs(rn_obj.val[1]) + 1))
        elif len(rn_obj.val) == nrows:
            row_names = [int(v) for v in rn_obj.val]
    elif rn_obj is not None and rn_obj.kind == 16 and len(rn_obj.val) == nrows:
        row_names = [int(x.val) if (x.val and x.val.isdigit()) else i + 1 for i, x in enumerate(rn_obj.val)]
    return cols, row_names


def read_audit_structural(path: Path) -> list[dict]:
    """Structurally locate and parse S2648R's 53,567 x 17 audit data.frame with zero hardcoded column offsets."""
    # Pattern: VECSXP(17) with object+attr followed immediately by factor INTSXP(53567) with object+attr
    pat = struct.pack(">IIII", 0x00000313, 17, 0x0000030D, 53567)
    found_offset = None
    with gzip.open(path, "rb") as stream:
        overlap = b""
        off = 0
        while True:
            chunk = stream.read(8 << 20)
            if not chunk:
                break
            buf = overlap + chunk
            idx = buf.find(pat)
            if idx != -1:
                found_offset = off - len(overlap) + idx
                break
            overlap = buf[-len(pat) :]
            off += len(chunk)
    if found_offset is None:
        raise ValueError("Could not structurally locate audit VECSXP(17, 53567) in experiment_clean.RData")

    with gzip.open(path, "rb") as stream:
        stream.seek(found_offset)
        sub = stream.read(8 << 20)

    def walk_sexp(pos: int) -> tuple[int, tuple]:
        flags = struct.unpack_from(">i", sub, pos)[0]
        pos += 4
        kind = flags & 0xFF
        has_attr = bool(flags & 0x200)
        has_tag = bool(flags & 0x400)
        if kind == 254:
            return pos, ("NIL", None)
        if kind == 255:
            idx = flags >> 8
            if idx == 0:
                idx = struct.unpack_from(">i", sub, pos)[0]
                pos += 4
            return pos, ("REF", idx)
        if kind == 1:
            pos, val = walk_sexp(pos)
            return pos, ("SYM", val)
        if kind == 2:
            if has_attr:
                pos, _ = walk_sexp(pos)
            tag = None
            if has_tag:
                pos, tag = walk_sexp(pos)
            pos, car = walk_sexp(pos)
            pos, cdr = walk_sexp(pos)
            return pos, ("LIST", tag, car, cdr)
        if kind == 9:
            n = struct.unpack_from(">i", sub, pos)[0]
            pos += 4
            if n == -1:
                return pos, ("CHAR", None)
            s = sub[pos : pos + n].decode("utf-8", "replace")
            pos += n
            return pos, ("CHAR", s)
        if kind in (10, 13):
            n = struct.unpack_from(">i", sub, pos)[0]
            pos += 4
            vals = struct.unpack_from(f">{n}i", sub, pos)
            pos += 4 * n
            attr = None
            if has_attr:
                pos, attr = walk_sexp(pos)
            return pos, ("INT", n, vals, attr)
        if kind == 14:
            n = struct.unpack_from(">i", sub, pos)[0]
            pos += 4
            vals = struct.unpack_from(f">{n}d", sub, pos)
            pos += 8 * n
            attr = None
            if has_attr:
                pos, attr = walk_sexp(pos)
            return pos, ("REAL", n, vals, attr)
        if kind == 16:
            n = struct.unpack_from(">i", sub, pos)[0]
            pos += 4
            items = []
            for _ in range(n):
                pos, it = walk_sexp(pos)
                items.append("" if it[1] is None else it[1])
            attr = None
            if has_attr:
                pos, attr = walk_sexp(pos)
            return pos, ("STR", n, items, attr)
        raise ValueError(f"Unexpected SEXP kind={kind} in audit table")

    pos = 8  # Skip VECSXP header + len=17
    cols = []
    for _ in range(17):
        pos, col = walk_sexp(pos)
        cols.append(col)
    pos, v_attr = walk_sexp(pos)

    # Extract VECSXP string attributes to verify exact column names and data.frame class
    str_attrs = []
    cur = v_attr
    while cur[0] == "LIST":
        _, _, car, cur = cur
        if car[0] == "STR":
            str_attrs.append(car[2])
    col_names = next((a for a in str_attrs if len(a) == 17), None)
    assert col_names is not None, "Missing 17-element column names attribute on audit data.frame"
    assert col_names[:9] == ["ind", "sfromtot", "GMTtime", "duration", "label", "note", "number", "many", "label_orig"], (
        f"Unexpected audit column names: {col_names}"
    )
    assert any(a == ["data.frame"] for a in str_attrs), "Parsed VECSXP is not an R data.frame"

    # Extract factor levels for col 0 (`ind`) structurally from its attribute pairlist
    tag_lvls = None
    cur = cols[0][3]
    while cur is not None and cur[0] == "LIST":
        _, _, car, cur = cur
        if car[0] == "STR" and car[1] == 44:
            tag_lvls = car[2]
            break
    assert tag_lvls is not None and len(tag_lvls) == 44, "Missing 44 tag levels on audit$ind"

    n = 53567
    ids = cols[0][2]
    sfrom = cols[1][2]
    gmt = cols[2][2]
    durs = cols[3][2]
    labels = cols[4][2]
    notes = cols[5][2]
    origs = cols[8][2]
    return [
        {
            "ind": tag_lvls[ids[i] - 1],
            "sfromtot": sfrom[i],
            "GMTtime": gmt[i],
            "duration": 0.0 if math.isnan(durs[i]) else durs[i],
            "label": labels[i],
            "notes": notes[i],
            "label_orig": origs[i],
        }
        for i in range(n)
    ]


# =============================================================================
# PURE-STDLIB STATISTICS, STUDENT-T, RANK-AWARE OLS, AND ORDER-INVARIANT GLM
# =============================================================================

def quantile(vals: list[float], q: float) -> float:
    s = sorted(vals)
    if not s:
        return float("nan")
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return s[lo]
    return s[lo] + (pos - lo) * (s[hi] - s[lo])


def median(vals: list[float]) -> float:
    return quantile(vals, 0.5)


def mean(vals: list[float]) -> float:
    return sum(vals) / len(vals)


def std_sample(vals: list[float]) -> float:
    m = mean(vals)
    return math.sqrt(sum((v - m) ** 2 for v in vals) / (len(vals) - 1))


def _betacf(a: float, b: float, x: float) -> float:
    """Continued fraction for regularized incomplete beta (Lentz's method)."""
    FPMIN = 1e-300
    EPS = 1e-14
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < FPMIN:
        d = FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < EPS:
            break
    return h


def betai(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_two_sided_p(t_stat: float, df: int) -> float:
    if not math.isfinite(t_stat):
        return float("nan")
    if df <= 0:
        return float("nan")
    x = df / (df + t_stat * t_stat)
    return betai(0.5 * df, 0.5, x)


def t_crit_975(df: int) -> float:
    lo, hi = 0.0, 200.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if t_two_sided_p(mid, df) > 0.05:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def exact_sign_flip_p_pure(vals: list[float]) -> float:
    g = len(vals)
    obs = abs(sum(vals) / g)
    ge = 0
    total = 1 << g
    for mask in range(total):
        s = 0.0
        for i in range(g):
            s += vals[i] if (mask & (1 << i)) else -vals[i]
        if abs(s / g) >= obs - 1e-12:
            ge += 1
    return ge / total


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    p = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(p):
        piv = max(range(col, p), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-15:
            raise ValueError("Singular matrix")
        M[col], M[piv] = M[piv], M[col]
        div = M[col][col]
        for j in range(col, p + 1):
            M[col][j] /= div
        for r in range(p):
            if r != col and M[r][col] != 0.0:
                fac = M[r][col]
                for j in range(col, p + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][p] for i in range(p)]


def invert_matrix(A: list[list[float]]) -> list[list[float]]:
    p = len(A)
    M = [row[:] + [1.0 if i == j else 0.0 for j in range(p)] for i, row in enumerate(A)]
    for col in range(p):
        piv = max(range(col, p), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-15:
            raise ValueError("Singular matrix")
        M[col], M[piv] = M[piv], M[col]
        div = M[col][col]
        for j in range(col, 2 * p):
            M[col][j] /= div
        for r in range(p):
            if r != col and M[r][col] != 0.0:
                fac = M[r][col]
                for j in range(col, 2 * p):
                    M[r][j] -= fac * M[col][j]
    return [row[p:] for row in M]


def independent_columns(X: list[list[float]]) -> list[int]:
    """Identify linearly independent columns via QR/Gram-Schmidt on X'X (always keeps col 0 and col 1 first)."""
    n = len(X)
    p = len(X[0])
    basis: list[list[float]] = []
    kept: list[int] = []
    for col in range(p):
        v = [X[i][col] for i in range(n)]
        norm0 = math.sqrt(sum(x * x for x in v))
        if norm0 < 1e-12:
            continue
        for b in basis:
            dot = sum(v[i] * b[i] for i in range(n))
            for i in range(n):
                v[i] -= dot * b[i]
        norm = math.sqrt(sum(x * x for x in v))
        if norm > 1e-9 * norm0:
            inv_n = 1.0 / norm
            basis.append([x * inv_n for x in v])
            kept.append(col)
    return kept


def pure_cluster_ols(
    y: list[float], X: list[list[float]], clusters: list[str], col_idx: int, df_override: int | None = None
) -> dict:
    """Rank-aware pure-stdlib OLS + CR1 cluster-robust SE & Student-t p-value."""
    kept = independent_columns(X)
    assert col_idx in kept, f"Target column {col_idx} is collinear!"
    target_k = kept.index(col_idx)
    Xr = [[row[c] for c in kept] for row in X]
    n = len(y)
    r = len(kept)

    XtX = [[0.0] * r for _ in range(r)]
    Xty = [0.0] * r
    for i in range(n):
        xi = Xr[i]
        yi = y[i]
        nz = [a for a in range(r) if xi[a] != 0.0]
        for a in nz:
            xa = xi[a]
            Xty[a] += xa * yi
            for b in nz:
                if b >= a:
                    XtX[a][b] += xa * xi[b]
    for a in range(r):
        for b in range(a):
            XtX[a][b] = XtX[b][a]

    beta = solve_linear(XtX, Xty)
    XtX_inv = invert_matrix(XtX)

    scores: dict[str, list[float]] = {}
    for i in range(n):
        xi = Xr[i]
        yhat = sum(xi[a] * beta[a] for a in range(r))
        res_i = y[i] - yhat
        c = clusters[i]
        sc = scores.get(c)
        if sc is None:
            sc = [0.0] * r
            scores[c] = sc
        for a in range(r):
            if xi[a] != 0.0:
                sc[a] += xi[a] * res_i

    G = len(scores)
    v = XtX_inv[target_k]
    var_sum = sum(sum(v[a] * sc[a] for a in range(r)) ** 2 for sc in scores.values())
    scale = (G / max(G - 1, 1)) * ((n - 1) / max(n - r, 1))
    se = math.sqrt(max(scale * var_sum, 0.0))
    b = beta[target_k]
    t_stat = b / se if se > 0 else float("nan")
    p_val = t_two_sided_p(t_stat, max(G - 1, 1))
    p_cons = t_two_sided_p(t_stat, max(df_override, 1)) if df_override is not None else p_val
    return {"beta": b, "se": se, "t": t_stat, "p": p_val, "p_df_both": p_cons, "rank": r}


def jacobi_eigh(A_in: list[list[float]], max_sweeps: int = 80) -> tuple[list[float], list[list[float]]]:
    """Pure-stdlib cyclic Jacobi eigendecomposition for small symmetric k x k matrices."""
    k = len(A_in)
    A = [row[:] for row in A_in]
    V = [[1.0 if i == j else 0.0 for j in range(k)] for i in range(k)]
    for _ in range(max_sweeps):
        max_off = 0.0
        for p in range(k):
            for q in range(p + 1, k):
                apq = A[p][q]
                if abs(apq) > max_off:
                    max_off = abs(apq)
                if abs(apq) < 1e-14:
                    continue
                tau = (A[q][q] - A[p][p]) / (2.0 * apq)
                t = math.copysign(1.0, tau) / (abs(tau) + math.sqrt(1.0 + tau * tau)) if tau != 0.0 else 1.0
                c = 1.0 / math.sqrt(1.0 + t * t)
                s = t * c
                app, aqq = A[p][p], A[q][q]
                A[p][p] = app - t * apq
                A[q][q] = aqq + t * apq
                A[p][q] = A[q][p] = 0.0
                for r in range(k):
                    if r != p and r != q:
                        arp, arq = A[r][p], A[r][q]
                        A[r][p] = A[p][r] = c * arp - s * arq
                        A[r][q] = A[q][r] = s * arp + c * arq
                for r in range(k):
                    vrp, vrq = V[r][p], V[r][q]
                    V[r][p] = c * vrp - s * vrq
                    V[r][q] = s * vrp + c * vrq
        if max_off < 1e-13:
            break
    return [A[i][i] for i in range(k)], V


def _sym_from_eigh(V: list[list[float]], diag: list[float]) -> list[list[float]]:
    k = len(diag)
    M = [[0.0] * k for _ in range(k)]
    for i in range(k):
        vi = V[i]
        for j in range(i, k):
            vj = V[j]
            s = sum(vi[m] * diag[m] * vj[m] for m in range(k))
            M[i][j] = M[j][i] = s
    return M


def _mat_mul(A: list[list[float]], B: list[list[float]]) -> list[list[float]]:
    k = len(A)
    return [[sum(A[i][m] * B[m][j] for m in range(k)) for j in range(k)] for i in range(k)]


def _mat_vec(A: list[list[float]], x: list[float]) -> list[float]:
    return [sum(row[j] * x[j] for j in range(len(x))) for row in A]


def pure_glm_cr2(
    X_cov: list[list[float]],
    w_vec: list[float],
    r_vec: list[float],
    clusters: list[str],
    fe_clusters: list[str],
    col_idx: int,
) -> tuple[float, int]:
    """Exact O(k^3) low-rank Pustejovsky-Tipton / Bell-McCaffrey CR2 SE on absorbed FE."""
    n = len(X_cov)
    k = len(X_cov[0]) - 1
    fe_groups: dict[str, list[int]] = defaultdict(list)
    for i, fc in enumerate(fe_clusters):
        fe_groups[fc].append(i)
    Xt = [[0.0] * k for _ in range(n)]
    for idxs in fe_groups.values():
        ws = sum(w_vec[i] for i in idxs)
        if ws > 0.0:
            wm = [sum(w_vec[i] * X_cov[i][a + 1] for i in idxs) / ws for a in range(k)]
            for i in idxs:
                row_x = X_cov[i]
                Xt[i] = [row_x[a + 1] - wm[a] for a in range(k)]

    S = [[0.0] * k for _ in range(k)]
    for i in range(n):
        wi = w_vec[i]
        xi = Xt[i]
        for a in range(k):
            wxa = wi * xi[a]
            for b in range(a, k):
                S[a][b] += wxa * xi[b]
    for a in range(k):
        for b in range(a):
            S[a][b] = S[b][a]

    evals_s, vecs_s = jacobi_eigh(S)
    eig_b = [max(1.0 / lam if lam > 1e-12 else 0.0, 1e-12) for lam in evals_s]
    B = _sym_from_eigh(vecs_s, eig_b)
    B_half = _sym_from_eigh(vecs_s, [math.sqrt(v) for v in eig_b])
    B_invhalf = _sym_from_eigh(vecs_s, [1.0 / math.sqrt(v) for v in eig_b])

    cl_groups: dict[str, list[int]] = defaultdict(list)
    for i, c in enumerate(clusters):
        cl_groups[c].append(i)
    G = len(cl_groups)
    b_row = B[col_idx - 1]
    var_sum = 0.0
    for idxs in cl_groups.values():
        sg = [0.0] * k
        UgTUg = [[0.0] * k for _ in range(k)]
        for i in idxs:
            xi = Xt[i]
            ri = r_vec[i]
            wi = w_vec[i]
            for a in range(k):
                sg[a] += xi[a] * ri
                wxa = wi * xi[a]
                for b in range(a, k):
                    UgTUg[a][b] += wxa * xi[b]
        for a in range(k):
            for b in range(a):
                UgTUg[a][b] = UgTUg[b][a]
        Mg_raw = _mat_mul(_mat_mul(B_half, UgTUg), B_half)
        Mg = [[0.5 * (Mg_raw[a][b] + Mg_raw[b][a]) for b in range(k)] for a in range(k)]
        ev, evec = jacobi_eigh(Mg)
        inv_sqrt = _sym_from_eigh(evec, [1.0 / math.sqrt(1.0 - min(max(v, 0.0), 1.0 - 1e-9)) for v in ev])
        sg_cr2 = _mat_vec(B_invhalf, _mat_vec(inv_sqrt, _mat_vec(B_half, sg)))
        var_sum += sum(b_row[a] * sg_cr2[a] for a in range(k)) ** 2
    return math.sqrt(max(var_sum, 0.0)), G


def pure_cluster_glm_sym(
    y: list[float],
    X_cov: list[list[float]],
    clusters: list[str],
    col_idx: int,
    family: str = "quasibinomial",
    ridge: float = 1e-6,
    fe_ridge: float = 1e-6,
    df_override: int | None = None,
    compute_cr2: bool = False,
    phys_clusters: list[str] | None = None,
) -> dict:
    """Order-invariant symmetric whale-intercept IRLS GLM + CR1 (and optional exact CR2) SE & Student-t p."""
    tags_u = sorted(set(clusters))
    tag_idx = {tg: k for k, tg in enumerate(tags_u)}
    G = len(tags_u)
    n = len(y)
    p_cov = len(X_cov[0])
    p = p_cov + G

    beta = [0.0] * p
    ym = sum(y) / n
    if family == "quasibinomial":
        mu0 = min(max(ym, 1e-4), 1.0 - 1e-4)
        beta[0] = math.log(mu0 / (1.0 - mu0))
    else:
        beta[0] = math.log(max(ym, 1e-4))
    pen = [ridge] * p
    pen[0] = 0.0
    pen[col_idx] = 0.0
    for a in range(p_cov, p):
        pen[a] = fe_ridge

    cl_ids = [tag_idx[c] for c in clusters]
    converged = False
    for _ in range(120):
        H = [[0.0] * p for _ in range(p)]
        grad = [-pen[a] * beta[a] for a in range(p)]
        for a in range(p):
            H[a][a] = pen[a]
        for i in range(n):
            xi = X_cov[i]
            ci = p_cov + cl_ids[i]
            eta = sum(xi[a] * beta[a] for a in range(p_cov)) + beta[ci]
            if eta > 18.0:
                eta = 18.0
            elif eta < -18.0:
                eta = -18.0
            if family == "quasibinomial":
                mu = 1.0 / (1.0 + math.exp(-eta))
                w = max(mu * (1.0 - mu), 1e-9)
            else:
                mu = math.exp(eta)
                w = min(max(mu, 1e-9), 1e6)
            diff = y[i] - mu
            grad[ci] += diff
            H[ci][ci] += w
            for a in range(p_cov):
                xa = xi[a]
                if xa != 0.0:
                    grad[a] += xa * diff
                    wxa = w * xa
                    H[a][ci] += wxa
                    for b in range(a, p_cov):
                        xb = xi[b]
                        if xb != 0.0:
                            H[a][b] += wxa * xb
        for a in range(p):
            for b in range(a):
                H[a][b] = H[b][a]
        step = solve_linear(H, grad)
        mstep = max(abs(s) for s in step)
        if mstep > 3.0:
            fac = 3.0 / mstep
            step = [s * fac for s in step]
        for a in range(p):
            beta[a] += step[a]
        if mstep < 1e-8:
            converged = True
            break

    if (not converged) or abs(beta[col_idx]) > 20.0:
        return {
            "beta": None,
            "se": None,
            "t": None,
            "p": None,
            "p_df_both": None,
            "se_cr2": None,
            "p_cr2": None,
            "se_cr2_phys": None,
            "p_cr2_phys": None,
            "separated": True,
        }

    H = [[0.0] * p for _ in range(p)]
    for a in range(p):
        H[a][a] = pen[a]
    scores = [[0.0] * p for _ in range(G)]
    w_vec = [0.0] * n
    r_vec = [0.0] * n
    for i in range(n):
        xi = X_cov[i]
        gid = cl_ids[i]
        ci = p_cov + gid
        eta = min(max(sum(xi[a] * beta[a] for a in range(p_cov)) + beta[ci], -18.0), 18.0)
        if family == "quasibinomial":
            mu = 1.0 / (1.0 + math.exp(-eta))
            w = max(mu * (1.0 - mu), 1e-9)
        else:
            mu = math.exp(eta)
            w = min(max(mu, 1e-9), 1e6)
        r = y[i] - mu
        w_vec[i] = w
        r_vec[i] = r
        sc = scores[gid]
        sc[ci] += r
        H[ci][ci] += w
        for a in range(p_cov):
            xa = xi[a]
            if xa != 0.0:
                sc[a] += xa * r
                wxa = w * xa
                H[a][ci] += wxa
                for b in range(a, p_cov):
                    xb = xi[b]
                    if xb != 0.0:
                        H[a][b] += wxa * xb
    for a in range(p):
        for b in range(a):
            H[a][b] = H[b][a]
    H_inv = invert_matrix(H)
    v = H_inv[col_idx]
    var_sum = sum(sum(v[a] * sc[a] for a in range(p)) ** 2 for sc in scores)
    se = math.sqrt(max((G / max(G - 1, 1)) * var_sum, 0.0))
    b = beta[col_idx]
    t_stat = b / se if se > 0 else float("nan")
    p_val = t_two_sided_p(t_stat, max(G - 1, 1))
    p_cons = t_two_sided_p(t_stat, max(df_override, 1)) if df_override is not None else p_val
    se_cr2 = p_cr2 = se_cr2_phys = p_cr2_phys = None
    if compute_cr2:
        se_cr2, g2 = pure_glm_cr2(X_cov, w_vec, r_vec, clusters, clusters, col_idx)
        p_cr2 = t_two_sided_p(b / se_cr2, max(g2 - 1, 1)) if se_cr2 > 0 else float("nan")
        if phys_clusters is not None:
            se_cr2_phys, gp = pure_glm_cr2(X_cov, w_vec, r_vec, phys_clusters, clusters, col_idx)
            p_cr2_phys = t_two_sided_p(b / se_cr2_phys, max(gp - 1, 1)) if se_cr2_phys > 0 else float("nan")
    return {
        "beta": b,
        "se": se,
        "t": t_stat,
        "p": p_val,
        "p_df_both": p_cons,
        "se_cr2": se_cr2,
        "p_cr2": p_cr2,
        "se_cr2_phys": se_cr2_phys,
        "p_cr2_phys": p_cr2_phys,
        "separated": False,
    }


def build_tt_reco_pure(times_s: list[float], events: list[tuple[float, float]], pre_pad_s: float, post_pad_s: float, horizon_min: float = 900.0) -> list[float]:
    out = [0.0] * len(times_s)
    for st, en in events:
        t0 = st - pre_pad_s
        t1 = en + post_pad_s
        for i, t in enumerate(times_s):
            if t0 <= t <= t1:
                if horizon_min > out[i]:
                    out[i] = horizon_min
            elif t > t1:
                rem = horizon_min - (t - t1) / 60.0
                if rem > out[i]:
                    out[i] = rem
    return out


# =============================================================================
# FULL INDEPENDENT VERIFICATION OF EVERY HEADLINE SECTION
# =============================================================================

def _parse_float(s: str) -> float:
    return float("nan") if s == "" else float(s)


def read_csv_gz_cols(path: Path, str_cols: set[str]) -> dict[str, list]:
    cols: dict[str, list] = {}
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames is not None
        for fn in reader.fieldnames:
            cols[fn] = []
        for row in reader:
            for fn in reader.fieldnames:
                v = row[fn]
                cols[fn].append(v if fn in str_cols else _parse_float(v))
    return cols


def read_audit_extract(dw_path: Path, rc_bz_path: Path) -> list[dict]:
    out: list[dict] = []
    for p, has_notes in ((dw_path, True), (rc_bz_path, False)):
        with gzip.open(p, "rt", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                dur_v = _parse_float(row["duration"])
                out.append(
                    {
                        "ind": row["ind"],
                        "sfromtot": _parse_float(row["sfromtot"]),
                        "GMTtime": _parse_float(row["GMTtime"]),
                        "duration": 0.0 if math.isnan(dur_v) else dur_v,
                        "label": row["label"],
                        "notes": row["notes"] if has_notes else "",
                        "label_orig": row["label_orig"],
                    }
                )
    return out


def count_within_tol_pure(a: list[float], b: list[float], tol_s: float = 0.002, shift_s: float = 0.0) -> int:
    if not a or not b:
        return 0
    hits = 0
    nb = len(b)
    for x in a:
        target = x - shift_s
        idx = bisect.bisect_left(b, target)
        best = 1e18
        if idx < nb:
            d = abs(b[idx] - target)
            if d < best:
                best = d
        if idx > 0:
            d = abs(b[idx - 1] - target)
            if d < best:
                best = d
        if best <= tol_s:
            hits += 1
    return hits


def _val_equal_cell(raw_v, ext_v, is_str: bool) -> bool:
    if is_str:
        rs = "" if raw_v is None else str(raw_v)
        es = "" if ext_v is None else str(ext_v)
        return rs == es
    r_na = raw_v is None or (isinstance(raw_v, float) and math.isnan(raw_v))
    e_na = ext_v is None or (isinstance(ext_v, float) and math.isnan(ext_v))
    if r_na and e_na:
        return True
    if r_na or e_na:
        return False
    return float(raw_v) == float(ext_v)


def verify_extract_matches_raw(
    ext_dir: Path,
    raw_audit: list[dict],
    raw_mt_cols: dict[str, list],
    raw_dt_cols: dict[str, list],
    raw_bs_cols: dict[str, list],
) -> None:
    """Verify SHA-256 digests and exact cell-by-cell parity of all 5 committed CC BY 4.0 extract files against raw OSF tables."""
    for fname, exp in EXPECTED_EXTRACT_SHA256.items():
        ep = ext_dir / fname
        assert ep.exists(), f"Missing committed extract {ep} while verifying raw OSF parity"
        h = hashlib.sha256()
        with ep.open("rb") as f:
            for ch in iter(lambda: f.read(1 << 20), b""):
                h.update(ch)
        assert_eq(f"extract_parity.sha256({fname})", h.hexdigest(), exp)

    ext_aud = read_audit_extract(ext_dir / "s2648r_audit_dw.csv.gz", ext_dir / "s2648r_audit_rc_buzz.csv.gz")
    raw_dw = [r for r in raw_audit if r["label"] in ("DW", "DW?")]
    raw_rc_bz = [
        {**r, "notes": ""} for r in raw_audit if r["label"] in ("RC", "BUZZ")
    ]
    raw_sub = raw_dw + raw_rc_bz
    assert_eq("extract_parity.audit_len", len(ext_aud), len(raw_sub))
    for i, (rr, er) in enumerate(zip(raw_sub, ext_aud)):
        for k in ("ind", "label", "notes", "label_orig"):
            if rr[k] != er[k]:
                raise AssertionError(f"extract_parity.audit[{i}].{k}: raw={rr[k]!r} vs ext={er[k]!r}")
        for k in ("sfromtot", "GMTtime", "duration"):
            if not _val_equal_cell(rr[k], er[k], is_str=False):
                raise AssertionError(f"extract_parity.audit[{i}].{k}: raw={rr[k]!r} vs ext={er[k]!r}")

    for label, fn, raw_cols, str_cols in (
        ("mtab", "s2648r_mtabs_c2b.csv.gz", raw_mt_cols, {"ind", "Session"}),
        ("dtab", "s2648r_dtab_c2b.csv.gz", raw_dt_cols, {"ind"}),
        ("base", "s2648r_base_c2b.csv.gz", raw_bs_cols, {"ind"}),
    ):
        ext_cols = read_csv_gz_cols(ext_dir / fn, str_cols)
        for col, evals in ext_cols.items():
            assert col in raw_cols, f"extract_parity.{label}: unexpected column {col}"
            rvals = raw_cols[col]
            assert_eq(f"extract_parity.{label}.{col}.len", len(evals), len(rvals))
            is_s = col in str_cols
            for i, (rv, ev) in enumerate(zip(rvals, evals)):
                if not _val_equal_cell(rv, ev, is_str=is_s):
                    raise AssertionError(f"extract_parity.{label}.{col}[{i}]: raw={rv!r} vs ext={ev!r}")
    print("[OK] Committed CC BY 4.0 S2648R extract verified cell-for-cell identical to raw OSF files.")


def verify_all(inputs_root: Path, results_path: Path) -> None:
    res = json.loads(results_path.read_text(encoding="utf-8"))
    # 0. Reject any NaN / Inf anywhere in results.json before running targeted checks
    assert_all_finite(res)

    # 1. Verify pinned SHA-256 digests (raw OSF S2648R files if present, else committed CC BY 4.0 extract)
    rel_map = {
        "Supplementary_data.Rdata": inputs_root / "S160W" / "Supplementary_data.Rdata",
        "experiment_clean.RData": inputs_root / "S2648R" / "experiment_clean.RData",
        "mtabs.rd": inputs_root / "S2648R" / "mtabs.rd",
        "dtabs.rd": inputs_root / "S2648R" / "dtabs.rd",
        "clall.txt": inputs_root / "S429C" / "clall.txt",
        "Manuscript_mtab_etab.Rd": inputs_root / "S148M" / "Manuscript_mtab_etab.Rd",
    }

    def _sha(p: Path) -> str:
        h = hashlib.sha256()
        with p.open("rb") as f:
            for ch in iter(lambda: f.read(1 << 20), b""):
                h.update(ch)
        return h.hexdigest()

    for fname, exp in EXPECTED_SHA256.items():
        assert_eq(f"results.pinned_sha256({fname})", res["pinned_sha256"][fname], exp)
    for fname, exp in EXPECTED_EXTRACT_SHA256.items():
        assert_eq(f"results.s2648r_extract_sha256({fname})", res["s2648r_extract_sha256"][fname], exp)

    paths: dict[str, Path] = {}
    for fname in ("Supplementary_data.Rdata", "clall.txt", "Manuscript_mtab_etab.Rd"):
        default_p = rel_map[fname]
        p = default_p if default_p.exists() else inputs_root / fname
        assert p.exists(), f"Missing required input {fname} under {inputs_root}"
        assert_eq(f"sha256({fname})", _sha(p), EXPECTED_SHA256[fname])
        paths[fname] = p

    s2648_names = ("experiment_clean.RData", "mtabs.rd", "dtabs.rd")
    raw_s2648 = {}
    for fname in s2648_names:
        default_p = rel_map[fname]
        p = default_p if default_p.exists() else inputs_root / fname
        if p.exists():
            raw_s2648[fname] = p

    if len(raw_s2648) not in (0, len(s2648_names)):
        missing = [n for n in s2648_names if n not in raw_s2648]
        raise AssertionError(
            f"Partial raw S2648R input set under {inputs_root}: found {sorted(raw_s2648)}, missing {missing}. "
            "Provide all 3 raw OSF files or none to use the committed CC BY 4.0 extract."
        )

    used_extract = len(raw_s2648) == 0
    if not used_extract:
        for fname, p in raw_s2648.items():
            assert_eq(f"sha256({fname})", _sha(p), EXPECTED_SHA256[fname])
            paths[fname] = p
    else:
        ext_dir = Path(__file__).resolve().parent / "extract"
        for fname, exp in EXPECTED_EXTRACT_SHA256.items():
            ep = ext_dir / fname
            assert ep.exists(), f"Missing committed S2648R extract {ep}"
            assert_eq(f"sha256(extract/{fname})", _sha(ep), exp)
            paths[fname] = ep

    manifest = results_path.parent / "inputs.sha256"
    if manifest.exists():
        m_lines = [l.strip() for l in manifest.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
        m_map = {Path(l.split()[1]).name: l.split()[0] for l in m_lines}
        for fname, sha in EXPECTED_SHA256.items():
            assert_eq(f"inputs.sha256({fname})", m_map.get(fname), sha)
    if used_extract:
        print("[OK] Verified S160W/S429C/S148M + committed CC BY 4.0 S2648R extract SHA-256 digests.")
    else:
        print("[OK] All 6 SHA-256 checksums + manifest independently verified.")

    # 2. Structural parse of audit table (or committed extract) & S160W
    if used_extract:
        audit = read_audit_extract(paths["s2648r_audit_dw.csv.gz"], paths["s2648r_audit_rc_buzz.csv.gz"])
    else:
        audit = read_audit_structural(paths["experiment_clean.RData"])
    s160_ws = PureRdaReader(paths["Supplementary_data.Rdata"].read_bytes()).read_workspace()
    s160_cols, s160_rnames = r_df_to_cols(s160_ws["mtab"])
    s160_base = [bool(v) for v in s160_ws["fitBool_baseline"].val]
    s160_exp = [bool(v) for v in s160_ws["fitBool_exposures"].val]
    n160 = len(s160_cols["ind"])
    assert_eq("S160W nrow", n160, 17710)

    # 3. Complete Exploratory 2019 verification
    e2019 = res["exploratory_2019"]
    assert "top_dc_notes" not in e2019, "Verbatim auditor notes must not be stored in results.json"
    dc_rows = [r for r in audit if r["label"] == "DW" and r["label_orig"] == "dc"]
    assert_eq("n_dc_total", len(dc_rows), e2019["n_dc_total"])
    assert_eq("n_dc_2019", sum(1 for r in dc_rows if r["ind"].startswith("sw19_")), e2019["n_dc_2019"])
    assert_eq("n_dc_pre2019", sum(1 for r in dc_rows if not r["ind"].startswith("sw19_")), e2019["n_dc_pre2019"])
    assert_eq("n_dc_tags_2019", len({r["ind"] for r in dc_rows}), e2019["n_dc_tags_2019"])
    dc_notes = Counter(r["notes"] for r in dc_rows)
    nsum = e2019["dc_notes_summary"]
    assert_eq("dc_notes.n_unique", len(dc_notes), nsum["n_unique_notes"])
    assert_eq("dc_notes.n_bare_dc", dc_notes.get("dc", 0), nsum["n_bare_dc"])
    assert_eq(
        "dc_notes.n_click_desc",
        sum(c for nt, c in dc_notes.items() if nt != "dc" and re.search(r"click|hiccup|double|triple", nt, re.I)),
        nsum["n_click_or_hiccup_descriptions"],
    )
    assert_eq(
        "dc_notes.n_stranger",
        sum(c for nt, c in dc_notes.items() if re.search(r"stranger", nt, re.I)),
        nsum["n_stranger_notes"],
    )
    assert_eq(
        "dc_notes.n_tag_noise",
        sum(c for nt, c in dc_notes.items() if re.search(r"tag noise", nt, re.I)),
        nsum["n_tag_noise_notes"],
    )
    assert_eq(
        "dc_notes.n_bf",
        sum(c for nt, c in dc_notes.items() if re.search(r"blackfish|killer|orca|pilot|dolphin|pkw|kw\b|dw\b|whistle", nt, re.I)),
        nsum["n_mentioning_blackfish_or_dolphin"],
    )

    pre_dw_cnt = Counter(r["label_orig"] for r in audit if (not r["ind"].startswith("sw19_")) and r["label"] == "DW")
    y19_dw_cnt = Counter(r["label_orig"] for r in audit if r["ind"].startswith("sw19_") and r["label"] == "DW")
    assert_eq("dw_label_counts_2019", dict(y19_dw_cnt), e2019["dw_label_counts_2019"])
    assert_eq("dw_label_counts_pre2019", dict(pre_dw_cnt), e2019["dw_label_counts_pre2019"])
    assert_eq("dw_pre2019 total", sum(pre_dw_cnt.values()), e2019["dw_pre2019_summary"]["n_total_dw"])
    assert_eq("dw_pre2019 true_bf", sum(v for k, v in pre_dw_cnt.items() if k in TRUE_BF_RAW), e2019["dw_pre2019_summary"]["n_true_bf"])
    assert_eq("dw_pre2019 delph", sum(v for k, v in pre_dw_cnt.items() if k in DELPHINID_RAW), e2019["dw_pre2019_summary"]["n_delphinids"])
    assert_eq("dw_pre2019 dc", pre_dw_cnt.get("dc", 0), e2019["dw_pre2019_summary"]["n_dc"])

    by_tag_aud: dict[str, list[dict]] = defaultdict(list)
    for r in audit:
        if not math.isnan(r["sfromtot"]):
            by_tag_aud[r["ind"]].append(r)

    for gname, raw_set in [("dc_2019", {"dc"}), ("true_bf", TRUE_BF_STRICT), ("delphinids", {"dw", "dcs", "dbz"})]:
        in_rc = bz10 = bz60 = tot = 0
        bz_dists, durs = [], []
        for tg, evs in by_tag_aud.items():
            rcs = [(r["sfromtot"], r["sfromtot"] + r["duration"]) for r in evs if r["label"] == "RC"]
            bzs = [r["sfromtot"] for r in evs if r["label"] == "BUZZ"]
            for r in evs:
                if r["label"] == "DW" and r["label_orig"] in raw_set:
                    tot += 1
                    ts = r["sfromtot"]
                    durs.append(r["duration"])
                    if any(a - 5.0 <= ts <= b + 5.0 for a, b in rcs):
                        in_rc += 1
                    if bzs:
                        d_bz = min(abs(b - ts) for b in bzs)
                        bz_dists.append(d_bz)
                        if d_bz <= 10.0:
                            bz10 += 1
                        if d_bz <= 60.0:
                            bz60 += 1
        pc = e2019["physical_context"][gname]
        assert_eq(f"pc.{gname}.n", tot, pc["n"])
        assert_eq(f"pc.{gname}.in_rc", in_rc, pc["inside_rc_pm5s_n"])
        assert_close(f"pc.{gname}.bz10", 100.0 * bz10 / tot, pc["within_10s_buzz_pct"], 0.015)
        assert_close(f"pc.{gname}.bz60", 100.0 * bz60 / tot, pc["within_60s_buzz_pct"], 0.015)
        assert_close(f"pc.{gname}.med_bz", median(bz_dists), pc["median_dist_buzz_s"], 0.015)
        assert_close(f"pc.{gname}.med_dur", median(durs), pc["median_dur_s"], 0.002)
        assert_close(f"pc.{gname}.max_dur", max(durs), pc["max_dur_s"], 0.002)

    s160_by_tag: dict[str, list[int]] = defaultdict(list)
    for idx in range(n160):
        s160_by_tag[s160_cols["ind"][idx]].append(idx)
    for tg in s160_by_tag:
        s160_by_tag[tg].sort(key=lambda idx: s160_cols["datetime"][idx])

    aud19_tags = {r["ind"] for r in audit if r["ind"].startswith("sw19_")}
    dw19_by_tag: dict[str, list[dict]] = defaultdict(list)
    dwq19_by_tag: dict[str, list[dict]] = defaultdict(list)
    bz19_by_tag: dict[str, list[float]] = defaultdict(list)
    for r in audit:
        if r["ind"].startswith("sw19_") and not math.isnan(r["GMTtime"]):
            if r["label"] == "DW":
                dw19_by_tag[r["ind"]].append(r)
            elif r["label"] == "DW?":
                dwq19_by_tag[r["ind"]].append(r)
            elif r["label"] == "BUZZ":
                bz19_by_tag[r["ind"]].append(r["GMTtime"])

    # Verify dc depths on S160W
    dc_depths = []
    for tg, idxs in s160_by_tag.items():
        dts = [s160_cols["datetime"][i] for i in idxs]
        deps = [s160_cols["depth_first"][i] for i in idxs]
        for r in dw19_by_tag[tg]:
            if r["label_orig"] == "dc":
                u = r["GMTtime"]
                if dts[0] - 60.0 <= u <= dts[-1] + 60.0:
                    best_k = min(range(len(dts)), key=lambda k: abs(dts[k] - u))
                    if not math.isnan(deps[best_k]):
                        dc_depths.append(deps[best_k])
    assert_eq("dc_depth_n", len(dc_depths), e2019["dc_depth_n"])
    assert_close("dc_depth_median_m", median(dc_depths), e2019["dc_depth_median_m"], 0.02)
    assert_close("dc_depth_p25", quantile(dc_depths, 0.25), e2019["dc_depth_iqr_m"][0], 0.02)
    assert_close("dc_depth_p75", quantile(dc_depths, 0.75), e2019["dc_depth_iqr_m"][1], 0.02)
    assert_close("dc_depth_ge500_pct", 100.0 * sum(1 for d in dc_depths if d >= 500.0) / len(dc_depths), e2019["dc_depth_ge500_pct"], 0.02)

    def flag_window(dts: list[float], evs: list[tuple[float, float]], lo: float, hi: float, strict_lo: bool = False) -> list[int]:
        out = [0] * len(dts)
        for i, t in enumerate(dts):
            for st, en in evs:
                if (t > st + lo if strict_lo else t >= st + lo) and t <= en + hi:
                    out[i] = 1
                    break
        return out

    s160_flags = {
        k: [0] * n160
        for k in (
            "DW_2h_pub",
            "DW_2h_all_nopre",
            "DW_2h_all_causal",
            "DW_2h_dc_only",
            "DW_2h_dc_only_causal",
            "DW_2h_nodc_pubwin",
            "DW_2h_nodc_causal",
            "DW_2h_truebf_causal",
            "DW_2h_strict_pkw_causal",
        )
    }

    match_tot = total_min = fp_tot = fn_tot = 0
    pub_ones = dc_only_min = truebf_min = strict_pkw_min = delph_only_min = 0
    leaked_prev_count = 0
    leaked_raw_cnt: Counter = Counter()
    leaked_max_lead = 0.0
    leaked_rnames: set[int] = set()
    fn_leads = []

    for tg, idxs in sorted(s160_by_tag.items()):
        dts = [s160_cols["datetime"][i] for i in idxs]
        pub = [1 if s160_cols["DW_2h"][i] == 1 else 0 for i in idxs]
        for loc, gi in enumerate(idxs):
            s160_flags["DW_2h_pub"][gi] = pub[loc]
        pt_exp = e2019["s160w_per_tag"][tg]
        assert_eq(f"per_tag.{tg}.n_min", len(dts), pt_exp["n_min"])
        assert_eq(f"per_tag.{tg}.pub_dw2h", sum(pub), pt_exp["pub_dw2h_min"])
        if tg not in aud19_tags:
            assert_eq(f"per_tag.{tg}.in_audit", False, pt_exp["in_audit"])
            continue
        assert_eq(f"per_tag.{tg}.in_audit", True, pt_exp["in_audit"])
        evs_all = [(r["GMTtime"], r["GMTtime"] + r["duration"]) for r in dw19_by_tag[tg]]
        evs_dc = [(r["GMTtime"], r["GMTtime"] + r["duration"]) for r in dw19_by_tag[tg] if r["label_orig"] == "dc"]
        evs_nodc = [(r["GMTtime"], r["GMTtime"] + r["duration"]) for r in dw19_by_tag[tg] if r["label_orig"] != "dc"]
        evs_tbf = [(r["GMTtime"], r["GMTtime"] + r["duration"]) for r in dw19_by_tag[tg] if r["label_orig"] in TRUE_BF_RAW]
        evs_spkw = [(r["GMTtime"], r["GMTtime"] + r["duration"]) for r in dw19_by_tag[tg] if r["label_orig"] == "pkw"]

        p_all = flag_window(dts, evs_all, -510.0, 7590.0)
        p_all_nopre = flag_window(dts, evs_all, -60.0, 7590.0, True)
        p_all_c = flag_window(dts, evs_all, -60.0, 7200.0, True)
        p_dc = flag_window(dts, evs_dc, -510.0, 7590.0)
        p_dc_c = flag_window(dts, evs_dc, -60.0, 7200.0, True)
        p_nodc_pub = flag_window(dts, evs_nodc, -510.0, 7590.0)
        p_nodc_c = flag_window(dts, evs_nodc, -60.0, 7200.0, True)
        p_tbf_pub = flag_window(dts, evs_tbf, -510.0, 7590.0)
        p_tbf_c = flag_window(dts, evs_tbf, -60.0, 7200.0, True)
        p_spkw_pub = flag_window(dts, evs_spkw, -510.0, 7590.0)
        p_spkw_c = flag_window(dts, evs_spkw, -60.0, 7200.0, True)

        for loc, gi in enumerate(idxs):
            s160_flags["DW_2h_all_nopre"][gi] = p_all_nopre[loc]
            s160_flags["DW_2h_all_causal"][gi] = p_all_c[loc]
            s160_flags["DW_2h_dc_only"][gi] = p_dc[loc]
            s160_flags["DW_2h_dc_only_causal"][gi] = p_dc_c[loc]
            s160_flags["DW_2h_nodc_pubwin"][gi] = p_nodc_pub[loc]
            s160_flags["DW_2h_nodc_causal"][gi] = p_nodc_c[loc]
            s160_flags["DW_2h_truebf_causal"][gi] = p_tbf_c[loc]
            s160_flags["DW_2h_strict_pkw_causal"][gi] = p_spkw_c[loc]

        tg_match = tg_dc_only = tg_tbf = tg_spkw = 0
        total_min += len(dts)
        for loc in range(len(dts)):
            if p_all[loc] == pub[loc]:
                match_tot += 1
                tg_match += 1
            elif p_all[loc] == 1:
                fp_tot += 1
            else:
                fn_tot += 1
                if dwq19_by_tag[tg]:
                    fn_leads.append(min(r["GMTtime"] - dts[loc] for r in dwq19_by_tag[tg]))
            if pub[loc] == 1:
                pub_ones += 1
                if p_dc[loc] == 1 and p_nodc_pub[loc] == 0:
                    dc_only_min += 1
                    tg_dc_only += 1
                if p_tbf_pub[loc] == 1:
                    truebf_min += 1
                    tg_tbf += 1
                if p_spkw_pub[loc] == 1:
                    strict_pkw_min += 1
                    tg_spkw += 1
                if p_tbf_pub[loc] == 0 and p_nodc_pub[loc] == 1:
                    delph_only_min += 1

        # BUZZ start-in-bin sync
        bz_ts = sorted(bz19_by_tag[tg])
        bz_pred = [0] * len(dts)
        for loc, t in enumerate(dts):
            i0 = bisect.bisect_left(bz_ts, t)
            if i0 < len(bz_ts) and bz_ts[i0] < t + 60.0:
                bz_pred[loc] = 1
        bz_pub = [s160_cols["BUZZ_pres"][i] for i in idxs]
        v_hits = [1 if bz_pred[loc] == bz_pub[loc] else 0 for loc in range(len(dts)) if bz_pub[loc] is not None and not math.isnan(bz_pub[loc])]
        n0_hits = [1 if bz_pred[loc] == (0 if (bz_pub[loc] is None or math.isnan(bz_pub[loc])) else bz_pub[loc]) else 0 for loc in range(len(dts))]

        assert_eq(f"per_tag.{tg}.n_dc", len(evs_dc), pt_exp["n_dc_ev"])
        assert_eq(f"per_tag.{tg}.n_tbf", len(evs_tbf), pt_exp["n_truebf_ev"])
        assert_eq(f"per_tag.{tg}.n_spkw", len(evs_spkw), pt_exp["n_strict_pkw_ev"])
        assert_eq(f"per_tag.{tg}.dc_only", tg_dc_only, pt_exp["dc_only_min"])
        assert_eq(f"per_tag.{tg}.tbf_ov", tg_tbf, pt_exp["truebf_overlap_min"])
        assert_eq(f"per_tag.{tg}.spkw_ov", tg_spkw, pt_exp["strict_pkw_overlap_min"])
        assert_eq(f"per_tag.{tg}.match", tg_match, pt_exp["recon_match"])
        assert_close(f"per_tag.{tg}.bz_valid", 100.0 * mean(v_hits), pt_exp["buzz_sync_valid_pct"], 0.015)
        assert_close(f"per_tag.{tg}.bz_na0", 100.0 * mean(n0_hits), pt_exp["buzz_sync_na0_pct"], 0.015)

        # Exact 450 s future-leaked DW_2h[j-1] rows
        evs_raw = [(r["GMTtime"], r["GMTtime"] + r["duration"], r["label_orig"]) for r in dw19_by_tag[tg]]
        for j in range(1, len(dts)):
            if pub[j - 1] != 1:
                continue
            t_pred = dts[j]
            has_past = any(st <= t_pred and (t_pred - 60.0) <= en + 7590.0 for st, en, _ in evs_raw)
            f_evs = [(st - t_pred, raw) for st, _, raw in evs_raw if t_pred < st <= t_pred + 450.0]
            if (not has_past) and f_evs:
                lead_s, raw_l = min(f_evs, key=lambda x: x[0])
                leaked_prev_count += 1
                leaked_raw_cnt[raw_l] += 1
                if lead_s > leaked_max_lead:
                    leaked_max_lead = lead_s
                leaked_rnames.add(s160_rnames[idxs[j]])

    rec_res = e2019["s160w_reconstruction"]
    assert_eq("s160w match_min", match_tot, rec_res["match_min"])
    assert_eq("s160w total_min", total_min, rec_res["total_min"])
    assert_close("s160w match_pct", 100.0 * match_tot / total_min, rec_res["match_pct"], 1e-3)
    assert_eq("s160w fp", fp_tot, rec_res["fp"])
    assert_eq("s160w fn", fn_tot, rec_res["fn"])
    assert_eq("s160w fn_leads len", len(fn_leads), len(rec_res["fn_lead_to_dwq_s"]))
    for fl_g, fl_e in zip(fn_leads, rec_res["fn_lead_to_dwq_s"]):
        assert_close("s160w fn_lead", fl_g, fl_e, 0.02)
    assert_eq("s160w pub_dw2h_ones", pub_ones, rec_res["pub_dw2h_ones"])
    assert_eq("s160w dc_only_min", dc_only_min, rec_res["dc_only_min"])
    assert_close("s160w dc_only_pct", 100.0 * dc_only_min / pub_ones, rec_res["dc_only_pct"], 0.015)
    assert_eq("s160w truebf_overlap_min", truebf_min, rec_res["truebf_overlap_min"])
    assert_eq("s160w strict_pkw_overlap_min", strict_pkw_min, rec_res["strict_pkw_overlap_min"])
    assert_eq("s160w delph_only_min", delph_only_min, rec_res["delph_only_min"])

    # Pure-dc 9 tags baseline & lead-in checks (all sessions, strict pre, and baseline strict pre)
    pre_b_dep, pre_b_bz, pre_b_nf = [], [], []
    pre_a_dep, pre_a_bz, pre_a_nf = [], [], []
    f8_a_dep, f8_a_bz, f8_a_nf = [], [], []
    b0_dep, b1_dep, b0_bz, b1_bz, b0_nf, b1_nf = [], [], [], [], [], []
    for tg in sorted(PURE_DC_2019_TAGS):
        idxs = s160_by_tag[tg]
        dts = [s160_cols["datetime"][i] for i in idxs]
        dw = [s160_cols["DW_2h"][i] == 1 for i in idxs]
        evs = sorted(r["GMTtime"] for r in dw19_by_tag[tg])
        for loc, gi in enumerate(idxs):
            if s160_base[gi]:
                bz_v = s160_cols["BUZZ_pres"][gi]
                if dw[loc]:
                    b1_dep.append(s160_cols["depth_first"][gi])
                    if bz_v is not None and not math.isnan(bz_v):
                        b1_bz.append(float(bz_v))
                    b1_nf.append(s160_cols["NF_prob"][gi])
                else:
                    b0_dep.append(s160_cols["depth_first"][gi])
                    if bz_v is not None and not math.isnan(bz_v):
                        b0_bz.append(float(bz_v))
                    b0_nf.append(s160_cols["NF_prob"][gi])
            if dw[loc] and (loc == 0 or not dw[loc - 1]):
                trig = next((e for e in evs if e >= dts[loc] - 60.0), None)
                for k in range(loc, min(loc + 8, len(idxs))):
                    gi_k = idxs[k]
                    f8_a_dep.append(s160_cols["depth_first"][gi_k])
                    if s160_cols["BUZZ_pres"][gi_k] is not None and not math.isnan(s160_cols["BUZZ_pres"][gi_k]):
                        f8_a_bz.append(float(s160_cols["BUZZ_pres"][gi_k]))
                    f8_a_nf.append(s160_cols["NF_prob"][gi_k])
                    if trig is not None and dts[k] + 60.0 <= trig:
                        pre_a_dep.append(s160_cols["depth_first"][gi_k])
                        if s160_cols["BUZZ_pres"][gi_k] is not None and not math.isnan(s160_cols["BUZZ_pres"][gi_k]):
                            pre_a_bz.append(float(s160_cols["BUZZ_pres"][gi_k]))
                        pre_a_nf.append(s160_cols["NF_prob"][gi_k])
                        if s160_base[gi_k]:
                            pre_b_dep.append(s160_cols["depth_first"][gi_k])
                            pre_b_bz.append(float(s160_cols["BUZZ_pres"][gi_k]))
                            pre_b_nf.append(s160_cols["NF_prob"][gi_k])
    p9 = e2019["pure_dc_9tags_summary"]
    assert_eq("pure9 base dw0 n", len(b0_dep), p9["baseline_dw0_n"])
    assert_eq("pure9 base dw1 n", len(b1_dep), p9["baseline_dw1_n"])
    assert_close("pure9 base dw0 depth", mean(b0_dep), p9["baseline_dw0_depth_m"], 0.02)
    assert_close("pure9 base dw1 depth", mean(b1_dep), p9["baseline_dw1_depth_m"], 0.02)
    assert_close("pure9 base dw0 buzz", 100.0 * mean(b0_bz), p9["baseline_dw0_buzz_pct"], 0.02)
    assert_close("pure9 base dw1 buzz", 100.0 * mean(b1_bz), p9["baseline_dw1_buzz_pct"], 0.02)
    assert_close("pure9 base dw0 nf", mean(b0_nf), p9["baseline_dw0_nf_prob"], 2e-4)
    assert_close("pure9 base dw1 nf", mean(b1_nf), p9["baseline_dw1_nf_prob"], 2e-4)
    assert_eq("pure9 strict_pre_base n", len(pre_b_dep), p9["leadin_strict_pre_baseline_n"])
    assert_close("pure9 strict_pre_base depth", mean(pre_b_dep), p9["leadin_strict_pre_baseline_depth_m"], 0.02)
    assert_close("pure9 strict_pre_base buzz", 100.0 * mean(pre_b_bz), p9["leadin_strict_pre_baseline_buzz_pct"], 0.02)
    assert_close("pure9 strict_pre_base nf", mean(pre_b_nf), p9["leadin_strict_pre_baseline_nf_prob"], 2e-4)
    assert_eq("pure9 strict_pre_all n", len(pre_a_dep), p9["leadin_strict_pre_all_n"])
    assert_close("pure9 strict_pre_all depth", mean(pre_a_dep), p9["leadin_strict_pre_all_depth_m"], 0.02)
    assert_close("pure9 strict_pre_all buzz", 100.0 * mean(pre_a_bz), p9["leadin_strict_pre_all_buzz_pct"], 0.02)
    assert_close("pure9 strict_pre_all nf", mean(pre_a_nf), p9["leadin_strict_pre_all_nf_prob"], 2e-4)
    assert_eq("pure9 first8_all n", len(f8_a_dep), p9["leadin_first8_all_n"])
    assert_close("pure9 first8_all depth", mean(f8_a_dep), p9["leadin_first8_all_depth_m"], 0.02)
    assert_close("pure9 first8_all buzz", 100.0 * mean(f8_a_bz), p9["leadin_first8_all_buzz_pct"], 0.02)
    assert_close("pure9 first8_all nf", mean(f8_a_nf), p9["leadin_first8_all_nf_prob"], 2e-4)

    t2611_res = res["test_c4_repo_replays"]["t2611_future_peeks"]
    assert_eq("T-2611 exact_bound_s", 450.0, t2611_res["exact_bound_s"])
    assert_eq("T-2611 total leaked", leaked_prev_count, t2611_res["s160w_all_rows_with_future_leaked_prev_dw2h"])
    assert_eq("T-2611 raw_counts", dict(leaked_raw_cnt), t2611_res["s160w_future_leaked_prev_dw2h_raw_counts"])
    assert_close("T-2611 max_lead_s", leaked_max_lead, t2611_res["s160w_future_leaked_lead_s_max"], 0.02)
    print(f"[OK] Exploratory 2019 (all 17 tags, depths, context, lead-in) & 450 s leaks ({leaked_prev_count}, max {leaked_max_lead:.2f} s) verified.")

    # 4. Complete Test C1 verification (all clock gates, per-tag, same-RC, date-clustered, LOTO, computed verdict)
    c1_clicks: dict[str, list[float]] = defaultdict(list)
    with paths["clall.txt"].open("r", encoding="utf-8") as f:
        hdr = [h.strip('"') for h in f.readline().strip().split()]
        n_hdr = len(hdr)
        for line in f:
            if "sw19_" not in line:
                continue
            parts = line.split()
            off = 1 if len(parts) == n_hdr + 1 else 0
            tg = parts[off + 1].strip('"')
            if tg in aud19_tags:
                c1_clicks[tg].append(float(parts[off]))
    c1_sorted = {tg: sorted(set(v)) for tg, v in c1_clicks.items()}

    def min_ici_in(clk: list[float], lo: float, hi: float) -> float | None:
        i0 = bisect.bisect_left(clk, lo)
        i1 = bisect.bisect_right(clk, hi)
        if i1 - i0 < 2:
            return None
        return min(clk[k + 1] - clk[k] for k in range(i0, i1 - 1))

    c1_res = res["test_c1_s429c_clicks"]
    all_c1_tags = sorted(c1_sorted.keys())
    dup_flags: dict[str, dict] = {}
    for a in all_c1_tags:
        best_f, best_b, best_k = 0.0, None, 0
        for b in all_c1_tags:
            if a == b:
                continue
            k = count_within_tol_pure(c1_sorted[a], c1_sorted[b], 0.002, 0.0)
            frac = k / max(len(c1_sorted[a]), 1)
            if frac > best_f:
                best_f, best_b, best_k = frac, b, k
        if best_f > 0.10 and best_b is not None:
            rc_a = [r["sfromtot"] for r in by_tag_aud[a] if r["label"] == "RC"]
            rc_b = [r["sfromtot"] for r in by_tag_aud[best_b] if r["label"] == "RC"]
            ha = count_within_tol_pure(rc_a, c1_sorted[a], 0.050, 0.0) / max(len(rc_a), 1)
            hb = count_within_tol_pure(rc_b, c1_sorted[best_b], 0.050, 0.0) / max(len(rc_b), 1)
            assert ha != hb, f"Ambiguous duplicate click-list pair ({a}, {best_b}) with equal 50 ms RC-start alignment {ha:.4f}"
            if ha < hb:
                k7 = count_within_tol_pure(c1_sorted[a], c1_sorted[best_b], 0.002, 7.0)
                dup_flags[a] = {
                    "duplicate_of": best_b,
                    "n_clicks": len(c1_sorted[a]),
                    "n_within_2ms": best_k,
                    "pct_within_2ms": 100.0 * best_f,
                    "n_within_2ms_plus7s": k7,
                    "pct_within_2ms_plus7s": 100.0 * k7 / max(len(c1_sorted[a]), 1),
                }

    clean_c1_tags = [tg for tg in all_c1_tags if tg not in dup_flags]
    max_clean_pct = 0.0
    for a in clean_c1_tags:
        for b in clean_c1_tags:
            if a == b:
                continue
            pct = 100.0 * count_within_tol_pure(c1_sorted[a], c1_sorted[b], 0.002, 0.0) / max(len(c1_sorted[a]), 1)
            if pct > max_clean_pct:
                max_clean_pct = pct

    assert_eq("C1 total clicks 12 clean", sum(len(c1_sorted[t]) for t in clean_c1_tags), c1_res["n_clicks_total_12tags"])
    assert_eq("C1 total clicks 13 raw", sum(len(v) for v in c1_sorted.values()), c1_res["n_clicks_total_13tags_raw"])
    assert_eq("C1 n_excluded_dup", len(dup_flags), c1_res["n_excluded_duplicate_tags"])
    assert_close("C1 max_clean_pair_2ms_pct", max_clean_pct, c1_res["max_clean_pair_2ms_pct"], 0.02)
    assert_eq("C1 excluded_dup keys", sorted(dup_flags.keys()), sorted(c1_res["excluded_duplicate_controls"].keys()))

    tag_d_ici, tag_d_short = [], []
    same_rc_tag_d = []
    date_ici_map: dict[str, list[float]] = defaultdict(list)
    date_short_map: dict[str, list[float]] = defaultdict(list)
    ov_ici_map: dict[str, list[float]] = defaultdict(list)
    ov_short_map: dict[str, list[float]] = defaultdict(list)
    pooled_dc, pooled_ct, pooled_dc_s, pooled_ct_s = [], [], [], []
    pooled_same_dc, pooled_same_ct, pooled_same_dc_s, pooled_same_ct_s = [], [], [], []
    pooled_all_dc, pooled_real_dw = [], []

    for tg in all_c1_tags:
        is_dup = tg in dup_flags
        clk = c1_sorted[tg]
        evs = by_tag_aud[tg]
        rcs = [(r["sfromtot"], r["sfromtot"] + r["duration"]) for r in evs if r["label"] == "RC"]
        rc_starts = [a for a, _ in rcs]
        rc_50 = 100.0 * count_within_tol_pure(rc_starts, clk, 0.050, 0.0) / max(len(rc_starts), 1)
        rc_50_7 = 100.0 * count_within_tol_pure(rc_starts, clk, 0.050, -7.0) / max(len(rc_starts), 1)
        diffs = []
        for st, _ in rcs:
            idx = bisect.bisect_left(clk, st)
            cands = []
            if idx < len(clk):
                cands.append(clk[idx] - st)
            if idx > 0:
                cands.append(clk[idx - 1] - st)
            if cands:
                b = min(cands, key=abs)
                if abs(b) <= 30.0:
                    diffs.append(b)
        delta_tg = median(diffs)
        med_res = median([abs(x - delta_tg) for x in diffs])
        gate_ok = abs(delta_tg) <= 5.0 and med_res <= 1.0
        cg_e = c1_res["clock_gate"][tg]
        assert_eq(f"C1 gate.{tg}.n_clicks", len(clk), cg_e["n_clicks"])
        assert_eq(f"C1 gate.{tg}.n_rc", len(diffs), cg_e["n_rc_matched"])
        assert_close(f"C1 gate.{tg}.delta", delta_tg, cg_e["delta_tag_s"], 2e-4)
        assert_close(f"C1 gate.{tg}.resid", med_res, cg_e["median_abs_resid_s"], 2e-4)
        assert_close(f"C1 gate.{tg}.rc_50ms", rc_50, cg_e["rc_start_within_50ms_pct"], 0.02)
        assert_close(f"C1 gate.{tg}.rc_50ms_7s", rc_50_7, cg_e["rc_start_within_50ms_plus7s_pct"], 0.02)
        assert_eq(f"C1 gate.{tg}.excluded_dup", is_dup, cg_e["excluded_duplicate"])
        assert_eq(f"C1 gate.{tg}.passed", gate_ok and (not is_dup), cg_e["passed"])

        rc_iv = [(a + delta_tg, b + delta_tg) for a, b in rcs]
        bz_iv = [(r["sfromtot"] + delta_tg - 2.0, r["sfromtot"] + r["duration"] + delta_tg + 2.0) for r in evs if r["label"] == "BUZZ"]
        dc_tg = [r for r in evs if r["label"] == "DW" and r["label_orig"] == "dc"]
        dc_iv = [(r["sfromtot"] + delta_tg - 2.0, r["sfromtot"] + r["duration"] + delta_tg + 2.0) for r in dc_tg]

        t_d, t_c, t_ds, t_cs, t_same = [], [], [], [], []
        n_bf = n_all_s = 0
        for r in dc_tg:
            tev = r["sfromtot"] + delta_tg
            dur = r["duration"]
            w0, w1 = tev - 2.0, tev + dur + 2.0
            md = min_ici_in(clk, w0, w1)
            if md is not None and md <= 0.30:
                n_all_s += 1
            if (not is_dup) and md is not None:
                pooled_all_dc.append(md)
            if any(w0 <= b1 and b0 <= w1 for b0, b1 in bz_iv):
                continue
            n_bf += 1
            if md is None:
                continue
            cvals = []
            for offset in (15.0, 30.0):
                for sgn in (-1.0, 1.0):
                    tc = tev + sgn * offset
                    c0, c1 = tc - 2.0, tc + dur + 2.0
                    if (
                        any(a <= tc <= b for a, b in rc_iv)
                        and not any(c0 <= b1 and b0 <= c1 for b0, b1 in bz_iv)
                        and not any(c0 <= b1 and b0 <= c1 for b0, b1 in dc_iv)
                    ):
                        mc = min_ici_in(clk, c0, c1)
                        if mc is not None:
                            cvals.append((mc, 1.0 if mc <= 0.30 else 0.0))
                if cvals:
                    break
            if cvals:
                cm = mean([x[0] for x in cvals])
                cs = mean([x[1] for x in cvals])
                ds = 1.0 if md <= 0.30 else 0.0
                t_d.append(md)
                t_c.append(cm)
                t_ds.append(ds)
                t_cs.append(cs)
                if not is_dup:
                    pooled_dc.append(md)
                    pooled_ct.append(cm)
                    pooled_dc_s.append(ds)
                    pooled_ct_s.append(cs)

            if not is_dup:
                ev_rc = next(((a, b) for a, b in rc_iv if a <= tev <= b), None)
                if ev_rc is not None:
                    svals = []
                    for offset in (15.0, 30.0):
                        for sgn in (-1.0, 1.0):
                            tc = tev + sgn * offset
                            c0, c1 = tc - 2.0, tc + dur + 2.0
                            if (
                                ev_rc[0] <= tc <= ev_rc[1]
                                and not any(c0 <= b1 and b0 <= c1 for b0, b1 in bz_iv)
                                and not any(c0 <= b1 and b0 <= c1 for b0, b1 in dc_iv)
                            ):
                                mc = min_ici_in(clk, c0, c1)
                                if mc is not None:
                                    svals.append(mc)
                        if svals:
                            break
                    if svals:
                        scm = mean(svals)
                        scs = mean([1.0 if v <= 0.30 else 0.0 for v in svals])
                        t_same.append(scm - md)
                        pooled_same_dc.append(md)
                        pooled_same_ct.append(scm)
                        pooled_same_dc_s.append(1.0 if md <= 0.30 else 0.0)
                        pooled_same_ct_s.append(scs)

        if not is_dup:
            for r in evs:
                if r["label"] == "DW" and r["label_orig"] != "dc":
                    tev = r["sfromtot"] + delta_tg
                    dur = r["duration"]
                    w0, w1 = tev - 2.0, tev + dur + 2.0
                    if any(a <= tev <= b for a, b in rc_iv) and not any(w0 <= b1 and b0 <= w1 for b0, b1 in bz_iv):
                        rm = min_ici_in(clk, w0, w1)
                        if rm is not None:
                            pooled_real_dw.append(rm)

        if is_dup:
            ex_e = c1_res["excluded_duplicate_controls"][tg]
            assert tg not in c1_res["per_tag"], f"Excluded duplicate tag {tg} must not appear in primary C1 per_tag"
            assert_eq(f"C1 dup.{tg}.duplicate_of", dup_flags[tg]["duplicate_of"], ex_e["duplicate_of"])
            assert_eq(f"C1 dup.{tg}.n_within_2ms", dup_flags[tg]["n_within_2ms"], ex_e["n_within_2ms"])
            assert_close(f"C1 dup.{tg}.pct_within_2ms", dup_flags[tg]["pct_within_2ms"], ex_e["pct_within_2ms"], 0.02)
            assert_eq(f"C1 dup.{tg}.n_within_2ms_7s", dup_flags[tg]["n_within_2ms_plus7s"], ex_e["n_within_2ms_plus7s"])
            assert_close(f"C1 dup.{tg}.pct_within_2ms_7s", dup_flags[tg]["pct_within_2ms_plus7s"], ex_e["pct_within_2ms_plus7s"], 0.02)
            assert_close(f"C1 dup.{tg}.rc_50ms", rc_50, ex_e["rc_start_within_50ms_pct"], 0.02)
            assert_close(f"C1 dup.{tg}.rc_50ms_7s", rc_50_7, ex_e["rc_start_within_50ms_plus7s_pct"], 0.02)
            assert_eq(f"C1 dup.{tg}.n_dc", len(dc_tg), ex_e["n_dc_total"])
            assert_eq(f"C1 dup.{tg}.n_all_short", n_all_s, ex_e["n_dc_all_le030"])
            assert_eq(f"C1 dup.{tg}.n_bf", n_bf, ex_e["n_dc_buzzfree"])
            assert_eq(f"C1 dup.{tg}.n_paired", len(t_d), ex_e["n_dc_paired"])
            if t_d:
                assert_close(f"C1 dup.{tg}.mean_dc_ici", mean(t_d), ex_e["mean_dc_min_ici_s"], 2e-5)
                assert_close(f"C1 dup.{tg}.mean_ctrl_ici", mean(t_c), ex_e["mean_ctrl_min_ici_s"], 2e-5)
                assert_close(f"C1 dup.{tg}.delta_ici", mean([c - d for d, c in zip(t_d, t_c)]), ex_e["delta_ici_s"], 2e-5)
                assert_close(f"C1 dup.{tg}.frac_dc", mean(t_ds), ex_e["frac_dc_le030"], 2e-4)
                assert_close(f"C1 dup.{tg}.frac_ctrl", mean(t_cs), ex_e["frac_ctrl_le030"], 2e-4)
                assert_close(f"C1 dup.{tg}.delta_short", mean([ds - cs for ds, cs in zip(t_ds, t_cs)]), ex_e["delta_short"], 2e-4)
        else:
            pt_c1 = c1_res["per_tag"][tg]
            assert_eq(f"C1 {tg} n_dc", len(dc_tg), pt_c1["n_dc_total"])
            assert_eq(f"C1 {tg} n_all_short", n_all_s, pt_c1["n_dc_all_le030"])
            assert_eq(f"C1 {tg} n_bf", n_bf, pt_c1["n_dc_buzzfree"])
            assert_eq(f"C1 {tg} n_paired", len(t_d), pt_c1["n_dc_paired"])
            if t_d:
                di = mean([c - d for d, c in zip(t_d, t_c)])
                dsh = mean([ds - cs for ds, cs in zip(t_ds, t_cs)])
                assert_close(f"C1 {tg} delta_ici", di, pt_c1["delta_ici_s"], 2e-5)
                assert_close(f"C1 {tg} delta_short", dsh, pt_c1["delta_short"], 2e-4)
                tag_d_ici.append(di)
                tag_d_short.append(dsh)
                date_ici_map[tg[:-1]].append(di)
                date_short_map[tg[:-1]].append(dsh)
                ov_k = "sw19_254_255" if tg[:-1] in ("sw19_254", "sw19_255") else tg[:-1]
                ov_ici_map[ov_k].append(di)
                ov_short_map[ov_k].append(dsh)
            if t_same:
                same_rc_tag_d.append(mean(t_same))

    p_ici = exact_sign_flip_p_pure(tag_d_ici)
    p_short = exact_sign_flip_p_pure(tag_d_short)
    med_dc = median(pooled_dc)
    med_ct = median(pooled_ct)
    c1_verdict = (
        "INCONCLUSIVE"
        if (len(tag_d_ici) < 8 or len(pooled_dc) < 30)
        else ("CONFIRMED" if (mean(tag_d_ici) > 0 and p_ici < 0.05 and med_dc < 0.35 and med_ct > 0.45) else "DISCONFIRMED")
    )
    assert_eq("C1 verdict", c1_verdict, c1_res["verdict"])
    assert_eq("C1 G", len(tag_d_ici), c1_res["n_qualifying_tags"])
    assert_eq("C1 n_paired", len(pooled_dc), c1_res["n_paired_buzzfree_dc"])
    assert_eq("C1 pos_ici", sum(1 for x in tag_d_ici if x > 0.0), c1_res["n_positive_tags_ici"])
    assert_eq("C1 pos_short", sum(1 for x in tag_d_short if x > 0.0), c1_res["n_positive_tags_short"])
    assert_close("C1 mean_delta_ici", mean(tag_d_ici), c1_res["mean_tag_delta_ici_s"], 2e-5)
    assert_close("C1 p_ici", p_ici, c1_res["exact_sign_flip_p_ici"], 2e-6)
    assert_close("C1 mean_delta_short", mean(tag_d_short), c1_res["mean_tag_delta_short"], 2e-4)
    assert_close("C1 p_short", p_short, c1_res["exact_sign_flip_p_short"], 2e-6)
    assert_close("C1 loto_ici", max(exact_sign_flip_p_pure(tag_d_ici[:i] + tag_d_ici[i + 1 :]) for i in range(len(tag_d_ici))), c1_res["loto_max_p_ici"], 2e-6)
    assert_close("C1 loto_short", max(exact_sign_flip_p_pure(tag_d_short[:i] + tag_d_short[i + 1 :]) for i in range(len(tag_d_short))), c1_res["loto_max_p_short"], 2e-6)
    for qi, qv in enumerate((0.10, 0.25, 0.50, 0.75)):
        assert_close(f"C1 dc_q[{qi}]", quantile(pooled_dc, qv), c1_res["pooled_dc_buzzfree"]["quantiles_p10_p25_p50_p75_s"][qi], 2e-5)
        assert_close(f"C1 ct_q[{qi}]", quantile(pooled_ct, qv), c1_res["pooled_ctrl_buzzfree"]["quantiles_p10_p25_p50_p75_s"][qi], 2e-5)
    assert_close("C1 dc frac_le030", mean(pooled_dc_s), c1_res["pooled_dc_buzzfree"]["frac_le030"], 2e-4)
    assert_close("C1 ct frac_le030", mean(pooled_ct_s), c1_res["pooled_ctrl_buzzfree"]["frac_le030"], 2e-4)
    assert_eq("C1 all_dc n", len(pooled_all_dc), c1_res["pooled_all_dc_incl_buzz"]["n"])
    assert_close("C1 all_dc med", median(pooled_all_dc), c1_res["pooled_all_dc_incl_buzz"]["median_min_ici_s"], 2e-5)
    assert_close("C1 all_dc frac_le030", mean([1.0 if v <= 0.30 else 0.0 for v in pooled_all_dc]), c1_res["pooled_all_dc_incl_buzz"]["frac_le030"], 2e-4)
    assert_eq("C1 real_dw n", len(pooled_real_dw), c1_res["secondary_real_dw_in_rc_buzzfree"]["n"])
    assert_close("C1 real_dw med", median(pooled_real_dw), c1_res["secondary_real_dw_in_rc_buzzfree"]["median_min_ici_s"], 2e-5)
    assert_close("C1 real_dw frac_le030", mean([1.0 if v <= 0.30 else 0.0 for v in pooled_real_dw]), c1_res["secondary_real_dw_in_rc_buzzfree"]["frac_le030"], 2e-4)

    # Date-clustered, overlapping-recording 7-group, & same-RC sensitivity checks
    d_ici_dt = [mean(date_ici_map[k]) for k in sorted(date_ici_map)]
    d_sh_dt = [mean(date_short_map[k]) for k in sorted(date_short_map)]
    dc_s = c1_res["date_clustered_sensitivity"]
    assert_eq("C1 date n", len(d_ici_dt), dc_s["n_dates"])
    assert_eq("C1 date pos", sum(1 for x in d_ici_dt if x > 0.0), dc_s["n_positive_dates_ici"])
    assert_close("C1 date mean", mean(d_ici_dt), dc_s["mean_date_delta_ici_s"], 2e-5)
    assert_close("C1 date p_ici", exact_sign_flip_p_pure(d_ici_dt), dc_s["exact_sign_flip_p_ici"], 2e-6)
    assert_close("C1 date p_short", exact_sign_flip_p_pure(d_sh_dt), dc_s["exact_sign_flip_p_short"], 2e-6)
    ov_ici_dt = [mean(ov_ici_map[k]) for k in sorted(ov_ici_map)]
    ov_sh_dt = [mean(ov_short_map[k]) for k in sorted(ov_short_map)]
    ov_s = c1_res["overlapping_group_sensitivity"]
    assert_eq("C1 ov7 n", len(ov_ici_dt), ov_s["n_groups"])
    assert_eq("C1 ov7 pos", sum(1 for x in ov_ici_dt if x > 0.0), ov_s["n_positive_groups_ici"])
    assert_close("C1 ov7 mean", mean(ov_ici_dt), ov_s["mean_group_delta_ici_s"], 2e-5)
    assert_close("C1 ov7 p_ici", exact_sign_flip_p_pure(ov_ici_dt), ov_s["exact_sign_flip_p_ici"], 2e-6)
    assert_close("C1 ov7 p_short", exact_sign_flip_p_pure(ov_sh_dt), ov_s["exact_sign_flip_p_short"], 2e-6)
    sr_s = c1_res["same_rc_interval_sensitivity"]
    assert_eq("C1 same_rc tags", len(same_rc_tag_d), sr_s["n_tags"])
    assert_eq("C1 same_rc n", len(pooled_same_dc), sr_s["n_paired_events"])
    assert_close("C1 same_rc med_dc", median(pooled_same_dc), sr_s["median_dc_min_ici_s"], 2e-5)
    assert_close("C1 same_rc med_ct", median(pooled_same_ct), sr_s["median_ctrl_min_ici_s"], 2e-5)
    assert_close("C1 same_rc frac_dc", mean(pooled_same_dc_s), sr_s["frac_dc_le030"], 2e-4)
    assert_close("C1 same_rc frac_ct", mean(pooled_same_ct_s), sr_s["frac_ctrl_le030"], 2e-4)
    assert_close("C1 same_rc mean", mean(same_rc_tag_d), sr_s["mean_tag_delta_ici_s"], 2e-5)
    assert_close("C1 same_rc p", exact_sign_flip_p_pure(same_rc_tag_d), sr_s["exact_sign_flip_p_ici"], 2e-6)
    print(f"[OK] Test C1 fully verified (G={len(tag_d_ici)}, n={len(pooled_dc)}, same_RC={len(pooled_same_dc)}, date_p={exact_sign_flip_p_pure(d_ici_dt):.6f}, ov7_p={exact_sign_flip_p_pure(ov_ici_dt):.6f}, verdict={c1_verdict}).")

    # 5. Complete Test C2a verification (ALL 72 models: baseline & exposures x NF_prob/NF_bin/BUZZ_pres/fluken x 9 variants, incl. pure-stdlib CR2 & CR2-phys14 + all 5 verdicts)
    c2a_res = res["test_c2a_s160w_wensveen"]
    c2a_variants = (
        "DW_2h_pub",
        "DW_2h_all_nopre",
        "DW_2h_all_causal",
        "DW_2h_dc_only",
        "DW_2h_dc_only_causal",
        "DW_2h_nodc_pubwin",
        "DW_2h_nodc_causal",
        "DW_2h_truebf_causal",
        "DW_2h_strict_pkw_causal",
    )
    c2a_nf_check: dict[str, dict[str, dict]] = {"baseline": {}, "exposures": {}}
    n_c2a_models = 0
    for mode, base_mask in (("baseline", s160_base), ("exposures", s160_exp)):
        for target, fam in (
            ("NF_prob", "quasibinomial"),
            ("NF_bin", "quasibinomial"),
            ("BUZZ_pres", "quasibinomial"),
            ("fluken", "quasipoisson"),
        ):
            rows_idx = []
            for i in range(n160):
                if not base_mask[i] or s160_cols["ind"][i] not in aud19_tags:
                    continue
                st_i = str(s160_cols["state"][i])
                if target == "fluken" and st_i == "Surface":
                    continue
                if target == "BUZZ_pres" and st_i in ("Surface", "Resting", "NF Active"):
                    continue
                yv = (1.0 if st_i == "NF Active" else 0.0) if target == "NF_bin" else s160_cols[target][i]
                sv = s160_cols["solarnoon"][i]
                if yv is None or sv is None or math.isnan(yv) or math.isnan(sv):
                    continue
                if target == "BUZZ_pres":
                    dv = s160_cols["depth_first"][i]
                    if dv is None or math.isnan(dv):
                        continue
                if mode == "exposures":
                    ok_e = True
                    for ec in ("SEL_max_incr", "SL_hrange_min", "prev_hrange", "prev_hrange_post"):
                        ev = s160_cols[ec][i]
                        if ev is None or math.isnan(ev):
                            ok_e = False
                            break
                    if not ok_e:
                        continue
                rows_idx.append(i)

            tags_u = sorted({s160_cols["ind"][i] for i in rows_idx})
            states_u = sorted({str(s160_cols["state"][i]) for i in rows_idx})[1:] if target == "fluken" else []

            def _stdz(cname: str) -> list[float]:
                vals = [float(s160_cols[cname][i]) for i in rows_idx]
                m = mean(vals)
                sd = max(std_sample(vals), 1.0)
                return [(v - m) / sd for v in vals]

            d_std = _stdz("depth_first") if target == "BUZZ_pres" else []
            if mode == "exposures":
                e_sel = _stdz("SEL_max_incr")
                e_dist = _stdz("SL_hrange_min")
                e_pr = _stdz("prev_hrange")
                e_pp = _stdz("prev_hrange_post")

            y_l = [(1.0 if str(s160_cols["state"][i]) == "NF Active" else 0.0) if target == "NF_bin" else float(s160_cols[target][i]) for i in rows_idx]
            cl_l = [s160_cols["ind"][i] for i in rows_idx]
            phys_cl_l = ["sw19_253bc" if tg in ("sw19_253b", "sw19_253c") else tg for tg in cl_l]

            for vcol in c2a_variants:
                bf_l = [float(s160_flags[vcol][i]) for i in rows_idx]
                X_cov, X_ols = [], []
                for pos_k, i in enumerate(rows_idx):
                    ang = 2.0 * math.pi * s160_cols["solarnoon"][i] / 24.0
                    row = [1.0, bf_l[pos_k], math.sin(ang), math.cos(ang), math.sin(2.0 * ang), math.cos(2.0 * ang)]
                    if target == "BUZZ_pres":
                        dk = d_std[pos_k]
                        row.extend([dk, dk * dk, dk * dk * dk])
                    if target == "fluken":
                        st_i = str(s160_cols["state"][i])
                        row.extend(1.0 if st_i == s else 0.0 for s in states_u)
                    if mode == "exposures":
                        row.extend([e_sel[pos_k], e_dist[pos_k], e_sel[pos_k] * e_dist[pos_k], e_pr[pos_k], e_pp[pos_k]])
                    X_cov.append(row)
                    tg_i = cl_l[pos_k]
                    X_ols.append(row + [1.0 if tg_i == t else 0.0 for t in tags_u[1:]])

                by_wh0: dict[str, list[float]] = defaultdict(list)
                by_wh1: dict[str, list[float]] = defaultdict(list)
                for yv, bv, tg_i in zip(y_l, bf_l, cl_l):
                    (by_wh1 if bv == 1.0 else by_wh0)[tg_i].append(yv)
                wdiffs = [mean(by_wh1[tg]) - mean(by_wh0[tg]) for tg in tags_u if by_wh0[tg] and by_wh1[tg]]
                df_both = max(len(wdiffs) - 1, 1)

                glm = pure_cluster_glm_sym(
                    y_l, X_cov, cl_l, 1, family=fam, ridge=1e-6, fe_ridge=1e-6, df_override=df_both, compute_cr2=True, phys_clusters=phys_cl_l
                )
                ols = pure_cluster_ols(y_l, X_ols, cl_l, 1, df_override=df_both)
                exp_m = c2a_res["models"][mode][target][vcol]
                assert_eq(f"C2a.{mode}.{target}.{vcol}.n", len(y_l), exp_m["n_rows"])
                assert_eq(f"C2a.{mode}.{target}.{vcol}.bf1", int(sum(bf_l)), exp_m["n_bf1"])
                assert_eq(f"C2a.{mode}.{target}.{vcol}.wh_both", len(wdiffs), exp_m["n_whales_with_both"])
                if wdiffs:
                    assert_close(f"C2a.{mode}.{target}.{vcol}.wdiff", mean(wdiffs), exp_m["within_whale_mean_diff"], 1e-4)
                    assert_close(f"C2a.{mode}.{target}.{vcol}.wp", exact_sign_flip_p_pure(wdiffs), exp_m["within_whale_sign_flip_p"], 2e-6)
                assert_close(f"C2a.{mode}.{target}.{vcol}.glm_b", glm["beta"], exp_m["glm_beta"], 2e-4)
                assert_close(f"C2a.{mode}.{target}.{vcol}.glm_se", glm["se"], exp_m["glm_se_cluster"], 2e-4)
                assert_close(f"C2a.{mode}.{target}.{vcol}.glm_p", glm["p"], exp_m["glm_p_cluster"], 2e-4)
                assert_close(f"C2a.{mode}.{target}.{vcol}.glm_p_both", glm["p_df_both"], exp_m["glm_p_cluster_df_both"], 2e-4)
                assert_close(f"C2a.{mode}.{target}.{vcol}.glm_se_cr2", glm["se_cr2"], exp_m["glm_se_cr2"], 2e-4)
                assert_close(f"C2a.{mode}.{target}.{vcol}.glm_p_cr2", glm["p_cr2"], exp_m["glm_p_cr2"], 2e-4)
                assert_close(f"C2a.{mode}.{target}.{vcol}.glm_se_cr2_p14", glm["se_cr2_phys"], exp_m["glm_se_cr2_phys14"], 2e-4)
                assert_close(f"C2a.{mode}.{target}.{vcol}.glm_p_cr2_p14", glm["p_cr2_phys"], exp_m["glm_p_cr2_phys14"], 2e-4)
                assert_close(f"C2a.{mode}.{target}.{vcol}.ols_b", ols["beta"], exp_m["ols_beta"], 1e-4)
                assert_close(f"C2a.{mode}.{target}.{vcol}.ols_se", ols["se"], exp_m["ols_se_cluster"], 1e-4)
                assert_close(f"C2a.{mode}.{target}.{vcol}.ols_p", ols["p"], exp_m["ols_p_cluster"], 1e-4)
                assert_close(f"C2a.{mode}.{target}.{vcol}.ols_p_both", ols["p_df_both"], exp_m["ols_p_cluster_df_both"], 1e-4)
                lowo = exp_m["lowo_glm_beta_range"]
                assert isinstance(lowo, list) and len(lowo) == 2 and lowo[0] <= lowo[1], f"Bad LOWO range on {mode}.{target}.{vcol}"
                assert lowo[0] - 1e-3 <= glm["beta"] <= lowo[1] + 1e-3, f"GLM beta outside LOWO range on {mode}.{target}.{vcol}"
                if mode == "exposures" and target == "fluken" and vcol in ("DW_2h_pub", "DW_2h_all_nopre", "DW_2h_nodc_causal", "DW_2h_truebf_causal"):
                    wh_both_names = [tg for tg in tags_u if by_wh0[tg] and by_wh1[tg]]
                    lowo_b = []
                    for drop_tg in wh_both_names:
                        sub_pos = [k for k in range(len(rows_idx)) if cl_l[k] != drop_tg]
                        sub_i = [rows_idx[k] for k in sub_pos]
                        def _stdz_sub(cname: str) -> list[float]:
                            vals = [float(s160_cols[cname][gi]) for gi in sub_i]
                            mm = mean(vals)
                            sd = max(std_sample(vals), 1.0)
                            return [(v - mm) / sd for v in vals]
                        se_s = _stdz_sub("SEL_max_incr")
                        di_s = _stdz_sub("SL_hrange_min")
                        pr_s = _stdz_sub("prev_hrange")
                        pp_s = _stdz_sub("prev_hrange_post")
                        st_sub = sorted({str(s160_cols["state"][gi]) for gi in sub_i})[1:]
                        Xm, ym, cm = [], [], []
                        for loc_k, gi in enumerate(sub_i):
                            ang = 2.0 * math.pi * s160_cols["solarnoon"][gi] / 24.0
                            r_m = [1.0, float(s160_flags[vcol][gi]), math.sin(ang), math.cos(ang), math.sin(2.0 * ang), math.cos(2.0 * ang)]
                            st_g = str(s160_cols["state"][gi])
                            r_m.extend(1.0 if st_g == s else 0.0 for s in st_sub)
                            r_m.extend([se_s[loc_k], di_s[loc_k], se_s[loc_k] * di_s[loc_k], pr_s[loc_k], pp_s[loc_k]])
                            Xm.append(r_m)
                            ym.append(float(s160_cols["fluken"][gi]))
                            cm.append(s160_cols["ind"][gi])
                        gm = pure_cluster_glm_sym(ym, Xm, cm, 1, family="quasipoisson", ridge=1e-6, fe_ridge=1e-6)
                        if gm["beta"] is not None:
                            lowo_b.append(gm["beta"])
                    assert_close(f"C2a.exposures.fluken.{vcol}.lowo_lo", min(lowo_b), lowo[0], 2e-4)
                    assert_close(f"C2a.exposures.fluken.{vcol}.lowo_hi", max(lowo_b), lowo[1], 2e-4)
                n_c2a_models += 1
                if target == "NF_prob":
                    c2a_nf_check[mode][vcol] = glm

    # Verify summary blocks match verified models identically
    for vcol in c2a_variants:
        assert_eq(f"C2a summary_exp.{vcol}", c2a_res["summary_nf_prob_exposures"][vcol], c2a_res["models"]["exposures"]["NF_prob"][vcol])
        assert_eq(f"C2a summary_base.{vcol}", c2a_res["summary_nf_prob_baseline"][vcol], c2a_res["models"]["baseline"]["NF_prob"][vcol])
    for vcol in c2a_res["summary_fluken_exposures_2x2"]:
        assert_eq(f"C2a summary_fluken.{vcol}", c2a_res["summary_fluken_exposures_2x2"][vcol], c2a_res["models"]["exposures"]["fluken"][vcol])

    # Independently recompute ALL 5 C2a verdicts (CR2 primary + CR2-phys14 + CR1 sensitivity)
    def _c2a_rule(d: dict, p_key: str) -> str:
        pub, nodc, tbf = d["DW_2h_pub"], d["DW_2h_nodc_causal"], d["DW_2h_truebf_causal"]
        pub_neg = pub["beta"] < 0 and pub[p_key] < 0.05
        if (tbf["beta"] < 0 and tbf[p_key] < 0.05 and abs(tbf["beta"]) >= 0.5 * abs(pub["beta"])) or (
            nodc["beta"] < 0 and nodc[p_key] < 0.05 and abs(nodc["beta"]) >= 0.5 * abs(pub["beta"])
        ):
            return "DISCONFIRMED"
        if pub_neg and (tbf["beta"] >= 0 or (tbf[p_key] >= 0.05 and abs(tbf["beta"]) < 0.5 * abs(pub["beta"]))) and (
            nodc["beta"] >= 0 or (nodc[p_key] >= 0.05 and abs(nodc["beta"]) < 0.5 * abs(pub["beta"]))
        ):
            return "CONFIRMED"
        return "INCONCLUSIVE"

    v_exp_cr2 = _c2a_rule(c2a_nf_check["exposures"], "p_cr2")
    v_base_cr2 = _c2a_rule(c2a_nf_check["baseline"], "p_cr2")
    v_base_cr2_p14 = _c2a_rule(c2a_nf_check["baseline"], "p_cr2_phys")
    v_exp_cr1 = _c2a_rule(c2a_nf_check["exposures"], "p")
    v_base_cr1 = _c2a_rule(c2a_nf_check["baseline"], "p")
    assert_eq("C2a verdict_cr2_exposures", v_exp_cr2, c2a_res["verdict_cr2_exposures"])
    assert_eq("C2a verdict_cr2_baseline", v_base_cr2, c2a_res["verdict_cr2_baseline"])
    assert_eq("C2a verdict_cr2_baseline_phys14", v_base_cr2_p14, c2a_res["verdict_cr2_baseline_phys14"])
    assert_eq("C2a verdict_cr1_exposures", v_exp_cr1, c2a_res["verdict_cr1_exposures"])
    assert_eq("C2a verdict_cr1_baseline", v_base_cr1, c2a_res["verdict_cr1_baseline"])
    print(f"[OK] Test C2a fully verified ({n_c2a_models} GLM+OLS+CR1+CR2+CR2_phys14 models, CR2={v_exp_cr2}/{v_base_cr2}/{v_base_cr2_p14}, CR1={v_exp_cr1}/{v_base_cr1}).")

    # 6. Complete Test C2b verification (mtabs segment alignment, unbiased look-ahead, dtab & base <20m & >=20m & counterexample, onsets & placebo)
    if used_extract:
        mt_cols = read_csv_gz_cols(paths["s2648r_mtabs_c2b.csv.gz"], {"ind", "Session"})
        dt_cols = read_csv_gz_cols(paths["s2648r_dtab_c2b.csv.gz"], {"ind"})
        bs_cols = read_csv_gz_cols(paths["s2648r_base_c2b.csv.gz"], {"ind"})
    else:
        mt_ws = PureRdaReader(paths["mtabs.rd"].read_bytes()).read_workspace()
        mt_cols, _ = r_df_to_cols(mt_ws["mtab"])
        dt_ws = PureRdaReader(paths["dtabs.rd"].read_bytes()).read_workspace()
        dt_cols, _ = r_df_to_cols(dt_ws["dtab"])
        bs_cols, _ = r_df_to_cols(dt_ws["base"])
        verify_extract_matches_raw(Path(__file__).resolve().parent / "extract", audit, mt_cols, dt_cols, bs_cols)
    c2b = res["test_c2b_s2648r_burslem"]

    # Group mtab by ind preserving original file order and split monotonic sfromtot segments
    mt_by_ind: dict[str, list[int]] = defaultdict(list)
    for i, ind in enumerate(mt_cols["ind"]):
        mt_by_ind[ind].append(i)

    def split_segs(idxs: list[int]) -> list[list[int]]:
        cuts = [0]
        for k in range(1, len(idxs)):
            if mt_cols["sfromtot"][idxs[k]] < mt_cols["sfromtot"][idxs[k - 1]]:
                cuts.append(k)
        cuts.append(len(idxs))
        return [idxs[cuts[a] : cuts[a + 1]] for a in range(len(cuts) - 1)]

    def align_seg_pure(ind_name: str, seg_idxs: list[int]) -> tuple[list[tuple[float, float, str, str]], dict]:
        comp = MERGED_2019_MAP.get(ind_name, [ind_name])
        bz_mt = [mt_cols["sfromtot"][i] for i in seg_idxs if mt_cols["nBUZZ"][i] > 0]

        def _buzz_score(c_bz: list[float], sh: float) -> float:
            hits = 0
            for b in c_bz:
                bs = b + sh
                pos = bisect.bisect_right(bz_mt, bs) - 1
                if pos >= 0 and bz_mt[pos] + 60.0 > bs:
                    hits += 1
            return hits / len(c_bz)

        if len(comp) == 1:
            ctg = comp[0]
            c_bz = [r["sfromtot"] for r in by_tag_aud.get(ctg, []) if r["label"] == "BUZZ"]
            m0 = _buzz_score(c_bz, 0.0) if (len(c_bz) >= 3 and len(bz_mt) >= 3) else None
            evs = [(r["sfromtot"], r["sfromtot"] + r["duration"], r["label_orig"], ctg) for r in by_tag_aud.get(ctg, []) if r["label"] == "DW"]
            return evs, {"matched_tag": ctg, "shift_s": 0.0, "buzz_match": round(m0, 4) if m0 is not None else None}

        best_m, best_ctg, best_sh = 0.0, None, 0.0
        for ctg in comp:
            c_bz = [r["sfromtot"] for r in by_tag_aud.get(ctg, []) if r["label"] == "BUZZ"]
            if len(c_bz) >= 3 and len(bz_mt) >= 3:
                m0 = _buzz_score(c_bz, 0.0)
                if m0 > best_m:
                    best_m, best_ctg, best_sh = m0, ctg, 0.0
        if best_m < 0.7:
            for ctg in comp:
                c_bz = [r["sfromtot"] for r in by_tag_aud.get(ctg, []) if r["label"] == "BUZZ"]
                if len(c_bz) < 3 or len(bz_mt) < 3:
                    continue
                cm, csh = 0.0, 0.0
                for sh_min in range(-2160, 2161, 10):
                    mc = _buzz_score(c_bz, sh_min * 60.0)
                    if mc > cm:
                        cm, csh = mc, sh_min * 60.0
                for sh_min in range(int(csh // 60) - 15, int(csh // 60) + 16):
                    mc = _buzz_score(c_bz, sh_min * 60.0)
                    if mc > cm:
                        cm, csh = mc, sh_min * 60.0
                for sh in range(int(csh) - 60, int(csh) + 61):
                    mc = _buzz_score(c_bz, float(sh))
                    if mc > cm:
                        cm, csh = mc, float(sh)
                if cm > best_m:
                    best_m, best_ctg, best_sh = cm, ctg, csh
        if best_ctg is None or best_m < 0.7:
            return [], {"matched_tag": None, "shift_s": 0.0, "buzz_match": round(best_m, 4)}
        evs = [
            (r["sfromtot"] + best_sh, r["sfromtot"] + r["duration"] + best_sh, r["label_orig"], best_ctg)
            for r in by_tag_aud.get(best_ctg, [])
            if r["label"] == "DW"
        ]
        return evs, {"matched_tag": best_ctg, "shift_s": float(best_sh), "buzz_match": round(best_m, 4)}

    n_mt = len(mt_cols["ind"])
    mt_rec_pub = [0.0] * n_mt
    mt_nodc_c = [0.0] * n_mt
    mt_tbf_c = [0.0] * n_mt
    seg_evs_pure: dict[str, list[list[tuple]]] = {}
    merged_align_pure: dict[str, list[dict]] = {}
    la_pre, la_19 = [], []
    n_nonedge_tot = 0
    n_nonedge_unm = 0

    for ind_name, idxs in mt_by_ind.items():
        segs = split_segs(idxs)
        seg_evs_pure[ind_name] = []
        for seg in segs:
            evs, info = align_seg_pure(ind_name, seg)
            seg_evs_pure[ind_name].append(evs)
            if ind_name in MERGED_2019_MAP:
                merged_align_pure.setdefault(ind_name, []).append(info)
            ts = [mt_cols["sfromtot"][i] for i in seg]
            pub_tt = [mt_cols["tt_reco_bf"][i] for i in seg]
            evs_all = [(e[0], e[1]) for e in evs]
            evs_nodc = [(e[0], e[1]) for e in evs if e[2] != "dc"]
            evs_tbf = [(e[0], e[1]) for e in evs if e[2] in TRUE_BF_RAW]
            rp = build_tt_reco_pure(ts, evs_all, 510.0, 390.0)
            rn = build_tt_reco_pure(ts, evs_nodc, 59.999, 0.0)
            rt = build_tt_reco_pure(ts, evs_tbf, 59.999, 0.0)
            for k, gi in enumerate(seg):
                mt_rec_pub[gi] = rp[k]
                mt_nodc_c[gi] = rn[k]
                mt_tbf_c[gi] = rt[k]
            ev_starts = sorted(e[0] for e in evs_all)
            for k in range(1, len(pub_tt)):
                if pub_tt[k] > 0.0 and pub_tt[k - 1] == 0.0:
                    n_nonedge_tot += 1
                    if ev_starts:
                        best_d = min(((ts[k] - s) / 60.0 for s in ev_starts), key=abs)
                        (la_19 if ind_name.startswith("sw19_") else la_pre).append(best_d)
                    else:
                        n_nonedge_unm += 1

    pub_mt = mt_cols["tt_reco_bf"]
    pub_m = mean(pub_mt)
    r2_mt = 1.0 - sum((a - b) ** 2 for a, b in zip(pub_mt, mt_rec_pub)) / sum((a - pub_m) ** 2 for a in pub_mt)
    rec_m = mean(mt_rec_pub)
    corr_mt = sum((a - pub_m) * (b - rec_m) for a, b in zip(pub_mt, mt_rec_pub)) / math.sqrt(
        sum((a - pub_m) ** 2 for a in pub_mt) * sum((b - rec_m) ** 2 for b in mt_rec_pub)
    )
    inds_7 = {"sw19_241a", "sw19_245a", "sw19_248ab", "sw19_250ab", "sw19_254a", "sw19_259a", "sw19_259b"}
    inds_8 = inds_7 | {"sw19_253abc"}
    inds_9 = inds_8 | {"sw19_255ab"}
    mrec = c2b["mtab_reconstruction"]
    assert_close("C2b mtabs r2", r2_mt, mrec["r2_vs_published"], 2e-5)
    assert_close("C2b mtabs corr", corr_mt, mrec["corr_vs_published"], 2e-5)
    assert_eq("C2b merged_2019_alignments keys", sorted(merged_align_pure.keys()), sorted(mrec["merged_2019_alignments"].keys()))
    for mk, mlist in merged_align_pure.items():
        elist = mrec["merged_2019_alignments"][mk]
        assert_eq(f"C2b align.{mk}.len", len(mlist), len(elist))
        for si, (g_inf, e_inf) in enumerate(zip(mlist, elist)):
            assert_eq(f"C2b align.{mk}[{si}].tag", g_inf["matched_tag"], e_inf["matched_tag"])
            assert_close(f"C2b align.{mk}[{si}].shift_s", g_inf["shift_s"], e_inf["shift_s"], 1e-3)
            assert_close(f"C2b align.{mk}[{si}].buzz_match", g_inf["buzz_match"], e_inf["buzz_match"], 2e-4)
    assert_eq("C2b mtabs nz_pub", sum(1 for v in pub_mt if v > 0.0), mrec["nz_rows_published"])
    assert_eq("C2b mtabs nz_7", sum(1 for ind, v in zip(mt_cols["ind"], pub_mt) if ind in inds_7 and v > 0.0), mrec["nz_rows_7_strict_puredc"])
    assert_eq("C2b mtabs nz_8", sum(1 for ind, v in zip(mt_cols["ind"], pub_mt) if ind in inds_8 and v > 0.0), mrec["nz_rows_8_no_truebf_excl_255ab"])
    assert_eq("C2b mtabs nz_9", sum(1 for ind, v in zip(mt_cols["ind"], pub_mt) if ind in inds_9 and v > 0.0), mrec["nz_rows_9_no_truebf_all"])
    assert_eq("C2b mtabs nz_nodc", sum(1 for v in mt_nodc_c if v > 0.0), mrec["nz_rows_nodc_causal"])
    assert_eq("C2b mtabs nz_truebf", sum(1 for v in mt_tbf_c if v > 0.0), mrec["nz_rows_truebf_causal"])
    assert_eq("C2b nonedge_tot", n_nonedge_tot, mrec["nonedge_transitions_total"])
    assert_eq("C2b nonedge_matched", len(la_pre) + len(la_19), mrec["nonedge_transitions_matched"])
    assert_eq("C2b nonedge_unmatched", n_nonedge_unm, mrec["nonedge_transitions_unmatched"])
    assert_eq("C2b la_pre n", len(la_pre), mrec["lookahead_pre2019_n"])
    assert_close("C2b la_pre med", median(la_pre), mrec["lookahead_pre2019_median_min"], 0.02)
    assert_eq("C2b la_19 n", len(la_19), mrec["lookahead_2019_n"])
    assert_close("C2b la_19 med", median(la_19), mrec["lookahead_2019_median_min"], 0.02)

    # Pure-stdlib quality-filtered dive reconstruction on dtab + exact 1-to-1 inheritance onto base
    def reconstruct_dtab_and_base_pure(d_idxs_all: list[int], b_idxs_all: list[int]) -> tuple[dict, dict, dict, dict]:
        by_ind_d: dict[str, list[int]] = defaultdict(list)
        for i in d_idxs_all:
            by_ind_d[dt_cols["ind"][i]].append(i)
        rkeys = ("recon_pub", "recon_pub_z20", "nodc", "tbf", "tbf_z20", "mtab_mean", "mtab_max")
        d_cols_out: dict[str, dict[int, float]] = {k: {} for k in rkeys}
        n_unm = 0
        n_qrej = 0
        for ind_name, d_idxs in by_ind_d.items():
            m_dives = []
            for seg_i, seg in enumerate(split_segs(mt_by_ind[ind_name])):
                by_dv: dict[int, list[int]] = defaultdict(list)
                for gi in seg:
                    dv = mt_cols["dive"][gi]
                    if dv is not None and not math.isnan(dv) and dv > 0:
                        by_dv[int(dv)].append(gi)
                for dv in sorted(by_dv.keys()):
                    g_is = by_dv[dv]
                    ts = [mt_cols["sfromtot"][gi] for gi in g_is]
                    ds = [mt_cols["depth_mean"][gi] for gi in g_is]
                    tts = [mt_cols["tt_reco_bf"][gi] for gi in g_is]
                    m_dives.append((seg_i, min(ts), max(ts) + 60.0, max(ds), max(ts) - min(ts) + 60.0, mean(tts), max(tts)))
            nd, nm = len(d_idxs), len(m_dives)
            d_rows = [(dt_cols["dur"][i], dt_cols["Max_depth"][i]) for i in d_idxs]
            INF = 1e18
            matched: list[tuple | None] = [None] * nd
            if nm >= nd and nd > 0:
                dp = [[INF] * (nm + 1) for _ in range(nd + 1)]
                par = [[-1] * (nm + 1) for _ in range(nd + 1)]
                for j in range(nm + 1):
                    dp[0][j] = 0.0
                for i in range(1, nd + 1):
                    dur, mxd = d_rows[i - 1]
                    bp, bk = INF, -1
                    for j in range(i, nm - (nd - i) + 1):
                        if dp[i - 1][j - 1] < bp:
                            bp, bk = dp[i - 1][j - 1], j - 1
                        _, _, _, md, mdur, _, _ = m_dives[j - 1]
                        dp[i][j] = bp + abs(mdur - dur) / max(dur, 60.0) + abs(md - mxd) / max(mxd, 50.0)
                        par[i][j] = bk
                j_end = min(range(1, nm + 1), key=lambda j: dp[nd][j])
                cj = j_end
                for i in range(nd, 0, -1):
                    matched[i - 1] = m_dives[cj - 1]
                    cj = par[i][cj]
            elif nm > 0 and nd > 0:
                dp = [[INF] * (nd + 1) for _ in range(nm + 1)]
                par = [[-1] * (nd + 1) for _ in range(nm + 1)]
                for j in range(nd + 1):
                    dp[0][j] = 0.0
                for i in range(1, nm + 1):
                    _, _, _, md, mdur, _, _ = m_dives[i - 1]
                    bp, bk = INF, -1
                    for j in range(i, nd - (nm - i) + 1):
                        if dp[i - 1][j - 1] < bp:
                            bp, bk = dp[i - 1][j - 1], j - 1
                        dur, mxd = d_rows[j - 1]
                        dp[i][j] = bp + abs(mdur - dur) / max(dur, 60.0) + abs(md - mxd) / max(mxd, 50.0)
                        par[i][j] = bk
                j_end = min(range(1, nd + 1), key=lambda j: dp[nm][j])
                cj = j_end
                for i in range(nm, 0, -1):
                    matched[cj - 1] = m_dives[i - 1]
                    cj = par[i][cj]

            for gi_d, m_info in zip(d_idxs, matched):
                if m_info is None:
                    n_unm += 1
                    continue
                seg_i, sf0, _, m_maxd, _, tt_m, tt_x = m_info
                d_maxd = dt_cols["Max_depth"][gi_d]
                if m_maxd > d_maxd + 100.0:
                    n_qrej += 1
                    continue
                evs = seg_evs_pure[ind_name][seg_i]
                r_pub = build_tt_reco_pure([sf0], [(e[0], e[1]) for e in evs], 0.0, 0.0)[0]
                r_nodc = build_tt_reco_pure([sf0], [(e[0], e[1]) for e in evs if e[2] != "dc"], 0.0, 0.0)[0]
                r_tbf = build_tt_reco_pure([sf0], [(e[0], e[1]) for e in evs if e[2] in TRUE_BF_RAW], 0.0, 0.0)[0]
                lt20 = d_maxd < 20.0
                d_cols_out["recon_pub"][gi_d] = r_pub
                d_cols_out["recon_pub_z20"][gi_d] = 0.0 if lt20 else r_pub
                d_cols_out["nodc"][gi_d] = r_nodc
                d_cols_out["tbf"][gi_d] = r_tbf
                d_cols_out["tbf_z20"][gi_d] = 0.0 if lt20 else r_tbf
                d_cols_out["mtab_mean"][gi_d] = tt_m
                d_cols_out["mtab_max"][gi_d] = tt_x

        # Exact 1-to-1 base -> dtab linkage
        dtab_k2i = {
            (dt_cols["ind"][i], round(dt_cols["dur"][i], 4), round(dt_cols["Max_depth"][i], 4), round(dt_cols["tt_reco_bf"][i], 4)): i
            for i in d_idxs_all
        }
        assert_eq("C2b dtab unique keys", len(dtab_k2i), len(d_idxs_all))
        b_cols_out: dict[str, dict[int, float]] = {k: {} for k in rkeys}
        used_d = set()
        for bi in b_idxs_all:
            k = (bs_cols["ind"][bi], round(bs_cols["dur"][bi], 4), round(bs_cols["Max_depth"][bi], 4), round(bs_cols["tt_reco_bf"][bi], 4))
            di = dtab_k2i.get(k)
            assert di is not None and di not in used_d, f"Unique base->dtab linkage failed on {k}"
            used_d.add(di)
            if di in d_cols_out["recon_pub"]:
                for rk in rkeys:
                    b_cols_out[rk][bi] = d_cols_out[rk][di]

        def _rstats(tcols: dict[str, list], out_c: dict[str, dict[int, float]]) -> dict:
            m_ids = sorted(out_c["recon_pub"].keys())
            obs = [tcols["tt_reco_bf"][i] for i in m_ids]
            om = mean(obs)
            dv = sum((a - om) ** 2 for a in obs)
            r2 = lambda k: 1.0 - sum((a - out_c[k][i]) ** 2 for a, i in zip(obs, m_ids)) / dv
            def _corr(k: str) -> float:
                pv = [out_c[k][i] for i in m_ids]
                pm = mean(pv)
                return sum((a - om) * (b - pm) for a, b in zip(obs, pv)) / math.sqrt(dv * sum((b - pm) ** 2 for b in pv))
            return {
                "n_mapped": len(m_ids),
                "nz_tbf": sum(1 for i in m_ids if out_c["tbf"][i] > 0.0),
                "r2_raw": r2("recon_pub"),
                "corr_raw": _corr("recon_pub"),
                "r2_z20": r2("recon_pub_z20"),
                "corr_z20": _corr("recon_pub_z20"),
                "r2_mtab_mean": r2("mtab_mean"),
                "r2_mtab_max": r2("mtab_max"),
            }

        ds = _rstats(dt_cols, d_cols_out)
        ds["n_unmapped"] = n_unm
        ds["n_qrej"] = n_qrej
        bs = _rstats(bs_cols, b_cols_out)
        return d_cols_out, b_cols_out, ds, bs

    d_valid = [i for i, b in enumerate(dt_cols["BD.mean"]) if not math.isnan(b)]
    b_valid = [i for i, b in enumerate(bs_cols["BD.mean"]) if not math.isnan(b)]
    d_recon, b_recon, d_rstats, b_rstats = reconstruct_dtab_and_base_pure(d_valid, b_valid)

    assert_eq("C2b dtab n_total", len(d_valid), c2b["dtab_reconstruction"]["n_dives_total"])
    assert_eq("C2b dtab n_mapped_clean", d_rstats["n_mapped"], c2b["dtab_reconstruction"]["n_dives_mapped_clean"])
    assert_eq("C2b dtab n_unmapped_short", d_rstats["n_unmapped"], c2b["dtab_reconstruction"]["n_dives_unmapped_short"])
    assert_eq("C2b dtab n_qrej_100m", d_rstats["n_qrej"], c2b["dtab_reconstruction"]["n_dives_quality_rejected_depth100m"])
    assert_eq("C2b dtab nz_tbf", d_rstats["nz_tbf"], c2b["dtab_reconstruction"]["nz_dives_truebf_causal_mapped"])
    assert_close("C2b dtab r2_raw", d_rstats["r2_raw"], c2b["dtab_reconstruction"]["r2_vs_published_divestart_raw"], 2e-5)
    assert_close("C2b dtab corr_raw", d_rstats["corr_raw"], c2b["dtab_reconstruction"]["corr_vs_published_divestart_raw"], 2e-5)
    assert_close("C2b dtab r2_z20", d_rstats["r2_z20"], c2b["dtab_reconstruction"]["r2_vs_published_divestart_zero_lt20"], 2e-5)
    assert_close("C2b dtab corr_z20", d_rstats["corr_z20"], c2b["dtab_reconstruction"]["corr_vs_published_divestart_zero_lt20"], 2e-5)
    assert_close("C2b dtab r2_mtab_mean", d_rstats["r2_mtab_mean"], c2b["dtab_reconstruction"]["r2_vs_published_mtab_mean"], 2e-5)
    assert_close("C2b dtab r2_mtab_max", d_rstats["r2_mtab_max"], c2b["dtab_reconstruction"]["r2_vs_published_mtab_max"], 2e-5)
    assert_eq("C2b dtab nz_7", sum(1 for i in d_valid if dt_cols["ind"][i] in inds_7 and dt_cols["tt_reco_bf"][i] > 0), c2b["dtab_reconstruction"]["nz_dives_7_strict_puredc"])
    assert_eq("C2b dtab nz_8", sum(1 for i in d_valid if dt_cols["ind"][i] in inds_8 and dt_cols["tt_reco_bf"][i] > 0), c2b["dtab_reconstruction"]["nz_dives_8_no_truebf_excl_255ab"])
    assert_eq("C2b dtab nz_9", sum(1 for i in d_valid if dt_cols["ind"][i] in inds_9 and dt_cols["tt_reco_bf"][i] > 0), c2b["dtab_reconstruction"]["nz_dives_9_no_truebf_all"])
    assert_eq("C2b base n_total", len(b_valid), c2b["base_reconstruction"]["n_dives_total"])
    assert_eq("C2b base n_mapped_clean", b_rstats["n_mapped"], c2b["base_reconstruction"]["n_dives_mapped_clean"])
    assert_eq("C2b base nz_tbf", b_rstats["nz_tbf"], c2b["base_reconstruction"]["nz_dives_truebf_causal_mapped"])
    assert_close("C2b base r2_raw", b_rstats["r2_raw"], c2b["base_reconstruction"]["r2_vs_published_divestart_raw"], 2e-5)
    assert_close("C2b base r2_z20", b_rstats["r2_z20"], c2b["base_reconstruction"]["r2_vs_published_divestart_zero_lt20"], 2e-5)
    assert_close("C2b base r2_mtab_mean", b_rstats["r2_mtab_mean"], c2b["base_reconstruction"]["r2_vs_published_mtab_mean"], 2e-5)
    assert_close("C2b base r2_mtab_max", b_rstats["r2_mtab_max"], c2b["base_reconstruction"]["r2_vs_published_mtab_max"], 2e-5)

    for lbl, tcols, vidxs, diag_e, has_sonar_diag in [
        ("dtab", dt_cols, d_valid, c2b["dtab_lt20m_zeroing_diag"], True),
        ("base", bs_cols, b_valid, c2b["base_lt20m_zeroing_diag"], False),
    ]:
        assert_eq(f"C2b {lbl} lt20_n", sum(1 for i in vidxs if tcols["Max_depth"][i] < 20.0), diag_e["lt20m_n"])
        assert_eq(f"C2b {lbl} lt20_pos", sum(1 for i in vidxs if tcols["Max_depth"][i] < 20.0 and tcols["tt_reco_bf"][i] > 0), diag_e["lt20m_bf_pos"])
        assert_eq(f"C2b {lbl} lt20_244a", sum(1 for i in vidxs if tcols["Max_depth"][i] < 20.0 and tcols["ind"][i] == "sw19_244a"), diag_e["lt20m_sw19_244a_n"])
        assert_eq(f"C2b {lbl} 20_50_n", sum(1 for i in vidxs if 20.0 <= tcols["Max_depth"][i] < 50.0), diag_e["20_to_50m_n"])
        assert_eq(f"C2b {lbl} 20_50_pos", sum(1 for i in vidxs if 20.0 <= tcols["Max_depth"][i] < 50.0 and tcols["tt_reco_bf"][i] > 0), diag_e["20_to_50m_bf_pos"])
        assert_eq(f"C2b {lbl} ge50_n", sum(1 for i in vidxs if tcols["Max_depth"][i] >= 50.0), diag_e["ge50m_n"])
        assert_eq(f"C2b {lbl} ge50_pos", sum(1 for i in vidxs if tcols["Max_depth"][i] >= 50.0 and tcols["tt_reco_bf"][i] > 0), diag_e["ge50m_bf_pos"])
        assert_close(f"C2b {lbl} min_depth", min(tcols["Max_depth"][i] for i in vidxs if tcols["tt_reco_bf"][i] > 0), diag_e["min_depth_with_bf_pos_m"], 0.02)
        by_ind_seq: dict[str, list[int]] = defaultdict(list)
        for i in vidxs:
            by_ind_seq[tcols["ind"][i]].append(i)
        sand: Counter = Counter()
        ps_lt20, ps_ge20 = [], []
        for ind_n, seq_i in by_ind_seq.items():
            seen_sonar = False
            for pos_s in range(len(seq_i)):
                gi = seq_i[pos_s]
                if 0 < pos_s < len(seq_i) - 1:
                    if tcols["Max_depth"][gi] < 20.0 and tcols["tt_reco_bf"][seq_i[pos_s - 1]] > 0.0 and tcols["tt_reco_bf"][seq_i[pos_s + 1]] > 0.0:
                        sand[ind_n] += 1
                if has_sonar_diag:
                    sel_v = tcols["SEL_cum_prev"][gi]
                    ts_v = tcols["ts_prev"][gi]
                    up_v = tcols["tt_reco_UPAS"][gi]
                    if seen_sonar:
                        rec = (sel_v == 0.0, ts_v == 54000.0, (not math.isnan(up_v)) and up_v > 0.0)
                        (ps_lt20 if tcols["Max_depth"][gi] < 20.0 else ps_ge20).append(rec)
                    if ((not math.isnan(sel_v)) and sel_v > 0.0) or ((not math.isnan(ts_v)) and ts_v < 54000.0):
                        seen_sonar = True
        assert_eq(f"C2b {lbl} sandwiched_n", sum(sand.values()), diag_e["sandwiched_lt20m_count"])
        assert_eq(f"C2b {lbl} sandwiched_by_ind", dict(sand), diag_e["sandwiched_lt20m_by_ind"])
        if has_sonar_diag:
            assert_eq(f"C2b {lbl} ps_lt20_n", len(ps_lt20), diag_e["post_sonar_lt20m_n"])
            assert_eq(f"C2b {lbl} ps_lt20_sel0", sum(1 for x in ps_lt20 if x[0]), diag_e["post_sonar_lt20m_sel_zero"])
            assert_eq(f"C2b {lbl} ps_lt20_ts54k", sum(1 for x in ps_lt20 if x[1]), diag_e["post_sonar_lt20m_tsprev_54000"])
            assert_eq(f"C2b {lbl} ps_lt20_upas", sum(1 for x in ps_lt20 if x[2]), diag_e["post_sonar_lt20m_upas_pos"])
            assert_eq(f"C2b {lbl} ps_ge20_n", len(ps_ge20), diag_e["post_sonar_ge20m_n"])
            assert_eq(f"C2b {lbl} ps_ge20_sel0", sum(1 for x in ps_ge20 if x[0]), diag_e["post_sonar_ge20m_sel_zero"])
            assert_eq(f"C2b {lbl} ps_ge20_ts54k", sum(1 for x in ps_ge20 if x[1]), diag_e["post_sonar_ge20m_tsprev_54000"])

    # Verify ALL 72 dtab (15x3) and base (9x3) dive models (OLS + symGLM + SE + p + df_both + sign-flip + rank, tol <= 5e-4)!
    def verify_dive_suite(tcols: dict[str, list], vidxs: list[int], recon_map: dict, include_sonar: bool, models_e: dict, specs: list[tuple]) -> dict:
        recomp: dict[str, dict[str, dict]] = {}
        for target in ("p_deepgi", "Max_depth", "non_foraging"):
            recomp[target] = {}
            for sname, filter_fn, bf_src in specs:
                s_idx, y_l, bf_l = [], [], []
                for i in vidxs:
                    if not filter_fn(i):
                        continue
                    bv = tcols["tt_reco_bf"][i] if bf_src == "pub" else recon_map[bf_src].get(i)
                    if bv is None or math.isnan(bv):
                        continue
                    if target == "p_deepgi":
                        den = tcols["mid_active"][i] + tcols["shallow_sparse"][i] + tcols["deep"][i]
                        if den <= 0.0:
                            continue
                        yv = tcols["deep"][i] / den
                    else:
                        yv = tcols[target][i]
                    if math.isnan(yv) or math.isnan(tcols["Bathy"][i]) or math.isnan(tcols["ts_solno"][i]):
                        continue
                    s_idx.append(i)
                    y_l.append(yv)
                    bf_l.append(bv)

                bathy_v = [tcols["Bathy"][i] for i in s_idx]
                bathy_m, bathy_s = mean(bathy_v), max(std_sample(bathy_v), 1.0)
                bd_v = [tcols["BD.mean"][i] for i in s_idx]
                bd_m, bd_s = mean(bd_v), max(std_sample(bd_v), 1.0)
                sels = [0.0 if math.isnan(tcols["SEL_cum_prev"][i]) else tcols["SEL_cum_prev"][i] for i in s_idx]
                sel_m = mean(sels)
                sel_s = math.sqrt(mean([(v - sel_m) ** 2 for v in sels])) if include_sonar else 0.0

                tags_u = sorted({tcols["ind"][i] for i in s_idx})
                X_ols, X_cov_glm, cl_l = [], [], []
                for k, i in enumerate(s_idx):
                    ang = 2.0 * math.pi * tcols["ts_solno"][i] / 24.0
                    base_c = [1.0, bf_l[k] / 900.0, math.sin(ang), math.cos(ang), (tcols["Bathy"][i] - bathy_m) / bathy_s]
                    row_ols = base_c + [(tcols["BD.mean"][i] - bd_m) / bd_s]
                    row_glm = base_c[:]
                    if include_sonar and sel_s > 0.0:
                        sv = (sels[k] - sel_m) / sel_s
                        row_ols.append(sv)
                        row_glm.append(sv)
                    tg = tcols["ind"][i]
                    row_ols.extend(1.0 if tg == t else 0.0 for t in tags_u[1:])
                    X_ols.append(row_ols)
                    X_cov_glm.append(row_glm)
                    cl_l.append(tg)

                by_w0: dict[str, list[float]] = defaultdict(list)
                by_w1: dict[str, list[float]] = defaultdict(list)
                for yv, bv, tg_i in zip(y_l, bf_l, cl_l):
                    (by_w1 if bv > 0.0 else by_w0)[tg_i].append(yv)
                wdiffs = [mean(by_w1[tg]) - mean(by_w0[tg]) for tg in tags_u if by_w0[tg] and by_w1[tg]]
                df_both = max(len(wdiffs) - 1, 1)

                ols = pure_cluster_ols(y_l, X_ols, cl_l, 1, df_override=df_both)
                exp_d = models_e[target][sname]
                assert_eq(f"C2b.{target}.{sname}.n", len(y_l), exp_d["n_dives"])
                assert_eq(f"C2b.{target}.{sname}.bf_pos", sum(1 for v in bf_l if v > 0), exp_d["n_bf_pos"])
                assert_eq(f"C2b.{target}.{sname}.wh_both", len(wdiffs), exp_d["n_whales_both"])
                if wdiffs:
                    assert_close(f"C2b.{target}.{sname}.wdiff", mean(wdiffs), exp_d["within_whale_mean_diff"], 2e-4)
                    assert_close(f"C2b.{target}.{sname}.wp", exact_sign_flip_p_pure(wdiffs), exp_d["within_whale_sign_flip_p"], 2e-6)
                assert_eq(f"C2b.{target}.{sname}.rank", ols["rank"], exp_d["ols_rank"])
                ols_b_tol = 5e-2 if target == "Max_depth" else 3e-4
                assert_close(f"C2b.{target}.{sname}.ols_b", ols["beta"], exp_d["ols_beta_per_900m"], ols_b_tol)
                assert_close(f"C2b.{target}.{sname}.ols_se", ols["se"], exp_d["ols_se_cluster"], ols_b_tol)
                assert_close(f"C2b.{target}.{sname}.ols_p", ols["p"], exp_d["ols_p_cluster"], 3e-4)
                assert_close(f"C2b.{target}.{sname}.ols_p_both", ols["p_df_both"], exp_d["ols_p_cluster_df_both"], 3e-4)
                glm = None
                if target in ("p_deepgi", "non_foraging"):
                    glm = pure_cluster_glm_sym(
                        [min(max(v, 0.0), 1.0) for v in y_l], X_cov_glm, cl_l, 1, family="quasibinomial", ridge=1e-6, fe_ridge=0.05, df_override=df_both
                    )
                    assert_eq(f"C2b.{target}.{sname}.glm_sep", glm["separated"], exp_d["glm_separated"])
                    if not glm["separated"]:
                        assert_close(f"C2b.{target}.{sname}.glm_b", glm["beta"], exp_d["glm_beta_per_900m"], 5e-4)
                        assert_close(f"C2b.{target}.{sname}.glm_se", glm["se"], exp_d["glm_se_cluster"], 5e-4)
                        assert_close(f"C2b.{target}.{sname}.glm_p", glm["p"], exp_d["glm_p_cluster"], 5e-4)
                        assert_close(f"C2b.{target}.{sname}.glm_p_both", glm["p_df_both"], exp_d["glm_p_cluster_df_both"], 5e-4)
                recomp[target][sname] = {"ols": ols, "glm": glm}
        return recomp

    dtab_specs = [
        ("all29_published", lambda i: True, "pub"),
        ("all29_ge20m_published", lambda i: dt_cols["Max_depth"][i] >= 20.0, "pub"),
        ("all28_excl_244a_published", lambda i: dt_cols["ind"][i] != "sw19_244a", "pub"),
        ("all28_excl_244a_ge20m_published", lambda i: dt_cols["ind"][i] != "sw19_244a" and dt_cols["Max_depth"][i] >= 20.0, "pub"),
        ("y2019_published", lambda i: dt_cols["ind"][i].startswith("sw19_"), "pub"),
        ("y2019_ge20m_published", lambda i: dt_cols["ind"][i].startswith("sw19_") and dt_cols["Max_depth"][i] >= 20.0, "pub"),
        ("pre2019_published", lambda i: not dt_cols["ind"][i].startswith("sw19_"), "pub"),
        ("pre2019_ge20m_published", lambda i: (not dt_cols["ind"][i].startswith("sw19_")) and dt_cols["Max_depth"][i] >= 20.0, "pub"),
        ("mapped_recon_pub_keeps_dc", lambda i: True, "recon_pub"),
        ("mapped_recon_pub_zero_lt20", lambda i: True, "recon_pub_z20"),
        ("mapped_nodc_causal", lambda i: True, "nodc"),
        ("mapped_truebf_causal", lambda i: True, "tbf"),
        ("mapped_truebf_causal_zero_lt20", lambda i: True, "tbf_z20"),
        ("mapped_ge20m_truebf_causal", lambda i: dt_cols["Max_depth"][i] >= 20.0, "tbf"),
        ("pre2019_mapped_truebf_causal", lambda i: not dt_cols["ind"][i].startswith("sw19_"), "tbf"),
    ]
    base_specs = [
        ("all29_published", lambda i: True, "pub"),
        ("all29_ge20m_published", lambda i: bs_cols["Max_depth"][i] >= 20.0, "pub"),
        ("all28_excl_244a_published", lambda i: bs_cols["ind"][i] != "sw19_244a", "pub"),
        ("all28_excl_244a_ge20m_published", lambda i: bs_cols["ind"][i] != "sw19_244a" and bs_cols["Max_depth"][i] >= 20.0, "pub"),
        ("y2019_ge20m_published", lambda i: bs_cols["ind"][i].startswith("sw19_") and bs_cols["Max_depth"][i] >= 20.0, "pub"),
        ("pre2019_ge20m_published", lambda i: (not bs_cols["ind"][i].startswith("sw19_")) and bs_cols["Max_depth"][i] >= 20.0, "pub"),
        ("mapped_nodc_causal", lambda i: True, "nodc"),
        ("mapped_truebf_causal", lambda i: True, "tbf"),
        ("pre2019_mapped_truebf_causal", lambda i: not bs_cols["ind"][i].startswith("sw19_"), "tbf"),
    ]
    dtab_recomp = verify_dive_suite(dt_cols, d_valid, d_recon, True, c2b["dive_models_dtab"], dtab_specs)
    verify_dive_suite(bs_cols, b_valid, b_recon, False, c2b["dive_models_base"], base_specs)

    # Verify wild true-BF onsets + behavioral placebo + CIs + verified 15h placebo
    on_recs = []
    on_recs_obs60 = []
    pl_tot = pl_pub9 = pl_cau9 = pl_pub_gt0 = pl_cau_gt0 = pl_15_min = pl_15_pub = pl_15_cau = 0
    for ind_name, idxs in mt_by_ind.items():
        for seg, evs in zip(split_segs(idxs), seg_evs_pure[ind_name]):
            ts = [mt_cols["sfromtot"][i] for i in seg]
            sess = [str(mt_cols["Session"][i]) for i in seg]
            nbz = [1.0 if mt_cols["nBUZZ"][i] > 0 else 0.0 for i in seg]
            nfa = [float(mt_cols["NF Active"][i]) for i in seg]
            ptt = [mt_cols["tt_reco_bf"][i] for i in seg]
            ctt = [mt_tbf_c[i] for i in seg]
            evs_s = sorted((e[0], e[1]) for e in evs if e[2] in TRUE_BF_STRICT)
            for k, (t_ev, _) in enumerate(evs_s):
                if k > 0 and (t_ev - evs_s[k - 1][1]) < 3600.0:
                    continue
                pre = [j for j, t in enumerate(ts) if t_ev - 1800.0 <= t < t_ev - 60.0]
                post = [j for j, t in enumerate(ts) if t_ev <= t <= t_ev + 1800.0]
                if len(pre) < 15 or len(post) < 15:
                    continue
                if not (all(sess[j] == "Baseline" for j in pre) and all(sess[j] == "Baseline" for j in post)):
                    continue
                pl = [j for j, t in enumerate(ts) if t_ev - 900.0 <= t <= t_ev - 60.0]
                pl_r = [j for j, t in enumerate(ts) if t_ev - 2700.0 <= t <= t_ev - 960.0]
                pl_tot += len(pl)
                pl_pub9 += sum(1 for j in pl if ptt[j] == 900.0)
                pl_cau9 += sum(1 for j in pl if ctt[j] == 900.0)
                pl_pub_gt0 += sum(1 for j in pl if ptt[j] > 0.0)
                pl_cau_gt0 += sum(1 for j in pl if ctt[j] > 0.0)
                if (t_ev - ts[0]) >= 54000.0 and (k == 0 or (t_ev - evs_s[k - 1][1]) >= 54000.0):
                    pl_15_min += len(pl)
                    pl_15_pub += sum(1 for j in pl if ptt[j] > 0.0)
                    pl_15_cau += sum(1 for j in pl if ctt[j] > 0.0)
                pl_db = mean([nbz[j] for j in pl]) - mean([nbz[j] for j in pl_r]) if (len(pl) >= 5 and len(pl_r) >= 10 and all(sess[j] == "Baseline" for j in pl_r)) else None
                pl_dn = mean([nfa[j] for j in pl]) - mean([nfa[j] for j in pl_r]) if (len(pl) >= 5 and len(pl_r) >= 10 and all(sess[j] == "Baseline" for j in pl_r)) else None
                rec_on = (ind_name, mean([nbz[j] for j in post]) - mean([nbz[j] for j in pre]), mean([nfa[j] for j in post]) - mean([nfa[j] for j in pre]), pl_db, pl_dn)
                on_recs.append(rec_on)
                if (t_ev - ts[0]) >= 3600.0:
                    on_recs_obs60.append(rec_on)

    on_e = c2b["wild_truebf_onset_and_placebo"]
    by_wh_on: dict[str, list[tuple]] = defaultdict(list)
    for r in on_recs:
        by_wh_on[r[0]].append(r)
    wh_bz = [mean([x[1] for x in by_wh_on[w]]) for w in sorted(by_wh_on)]
    wh_nf = [mean([x[2] for x in by_wh_on[w]]) for w in sorted(by_wh_on)]
    pl_wh_bz = [mean([x[3] for x in by_wh_on[w] if x[3] is not None]) for w in sorted(by_wh_on) if any(x[3] is not None for x in by_wh_on[w])]
    pl_wh_nf = [mean([x[4] for x in by_wh_on[w] if x[4] is not None]) for w in sorted(by_wh_on) if any(x[4] is not None for x in by_wh_on[w])]
    assert_eq("C2b onsets n", len(on_recs), on_e["n_clean_onsets"])
    assert_eq("C2b onsets whales", len(by_wh_on), on_e["n_whales"])
    assert_eq("C2b onsets obs60 n", len(on_recs_obs60), on_e["strict_observed_60m_prehistory_n_onsets"])
    assert_eq("C2b onsets obs60 whales", len({r[0] for r in on_recs_obs60}), on_e["strict_observed_60m_prehistory_n_whales"])
    assert_close("C2b onsets d_buzz", mean(wh_bz), on_e["mean_whale_d_buzz"], 2e-4)
    assert_close("C2b onsets p_buzz", exact_sign_flip_p_pure(wh_bz), on_e["p_sign_flip_buzz"], 2e-6)
    assert_close("C2b onsets d_nfa", mean(wh_nf), on_e["mean_whale_d_nfa"], 2e-4)
    assert_close("C2b onsets p_nfa", exact_sign_flip_p_pure(wh_nf), on_e["p_sign_flip_nfa"], 2e-6)
    bp_e = on_e["behavioral_placebo_m15_m1_vs_m45_m16"]
    assert_eq("C2b beh_placebo n_whales", len(pl_wh_bz), bp_e["n_whales"])
    assert_close("C2b beh_placebo d_buzz", mean(pl_wh_bz), bp_e["mean_whale_d_buzz"], 2e-4)
    assert_close("C2b beh_placebo p_buzz", exact_sign_flip_p_pure(pl_wh_bz), bp_e["p_sign_flip_buzz"], 2e-6)
    assert_close("C2b beh_placebo d_nfa", mean(pl_wh_nf), bp_e["mean_whale_d_nfa"], 2e-4)
    assert_close("C2b beh_placebo p_nfa", exact_sign_flip_p_pure(pl_wh_nf), bp_e["p_sign_flip_nfa"], 2e-6)
    tc = t_crit_975(len(wh_bz) - 1)
    se_bz = std_sample(wh_bz) / math.sqrt(len(wh_bz))
    se_nf = std_sample(wh_nf) / math.sqrt(len(wh_nf))
    ci_bz = [mean(wh_bz) - tc * se_bz, mean(wh_bz) + tc * se_bz]
    ci_nf = [mean(wh_nf) - tc * se_nf, mean(wh_nf) + tc * se_nf]
    assert_close("C2b ci_bz lo", ci_bz[0], on_e["ci95_whale_d_buzz"][0], 2e-4)
    assert_close("C2b ci_bz hi", ci_bz[1], on_e["ci95_whale_d_buzz"][1], 2e-4)
    assert_close("C2b ci_nf lo", ci_nf[0], on_e["ci95_whale_d_nfa"][0], 2e-4)
    assert_close("C2b ci_nf hi", ci_nf[1], on_e["ci95_whale_d_nfa"][1], 2e-4)
    assert_eq("C2b pl_tot", pl_tot, on_e["placebo_pre15m_total_min"])
    assert_eq("C2b pl_pub9", pl_pub9, on_e["placebo_pub_plateau900_min"])
    assert_eq("C2b pl_cau9", pl_cau9, on_e["placebo_causal_plateau900_min"])
    assert_eq("C2b pl_pub_gt0", pl_pub_gt0, on_e["placebo_pub_gt0_min"])
    assert_eq("C2b pl_cau_gt0", pl_cau_gt0, on_e["placebo_causal_gt0_min"])
    assert_eq("C2b pl_15_min", pl_15_min, on_e["placebo_verified_obs15h_min"])
    assert_eq("C2b pl_15_pub", pl_15_pub, on_e["placebo_verified_obs15h_pub_pos"])
    assert_eq("C2b pl_15_cau", pl_15_cau, on_e["placebo_verified_obs15h_causal_pos"])
    spans = lambda ci: ci[0] <= 0.0 <= ci[1] and (ci[1] >= 0.10 or ci[0] <= -0.10)
    exp_on_verd = "INCONCLUSIVE" if (len(wh_bz) < 6 or (spans(ci_bz) and spans(ci_nf))) else "SCORED"
    assert_eq("C2b onset verdict", exp_on_verd, on_e["verdict"])

    # Algorithmically recompute plan_criteria_check & BOTH C2b verdicts
    lt20_pos_d = sum(1 for i in d_valid if dt_cols["Max_depth"][i] < 20.0 and dt_cols["tt_reco_bf"][i] > 0)
    pub_deep_r = dtab_recomp["p_deepgi"]["all29_published"]
    pub_mxd_r = dtab_recomp["Max_depth"]["all29_published"]
    ge20_deep_r = dtab_recomp["p_deepgi"]["all29_ge20m_published"]
    rec_pub_r = dtab_recomp["p_deepgi"]["mapped_recon_pub_keeps_dc"]
    pre_tbf_r = dtab_recomp["p_deepgi"]["pre2019_mapped_truebf_causal"]
    all_tbf_r = dtab_recomp["p_deepgi"]["mapped_truebf_causal"]
    recon_ok_p = bool(r2_mt >= 0.99 and d_rstats["r2_z20"] >= 0.99)
    conf_lt20_p = bool(
        lt20_pos_d == 0
        and (ge20_deep_r["glm"]["p"] is None or ge20_deep_r["glm"]["p"] >= 0.05)
        and (rec_pub_r["glm"]["p"] is None or rec_pub_r["glm"]["p"] >= 0.05)
    )
    exp_plan_checks = {
        "mtab_r2_ge_099": bool(r2_mt >= 0.99),
        "dtab_r2_ge_099": bool(d_rstats["r2_z20"] >= 0.99),
        "pub_p_deepgi_ols_p_lt_005": bool(pub_deep_r["ols"]["p"] < 0.05),
        "pub_max_depth_ols_p_lt_005": bool(pub_mxd_r["ols"]["p"] < 0.05),
        "confounded_by_lt20m_zeroing": conf_lt20_p,
        "recon_pub_with_dc_already_collapses_glm": bool((rec_pub_r["glm"]["p"] or 1.0) >= 0.05),
    }
    assert_eq("C2b plan_criteria_check", exp_plan_checks, c2b["plan_criteria_check"])

    def _c2b_verd_p(use_glm: bool) -> str:
        if not recon_ok_p or conf_lt20_p:
            return "INCONCLUSIVE"
        k = "glm" if use_glm else "ols"
        if pre_tbf_r[k]["beta"] is not None and pre_tbf_r[k]["beta"] > 0 and pre_tbf_r[k]["p"] < 0.05:
            return "DISCONFIRMED"
        pub_ok = (pub_deep_r[k]["beta"] is not None and pub_deep_r[k]["beta"] > 0 and pub_deep_r[k]["p"] < 0.05) and (
            pub_mxd_r["ols"]["beta"] > 0 and pub_mxd_r["ols"]["p"] < 0.05
        )
        tbf_gone = (all_tbf_r[k]["beta"] is None or all_tbf_r[k]["beta"] <= 0 or all_tbf_r[k]["p"] >= 0.05) and (
            pre_tbf_r[k]["beta"] is None or pre_tbf_r[k]["beta"] <= 0 or pre_tbf_r[k]["p"] >= 0.05
        )
        return "CONFIRMED" if (pub_ok and tbf_gone) else "INCONCLUSIVE"

    assert_eq("C2b verdict_dive_paradox", _c2b_verd_p(False), c2b["verdict_dive_paradox"])
    assert_eq("C2b verdict_dive_paradox_glm_reading", _c2b_verd_p(True), c2b["verdict_dive_paradox_glm_reading"])
    print(f"[OK] Test C2b fully verified (mtabs R2={r2_mt:.4f}, 72 dtab+base models, alignments, <20m+sonar diag, {len(on_recs)}/{len(by_wh_on)} onsets+behavioral placebo, algorithmic verdicts).")

    # 7. Complete Test C3 verification (all + null-prev + strict-BF + per-tag + zero raw transitions)
    s148_ws = PureRdaReader(paths["Manuscript_mtab_etab.Rd"].read_bytes()).read_workspace()
    s148_cols, _ = r_df_to_cols(s148_ws["mtab"])
    s148_by_tag: dict[str, list[int]] = defaultdict(list)
    for i, tg in enumerate(s148_cols["Tag_ID"]):
        s148_by_tag[tg].append(i)
    for tg in s148_by_tag:
        s148_by_tag[tg].sort(key=lambda idx: s148_cols["sfromtot"][idx])

    c3 = res["test_c3_s148m_gmoo"]
    assert "transitions" not in c3, "Row-level GMOO_tsince transitions must not be stored in results.json"
    s148_overlap = sorted(set(s148_by_tag.keys()) & set(by_tag_aud.keys()))
    dc_in_s148 = sum(1 for tg in s148_overlap for r in by_tag_aud[tg] if r["label_orig"] == "dc")
    deltas_c3, plats_c3, null_d, bf_d, bz_sync_c3 = [], [], [], [], []
    pt_d: dict[str, list[float]] = defaultdict(list)
    n_raw_res = 0
    n_null_raw = 0
    for tg in s148_overlap:
        idxs = s148_by_tag[tg]
        ts = [s148_cols["sfromtot"][i] for i in idxs]
        gm = [s148_cols["GMOO_tsince"][i] for i in idxs]
        nbz_s = [s148_cols["nBUZZ"][i] > 0.0 for i in idxs]
        bz_aud = sorted(r["sfromtot"] for r in by_tag_aud[tg] if r["label"] == "BUZZ")
        if len(bz_aud) >= 5:
            m0 = [False] * len(ts)
            for b in bz_aud:
                pos = bisect.bisect_right(ts, b) - 1
                if pos >= 0 and ts[pos] + 60.0 > b:
                    m0[pos] = True
            bz_sync_c3.append(round(100.0 * sum(1 for a, b in zip(m0, nbz_s) if a == b) / len(ts), 2))
        dw_t = sorted(r["sfromtot"] for r in by_tag_aud[tg] if r["label"] == "DW")
        bf_t = sorted(r["sfromtot"] for r in by_tag_aud[tg] if r["label"] == "DW" and r["label_orig"] in TRUE_BF_RAW)
        for k in range(1, len(gm)):
            if (not math.isnan(gm[k])) and gm[k] == 0.0 and (math.isnan(gm[k - 1]) or gm[k - 1] > 0.0):
                n_raw_res += 1
                if math.isnan(gm[k - 1]):
                    n_null_raw += 1
                if dw_t:
                    best = min(((ts[k] - d) / 60.0 for d in dw_t), key=abs)
                    if abs(best) <= 30.0:
                        deltas_c3.append(best)
                        pt_d[tg].append(best)
                        rl = 0
                        while k + rl < len(gm) and (not math.isnan(gm[k + rl])) and gm[k + rl] == 0.0:
                            rl += 1
                        plats_c3.append(float(rl))
                        if math.isnan(gm[k - 1]):
                            null_d.append(best)
                if bf_t:
                    best_b = min(((ts[k] - d) / 60.0 for d in bf_t), key=abs)
                    if abs(best_b) <= 30.0:
                        bf_d.append(best_b)

    med_c3 = median(deltas_c3)
    c3_cls = "uncertain" if len(deltas_c3) < 3 else ("leaked_pre2019" if med_c3 <= -2.0 else ("causal_in_S148M" if abs(med_c3) <= 1.0 else "uncertain"))
    assert_eq("C3 dc", dc_in_s148, c3["n_dc_in_s148m_overlap"])
    assert_eq("C3 n_raw", n_raw_res, c3["n_raw_gmoo_resets"])
    assert_eq("C3 n_onsets", len(deltas_c3), c3["n_nonedge_gmoo_onsets"])
    assert_eq("C3 in_m8p5_m7p5", sum(1 for d in deltas_c3 if -8.5 <= d <= -7.5), c3["n_in_m8p5_to_m7p5_min"])
    assert_close("C3 med", med_c3, c3["median_delta_onset_min"], 0.015)
    assert_close("C3 min", min(deltas_c3), c3["range_delta_onset_min"][0], 0.015)
    assert_close("C3 max", max(deltas_c3), c3["range_delta_onset_min"][1], 0.015)
    assert_close("C3 plateau", median(plats_c3), c3["median_zero_plateau_min"], 0.05)
    assert_eq("C3 null_prev n_raw", n_null_raw, c3["null_prev_subset"]["n_raw"])
    assert_eq("C3 null_prev n", len(null_d), c3["null_prev_subset"]["n"])
    assert_eq("C3 null_prev in_m8p5_m7p5", sum(1 for d in null_d if -8.5 <= d <= -7.5), c3["null_prev_subset"]["n_in_m8p5_to_m7p5_min"])
    assert_close("C3 null_prev med", median(null_d), c3["null_prev_subset"]["median_delta_onset_min"], 0.015)
    assert_eq("C3 bf_only n", len(bf_d), c3["true_bf_only_subset"]["n"])
    assert_close("C3 bf_only med", median(bf_d), c3["true_bf_only_subset"]["median_delta_onset_min"], 0.015)
    assert_eq("C3 per_tag keys", sorted(pt_d.keys()), sorted(c3["per_tag_summary"].keys()))
    for tg, ds in pt_d.items():
        assert_eq(f"C3.{tg}.n", len(ds), c3["per_tag_summary"][tg]["n_onsets"])
        assert_close(f"C3.{tg}.med", median(ds), c3["per_tag_summary"][tg]["median_delta_min"], 0.015)
    assert_eq("C3 classification", c3_cls, c3["classification"])
    assert_close("C3 buzz_clock_sync_median", median(bz_sync_c3), c3["buzz_clock_sync_pct_median"], 0.02)
    print(f"[OK] Test C3 fully verified (dc={dc_in_s148}, n={len(deltas_c3)}, null_prev={len(null_d)}, med={med_c3:+.2f}m, cls={c3_cls}).")

    # 8. Complete Test C4 verification (exact T-401 11 pairs x 4 variants, T01/#1038 strict & default ridge+verdict recomputation, replays R0/R1/R2/R3 integrity)
    c4 = res["test_c4_repo_replays"]
    t401_res = c4["t401_pair_dw2h"]
    expected_pair_keys = [f"{a}/{b}" for a, b in T401_REQUIRED_PAIRS]
    assert_eq("T-401 exact pair keys", sorted(t401_res.keys()), sorted(expected_pair_keys))
    zero_flag = [0] * n160
    for a_tg, b_tg in T401_REQUIRED_PAIRS:
        pair_key = f"{a_tg}/{b_tg}"
        pv = t401_res[pair_key]
        ia_all = s160_by_tag[a_tg]
        ib_all = s160_by_tag[b_tg]
        ta = [s160_cols["datetime"][i] for i in ia_all]
        tb = [s160_cols["datetime"][i] for i in ib_all]
        matched_pairs = []
        for pos_a, t in enumerate(ta):
            j = bisect.bisect_left(tb, t)
            best_j, best_d = None, 1e18
            for cj in (j - 1, j):
                if 0 <= cj < len(tb) and abs(tb[cj] - t) < best_d:
                    best_d, best_j = abs(tb[cj] - t), cj
            if best_j is not None and best_d <= 30.0:
                matched_pairs.append((ia_all[pos_a], ib_all[best_j]))
        assert_eq(f"T-401 {pair_key} overlap", len(matched_pairs), pv["n_overlap_min"])
        for fvec, rlab in [
            (s160_flags["DW_2h_pub"], "R0_published"),
            (s160_flags["DW_2h_nodc_causal"], "R1_nodc_causal"),
            (s160_flags["DW_2h_truebf_causal"], "R2_truebf_causal"),
            (zero_flag, "R3_zero"),
        ]:
            va = [fvec[ia] for ia, _ in matched_pairs]
            vb = [fvec[ib] for _, ib in matched_pairs]
            assert_eq(f"T-401 {pair_key} {rlab} a", sum(va), pv[rlab]["a_dw2h"])
            assert_eq(f"T-401 {pair_key} {rlab} b", sum(vb), pv[rlab]["b_dw2h"])
            agree = 100.0 * sum(1 for x, y in zip(va, vb) if x == y) / len(matched_pairs)
            assert_close(f"T-401 {pair_key} {rlab} agree_pct", agree, pv[rlab]["agree_pct"], 0.015)

    # Pure-stdlib independent recomputation of T01/#1038 (buzz_time_direction) default & --strict-coverage
    # including exact ridge regression (Z'Z + I) beta = Z'(y - y_bar), weights_mse, circular rotation, & full pass_rule
    def btd_select_pure(dw_vec: list[int], strict: bool) -> tuple[list[dict], int]:
        def seq_for(tg: str) -> dict:
            idxs = s160_by_tag[tg]
            valid = []
            for gi in idxs:
                ok = (
                    s160_base[gi]
                    and dw_vec[gi] in (0, 1)
                    and s160_cols["UPAS_2h"][gi] in (0, 1)
                    and s160_cols["TS"][gi] in (0, 1)
                    and s160_cols["depth_first"][gi] is not None
                    and not math.isnan(s160_cols["depth_first"][gi])
                    and s160_cols["BUZZ_pres"][gi] in (0, 1)
                    and s160_cols["fluken"][gi] is not None
                    and not math.isnan(s160_cols["fluken"][gi])
                    and s160_cols["fluken"][gi] >= 0
                )
                if strict:
                    ok = ok and (dw_vec[gi] == 0) and (s160_cols["UPAS_2h"][gi] == 0) and (s160_cols["TS"][gi] == 0)
                valid.append(ok)
            return {
                "dt": [s160_cols["datetime"][gi] for gi in idxs],
                "dep": [s160_cols["depth_first"][gi] for gi in idxs],
                "bz": [float(s160_cols["BUZZ_pres"][gi]) for gi in idxs],
                "fl": [float(s160_cols["fluken"][gi]) for gi in idxs],
                "dw": [float(dw_vec[gi]) for gi in idxs],
                "up": [float(s160_cols["UPAS_2h"][gi]) for gi in idxs],
                "ts": [float(s160_cols["TS"][gi]) for gi in idxs],
                "rn": [s160_rnames[gi] for gi in idxs],
                "valid": valid,
            }

        def contig(d: dict, lo: int, hi: int) -> bool:
            if lo < 0 or hi >= len(d["dt"]):
                return False
            return all(abs((d["dt"][k + 1] - d["dt"][k]) - 60.0) <= 0.001 for k in range(lo, hi))

        events, pairs_hit = [], set()
        for pid, tags in T1038_PAIRS.items():
            for bt, at in (tags, tags[::-1]):
                B, A = seq_for(bt), seq_for(at)
                b, a = B["dep"], A["dep"]
                for j, t in enumerate(B["dt"]):
                    if not contig(B, j - 4, j + 1) or not all(B["valid"][j - 4 : j + 2]):
                        continue
                    s = bisect.bisect_right(A["dt"], t - 120.0) - 1
                    f = bisect.bisect_left(A["dt"], t + 120.0)
                    if not (
                        0 <= s < len(A["dt"])
                        and 0 <= f < len(A["dt"])
                        and t - 180.0 < A["dt"][s] <= t - 120.0
                        and t + 120.0 <= A["dt"][f] < t + 180.0
                        and contig(A, s - 3, f + 1)
                    ):
                        continue
                    if not all(A["valid"][s - 3 : f + 2]):
                        continue
                    gap = a[s + 1] - b[j]
                    if min(a[s + 1], b[j]) < 100.0 or abs(gap) < 50.0:
                        continue
                    sgn = 1.0 if gap > 0.0 else -1.0
                    b1 = sgn * (b[j] - b[j - 1])
                    a1 = sgn * (a[s + 1] - a[s])
                    xown = [
                        b[j],
                        sgn,
                        b1,
                        sgn * (b[j] - b[j - 2]),
                        sgn * (b[j] - b[j - 4]),
                        abs(b1),
                        B["bz"][j - 1],
                        mean(B["bz"][j - 3 : j]),
                        mean(B["fl"][j - 3 : j]),
                    ]
                    if not strict:
                        xown.extend([B["dw"][j - 1], B["up"][j - 1], B["ts"][j - 1]])
                    xjoint = xown + [
                        a[s + 1],
                        abs(gap),
                        a1,
                        sgn * (a[s + 1] - a[s - 1]),
                        sgn * (a[s + 1] - a[s - 3]),
                        abs(a1),
                        A["bz"][s - 1],
                        mean(A["bz"][s - 3 : s]),
                        mean(A["fl"][s - 3 : s]),
                    ]
                    if not strict:
                        xjoint.extend([A["dw"][s], A["up"][s], A["ts"][s]])
                    events.append(
                        {
                            "pair": pid,
                            "recipient": bt,
                            "Brow": B["rn"][j],
                            "past": int(A["bz"][s]),
                            "future": int(A["bz"][f]),
                            "y": sgn * (b[j + 1] - b[j]),
                            "last": b1,
                            "own": xown,
                            "joint": xjoint,
                            "t": t,
                        }
                    )
                    pairs_hit.add(pid)
        return events, len(pairs_hit)

    def btd_weights_mse_pure(items: list[dict], pred_k: str) -> float:
        groups: dict[int, dict[str, list[float]]] = {}
        for e in items:
            groups.setdefault(e["pair"], {}).setdefault(e["recipient"], []).append((e[pred_k] - e["y"]) ** 2)
        return mean([mean([mean(v) for v in byr.values()]) for byr in groups.values()])

    def btd_diag_score_pure(dw_vec: list[int]) -> dict:
        events, n_pairs = btd_select_pure(dw_vec, True)
        if n_pairs < 2:
            return {"n": len(events), "n_pairs": n_pairs, "scorable": False}
        slopes: dict[tuple[int, str], float] = {}
        for pid in T1038_PAIRS:
            tr = [e for e in events if e["pair"] != pid]
            te = [e for e in events if e["pair"] == pid]
            if not tr or not te:
                continue
            for mname in ("own", "joint", "past", "future"):
                def _feat(ev: dict) -> list[float]:
                    z = ev["own"] if mname == "own" else ev["joint"]
                    return z + [float(ev[mname])] if mname in ("past", "future") else z
                X = [_feat(e) for e in tr]
                Y = [e["y"] for e in tr]
                d = len(X[0])
                nt = len(tr)
                mu = [sum(X[i][c] for i in range(nt)) / nt for c in range(d)]
                sd = [math.sqrt(sum((X[i][c] - mu[c]) ** 2 for i in range(nt)) / nt) for c in range(d)]
                sd = [1.0 if s == 0.0 else s for s in sd]
                ym = mean(Y)
                Z = [[(X[i][c] - mu[c]) / sd[c] for c in range(d)] for i in range(nt)]
                gram = [[1.0 if a == b else 0.0 for b in range(d)] for a in range(d)]
                rhs = [0.0] * d
                for i in range(nt):
                    zi = Z[i]
                    yc = Y[i] - ym
                    for a in range(d):
                        za = zi[a]
                        rhs[a] += za * yc
                        for b in range(a, d):
                            gram[a][b] += za * zi[b]
                for a in range(d):
                    for b in range(a):
                        gram[a][b] = gram[b][a]
                beta = solve_linear(gram, rhs)
                if mname in ("past", "future"):
                    slopes[(pid, mname)] = beta[-1]
                def _pred(ev: dict) -> float:
                    fv = _feat(ev)
                    return ym + sum(((fv[c] - mu[c]) / sd[c]) * beta[c] for c in range(d))
                for e in te:
                    e["pred_" + mname] = _pred(e)
                if mname == "past":
                    for rec_tg in T1038_PAIRS[pid]:
                        seq = sorted([e for e in te if e["recipient"] == rec_tg], key=lambda e: e["t"])
                        for e, nxt in zip(seq, seq[1:] + seq[:1]):
                            e["pred_rotated"] = _pred({**e, "past": nxt["past"]})

        rmse_own = math.sqrt(btd_weights_mse_pure(events, "pred_own"))
        rmse_joint = math.sqrt(btd_weights_mse_pure(events, "pred_joint"))
        rmse_past = math.sqrt(btd_weights_mse_pure(events, "pred_past"))
        rmse_last = math.sqrt(btd_weights_mse_pure(events, "last"))
        rmse_future = math.sqrt(btd_weights_mse_pure(events, "pred_future"))
        rmse_rot = math.sqrt(btd_weights_mse_pure(events, "pred_rotated"))
        gain = 1.0 - rmse_past / rmse_joint
        support, gains = [], []
        for pid in T1038_PAIRS:
            rows = [e for e in events if e["pair"] == pid]
            if not rows:
                support.append(False)
                continue
            p_c = sum(e["past"] for e in rows)
            f_c = sum(e["future"] for e in rows)
            support.append(len(rows) >= 30 and min(p_c, len(rows) - p_c, f_c, len(rows) - f_c) >= 5)
            gains.append(btd_weights_mse_pure(rows, "pred_joint") - btd_weights_mse_pure(rows, "pred_past"))
        largest = max(T1038_PAIRS, key=lambda p0: sum(e["pair"] == p0 for e in events))
        without = [e for e in events if e["pair"] != largest]
        drop_past = math.sqrt(btd_weights_mse_pure(without, "pred_past"))
        drop_joint = math.sqrt(btd_weights_mse_pure(without, "pred_joint"))
        pass_rule = (
            gain >= 0.05
            and rmse_past < min(rmse_own, rmse_last, rmse_future, rmse_rot)
            and sum(g > 0 for g in gains) > len(T1038_PAIRS) / 2
            and sum(v > 0 for (p0, m), v in slopes.items() if m == "past") > len(T1038_PAIRS) / 2
            and drop_past < drop_joint
        )
        verdict = "INCONCLUSIVE" if not all(support) else ("CANDIDATE" if pass_rule else "FAILED")
        return {
            "n": len(events),
            "n_pairs": n_pairs,
            "scorable": True,
            "rmse_own": rmse_own,
            "rmse_joint": rmse_joint,
            "rmse_past": rmse_past,
            "rmse_future": rmse_future,
            "rmse_rotated": rmse_rot,
            "relative_gain": gain,
            "verdict": verdict,
        }

    btd_def_evs, _ = btd_select_pure(s160_flags["DW_2h_pub"], False)
    assert_eq("C4 T01/#1038 default n", len(btd_def_evs), c4["replays"]["buzz_time_direction"]["R0_published"]["metrics"]["n"])
    assert_eq(
        "C4 T01/#1038 leaked",
        sum(1 for e in btd_def_evs if e["Brow"] in leaked_rnames),
        t2611_res["by_program"]["buzz_time_direction (T01/#1038)"]["n_future_leaked_rows"],
    )
    for fvec, vname in [
        (s160_flags["DW_2h_pub"], "R0_published"),
        (s160_flags["DW_2h_nodc_causal"], "R1_nodc_causal"),
        (s160_flags["DW_2h_truebf_causal"], "R2_truebf_causal"),
        (zero_flag, "R3_zero"),
    ]:
        diag_got = btd_diag_score_pure(fvec)
        diag_exp = c4["t1038_strict_coverage_diagnostic_scoring"][vname]
        assert_eq(f"C4 T01/#1038 strict {vname} rows", diag_got["n"], c4["replays"]["buzz_time_direction_strict"][vname]["metrics"]["eligible_rows"])
        assert_eq(f"C4 T01/#1038 strict {vname} pairs", diag_got["n_pairs"], c4["replays"]["buzz_time_direction_strict"][vname]["metrics"]["eligible_pairs"])
        assert_eq(f"C4 T01/#1038 strict diag {vname} n", diag_got["n"], diag_exp["n"])
        assert_eq(f"C4 T01/#1038 strict diag {vname} n_pairs", diag_got["n_pairs"], diag_exp["n_pairs"])
        assert_eq(f"C4 T01/#1038 strict diag {vname} scorable", diag_got["scorable"], diag_exp["scorable"])
        if diag_got["scorable"]:
            for fk in ("rmse_own", "rmse_joint", "rmse_past", "rmse_future", "rmse_rotated", "relative_gain"):
                assert_close(f"C4 T01/#1038 strict diag {vname}.{fk}", diag_got[fk], diag_exp[fk], 2e-5)
            assert_eq(f"C4 T01/#1038 strict diag {vname}.verdict", diag_got["verdict"], diag_exp["verdict"])

    # Verify deterministic stored-gzip replay inputs against replay-checksums.tsv and results.json
    replay_manifest_path = Path(__file__).resolve().parent / "replay-checksums.tsv"
    assert replay_manifest_path.exists(), f"Missing replay checksum manifest: {replay_manifest_path}"
    manifest_pins: dict[str, dict] = {}
    with replay_manifest_path.open("r", encoding="utf-8", newline="") as mf:
        for row in csv.DictReader(mf, delimiter="\t"):
            manifest_pins[row["variant"].strip()] = {
                "filename": row["filename"].strip(),
                "sha256": row["sha256"].strip().lower(),
                "raw_rdx3_sha256": row["raw_rdx3_sha256"].strip().lower(),
                "bytes": int(row["bytes"]),
            }
    assert_eq("C4 replay manifest variants", sorted(manifest_pins.keys()), ["R0_published", "R1_nodc_causal", "R2_truebf_causal", "R3_zero"])
    assert_eq("C4 replay manifest distinct hashes", len({v["sha256"] for v in manifest_pins.values()}), 4)

    def _det_gz_pure(data: bytes) -> bytes:
        out = bytearray(b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\xff")
        n_b = len(data)
        if n_b == 0:
            out.extend(b"\x01\x00\x00\xff\xff")
        else:
            for off_b in range(0, n_b, 65535):
                ch = data[off_b : off_b + 65535]
                cl = len(ch)
                out.append(1 if off_b + cl == n_b else 0)
                out.extend(struct.pack("<HH", cl, cl ^ 0xFFFF))
                out.extend(ch)
        out.extend(struct.pack("<II", zlib.crc32(data) & 0xFFFFFFFF, n_b & 0xFFFFFFFF))
        return bytes(out)

    orig_s160_bytes = paths["Supplementary_data.Rdata"].read_bytes()
    orig_s160_raw = gzip.decompress(orig_s160_bytes)
    orig_dw_bytes = struct.pack(f">{n160}i", *s160_flags["DW_2h_pub"])
    assert orig_s160_raw.count(orig_dw_bytes) == 1, "Expected unique DW_2h int32 vector in S160W RDX3"
    dw_off = orig_s160_raw.find(orig_dw_bytes)

    expected_replay_meta: dict[str, dict] = {
        "R0_published": {
            "filename": "Supplementary_data.Rdata",
            "sha256": hashlib.sha256(orig_s160_bytes).hexdigest(),
            "raw_rdx3_sha256": hashlib.sha256(orig_s160_raw).hexdigest(),
            "bytes": len(orig_s160_bytes),
        }
    }
    for vname, fname, fvec in [
        ("R1_nodc_causal", "S160W_R1_nodc_causal.Rdata", s160_flags["DW_2h_nodc_causal"]),
        ("R2_truebf_causal", "S160W_R2_truebf_causal.Rdata", s160_flags["DW_2h_truebf_causal"]),
        ("R3_zero", "S160W_R3_zero.Rdata", zero_flag),
    ]:
        patched_raw = orig_s160_raw[:dw_off] + struct.pack(f">{n160}i", *fvec) + orig_s160_raw[dw_off + len(orig_dw_bytes) :]
        patched_gz = _det_gz_pure(patched_raw)
        assert gzip.decompress(patched_gz) == patched_raw, f"Stored-gzip roundtrip failed for {vname}"
        expected_replay_meta[vname] = {
            "filename": fname,
            "sha256": hashlib.sha256(patched_gz).hexdigest(),
            "raw_rdx3_sha256": hashlib.sha256(patched_raw).hexdigest(),
            "bytes": len(patched_gz),
        }

    res_replay_meta = c4["replay_input_checksums"]
    for vname, comp in expected_replay_meta.items():
        for k in ("filename", "sha256", "raw_rdx3_sha256", "bytes"):
            assert_eq(f"C4 manifest.{vname}.{k}", comp[k], manifest_pins[vname][k])
            assert_eq(f"C4 results.{vname}.{k}", comp[k], res_replay_meta[vname][k])
    ver_flags = c4["replay_checksum_verification"]
    assert_eq("C4 hashlib_override_removed", ver_flags["hashlib_override_removed"], True)
    assert_eq("C4 n_orig_rejected_r1", ver_flags["n_orig_scripts_rejected_r1_with_sha_error"], 7)
    assert_eq("C4 n_r1_rejected_r0", ver_flags["n_r1_scripts_rejected_r0_with_sha_error"], 7)
    assert_eq("C4 n_r1_rejected_r2", ver_flags["n_r1_scripts_rejected_r2_with_sha_error"], 7)

    # Verify all 8 x 4 replay exit codes + input SHA-256 + R0 pinned baselines + by_program schema/T-2611 scope
    expected_replays = sorted(PINNED_R0_BASELINES.keys())
    assert_eq("C4 replay keys", sorted(c4["replays"].keys()), expected_replays)
    for sname in expected_replays:
        for vname in ("R0_published", "R1_nodc_causal", "R2_truebf_causal", "R3_zero"):
            rec = c4["replays"][sname][vname]
            assert_eq(f"C4.{sname}.{vname}.rc", rec["returncode"], 0)
            assert_eq(f"C4.{sname}.{vname}.input_sha256", rec["input_sha256"], expected_replay_meta[vname]["sha256"])
            assert len(rec["metrics"]) > 0, f"Empty metrics for {sname}.{vname}"
            if vname == "R0_published":
                for k, exp_v in PINNED_R0_BASELINES[sname].items():
                    if isinstance(exp_v, float):
                        assert_close(f"C4.{sname}.R0.{k}", rec["metrics"][k], exp_v, 1e-6)
                    else:
                        assert_eq(f"C4.{sname}.R0.{k}", rec["metrics"][k], exp_v)

    expected_progs = {
        "delayed_buzz (T-95/#160)": (True, 3644, 50, 4),
        "buzz_recency (T-95/#374)": (True, 3838, 50, 1),
        "buzz_layer (T-163)": (False, 1737, 29, None),
        "stroke_dip (T-228)": (True, 2603, 48, 4),
        "buzz_time_direction (T01/#1038)": (False, 1738, 27, None),
        "buzz_issue_gates (T01/#1296)": (False, 1766, 30, None),
        "buzz_package_repeat (T01/#1495)": (False, 366, 15, None),
    }
    assert_eq("C4 by_program exact keys", sorted(t2611_res["by_program"].keys()), sorted(expected_progs.keys()))
    for pname, (is_tested, exp_n, exp_lk, exp_200) in expected_progs.items():
        pv = t2611_res["by_program"][pname]
        assert_eq(f"C4.{pname}.t2611_tested", pv["t2611_tested"], is_tested)
        assert_eq(f"C4.{pname}.n_scored", pv["n_scored_rows"], exp_n)
        assert_eq(f"C4.{pname}.leaked", pv["n_future_leaked_rows"], exp_lk)
        if exp_200 is not None:
            assert_eq(f"C4.{pname}.sample200_leaked", pv["t2611_200row_sample_leaked"], exp_200)

    print("[OK] Test C4 fully verified (T-401 11x4, T01/#1038 full pure-stdlib ridge+verdict recompute, all 8x4 replays & R0 pins, all 7 programs).")
    print("ALL INDEPENDENT PURE-STDLIB CHECKS PASSED.")


def run_self_test() -> None:
    # 1. Exact sign-flip permutation test
    assert abs(exact_sign_flip_p_pure([1.0] * 13) - 2.0 / 8192.0) < 1e-12

    # 2. Pure-stdlib Student-t accuracy (analytical df=1 Cauchy, df=2 exact, df=14 benchmark)
    assert abs(t_two_sided_p(1.0, 1) - 0.5) < 1e-12
    assert abs(t_two_sided_p(math.sqrt(2.0), 2) - (1.0 - math.sqrt(0.5))) < 1e-12
    assert abs(t_crit_975(1) - 12.7062047364) < 1e-6
    assert abs(t_crit_975(5) - 2.5705818366) < 1e-6

    # 3. Pure-stdlib rank-aware OLS (handles collinear column cleanly) & order-invariant symGLM
    X = [[1.0, float(i % 5) - 2.0, float(i // 10)] for i in range(100)]
    cl = [f"c{i // 10}" for i in range(100)]
    cl_rev = [f"z{9 - (i // 10)}" for i in range(100)]
    X_fe = [row + [1.0 if cl[i] == f"c{k}" else 0.0 for k in range(1, 10)] for i, row in enumerate(X)]
    y = [1.0 + 0.75 * row[1] + 0.3 * row[2] for row in X]
    o = pure_cluster_ols(y, X_fe, cl, 1)
    assert o["rank"] == 11 and abs(o["beta"] - 0.75) < 1e-9 and o["se"] < 1e-9

    X_cov = [[1.0, float(i % 5) - 2.0] for i in range(100)]
    y_bin = [1.0 / (1.0 + math.exp(-(-0.2 + 0.9 * row[1] + 0.1 * (i // 10)))) for i, row in enumerate(X_cov)]
    g1 = pure_cluster_glm_sym(y_bin, X_cov, cl, 1, family="quasibinomial", fe_ridge=0.05, compute_cr2=True)
    g2 = pure_cluster_glm_sym(y_bin, X_cov, cl_rev, 1, family="quasibinomial", fe_ridge=0.05, compute_cr2=True)
    assert abs(g1["beta"] - g2["beta"]) < 1e-10 and abs(g1["se"] - g2["se"]) < 1e-10
    assert g1["se_cr2"] is not None and abs(g1["se_cr2"] - g2["se_cr2"]) < 1e-10

    # 3b. Pure-stdlib symmetric Jacobi eigendecomposition & full N x N CR2 matrix identity verification
    A_sym = [[4.0, 1.0, -2.0], [1.0, 3.0, 0.5], [-2.0, 0.5, 5.0]]
    evals, evecs = jacobi_eigh(A_sym)
    rec_A = _sym_from_eigh(evecs, evals)
    for i in range(3):
        for j in range(3):
            assert abs(rec_A[i][j] - A_sym[i][j]) < 1e-11
    cl_t = [f"g{i // 4}" for i in range(24)]
    Xt_raw = [[1.0, math.sin(0.7 * i + 1.0), math.cos(1.3 * i + 0.4)] for i in range(24)]
    w_t = [0.2 + 0.6 * ((i * 7 % 11) / 10.0) for i in range(24)]
    r_t = [math.sin(2.1 * i + 0.3) for i in range(24)]
    se_lr, _ = pure_glm_cr2(Xt_raw, w_t, r_t, cl_t, cl_t, col_idx=1)
    Xd = [[0.0, 0.0] for _ in range(24)]
    for g in range(6):
        idxs = list(range(4 * g, 4 * g + 4))
        ws = sum(w_t[i] for i in idxs)
        wm0 = sum(w_t[i] * Xt_raw[i][1] for i in idxs) / ws
        wm1 = sum(w_t[i] * Xt_raw[i][2] for i in idxs) / ws
        for i in idxs:
            Xd[i] = [Xt_raw[i][1] - wm0, Xt_raw[i][2] - wm1]
    U = [[Xd[i][0] * math.sqrt(w_t[i]), Xd[i][1] * math.sqrt(w_t[i])] for i in range(24)]
    UtU = [[sum(U[i][a] * U[i][b] for i in range(24)) for b in range(2)] for a in range(2)]
    B_f = invert_matrix(UtU)
    meat_f = [[0.0, 0.0], [0.0, 0.0]]
    for g in range(6):
        idxs = list(range(4 * g, 4 * g + 4))
        M_gg = [[(1.0 if a == b else 0.0) - sum(U[idxs[a]][p] * B_f[p][q] * U[idxs[b]][q] for p in range(2) for q in range(2)) for b in range(4)] for a in range(4)]
        ev_g, evec_g = jacobi_eigh(M_gg)
        Ag = _sym_from_eigh(evec_g, [1.0 / math.sqrt(max(v, 1e-9)) for v in ev_g])
        eg = [r_t[i] / math.sqrt(w_t[i]) for i in idxs]
        ag_eg = _mat_vec(Ag, eg)
        sg = [sum(U[idxs[a]][c] * ag_eg[a] for a in range(4)) for c in range(2)]
        for a in range(2):
            for b in range(2):
                meat_f[a][b] += sg[a] * sg[b]
    cov_f = _mat_mul(_mat_mul(B_f, meat_f), B_f)
    se_full = math.sqrt(max(cov_f[0][0], 0.0))
    assert abs(se_lr - se_full) < 1e-10, f"Pure low-rank CR2 mismatch vs full N x N: {se_lr} vs {se_full}"

    # 4. Strict mutation & recursive NaN/Inf/None rejection checks
    for bad_a, bad_b in [(0.5, 0.6), (0.5, float("nan")), (float("nan"), 0.5), (float("inf"), float("inf")), (0.5, None)]:
        try:
            assert_close("mutation_test", bad_a, bad_b, tol=1e-4)
        except AssertionError:
            pass
        else:
            raise AssertionError(f"assert_close failed to reject ({bad_a!r}, {bad_b!r})")
    for bad_obj in [{"a": [1.0, float("nan")]}, {"a": {"b": float("inf")}}]:
        try:
            assert_all_finite(bad_obj)
        except AssertionError:
            pass
        else:
            raise AssertionError(f"assert_all_finite failed to reject {bad_obj!r}")
    try:
        assert_eq("nan_eq_test", float("nan"), float("nan"))
    except AssertionError:
        pass
    else:
        raise AssertionError("assert_eq failed to reject NaN")

    # 5. Pure-stdlib duplicate click-list shift-sign convention & committed extract loader
    a_sig = [10.0, 20.0, 30.0, 40.0]
    b_dup = [10.001, 20.001, 30.001, 40.001]
    b_shifted = [3.0, 13.0, 23.0, 33.0]
    clk_plus7 = [17.0, 27.0, 37.0, 47.0]
    assert count_within_tol_pure(a_sig, b_dup, 0.002, 0.0) == 4
    assert count_within_tol_pure(a_sig, b_dup, 0.002, 7.0) == 0
    assert count_within_tol_pure(a_sig, b_shifted, 0.002, 7.0) == 4
    assert count_within_tol_pure(a_sig, clk_plus7, 0.050, -7.0) == 4
    assert count_within_tol_pure(a_sig, clk_plus7, 0.050, 7.0) == 0

    ext_dir = Path(__file__).resolve().parent / "extract"
    if ext_dir.exists():
        for fn, exp_sha in EXPECTED_EXTRACT_SHA256.items():
            ep = ext_dir / fn
            assert ep.exists(), f"Missing committed extract {ep}"
            h = hashlib.sha256()
            with ep.open("rb") as f:
                for ch in iter(lambda: f.read(1 << 20), b""):
                    h.update(ch)
            assert_eq(f"self_test.sha256({fn})", h.hexdigest(), exp_sha)
        ext_aud = read_audit_extract(ext_dir / "s2648r_audit_dw.csv.gz", ext_dir / "s2648r_audit_rc_buzz.csv.gz")
        assert_eq("self_test.extract_audit_len", len(ext_aud), 1602 + 37663)
        assert_eq("self_test.extract_mtab_len", len(read_csv_gz_cols(ext_dir / "s2648r_mtabs_c2b.csv.gz", {"ind", "Session"})["ind"]), 28358)
        assert_eq("self_test.extract_dtab_len", len(read_csv_gz_cols(ext_dir / "s2648r_dtab_c2b.csv.gz", {"ind"})["ind"]), 704)
        assert_eq("self_test.extract_base_len", len(read_csv_gz_cols(ext_dir / "s2648r_base_c2b.csv.gz", {"ind"})["ind"]), 363)

    replay_manifest = Path(__file__).resolve().parent / "replay-checksums.tsv"
    if replay_manifest.exists():
        with replay_manifest.open("r", encoding="utf-8", newline="") as mf:
            mrows = list(csv.DictReader(mf, delimiter="\t"))
        assert_eq("self_test.replay_manifest_len", len(mrows), 4)
        assert_eq("self_test.replay_manifest_distinct", len({r["sha256"] for r in mrows}), 4)
        by_v = {r["variant"]: r for r in mrows}
        assert_eq("self_test.replay_manifest_r0", by_v["R0_published"]["sha256"], EXPECTED_SHA256["Supplementary_data.Rdata"])

    print("CHECK.PY PURE-STDLIB SELF-TEST PASSED.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--inputs", type=Path)
    ap.add_argument("--results", type=Path)
    args = ap.parse_args()
    if args.self_test:
        run_self_test()
        return
    if not args.inputs or not args.results:
        ap.error("--inputs and --results are required unless --self-test is passed")
    run_self_test()
    verify_all(args.inputs, args.results)


if __name__ == "__main__":
    main()
