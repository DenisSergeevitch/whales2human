"""Decompose T01 (#5368) Norway clock shifts vs training instability across 81 shift tuples.

Pure Python standard library (single-threaded, no NumPy, no R execution).
Reads the two pinned repository S2648R extracts and the external pinned S160W
Supplementary_data.Rdata archive via --rdata or $WHALES_DATA_DIR.
Never writes S160W case-level records inside the repository.

Usage:
    WHALES_DATA_DIR=/path/to/external python3 -I -B experiments/norway-clock-decomp/analyze.py
    WHALES_DATA_DIR=/path/to/external python3 -I -B experiments/norway-clock-decomp/analyze.py --no-write
"""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, field
from datetime import datetime, timezone
import gzip
from hashlib import sha256
import math
from math import fsum, inf, isfinite, sqrt
import os
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = Path(__file__).resolve().parent / "summary.txt"

AUDIT_REL = "experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
HEADINGS_REL = "experiments/tagged-course/norway/headings.csv.gz"

EXPECTED_SHA256 = {
    AUDIT_REL: "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d",
    HEADINGS_REL: "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b",
    "Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
}
EXPECTED_RDATA_BYTES = 331_837

MINUTE = 60_000
BLOCK = 30 * MINUTE
SHIFTS_S = (-20, 0, 20)
GROUPS = {
    "241": ("sw19_241a", "sw19_241b"),
    "182": ("sw17_182a", "sw17_182b"),
    "186": ("sw17_186a", "sw17_186b"),
    "259": ("sw19_259a", "sw19_259b"),
}
COMP_GROUPS = ("182", "186", "259")
MODELS = ("H", "C", "persistence", "F", "U", "mirror")
EXPOSURE_COLS = ("SEL_max_incr", "NS", "TS", "UPAS_2h")
EXCLUSION_BUCKETS = (
    "before_common_or_after_censor",
    "no_A_anchor",
    "depth_history",
    "no_recent_pause",
    "short_gap",
    "history_clock_gap",
    "unmeasured_outcome",
)


@dataclass(frozen=True)
class DepthRow:
    start: int
    available: int
    metres: float
    locator: int
    exposure_known: bool


@dataclass(frozen=True)
class Span:
    start: int
    end: int
    first_row: int
    last_row: int


@dataclass
class RObj:
    kind: int
    val: object
    attr: dict = field(default_factory=dict)


class InertRDX3:
    """Inert pure-Python XDR parser for the pinned RDX3 workspace (no R evaluation)."""

    def __init__(self, raw: bytes) -> None:
        if len(raw) != EXPECTED_RDATA_BYTES:
            raise ValueError(f"Unexpected S160W byte size: {len(raw)} != {EXPECTED_RDATA_BYTES}")
        digest = sha256(raw).hexdigest()
        if digest != EXPECTED_SHA256["Supplementary_data.Rdata"]:
            raise ValueError(f"S160W SHA-256 mismatch: {digest}")
        data = gzip.decompress(raw)
        if data[:7] != b"RDX3\nX\n":
            raise ValueError("Unexpected RDX3 header")
        self.data = data
        self.pos = 7
        self.refs: list[RObj] = []
        if self.read_i32() != 3:
            raise ValueError("Unexpected RDX3 format version")
        self.writer_version = self.read_i32()
        self.reader_version = self.read_i32()
        enc_len = self.read_i32()
        self.encoding = self.take(enc_len).decode("ascii")

    def take(self, n: int) -> bytes:
        if n < 0 or self.pos + n > len(self.data):
            raise ValueError("Unexpected EOF in RDX3 stream")
        chunk = self.data[self.pos:self.pos + n]
        self.pos += n
        return chunk

    def read_i32(self) -> int:
        return struct.unpack(">i", self.take(4))[0]

    def parse(self) -> RObj:
        flags = self.read_i32()
        kind = flags & 255
        has_attr = bool(flags & 512)
        has_tag = bool(flags & 1024)
        if kind == 254:
            return RObj(kind, None)
        if kind == 255:
            idx = (flags >> 8) or self.read_i32()
            return self.refs[idx - 1]
        if kind == 1:
            sym = RObj(kind, self.parse().val)
            self.refs.append(sym)
            return sym
        if kind == 2:
            attrs = self.parse() if has_attr else None
            name = self.parse().val if has_tag else None
            car = self.parse()
            cdr = self.parse()
            return RObj(kind, (name, car, cdr), {} if attrs is None else self.pairs(attrs))
        if kind == 9:
            n = self.read_i32()
            return RObj(kind, None if n == -1 else self.take(n).decode(self.encoding))
        if kind in (10, 13):
            n = self.read_i32()
            if not 0 <= n < 10_000_000:
                raise ValueError(f"Unreasonable vector length {n}")
            val = struct.unpack(f">{n}i", self.take(4 * n))
        elif kind == 14:
            n = self.read_i32()
            if not 0 <= n < 10_000_000:
                raise ValueError(f"Unreasonable vector length {n}")
            val = struct.unpack(f">{n}d", self.take(8 * n))
        elif kind in (16, 19):
            n = self.read_i32()
            if not 0 <= n < 10_000_000:
                raise ValueError(f"Unreasonable list length {n}")
            val = [self.parse() for _ in range(n)]
        else:
            raise ValueError(f"Unsupported RDX3 kind {kind} at offset {self.pos - 4}")
        return RObj(kind, val, self.pairs(self.parse()) if has_attr else {})

    @staticmethod
    def pairs(node: RObj) -> dict[str, RObj]:
        out: dict[str, RObj] = {}
        while node.kind == 2:
            name, car, node = node.val
            if name in out:
                raise ValueError(f"Duplicate pairlist key {name}")
            out[name] = car
        if node.kind != 254:
            raise ValueError("Malformed pairlist terminator")
        return out


def resolve_rdata_path(cli_rdata: Path | None) -> Path:
    if cli_rdata is not None:
        return cli_rdata.resolve()
    env_dir = os.environ.get("WHALES_DATA_DIR")
    if env_dir:
        candidate = Path(env_dir) / "Supplementary_data.Rdata"
        if candidate.is_file():
            return candidate.resolve()
        raise FileNotFoundError(
            f"WHALES_DATA_DIR is set, but Supplementary_data.Rdata was not found inside it."
        )
    raise FileNotFoundError(
        "Provide --rdata PATH or set WHALES_DATA_DIR to the external directory holding Supplementary_data.Rdata."
    )


def verify_and_read(rel_path: str) -> bytes:
    full = ROOT / rel_path
    raw = full.read_bytes()
    digest = sha256(raw).hexdigest()
    if digest != EXPECTED_SHA256[rel_path]:
        raise ValueError(f"SHA-256 mismatch for {rel_path}: {digest}")
    return raw


def parse_float(value: str) -> float:
    return float(value) if value not in ("", "NA", "NaN") else float("nan")


def to_ms(value: float) -> int:
    return round(float(value) * 1000)


def load_sources(rdata_path: Path):
    audit_raw = verify_and_read(AUDIT_REL)
    headings_raw = verify_and_read(HEADINGS_REL)
    rdata_raw = rdata_path.read_bytes()

    file_meta = {
        AUDIT_REL: (len(audit_raw), sha256(audit_raw).hexdigest()),
        HEADINGS_REL: (len(headings_raw), sha256(headings_raw).hexdigest()),
        "Supplementary_data.Rdata": (len(rdata_raw), sha256(rdata_raw).hexdigest()),
    }

    all_tags = {tag for pair in GROUPS.values() for tag in pair}
    marks: dict[str, list[Span]] = defaultdict(list)
    origins: dict[str, list[int]] = defaultdict(list)
    depths: dict[str, list[DepthRow]] = defaultdict(list)
    censors: dict[str, list[int]] = defaultdict(list)

    audit_reader = csv.DictReader(gzip.decompress(audit_raw).decode("utf-8").splitlines())
    for row_number, row in enumerate(audit_reader, 2):
        tag = row["ind"]
        if tag not in all_tags or row["label"] != "RC":
            continue
        event = parse_float(row["GMTtime"])
        duration = parse_float(row["duration"])
        elapsed = parse_float(row["sfromtot"])
        if not (isfinite(event) and isfinite(duration) and isfinite(elapsed)) or duration < 0:
            raise ValueError(f"Invalid RC mark: {tag}, row {row_number}")
        origins[tag].append(to_ms(event) - to_ms(elapsed))
        marks[tag].append(Span(to_ms(event), to_ms(event + duration), row_number, row_number))

    for tag in all_tags:
        if not origins[tag] or max(origins[tag]) - min(origins[tag]) > 100:
            raise ValueError(f"RC origin mismatch: {tag}")
        marks[tag].sort(key=lambda sp: (sp.start, sp.end, sp.first_row))

    heading_tags: set[str] = set()
    headings_reader = csv.DictReader(gzip.decompress(headings_raw).decode("utf-8").splitlines())
    for row_number, row in enumerate(headings_reader, 2):
        tag = row["tag"]
        if tag not in all_tags:
            continue
        heading_tags.add(tag)
        start = to_ms(datetime.fromisoformat(row["start_utc"]).replace(tzinfo=timezone.utc).timestamp())
        if row["sonar"] not in ("yes", "no") or not row["session"]:
            raise ValueError(f"Unknown session row: {tag}, {row_number}")
        if row["sonar"] == "yes" or row["session"] != "Baseline":
            censors[tag].append(start)
        if tag not in GROUPS["241"]:
            depths[tag].append(
                DepthRow(start, start + MINUTE, parse_float(row["least_depth_m"]), row_number, True)
            )
    if heading_tags != all_tags - {"sw19_241b"}:
        raise ValueError("Unexpected tag coverage in headings.csv.gz")

    reader = InertRDX3(rdata_raw)
    root = reader.pairs(reader.parse())
    if reader.pos != len(reader.data) or set(root) != {"mtab", "fitBool_baseline", "fitBool_exposures"}:
        raise ValueError("Unexpected S160W archive structure")
    frame = root["mtab"]
    cols = {name.val: val for name, val in zip(frame.attr["names"].val, frame.val)}
    if [a.val for a in cols["datetime"].attr["tzone"].val] != ["GMT"]:
        raise ValueError("Expected S160W GMT timezone")
    levels = [lvl.val for lvl in cols["ind"].attr["levels"].val]
    ind_vals = cols["ind"].val
    dt_vals = cols["datetime"].val
    depth_vals = cols["depth_first"].val
    row_names = frame.attr["row.names"].val
    exp_vecs = [cols[name].val for name in EXPOSURE_COLS]

    for idx, level in enumerate(ind_vals):
        if not 1 <= level <= len(levels):
            raise ValueError(f"Invalid S160W factor index {level}")
        tag = levels[level - 1]
        if tag not in GROUPS["241"]:
            continue
        t_ms = to_ms(dt_vals[idx])
        fields = [float(vec[idx]) for vec in exp_vecs]
        if any(isfinite(v) and v > 0 for v in fields):
            censors[tag].append(t_ms)
        depths[tag].append(
            DepthRow(t_ms, t_ms, float(depth_vals[idx]), int(row_names[idx]), all(map(isfinite, fields)))
        )

    for tag in all_tags:
        rows = depths[tag]
        rows.sort(key=lambda r: r.available)
        if not rows or len({r.available for r in rows}) != len(rows):
            raise ValueError(f"Missing or duplicate depth stamps for {tag}")

    return (marks, depths, censors), file_meta


def merge_spans(raw_spans: list[Span]) -> list[Span]:
    merged_list: list[Span] = []
    for sp in raw_spans:
        if not merged_list or sp.start > merged_list[-1].end:
            merged_list.append(sp)
        elif sp.end > merged_list[-1].end:
            prev = merged_list[-1]
            merged_list[-1] = Span(prev.start, sp.end, prev.first_row, sp.last_row)
    return merged_list


def classify_risk(spans: list[Span], starts: list[int], q: int):
    idx = bisect_left(starts, q)
    if idx == 0 or not (q - MINUTE <= spans[idx - 1].end <= q):
        return "no_recent_pause", None, None
    prior = spans[idx - 1]
    if idx == len(spans) or spans[idx].start >= q + MINUTE:
        return "continued", prior, None
    onset = spans[idx]
    if not (20_000 <= onset.start - prior.end <= 120_000):
        return "short_gap", prior, onset
    return "restart", prior, onset


def own_rc_context(spans: list[Span], starts: list[int], q: int) -> tuple[int, float]:
    idx = bisect_right(starts, q)
    if not idx:
        return 0, 120.0
    sp = spans[idx - 1]
    return int(sp.start <= q < sp.end), min(120_000, q - sp.start) / 1000.0


def build_depth_history(rows: list[DepthRow], index: int, lower: int) -> list[float] | None:
    count = 0
    for k in range(index, max(index - 10, -1), -1):
        row = rows[k]
        if (
            row.start < lower
            or not row.exposure_known
            or not isfinite(row.metres)
            or row.metres < 100.0
            or (k < index and abs(rows[k + 1].available - row.available - MINUTE) > 1)
        ):
            break
        count += 1
    if count < 3:
        return None
    d0 = rows[index].metres
    d1 = rows[index - 1].metres
    d2 = rows[index - 2].metres
    return [d0, d0 - d1, d1 - d2, float(count)]


def is_covered(rows: list[DepthRow], times: list[int], start: int, stop: int) -> bool:
    left = bisect_right(times, start) - 1
    right = bisect_right(times, stop) - 1
    if left < 0 or start - times[left] >= MINUTE or stop - times[right] >= MINUTE:
        return False
    for k in range(left, right):
        if not rows[k].exposure_known or abs(times[k + 1] - times[k] - MINUTE) > 1:
            return False
    return rows[right].exposure_known


def collect_group(source, group: str, shift_s: int, verify_prefix: bool = False):
    raw_marks, raw_depths, raw_censors = source
    pair = GROUPS[group]
    shift_ms = shift_s * 1000
    moves = (0, shift_ms)
    depths: dict[str, list[DepthRow]] = {}
    spans: dict[str, list[Span]] = {}
    censor = inf
    for tag, change in zip(pair, moves):
        depths[tag] = [
            DepthRow(r.start + change, r.available + change, r.metres, r.locator, r.exposure_known)
            for r in raw_depths[tag]
        ]
        spans[tag] = merge_spans(
            [Span(s.start + change, s.end + change, s.first_row, s.last_row) for s in raw_marks[tag]]
        )
        censor = min(censor, min((t + change for t in raw_censors[tag]), default=inf))

    earliest = max(depths[tag][0].start for tag in pair) + 3 * MINUTE
    last = min(depths[tag][-1].available for tag in pair)
    limit = min(last, censor - 20_000)

    issued = []
    flows: dict[str, Counter] = {}
    status_by_key: dict[tuple[str, str, int], str] = {}
    prefix_checked = 0

    for a, b in (pair, pair[::-1]):
        a_rows, b_rows = depths[a], depths[b]
        a_times = [r.available for r in a_rows]
        b_times = [r.available for r in b_rows]
        a_starts = [s.start for s in spans[a]]
        b_starts = [s.start for s in spans[b]]
        flow: Counter = Counter()
        flows[b] = flow

        for bi, row in enumerate(b_rows):
            t = row.available
            q = t - 80_000
            rkey = (group, b, row.locator)
            flow["B_boundaries"] += 1
            if t < earliest or t > limit:
                flow["before_common_or_after_censor"] += 1
                status_by_key[rkey] = "before_common_or_after_censor"
                continue
            ai = bisect_right(a_times, q) - 1
            if ai < 0 or q - a_rows[ai].available >= MINUTE:
                flow["no_A_anchor"] += 1
                status_by_key[rkey] = "no_A_anchor"
                continue
            a_hist = build_depth_history(a_rows, ai, earliest)
            b_hist = build_depth_history(b_rows, bi, earliest)
            if a_hist is None or b_hist is None:
                flow["depth_history"] += 1
                status_by_key[rkey] = "depth_history"
                continue
            sound, previous, restart = classify_risk(spans[a], a_starts, q)
            flow[sound] += 1
            if sound not in ("restart", "continued"):
                status_by_key[rkey] = sound
                continue
            starts_at = min(a_rows[ai - 2].available, b_rows[bi - 2].available)
            if not (is_covered(a_rows, a_times, starts_at, t) and is_covered(b_rows, b_times, starts_at, t)):
                flow["history_clock_gap"] += 1
                status_by_key[rkey] = "history_clock_gap"
                continue

            b_ctx = own_rc_context(spans[b], b_starts, q)
            h_vec = b_hist + [float(b_ctx[0]), b_ctx[1]]
            c_vec = h_vec + a_hist + [(q - previous.end) / 1000.0, a_hist[0] - b_hist[0]]

            if verify_prefix:
                assert shift_ms == 0
                short_a = merge_spans(
                    [Span(s.start, min(s.end, t), s.first_row, s.last_row) for s in raw_marks[a] if s.start <= t]
                )
                short_b = merge_spans(
                    [Span(s.start, min(s.end, t), s.first_row, s.last_row) for s in raw_marks[b] if s.start <= t]
                )
                p_kind, p_prev, p_onset = classify_risk(short_a, [s.start for s in short_a], q)
                assert p_kind == sound and p_prev == previous
                assert (p_onset.start if p_onset else None) == (restart.start if restart else None)
                assert own_rc_context(short_b, [s.start for s in short_b], q) == b_ctx
                assert build_depth_history(a_rows[:bisect_right(a_times, t)], ai, earliest) == a_hist
                assert build_depth_history(b_rows[:bi + 1], bi, earliest) == b_hist
                prefix_checked += 1

            future = None
            if t + 160_000 < limit:
                later = classify_risk(spans[a], a_starts, t + 100_000)[0]
                if later in ("restart", "continued"):
                    future = later

            measured = bi + 1 < len(b_rows) and t + MINUTE <= limit
            target = None
            if measured:
                target = b_rows[bi + 1]
                measured = (
                    abs(target.available - t - MINUTE) <= 1
                    and isfinite(target.metres)
                    and is_covered(a_rows, a_times, t, target.available)
                    and is_covered(b_rows, b_times, t, target.available)
                )
            if not measured:
                flow["unavailable_" + sound] += 1
                status_by_key[rkey] = "unmeasured_outcome"
            else:
                flow["measured_" + sound] += 1
                status_by_key[rkey] = "scored"

            issued.append({
                "group": group,
                "a": a,
                "b": b,
                "key": rkey,
                "issue_ms": t,
                "issue_row": row.locator,
                "a_depth_row": a_rows[ai].locator,
                "b_outcome_row": target.locator if measured else None,
                "sound": sound,
                "later": future,
                "h": h_vec,
                "c": c_vec,
                "direction": sign(c_vec[7]),
                "step": (target.metres - row.metres) if measured else None,
                "y": int(target.metres > row.metres) if measured else None,
            })

    scored = [r for r in issued if r["y"] is not None]
    return {
        "issued": issued,
        "scored": scored,
        "flows": flows,
        "status_by_key": status_by_key,
        "prefix_checked": prefix_checked,
    }


def sign(value: float) -> int:
    return int(value > 0.0) - int(value < 0.0)


def log_odds_update(prob: float, direction_val: int) -> float:
    mult = 2.0 ** direction_val
    return (prob * mult) / (1.0 - prob + prob * mult)


def cholesky_solve(mat: list[list[float]], rhs: list[float]) -> list[float]:
    p = len(rhs)
    L = [[0.0] * p for _ in range(p)]
    for i in range(p):
        for j in range(i + 1):
            s = fsum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                diag = mat[i][i] - s
                if diag <= 0.0:
                    raise ValueError("Matrix is not positive definite")
                L[i][j] = sqrt(diag)
            else:
                L[i][j] = (mat[i][j] - s) / L[j][j]
    y_vec = [0.0] * p
    for i in range(p):
        y_vec[i] = (rhs[i] - fsum(L[i][k] * y_vec[k] for k in range(i))) / L[i][i]
    x_vec = [0.0] * p
    for i in range(p - 1, -1, -1):
        x_vec[i] = (y_vec[i] - fsum(L[k][i] * x_vec[k] for k in range(i + 1, p))) / L[i][i]
    return x_vec


def fit_ridge_lpm(train_rows: list[dict], key: str, penalty: float = 10.0):
    if not train_rows:
        return None
    n = len(train_rows)
    p = len(train_rows[0][key])
    y_vals = [float(r["y"]) for r in train_rows]
    intercept = fsum(y_vals) / n
    y_centered = [v - intercept for v in y_vals]

    centers = [0.0] * p
    scales = [1.0] * p
    for j in range(p):
        mu = fsum(r[key][j] for r in train_rows) / n
        centers[j] = mu
        var_j = fsum((r[key][j] - mu) ** 2 for r in train_rows) / n
        scales[j] = sqrt(var_j) if var_j > 0.0 else 1.0

    z_rows = [[(r[key][j] - centers[j]) / scales[j] for j in range(p)] for r in train_rows]
    gram = [[0.0] * p for _ in range(p)]
    rhs = [0.0] * p
    for j in range(p):
        rhs[j] = fsum(z_rows[i][j] * y_centered[i] for i in range(n))
        for k in range(j, p):
            val = fsum(z_rows[i][j] * z_rows[i][k] for i in range(n))
            if j == k:
                val += penalty
            gram[j][k] = val
            gram[k][j] = val

    beta = cholesky_solve(gram, rhs)
    return centers, scales, beta, intercept


def predict_ridge_lpm(model, features: list[float]) -> float:
    centers, scales, beta, intercept = model
    raw = intercept + fsum(((features[j] - centers[j]) / scales[j]) * beta[j] for j in range(len(beta)))
    return min(0.95, max(0.05, raw))


def score_rows(target_rows: list[dict], train_rows: list[dict]):
    h_model = fit_ridge_lpm(train_rows, "h")
    c_model = fit_ridge_lpm(train_rows, "c")
    if h_model is None or c_model is None:
        return None
    out = []
    for r in target_rows:
        p_h = predict_ridge_lpm(h_model, r["h"])
        p_c = predict_ridge_lpm(c_model, r["c"])
        d = r["direction"]
        gate = d if r["sound"] == "restart" else 0
        preds = {
            "H": p_h,
            "C": p_c,
            "persistence": 0.5 + 0.25 * sign(r["h"][1]),
            "F": log_odds_update(p_c, gate),
            "U": log_odds_update(p_c, d),
            "mirror": log_odds_update(p_c, -gate),
        }
        if r["later"] is not None:
            preds["future"] = log_odds_update(p_c, d if r["later"] == "restart" else 0)
        losses = {m: (p - r["y"]) ** 2 for m, p in preds.items()}
        out.append({
            "row": r,
            "key": r["key"],
            "b": r["b"],
            "sound": r["sound"],
            "direction": d,
            "y": r["y"],
            "step": r["step"],
            "p": preds,
            "losses": losses,
            "gain": losses["C"] - losses["F"],
        })
    return out


def weighted_losses(scored_evals: list[dict], models=MODELS) -> dict[str, float]:
    buckets: dict[str, list[dict]] = defaultdict(list)
    for item in scored_evals:
        buckets[item["b"]].append(item["losses"])
    if not buckets:
        return {}
    n_dirs = len(buckets)
    res = {}
    for m in models:
        dir_means = [fsum(entry[m] for entry in grp) / len(grp) for grp in buckets.values()]
        res[m] = fsum(dir_means) / n_dirs
    return res


def row_weights(scored_evals: list[dict]) -> dict[tuple[str, str, int], float]:
    counts: Counter = Counter(item["b"] for item in scored_evals)
    if not counts:
        return {}
    n_dirs = len(counts)
    return {item["key"]: 1.0 / (n_dirs * counts[item["b"]]) for item in scored_evals}


def summarize_eval(scored_evals: list[dict]):
    losses = weighted_losses(scored_evals)
    restarts = [e for e in scored_evals if e["sound"] == "restart"]
    continued = [e for e in scored_evals if e["sound"] == "continued"]
    loss_restarts = weighted_losses(restarts)
    loss_continued = weighted_losses(continued)
    conflicts = sum(1 for e in restarts if (e["p"]["C"] >= 0.5) != (e["p"]["F"] >= 0.5))
    comp = Counter(sign(e["losses"]["C"] - e["losses"]["F"]) for e in scored_evals)
    dir_counts = Counter(e["b"] for e in scored_evals)
    return {
        "n": len(scored_evals),
        "n_restart": len(restarts),
        "n_continued": len(continued),
        "dir_counts": dir_counts,
        "losses": losses,
        "gain": (losses["C"] - losses["F"]) if losses else None,
        "loss_restarts": loss_restarts,
        "gain_restarts": (loss_restarts["C"] - loss_restarts["F"]) if loss_restarts else None,
        "loss_continued": loss_continued,
        "conflicts": conflicts,
        "wins": comp[1],
        "losses_cnt": comp[-1],
        "ties": comp[0],
        "deeper": sum(e["y"] for e in scored_evals),
        "flat": sum(1 for e in scored_evals if e["step"] == 0),
        "signs_real": Counter(e["direction"] for e in restarts),
    }


def median_val(vals: list[float]) -> float:
    s = sorted(vals)
    m = len(s)
    mid = m // 2
    return s[mid] if m % 2 == 1 else 0.5 * (s[mid - 1] + s[mid])


def pop_sd(vals: list[float]) -> float:
    mu = fsum(vals) / len(vals)
    return sqrt(fsum((v - mu) ** 2 for v in vals) / len(vals))


def decompose_pair_shift(eval_from: list[dict], eval_to: list[dict], status_from: dict, status_to: dict, scope: str):
    if scope != "ALL":
        sub_from = [e for e in eval_from if e["b"] == scope]
        sub_to = [e for e in eval_to if e["b"] == scope]
    else:
        sub_from = eval_from
        sub_to = eval_to

    map_from = {e["key"]: e for e in sub_from}
    map_to = {e["key"]: e for e in sub_to}
    w_from = row_weights(sub_from)
    w_to = row_weights(sub_to)

    keys_from = set(map_from)
    keys_to = set(map_to)
    retained = sorted(keys_from & keys_to)
    entered = sorted(keys_to - keys_from)
    exited = sorted(keys_from - keys_to)

    trans_counts = Counter()
    dir_changed = 0
    anchor_changed = 0
    for k in retained:
        ef, et = map_from[k], map_to[k]
        code = ("r" if ef["sound"] == "restart" else "c") + ("r" if et["sound"] == "restart" else "c")
        trans_counts[code] += 1
        if ef["direction"] != et["direction"]:
            dir_changed += 1
        if ef["row"]["a_depth_row"] != et["row"]["a_depth_row"]:
            anchor_changed += 1

    def decomp_metric(getter):
        val_from = fsum(w_from[k] * getter(map_from[k]) for k in keys_from)
        val_to = fsum(w_to[k] * getter(map_to[k]) for k in keys_to)
        delta_total = val_to - val_from

        ret_by_code = {c: 0.0 for c in ("rr", "rc", "cr", "cc")}
        ret_wt = 0.0
        for k in retained:
            ef, et = map_from[k], map_to[k]
            vf, vt = getter(ef), getter(et)
            wf, wt = w_from[k], w_to[k]
            code = ("r" if ef["sound"] == "restart" else "c") + ("r" if et["sound"] == "restart" else "c")
            ret_by_code[code] += 0.5 * (wf + wt) * (vt - vf)
            ret_wt += (wt - wf) * 0.5 * (vf + vt)

        ret_val = fsum(ret_by_code.values())
        d_entered = fsum(w_to[k] * getter(map_to[k]) for k in entered)
        d_exited = -fsum(w_from[k] * getter(map_from[k]) for k in exited)
        d_comp = d_entered + d_exited + ret_wt
        residual = delta_total - (ret_val + ret_wt + d_entered + d_exited)
        return {
            "from": val_from,
            "to": val_to,
            "delta_total": delta_total,
            "ret_val": ret_val,
            "ret_rr": ret_by_code["rr"],
            "ret_rc": ret_by_code["rc"],
            "ret_cr": ret_by_code["cr"],
            "ret_cc": ret_by_code["cc"],
            "ret_wt": ret_wt,
            "entered": d_entered,
            "exited": d_exited,
            "composition": d_comp,
            "residual": residual,
        }

    gain_dec = decomp_metric(lambda e: e["gain"])
    lc_dec = decomp_metric(lambda e: e["losses"]["C"])
    lf_dec = decomp_metric(lambda e: e["losses"]["F"])

    if retained:
        common_from = weighted_losses([map_from[k] for k in retained])
        common_to = weighted_losses([map_to[k] for k in retained])
        gain_common_from = common_from["C"] - common_from["F"]
        gain_common_to = common_to["C"] - common_to["F"]
    else:
        gain_common_from = None
        gain_common_to = None

    exited_reasons = Counter(status_to[k] for k in exited)
    entered_reasons = Counter(status_from[k] for k in entered)

    return {
        "n_from": len(sub_from),
        "n_to": len(sub_to),
        "retained": len(retained),
        "entered": len(entered),
        "exited": len(exited),
        "ret_rr": trans_counts["rr"],
        "ret_cc": trans_counts["cc"],
        "ret_rc": trans_counts["rc"],
        "ret_cr": trans_counts["cr"],
        "ret_cue_changed": trans_counts["rc"] + trans_counts["cr"],
        "ret_dir_changed": dir_changed,
        "ret_anchor_changed": anchor_changed,
        "gain_dec": gain_dec,
        "lc_dec": lc_dec,
        "lf_dec": lf_dec,
        "gain_common_from": gain_common_from,
        "gain_common_to": gain_common_to,
        "exited_reasons": exited_reasons,
        "entered_reasons": entered_reasons,
    }


def run_synthetic_controls() -> None:
    assert log_odds_update(0.45, 1) > 0.5 and 0.45 < 0.5
    assert log_odds_update(0.2, 1) < 0.5 and log_odds_update(0.45, 0) == 0.45
    spans = [Span(0, 20_000, 2, 2), Span(75_000, 100_000, 3, 3)]
    starts = [s.start for s in spans]
    assert classify_risk(spans, starts, 40_000)[0] == "restart"
    assert classify_risk(spans, starts, 105_000)[0] == "continued"
    assert classify_risk(spans, starts, 90_000)[0] == "no_recent_pause"
    assert classify_risk(spans, starts, 15_000)[0] == "no_recent_pause"
    assert classify_risk(spans, starts, 15_000 + MINUTE)[0] == "restart"


def fmt_shift(s: int) -> str:
    return f"{s:+d}" if s != 0 else "0"


def fmt_opt(val: float | None) -> str:
    return "NA" if val is None else f"{val:+.6f}"


def build_summary_text(rdata_path: Path) -> str:
    run_synthetic_controls()
    source, file_meta = load_sources(rdata_path)

    # Collect per-group case sets for each independent shift in {-20, 0, +20} s.
    collected: dict[tuple[str, int], dict] = {}
    total_prefix_checked = 0
    for grp in GROUPS:
        for s in SHIFTS_S:
            res = collect_group(source, grp, s, verify_prefix=(s == 0))
            collected[(grp, s)] = res
            total_prefix_checked += res["prefix_checked"]

    # Evaluate full 81-point grid (s_241; s_182, s_186, s_259).
    grid_evals: dict[tuple[int, int, int, int], list[dict]] = {}
    grid_summ: dict[tuple[int, int, int, int], dict] = {}
    grid_train_counts: dict[tuple[int, int, int], tuple[int, int, int, int]] = {}
    for s182 in SHIFTS_S:
        for s186 in SHIFTS_S:
            for s259 in SHIFTS_S:
                tr_182 = collected[("182", s182)]["scored"]
                tr_186 = collected[("186", s186)]["scored"]
                tr_259 = collected[("259", s259)]["scored"]
                train_pool = tr_182 + tr_186 + tr_259
                grid_train_counts[(s182, s186, s259)] = (
                    len(tr_182), len(tr_186), len(tr_259), len(train_pool)
                )
                for s241 in SHIFTS_S:
                    evals = score_rows(collected[("241", s241)]["scored"], train_pool)
                    if evals is None:
                        raise RuntimeError(f"Empty training set at {(s182, s186, s259)}")
                    grid_evals[(s241, s182, s186, s259)] = evals
                    grid_summ[(s241, s182, s186, s259)] = summarize_eval(evals)

    # Module A: Exact #5368 baseline replay (diagonal shifts + nominal comparison leave-one-out).
    comp_replay = {}
    for grp in COMP_GROUPS:
        train_loo = [
            r for other in COMP_GROUPS if other != grp for r in collected[(other, 0)]["scored"]
        ]
        ev = score_rows(collected[(grp, 0)]["scored"], train_loo)
        comp_replay[grp] = summarize_eval(ev)
    comp_mean_losses = {
        m: fsum(comp_replay[g]["losses"][m] for g in COMP_GROUPS) / len(COMP_GROUPS) for m in MODELS
    }
    comp_mean_gain = comp_mean_losses["C"] - comp_mean_losses["F"]

    nom_evals = grid_evals[(0, 0, 0, 0)]
    nom_summ = grid_summ[(0, 0, 0, 0)]
    blocks = sorted({e["row"]["issue_ms"] // BLOCK for e in nom_evals})
    block_gains = []
    for blk in blocks:
        sub = [e for e in nom_evals if e["row"]["issue_ms"] // BLOCK != blk]
        wl = weighted_losses(sub)
        if wl:
            block_gains.append(wl["C"] - wl["F"])
    future_rows = [e for e in nom_evals if e["row"]["later"] is not None]
    future_losses = weighted_losses(future_rows, ("C", "F", "future"))
    future_live_restarts = sum(1 for e in future_rows if e["sound"] == "restart")
    future_later_restarts = sum(1 for e in future_rows if e["row"]["later"] == "restart")

    keys_m20 = {e["key"] for e in grid_evals[(-20, -20, -20, -20)]}
    keys_0 = {e["key"] for e in grid_evals[(0, 0, 0, 0)]}
    keys_p20 = {e["key"] for e in grid_evals[(20, 20, 20, 20)]}
    common_3way_keys = keys_m20 & keys_0 & keys_p20

    diag_common_gains = {}
    for s_diag in (-20, 20):
        inter_rows = [e for e in grid_evals[(s_diag, s_diag, s_diag, s_diag)] if e["key"] in common_3way_keys]
        wl_inter = weighted_losses(inter_rows)
        diag_common_gains[s_diag] = (wl_inter["C"] - wl_inter["F"]) if wl_inter else None

    signs_real = nom_summ["signs_real"]
    nom_losses = nom_summ["losses"]
    gates_5368 = {
        "directional_support": (
            nom_summ["n_restart"] >= 10
            and nom_summ["n_continued"] >= 10
            and signs_real[1] >= 3
            and signs_real[-1] >= 3
            and len(nom_summ["dir_counts"]) == 2
            and nom_summ["conflicts"] >= 5
        ),
        "gain_at_least_005": bool(nom_losses and nom_summ["gain"] >= 0.005),
        "beats_H_persistence_U_mirror": bool(
            nom_losses and all(nom_losses["F"] < nom_losses[m] for m in ("H", "persistence", "U", "mirror"))
        ),
        "positive_block_omissions": bool(block_gains and min(block_gains) > 0.0),
        "positive_shift_common": all(
            g is not None and g > 0.0 for g in diag_common_gains.values()
        ),
        "beats_future": bool(
            future_losses
            and min(future_live_restarts, future_later_restarts) >= 5
            and future_losses["F"] < future_losses["future"]
        ),
    }
    verdict_5368 = (
        "candidate"
        if all(gates_5368.values())
        else "rejected"
        if gates_5368["directional_support"] and nom_summ["gain"] <= 0.0
        else "unresolved"
    )

    issued_totals = {
        s: sum(len(collected[(g, s)]["issued"]) for g in GROUPS) for s in SHIFTS_S
    }
    replay_ok = (
        nom_summ["n"] == 11
        and nom_summ["n_restart"] == 7
        and nom_summ["n_continued"] == 4
        and f"{nom_summ['losses']['C']:.6f}" == "0.155889"
        and f"{nom_summ['losses']['F']:.6f}" == "0.131468"
        and f"{nom_summ['gain']:+.6f}" == "+0.024421"
        and grid_summ[(-20, -20, -20, -20)]["n"] == 13
        and f"{grid_summ[(-20, -20, -20, -20)]['gain']:+.6f}" == "+0.009426"
        and grid_summ[(20, 20, 20, 20)]["n"] == 15
        and f"{grid_summ[(20, 20, 20, 20)]['gain']:+.6f}" == "-0.019491"
        and issued_totals[-20] == 48
        and issued_totals[0] == 47
        and issued_totals[20] == 56
        and len(common_3way_keys) == 0
    )
    if not replay_ok:
        raise RuntimeError("Failed exact #5368 baseline replay")

    lines: list[str] = []
    lines.append("# Norway T01 (#5368) Clock-Shift vs Training-Instability Decomposition")
    lines.append("# Exact pure-Python stdlib summary generated by experiments/norway-clock-decomp/analyze.py")
    lines.append("")

    # [INPUTS]
    lines.append("[INPUTS]")
    for name in (AUDIT_REL, HEADINGS_REL, "Supplementary_data.Rdata"):
        sz, dig = file_meta[name]
        lines.append(f"INPUT_FILE name={name} bytes={sz} sha256={dig}")
    lines.append("SELF_TEST synthetic_controls=PASS")
    lines.append(f"PREFIX_CAUSALITY shift0_issued_checked={total_prefix_checked} status=PASS")
    lines.append("")

    # [MODULE_A_REPLAY]
    lines.append("[MODULE_A_REPLAY]")
    for s in SHIFTS_S:
        sm = grid_summ[(s, s, s, s)]
        ls = sm["losses"]
        lines.append(
            f"A_DIAG_241 shift={fmt_shift(s)} n={sm['n']} n_restart={sm['n_restart']} n_continued={sm['n_continued']} "
            f"n_241a={sm['dir_counts']['sw19_241a']} n_241b={sm['dir_counts']['sw19_241b']} "
            f"H={ls['H']:.6f} C={ls['C']:.6f} persistence={ls['persistence']:.6f} "
            f"F={ls['F']:.6f} U={ls['U']:.6f} mirror={ls['mirror']:.6f} "
            f"gain={sm['gain']:+.6f} conflicts={sm['conflicts']} "
            f"wins={sm['wins']} losses={sm['losses_cnt']} ties={sm['ties']}"
        )
    lines.append(
        f"A_NOMINAL_241_DETAIL restart_C={nom_summ['loss_restarts']['C']:.6f} "
        f"restart_F={nom_summ['loss_restarts']['F']:.6f} restart_gain={nom_summ['gain_restarts']:+.6f} "
        f"continued_C={nom_summ['loss_continued']['C']:.6f} continued_F={nom_summ['loss_continued']['F']:.6f} "
        f"n_blocks={len(blocks)} block_min={min(block_gains):+.6f} block_max={max(block_gains):+.6f} "
        f"deeper={nom_summ['deeper']} flat={nom_summ['flat']} "
        f"signs_pos={signs_real[1]} signs_neg={signs_real[-1]} signs_zero={signs_real[0]} "
        f"common_3way_diag={len(common_3way_keys)} "
        f"future_n={len(future_rows)} future_marks_live={future_live_restarts} "
        f"future_marks_later={future_later_restarts} future_C={future_losses['C']:.6f} "
        f"future_F={future_losses['F']:.6f} future_later={future_losses['future']:.6f} "
        f"verdict_5368={verdict_5368}"
    )
    for grp in COMP_GROUPS:
        sm = comp_replay[grp]
        ls = sm["losses"]
        lines.append(
            f"A_COMP_GROUP group={grp} depth_def=minute_min n={sm['n']} "
            f"n_restart={sm['n_restart']} n_continued={sm['n_continued']} "
            f"H={ls['H']:.6f} C={ls['C']:.6f} persistence={ls['persistence']:.6f} "
            f"F={ls['F']:.6f} U={ls['U']:.6f} mirror={ls['mirror']:.6f} "
            f"gain={sm['gain']:+.6f} conflicts={sm['conflicts']}"
        )
    lines.append(
        f"A_COMP_MEAN depth_def=minute_min n_total={sum(comp_replay[g]['n'] for g in COMP_GROUPS)} "
        f"n_restart={sum(comp_replay[g]['n_restart'] for g in COMP_GROUPS)} "
        f"n_continued={sum(comp_replay[g]['n_continued'] for g in COMP_GROUPS)} "
        f"H={comp_mean_losses['H']:.6f} C={comp_mean_losses['C']:.6f} "
        f"persistence={comp_mean_losses['persistence']:.6f} F={comp_mean_losses['F']:.6f} "
        f"U={comp_mean_losses['U']:.6f} mirror={comp_mean_losses['mirror']:.6f} "
        f"gain={comp_mean_gain:+.6f} conflicts={sum(comp_replay[g]['conflicts'] for g in COMP_GROUPS)}"
    )
    lines.append(
        f"A_REPLAY_CHECK exact_5368_match={int(replay_ok)} "
        f"issued_m20={issued_totals[-20]} issued_0={issued_totals[0]} issued_p20={issued_totals[20]}"
    )
    lines.append("")

    # [MODULE_B_CONTROL1_FIXED_241]
    lines.append("[MODULE_B_CONTROL1_FIXED_241]")
    nom_p_c = {e["key"]: e["p"]["C"] for e in grid_evals[(0, 0, 0, 0)]}
    for s182 in SHIFTS_S:
        for s186 in SHIFTS_S:
            for s259 in SHIFTS_S:
                n182, n186, n259, n_tr = grid_train_counts[(s182, s186, s259)]
                sm = grid_summ[(0, s182, s186, s259)]
                ls = sm["losses"]
                max_dc = max(abs(e["p"]["C"] - nom_p_c[e["key"]]) for e in grid_evals[(0, s182, s186, s259)])
                lines.append(
                    f"B_C1_ROW s182={fmt_shift(s182)} s186={fmt_shift(s186)} s259={fmt_shift(s259)} "
                    f"n182={n182} n186={n186} n259={n259} n_train={n_tr} "
                    f"H={ls['H']:.6f} C={ls['C']:.6f} F={ls['F']:.6f} U={ls['U']:.6f} mirror={ls['mirror']:.6f} "
                    f"gain={sm['gain']:+.6f} gain_restarts={sm['gain_restarts']:+.6f} "
                    f"conflicts={sm['conflicts']} wins={sm['wins']} losses={sm['losses_cnt']} ties={sm['ties']} "
                    f"max_abs_dC={max_dc:.6f}"
                )

    slice_nonpos: dict[int, int] = {}
    for s241 in SHIFTS_S:
        sms = [grid_summ[(s241, a, b, c)] for a in SHIFTS_S for b in SHIFTS_S for c in SHIFTS_S]
        gains = [x["gain"] for x in sms]
        n_pos = sum(1 for g in gains if g > 0.0)
        n_nonpos = sum(1 for g in gains if g <= 0.0)
        slice_nonpos[s241] = n_nonpos
        n_ge_005 = sum(1 for g in gains if g >= 0.005)
        n_beats_H = sum(1 for x in sms if x["losses"]["F"] < x["losses"]["H"])
        n_beats_U = sum(1 for x in sms if x["losses"]["F"] < x["losses"]["U"])
        n_beats_mir = sum(1 for x in sms if x["losses"]["F"] < x["losses"]["mirror"])
        max_conf = max(x["conflicts"] for x in sms)
        ref0 = grid_summ[(s241, 0, 0, 0)]
        lines.append(
            f"B_SLICE_SUMMARY s241={fmt_shift(s241)} n241={ref0['n']} n_restart={ref0['n_restart']} "
            f"n_continued={ref0['n_continued']} n_models=27 "
            f"gain_min={min(gains):+.6f} gain_med={median_val(gains):+.6f} gain_max={max(gains):+.6f} "
            f"gain_mean={fsum(gains)/len(gains):+.6f} gain_sd={pop_sd(gains):.6f} "
            f"n_pos={n_pos} n_nonpos={n_nonpos} n_ge_005={n_ge_005} "
            f"n_beats_H={n_beats_H} n_beats_U={n_beats_U} n_beats_mirror={n_beats_mir} "
            f"max_conflicts={max_conf} "
            f"diag_minus20_gain={grid_summ[(s241, -20, -20, -20)]['gain']:+.6f} "
            f"diag_zero_gain={grid_summ[(s241, 0, 0, 0)]['gain']:+.6f} "
            f"diag_plus20_gain={grid_summ[(s241, 20, 20, 20)]['gain']:+.6f}"
        )

    for s241 in SHIFTS_S:
        for grp, getter in (
            ("182", lambda v, s0=s241: grid_summ[(s0, v, 0, 0)]["gain"]),
            ("186", lambda v, s0=s241: grid_summ[(s0, 0, v, 0)]["gain"]),
            ("259", lambda v, s0=s241: grid_summ[(s0, 0, 0, v)]["gain"]),
        ):
            vals = [getter(v) for v in SHIFTS_S]
            lines.append(
                f"B_SINGLE_PAIR_SWEEP s241={fmt_shift(s241)} pair={grp} gain_m20={vals[0]:+.6f} "
                f"gain_0={vals[1]:+.6f} gain_p20={vals[2]:+.6f} span={max(vals) - min(vals):.6f}"
            )
    lines.append("")

    # [MODULE_C_CONTROL2_FIXED_TRAIN000]
    lines.append("[MODULE_C_CONTROL2_FIXED_TRAIN000]")
    for s241 in SHIFTS_S:
        sm = grid_summ[(s241, 0, 0, 0)]
        ls = sm["losses"]
        lines.append(
            f"C_FIXED_TRAIN s241={fmt_shift(s241)} n={sm['n']} n_restart={sm['n_restart']} "
            f"n_continued={sm['n_continued']} n_241a={sm['dir_counts']['sw19_241a']} "
            f"n_241b={sm['dir_counts']['sw19_241b']} "
            f"H={ls['H']:.6f} C={ls['C']:.6f} persistence={ls['persistence']:.6f} "
            f"F={ls['F']:.6f} U={ls['U']:.6f} mirror={ls['mirror']:.6f} "
            f"gain={sm['gain']:+.6f} gain_restarts={sm['gain_restarts']:+.6f} "
            f"conflicts={sm['conflicts']} wins={sm['wins']} losses={sm['losses_cnt']} ties={sm['ties']} "
            f"deeper={sm['deeper']} flat={sm['flat']}"
        )

    decomp_store = {}
    pair_specs = (("0_to_-20", 0, -20), ("0_to_+20", 0, 20), ("-20_to_+20", -20, 20))
    for label, sf, st in pair_specs:
        for scope in ("ALL", "sw19_241a", "sw19_241b"):
            d = decompose_pair_shift(
                grid_evals[(sf, 0, 0, 0)],
                grid_evals[(st, 0, 0, 0)],
                collected[("241", sf)]["status_by_key"],
                collected[("241", st)]["status_by_key"],
                scope,
            )
            decomp_store[(label, scope)] = d
            assert abs(d["gain_dec"]["residual"]) < 1e-12
            assert abs(d["lc_dec"]["residual"]) < 1e-12
            assert abs(d["lf_dec"]["residual"]) < 1e-12
            lines.append(
                f"C_TURNOVER_COUNTS pair_cmp={label} scope={scope} n_from={d['n_from']} n_to={d['n_to']} "
                f"retained={d['retained']} entered={d['entered']} exited={d['exited']} "
                f"ret_rr={d['ret_rr']} ret_cc={d['ret_cc']} ret_rc={d['ret_rc']} ret_cr={d['ret_cr']} "
                f"ret_cue_changed={d['ret_cue_changed']} ret_dir_changed={d['ret_dir_changed']} "
                f"ret_anchor_changed={d['ret_anchor_changed']}"
            )
            gd = d["gain_dec"]
            lines.append(
                f"C_DECOMP_GAIN pair_cmp={label} scope={scope} "
                f"gain_from={gd['from']:+.6f} gain_to={gd['to']:+.6f} delta_total={gd['delta_total']:+.6f} "
                f"delta_ret_val={gd['ret_val']:+.6f} delta_ret_rr={gd['ret_rr']:+.6f} "
                f"delta_ret_rc={gd['ret_rc']:+.6f} delta_ret_cr={gd['ret_cr']:+.6f} "
                f"delta_ret_cc={gd['ret_cc']:+.6f} delta_ret_wt={gd['ret_wt']:+.6f} "
                f"delta_entered={gd['entered']:+.6f} delta_exited={gd['exited']:+.6f} "
                f"delta_composition={gd['composition']:+.6f} abs_residual={abs(gd['residual']):.6f} "
                f"gain_common_from={fmt_opt(d['gain_common_from'])} gain_common_to={fmt_opt(d['gain_common_to'])}"
            )

    for label, _, _ in pair_specs:
        for scope in ("ALL", "sw19_241a", "sw19_241b"):
            d = decomp_store[(label, scope)]
            for mname, md in (("L_C", d["lc_dec"]), ("L_F", d["lf_dec"])):
                lines.append(
                    f"C_DECOMP_LC_LF pair_cmp={label} scope={scope} metric={mname} "
                    f"val_from={md['from']:.6f} val_to={md['to']:.6f} delta_total={md['delta_total']:+.6f} "
                    f"delta_ret_val={md['ret_val']:+.6f} delta_ret_wt={md['ret_wt']:+.6f} "
                    f"delta_entered={md['entered']:+.6f} delta_exited={md['exited']:+.6f} "
                    f"delta_composition={md['composition']:+.6f} abs_residual={abs(md['residual']):.6f}"
                )
            for flow_name, cnt in (("exited_at_to", d["exited_reasons"]), ("entered_was_at_from", d["entered_reasons"])):
                parts = " ".join(f"{b}={cnt[b]}" for b in EXCLUSION_BUCKETS)
                lines.append(
                    f"C_EXCLUSION_REASONS pair_cmp={label} scope={scope} flow={flow_name} "
                    f"total={sum(cnt.values())} {parts}"
                )

    c3_keys = (
        {e["key"] for e in grid_evals[(-20, 0, 0, 0)]}
        & {e["key"] for e in grid_evals[(0, 0, 0, 0)]}
        & {e["key"] for e in grid_evals[(20, 0, 0, 0)]}
    )
    lines.append(
        f"C_COMMON_3WAY n_m20={len(grid_evals[(-20, 0, 0, 0)])} n_0={len(grid_evals[(0, 0, 0, 0)])} "
        f"n_p20={len(grid_evals[(20, 0, 0, 0)])} n_common_3way={len(c3_keys)} "
        f"gain_common_3way={'NA' if not c3_keys else 'DEFINED'}"
    )
    lines.append("")

    # [MODULE_D_GRID81_AND_ANOVA]
    lines.append("[MODULE_D_GRID81_AND_ANOVA]")
    all_gains: list[float] = []
    all_cells = []
    for s241 in SHIFTS_S:
        for s182 in SHIFTS_S:
            for s186 in SHIFTS_S:
                for s259 in SHIFTS_S:
                    sm = grid_summ[(s241, s182, s186, s259)]
                    ls = sm["losses"]
                    n_tr = grid_train_counts[(s182, s186, s259)][3]
                    all_gains.append(sm["gain"])
                    all_cells.append(sm)
                    lines.append(
                        f"D_GRID81 s241={fmt_shift(s241)} s182={fmt_shift(s182)} s186={fmt_shift(s186)} s259={fmt_shift(s259)} "
                        f"n241={sm['n']} n_train={n_tr} "
                        f"H={ls['H']:.6f} C={ls['C']:.6f} F={ls['F']:.6f} U={ls['U']:.6f} mirror={ls['mirror']:.6f} "
                        f"gain={sm['gain']:+.6f} conflicts={sm['conflicts']} "
                        f"wins={sm['wins']} losses={sm['losses_cnt']} ties={sm['ties']}"
                    )

    lines.append(
        f"D_GRID81_SUMMARY n_cells=81 n_pos={sum(1 for g in all_gains if g > 0.0)} "
        f"n_nonpos={sum(1 for g in all_gains if g <= 0.0)} n_ge_005={sum(1 for g in all_gains if g >= 0.005)} "
        f"gain_min={min(all_gains):+.6f} gain_med={median_val(all_gains):+.6f} gain_max={max(all_gains):+.6f} "
        f"gain_mean={fsum(all_gains)/81.0:+.6f} gain_sd={pop_sd(all_gains):.6f} "
        f"n_beats_H={sum(1 for x in all_cells if x['losses']['F'] < x['losses']['H'])} "
        f"n_beats_U={sum(1 for x in all_cells if x['losses']['F'] < x['losses']['U'])} "
        f"n_beats_mirror={sum(1 for x in all_cells if x['losses']['F'] < x['losses']['mirror'])} "
        f"n_zero_conflicts={sum(1 for x in all_cells if x['conflicts'] == 0)}"
    )

    path_info = {}
    g0000 = grid_summ[(0, 0, 0, 0)]["gain"]
    for s in (-20, 20):
        g_diag = grid_summ[(s, s, s, s)]["gain"]
        g_tr_only = grid_summ[(0, s, s, s)]["gain"]
        g_tg_only = grid_summ[(s, 0, 0, 0)]["gain"]
        diag_delta = g_diag - g0000
        tr_only = g_tr_only - g0000
        tg_only = g_tg_only - g0000
        inter = diag_delta - tr_only - tg_only
        resid = diag_delta - (tr_only + tg_only + inter)
        assert abs(resid) < 1e-12
        path_info[s] = (tr_only, tg_only, inter)
        lines.append(
            f"D_PATH_DECOMP shift={fmt_shift(s)} gain_0000={g0000:+.6f} gain_diag={g_diag:+.6f} "
            f"diag_delta={diag_delta:+.6f} train_only={tr_only:+.6f} target_only={tg_only:+.6f} "
            f"interaction={inter:+.6f} abs_residual={abs(resid):.6f}"
        )

    # Exact 2-way ANOVA across 3 target shifts x 27 training configurations.
    grand_mean = fsum(all_gains) / 81.0
    mean_241 = {
        s241: fsum(grid_summ[(s241, a, b, c)]["gain"] for a in SHIFTS_S for b in SHIFTS_S for c in SHIFTS_S) / 27.0
        for s241 in SHIFTS_S
    }
    mean_train = {
        (a, b, c): fsum(grid_summ[(s241, a, b, c)]["gain"] for s241 in SHIFTS_S) / 3.0
        for a in SHIFTS_S for b in SHIFTS_S for c in SHIFTS_S
    }
    ss_total = fsum((g - grand_mean) ** 2 for g in all_gains)
    ss_241 = 27.0 * fsum((mean_241[s241] - grand_mean) ** 2 for s241 in SHIFTS_S)
    ss_train = 3.0 * fsum((m - grand_mean) ** 2 for m in mean_train.values())
    ss_interact = fsum(
        (grid_summ[(s241, a, b, c)]["gain"] - mean_241[s241] - mean_train[(a, b, c)] + grand_mean) ** 2
        for s241 in SHIFTS_S for a in SHIFTS_S for b in SHIFTS_S for c in SHIFTS_S
    )
    anova_resid = ss_total - (ss_241 + ss_train + ss_interact)
    assert abs(anova_resid) < 1e-12
    lines.append(
        f"D_ANOVA_81 grand_mean={grand_mean:+.6f} ss_total={ss_total:.8f} "
        f"ss_241={ss_241:.8f} pct_241={100.0 * ss_241 / ss_total:.4f} "
        f"ss_train={ss_train:.8f} pct_train={100.0 * ss_train / ss_total:.4f} "
        f"ss_interact={ss_interact:.8f} pct_interact={100.0 * ss_interact / ss_total:.4f} "
        f"abs_residual={abs(anova_resid):.6f}"
    )

    mean_182 = {
        a: fsum(mean_train[(a, b, c)] for b in SHIFTS_S for c in SHIFTS_S) / 9.0 for a in SHIFTS_S
    }
    mean_186 = {
        b: fsum(mean_train[(a, b, c)] for a in SHIFTS_S for c in SHIFTS_S) / 9.0 for b in SHIFTS_S
    }
    mean_259 = {
        c: fsum(mean_train[(a, b, c)] for a in SHIFTS_S for b in SHIFTS_S) / 9.0 for c in SHIFTS_S
    }
    ss_182 = 27.0 * fsum((mean_182[a] - grand_mean) ** 2 for a in SHIFTS_S)
    ss_186 = 27.0 * fsum((mean_186[b] - grand_mean) ** 2 for b in SHIFTS_S)
    ss_259 = 27.0 * fsum((mean_259[c] - grand_mean) ** 2 for c in SHIFTS_S)
    ss_train_int = ss_train - (ss_182 + ss_186 + ss_259)
    tr_resid = ss_train - (ss_182 + ss_186 + ss_259 + ss_train_int)
    assert abs(tr_resid) < 1e-12
    lines.append(
        f"D_ANOVA_TRAIN_FACTORS ss_train={ss_train:.8f} "
        f"ss_182={ss_182:.8f} pct_182={100.0 * ss_182 / ss_total:.4f} "
        f"ss_186={ss_186:.8f} pct_186={100.0 * ss_186 / ss_total:.4f} "
        f"ss_259={ss_259:.8f} pct_259={100.0 * ss_259 / ss_total:.4f} "
        f"ss_train_int={ss_train_int:.8f} pct_train_int={100.0 * ss_train_int / ss_total:.4f} "
        f"abs_residual={abs(tr_resid):.6f}"
    )

    for grp in COMP_GROUPS:
        pair = GROUPS[grp]
        keys_0_g = {r["key"] for r in collected[(grp, 0)]["scored"]}
        for s in SHIFTS_S:
            rows_g = collected[(grp, s)]["scored"]
            keys_s_g = {r["key"] for r in rows_g}
            lines.append(
                f"D_COMP_SHIFT_INVENTORY group={grp} depth_def=minute_min shift={fmt_shift(s)} "
                f"n={len(rows_g)} n_restart={sum(1 for r in rows_g if r['sound'] == 'restart')} "
                f"n_continued={sum(1 for r in rows_g if r['sound'] == 'continued')} "
                f"n_dir_a={sum(1 for r in rows_g if r['b'] == pair[0])} "
                f"n_dir_b={sum(1 for r in rows_g if r['b'] == pair[1])} "
                f"deeper_y={sum(r['y'] for r in rows_g)} "
                f"retained_vs_0={len(keys_0_g & keys_s_g)} "
                f"entered_vs_0={len(keys_s_g - keys_0_g)} "
                f"exited_vs_0={len(keys_0_g - keys_s_g)}"
            )
    lines.append("")

    # [VERDICT]
    lines.append("[VERDICT]")
    train_sign_flip_at_0 = slice_nonpos[0] > 0
    train_diag_flip_at_0 = grid_summ[(0, 20, 20, 20)]["gain"] <= 0.0
    target_plus20_flip_at_000 = grid_summ[(20, 0, 0, 0)]["gain"] <= 0.0
    target_minus20_flip_at_000 = grid_summ[(-20, 0, 0, 0)]["gain"] <= 0.0
    target_sign_flip_at_000 = target_plus20_flip_at_000 or target_minus20_flip_at_000

    if train_sign_flip_at_0 and not target_sign_flip_at_000:
        primary_verdict = "TRAINING_INSTABILITY_SUFFICIENT"
    elif train_sign_flip_at_0 and target_sign_flip_at_000:
        primary_verdict = "BOTH_TRAINING_AND_TARGET_FLIP_SIGN"
    elif not train_sign_flip_at_0 and target_sign_flip_at_000:
        primary_verdict = "TARGET_241_CLOCK_AND_TURNOVER_DRIVEN"
    else:
        primary_verdict = "INTERACTION_ONLY_SIGN_FLIP"

    if ss_241 > ss_train:
        var_driver = "TARGET_241"
    elif ss_train > ss_241:
        var_driver = "TRAINING_SHIFTS"
    else:
        var_driver = "TIE"

    p20_tr, p20_tg, p20_int = path_info[20]
    p20_candidates = [
        ("TRAINING_ONLY", abs(p20_tr)),
        ("TARGET_241_ONLY", abs(p20_tg)),
        ("INTERACTION", abs(p20_int)),
    ]
    plus20_driver = max(p20_candidates, key=lambda kv: kv[1])[0]

    d_p20 = decomp_store[("0_to_+20", "ALL")]
    if d_p20["retained"] == 0:
        p20_mech = "PURE_SAMPLE_TURNOVER"
    elif abs(d_p20["gain_dec"]["composition"]) >= abs(d_p20["gain_dec"]["ret_val"]):
        p20_mech = "COMPOSITION_DOMINANT"
    else:
        p20_mech = "RETAINED_SHIFT_DOMINANT"

    lines.append(
        f"V_FLAGS train_sign_flip_at_0={int(train_sign_flip_at_0)} "
        f"train_diag_flip_at_0={int(train_diag_flip_at_0)} "
        f"target_sign_flip_at_000={int(target_sign_flip_at_000)} "
        f"target_plus20_flip_at_000={int(target_plus20_flip_at_000)} "
        f"target_minus20_flip_at_000={int(target_minus20_flip_at_000)} "
        f"n_nonpos_at_s241_0={slice_nonpos[0]} "
        f"n_nonpos_at_s241_m20={slice_nonpos[-20]} "
        f"n_nonpos_at_s241_p20={slice_nonpos[20]}"
    )
    lines.append(f"PRIMARY_VERDICT={primary_verdict}")
    lines.append(f"VARIANCE_DOMINANT_FACTOR={var_driver}")
    lines.append(f"PLUS20_PRIMARY_DRIVER={plus20_driver}")
    lines.append(f"TARGET_PLUS20_MECHANISM={p20_mech}")
    lines.append("LISTENER_STATUS=UNRESOLVED_UNCHANGED")

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Run T01 (#5368) Norway clock-shift vs training-instability decomposition.")
    parser.add_argument("--rdata", type=Path, default=None, help="Path to external Supplementary_data.Rdata.")
    parser.add_argument(
        "--no-write",
        action="store_true",
        help="Verify generated output matches summary.txt byte-for-byte without writing.",
    )
    args = parser.parse_args()
    rdata_path = resolve_rdata_path(args.rdata)
    text = build_summary_text(rdata_path)

    if args.no_write:
        if not SUMMARY_PATH.exists():
            print("ERROR: summary.txt does not exist", file=sys.stderr)
            return 1
        existing = SUMMARY_PATH.read_text(encoding="utf-8")
        if existing != text:
            print("ERROR: --no-write output differs from summary.txt", file=sys.stderr)
            for idx, (a_l, b_l) in enumerate(zip(existing.splitlines(), text.splitlines()), 1):
                if a_l != b_l:
                    print(f"First diff at line {idx}:\n  file: {a_l}\n  calc: {b_l}", file=sys.stderr)
                    break
            return 1
        print("NO_WRITE_CHECK PASS: 0 differences from summary.txt")
        return 0

    SUMMARY_PATH.write_text(text, encoding="utf-8")
    print(f"Wrote {SUMMARY_PATH.relative_to(ROOT)} ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
