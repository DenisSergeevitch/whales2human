"""Independent verifier for experiments/norway-clock-decomp/summary.txt.

Zero imports from analyze.py. Independently implements:
1. Binary RDX3 XDR decoding via array.array + byte-swap (no R, no NumPy).
2. Scan-based interval union and linear time/mark joins (no bisect).
3. Augmented least-squares ridge solver via Householder QR decomposition.
4. Full 81-combination grid, Controls 1 & 2, row-turnover algebra, 2-way ANOVA,
   and 100% line-by-line verification of every data line in summary.txt.

Usage:
    WHALES_DATA_DIR=/path/to/external python3 -I -B experiments/norway-clock-decomp/recount.py
"""

from __future__ import annotations

import argparse
from array import array
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import math
import os
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
SUMMARY = Path(__file__).resolve().parent / "summary.txt"

AUDIT_PATH = "experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
HEADINGS_PATH = "experiments/tagged-course/norway/headings.csv.gz"

PINNED_SHA256 = {
    AUDIT_PATH: "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d",
    HEADINGS_PATH: "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b",
    "Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
}

PAIRS = (
    ("241", ("sw19_241a", "sw19_241b")),
    ("182", ("sw17_182a", "sw17_182b")),
    ("186", ("sw17_186a", "sw17_186b")),
    ("259", ("sw19_259a", "sw19_259b")),
)
COMP_IDS = ("182", "186", "259")
SHIFT_GRID = (-20, 0, 20)
EXPOSURE_FIELDS = ("SEL_max_incr", "NS", "TS", "UPAS_2h")
ALL_MODELS = ("H", "C", "persistence", "F", "U", "mirror")
EXCLUSION_GATES = (
    "before_common_or_after_censor",
    "no_A_anchor",
    "depth_history",
    "no_recent_pause",
    "short_gap",
    "history_clock_gap",
    "unmeasured_outcome",
)


def find_rdata(cli_arg: Path | None) -> Path:
    if cli_arg is not None:
        return cli_arg.resolve()
    env_val = os.environ.get("WHALES_DATA_DIR")
    if env_val:
        cand = Path(env_val) / "Supplementary_data.Rdata"
        if cand.is_file():
            return cand.resolve()
        raise FileNotFoundError("Supplementary_data.Rdata missing in WHALES_DATA_DIR")
    raise FileNotFoundError("Pass --rdata PATH or set WHALES_DATA_DIR")


def decode_rdx3_mtab(raw_bytes: bytes) -> dict:
    """Independent inert RDX3 decoder using array.array with endian swap."""
    if len(raw_bytes) != 331_837:
        raise ValueError(f"Wrong S160W size: {len(raw_bytes)}")
    if hashlib.sha256(raw_bytes).hexdigest() != PINNED_SHA256["Supplementary_data.Rdata"]:
        raise ValueError("S160W digest mismatch")

    buf = memoryview(gzip.decompress(raw_bytes))
    if bytes(buf[:7]) != b"RDX3\nX\n":
        raise ValueError("Bad RDX3 magic")
    cursor = [7]
    sym_table: list[tuple] = []

    def pull(n: int) -> memoryview:
        start = cursor[0]
        stop = start + n
        if n < 0 or stop > len(buf):
            raise ValueError("Truncated RDX3 payload")
        cursor[0] = stop
        return buf[start:stop]

    def i32() -> int:
        return struct.unpack(">i", pull(4))[0]

    if i32() != 3:
        raise ValueError("Unsupported RDX3 version")
    _writer = i32()
    _reader = i32()
    encoding = bytes(pull(i32())).decode("ascii")

    def read_pairlist(node) -> dict:
        mapping = {}
        while node[0] == 2:
            _, (tag_name, head, tail), _ = node
            if tag_name in mapping:
                raise ValueError(f"Duplicate pairlist tag {tag_name}")
            mapping[tag_name] = head
            node = tail
        if node[0] != 254:
            raise ValueError("Expected NIL terminator")
        return mapping

    def read_obj():
        header = i32()
        code = header & 0xFF
        with_attr = bool(header & 0x200)
        with_tag = bool(header & 0x400)
        if code == 254:
            return (254, None, {})
        if code == 255:
            ref_idx = (header >> 8) or i32()
            return sym_table[ref_idx - 1]
        if code == 1:
            sym = (1, read_obj()[1], {})
            sym_table.append(sym)
            return sym
        if code == 2:
            a_node = read_obj() if with_attr else None
            t_name = read_obj()[1] if with_tag else None
            car = read_obj()
            cdr = read_obj()
            return (2, (t_name, car, cdr), {} if a_node is None else read_pairlist(a_node))
        if code == 9:
            length = i32()
            text = None if length == -1 else bytes(pull(length)).decode(encoding)
            return (9, text, {})
        if code in (10, 13):
            length = i32()
            arr = array("i")
            arr.frombytes(pull(4 * length))
            if sys.byteorder == "little":
                arr.byteswap()
            payload = tuple(arr)
        elif code == 14:
            length = i32()
            arr = array("d")
            arr.frombytes(pull(8 * length))
            if sys.byteorder == "little":
                arr.byteswap()
            payload = tuple(arr)
        elif code in (16, 19):
            length = i32()
            payload = [read_obj() for _ in range(length)]
        else:
            raise ValueError(f"Unknown RDX3 code {code}")
        attrs = read_pairlist(read_obj()) if with_attr else {}
        return (code, payload, attrs)

    root = read_pairlist(read_obj())
    if cursor[0] != len(buf) or set(root) != {"mtab", "fitBool_baseline", "fitBool_exposures"}:
        raise ValueError("Unexpected RDX3 root")
    return root["mtab"]


def load_all_inputs(rdata_path: Path):
    audit_bytes = (ROOT / AUDIT_PATH).read_bytes()
    head_bytes = (ROOT / HEADINGS_PATH).read_bytes()
    rdata_bytes = rdata_path.read_bytes()

    meta = {
        AUDIT_PATH: (len(audit_bytes), hashlib.sha256(audit_bytes).hexdigest()),
        HEADINGS_PATH: (len(head_bytes), hashlib.sha256(head_bytes).hexdigest()),
        "Supplementary_data.Rdata": (len(rdata_bytes), hashlib.sha256(rdata_bytes).hexdigest()),
    }
    for k, expected in PINNED_SHA256.items():
        if meta[k][1] != expected:
            raise ValueError(f"Hash mismatch on {k}")

    known_tags = {t for _, pair in PAIRS for t in pair}
    rc_raw: dict[str, list[tuple[int, int, int]]] = defaultdict(list)
    origins: dict[str, list[int]] = defaultdict(list)
    depth_raw: dict[str, list[tuple[int, int, float, int, bool]]] = defaultdict(list)
    censor_raw: dict[str, list[int]] = defaultdict(list)

    def num(s: str) -> float:
        return float("nan") if s in ("", "NA", "NaN") else float(s)

    for lineno, row in enumerate(csv.DictReader(gzip.decompress(audit_bytes).decode("utf-8").splitlines()), 2):
        tag = row["ind"]
        if tag not in known_tags or row["label"] != "RC":
            continue
        gmt, dur, sft = num(row["GMTtime"]), num(row["duration"]), num(row["sfromtot"])
        if not (math.isfinite(gmt) and math.isfinite(dur) and math.isfinite(sft)) or dur < 0:
            raise ValueError(f"Bad RC record {tag} line {lineno}")
        origins[tag].append(round(gmt * 1000) - round(sft * 1000))
        rc_raw[tag].append((round(gmt * 1000), round((gmt + dur) * 1000), lineno))

    for tag in known_tags:
        if not origins[tag] or max(origins[tag]) - min(origins[tag]) > 100:
            raise ValueError(f"Origin drift on {tag}")
        rc_raw[tag].sort()

    seen_head = set()
    for lineno, row in enumerate(csv.DictReader(gzip.decompress(head_bytes).decode("utf-8").splitlines()), 2):
        tag = row["tag"]
        if tag not in known_tags:
            continue
        seen_head.add(tag)
        ts = round(datetime.fromisoformat(row["start_utc"]).replace(tzinfo=timezone.utc).timestamp() * 1000)
        if row["sonar"] not in ("yes", "no") or not row["session"]:
            raise ValueError(f"Bad session record {tag} line {lineno}")
        if row["sonar"] == "yes" or row["session"] != "Baseline":
            censor_raw[tag].append(ts)
        if tag not in ("sw19_241a", "sw19_241b"):
            depth_raw[tag].append((ts, ts + 60_000, num(row["least_depth_m"]), lineno, True))
    if seen_head != known_tags - {"sw19_241b"}:
        raise ValueError("Unexpected headings tag set")

    _, col_list, df_attr = decode_rdx3_mtab(rdata_bytes)
    col_names = [item[1] for item in df_attr["names"][1]]
    cols = dict(zip(col_names, col_list))
    tzone = [item[1] for item in cols["datetime"][2]["tzone"][1]]
    if tzone != ["GMT"]:
        raise ValueError(f"Unexpected S160W timezone {tzone}")
    levels = [item[1] for item in cols["ind"][2]["levels"][1]]
    row_ids = df_attr["row.names"][1]
    ind_v = cols["ind"][1]
    dt_v = cols["datetime"][1]
    dep_v = cols["depth_first"][1]
    exp_vs = [cols[c][1] for c in EXPOSURE_FIELDS]

    for idx, lv in enumerate(ind_v):
        tag = levels[lv - 1]
        if tag not in ("sw19_241a", "sw19_241b"):
            continue
        t_ms = round(float(dt_v[idx]) * 1000)
        evs = [float(vec[idx]) for vec in exp_vs]
        if any(math.isfinite(x) and x > 0.0 for x in evs):
            censor_raw[tag].append(t_ms)
        depth_raw[tag].append((t_ms, t_ms, float(dep_v[idx]), int(row_ids[idx]), all(math.isfinite(x) for x in evs)))

    for tag in known_tags:
        depth_raw[tag].sort(key=lambda rec: rec[1])
        if not depth_raw[tag] or len({rec[1] for rec in depth_raw[tag]}) != len(depth_raw[tag]):
            raise ValueError(f"Duplicate or missing timestamps for {tag}")

    return (rc_raw, depth_raw, censor_raw), meta


def union_components(raw_list: list[tuple[int, int, int]], shift_ms: int) -> list[tuple[int, int, int, int]]:
    """Independent interval component merger walking sorted intervals."""
    out: list[tuple[int, int, int, int]] = []
    comp: list[tuple[int, int, int]] = []
    right_end = None
    for st, en, row_id in sorted(raw_list):
        a, b = st + shift_ms, en + shift_ms
        if right_end is not None and a > right_end:
            best = max(comp, key=lambda item: item[1])
            out.append((comp[0][0], right_end, comp[0][2], best[2]))
            comp = []
        comp.append((a, b, row_id))
        right_end = max(item[1] for item in comp)
    if comp:
        best = max(comp, key=lambda item: item[1])
        out.append((comp[0][0], right_end, comp[0][2], best[2]))
    return out


def scan_cue(spans: list[tuple[int, int, int, int]], anchor: int):
    before = [sp for sp in spans if sp[0] < anchor]
    if not before or not (0 <= anchor - before[-1][1] <= 60_000):
        return "no_recent_pause", None, None
    prev = before[-1]
    within = [sp for sp in spans if anchor <= sp[0] < anchor + 60_000]
    if not within:
        return "continued", prev, None
    nxt = within[0]
    if 20_000 <= nxt[0] - prev[1] <= 120_000:
        return "restart", prev, nxt
    return "short_gap", prev, nxt


def scan_covered(rows: list[tuple[int, int, float, int, bool]], lo: int, hi: int) -> bool:
    window = [r for r in rows if lo - 60_000 < r[1] <= hi]
    at_or_before = [r for r in window if r[1] <= lo]
    if not at_or_before or not window or hi - window[-1][1] >= 60_000:
        return False
    chain = [r for r in window if r[1] >= at_or_before[-1][1]]
    return all(r[4] for r in chain) and all(
        59_999 <= b[1] - a[1] <= 60_001 for a, b in zip(chain, chain[1:])
    )


def scan_past(rows: list[tuple[int, int, float, int, bool]], at: int, floor_ms: int):
    cand = [r for r in rows if r[1] <= at][-10:][::-1]
    if not cand or at - cand[0][1] >= 60_000:
        return None
    run = []
    for rec in cand:
        if (
            rec[0] < floor_ms
            or not rec[4]
            or not math.isfinite(rec[2])
            or rec[2] < 100.0
            or (run and not (59_999 <= run[-1][1] - rec[1] <= 60_001))
        ):
            break
        run.append(rec)
    if len(run) < 3:
        return None
    d0, d1, d2 = run[0][2], run[1][2], run[2][2]
    return [d0, d0 - d1, d1 - d2, float(len(run))], run


def scan_collect_group(raw_data, grp: str, pair: tuple[str, str], shift_s: int, verify_prefix: bool):
    rc_raw, depth_raw, censor_raw = raw_data
    clock = {pair[0]: 0, pair[1]: shift_s * 1000}
    spans = {t: union_components(rc_raw[t], clock[t]) for t in pair}
    rows = {
        t: [(r[0] + clock[t], r[1] + clock[t], r[2], r[3], r[4]) for r in depth_raw[t]]
        for t in pair
    }
    oldest = max(seq[0][0] for seq in rows.values()) + 180_000
    horizons = [seq[-1][1] for seq in rows.values()]
    horizons.extend(ts + clock[t] - 20_000 for t in pair for ts in censor_raw[t])
    ending = min(horizons)

    issued = []
    status_map = {}
    prefix_cnt = 0

    for a, b in (pair, pair[::-1]):
        for idx, (_, t, depth_val, row_id, _) in enumerate(rows[b]):
            k = (grp, b, row_id)
            if not (oldest <= t <= ending):
                status_map[k] = "before_common_or_after_censor"
                continue
            q = t - 80_000
            a_cand = [r for r in rows[a] if r[1] <= q]
            if not a_cand or q - a_cand[-1][1] >= 60_000:
                status_map[k] = "no_A_anchor"
                continue
            a_past = scan_past(rows[a], q, oldest)
            b_past = scan_past(rows[b], t, oldest)
            if a_past is None or b_past is None:
                status_map[k] = "depth_history"
                continue
            cue_kind, prev_sp, onset_sp = scan_cue(spans[a], q)
            if cue_kind not in ("restart", "continued"):
                status_map[k] = cue_kind
                continue
            a_feat, a_run = a_past
            b_feat, b_run = b_past
            start_cov = min(a_run[2][1], b_run[2][1])
            if not (scan_covered(rows[a], start_cov, t) and scan_covered(rows[b], start_cov, t)):
                status_map[k] = "history_clock_gap"
                continue

            b_before = [sp for sp in spans[b] if sp[0] <= q]
            if not b_before:
                b_active, b_age = 0.0, 120.0
            else:
                b_active = float(int(q < b_before[-1][1]))
                b_age = min(120_000, q - b_before[-1][0]) / 1000.0

            h_vec = b_feat + [b_active, b_age]
            c_vec = h_vec + a_feat + [(q - prev_sp[1]) / 1000.0, a_feat[0] - b_feat[0]]

            if verify_prefix:
                assert shift_s == 0
                trunc_a = union_components(
                    [(st, min(en, t), rno) for st, en, rno in rc_raw[a] if st <= t], 0
                )
                trunc_b = union_components(
                    [(st, min(en, t), rno) for st, en, rno in rc_raw[b] if st <= t], 0
                )
                ck, psp, osp = scan_cue(trunc_a, q)
                assert ck == cue_kind and psp == prev_sp
                assert (osp[0] if osp else None) == (onset_sp[0] if onset_sp else None)
                tb_bef = [sp for sp in trunc_b if sp[0] <= q]
                if not tb_bef:
                    assert (b_active, b_age) == (0.0, 120.0)
                else:
                    assert (b_active, b_age) == (float(int(q < tb_bef[-1][1])), min(120_000, q - tb_bef[-1][0]) / 1000.0)
                assert scan_past([r for r in rows[a] if r[1] <= t], q, oldest)[0] == a_feat
                assert scan_past([r for r in rows[b] if r[1] <= t], t, oldest)[0] == b_feat
                prefix_cnt += 1

            later = None
            if t + 160_000 < ending:
                lk = scan_cue(spans[a], t + 100_000)[0]
                if lk in ("restart", "continued"):
                    later = lk

            y_val, step_val = None, None
            if idx + 1 < len(rows[b]) and t + 60_000 <= ending:
                nxt_t, nxt_d = rows[b][idx + 1][1], rows[b][idx + 1][2]
                if (
                    59_999 <= nxt_t - t <= 60_001
                    and math.isfinite(nxt_d)
                    and scan_covered(rows[a], t, nxt_t)
                    and scan_covered(rows[b], t, nxt_t)
                ):
                    step_val = nxt_d - depth_val
                    y_val = int(nxt_d > depth_val)
            status_map[k] = "scored" if y_val is not None else "unmeasured_outcome"
            issued.append({
                "group": grp,
                "b": b,
                "key": k,
                "issue_ms": t,
                "a_depth_row": a_run[0][3],
                "sound": cue_kind,
                "later": later,
                "h": h_vec,
                "c": c_vec,
                "direction": (1 if c_vec[7] > 0 else (-1 if c_vec[7] < 0 else 0)),
                "step": step_val,
                "y": y_val,
            })

    return issued, [r for r in issued if r["y"] is not None], status_map, prefix_cnt


def householder_lstsq(mat: list[list[float]], rhs: list[float]) -> list[float]:
    """Solve min ||mat @ x - rhs||_2 via in-place Householder QR decomposition."""
    m = len(mat)
    n = len(mat[0])
    A = [row[:] for row in mat]
    b = rhs[:]

    for k in range(n):
        norm_sq = math.fsum(A[i][k] * A[i][k] for i in range(k, m))
        norm = math.sqrt(norm_sq)
        if norm == 0.0:
            continue
        sign_val = 1.0 if A[k][k] >= 0.0 else -1.0
        u0 = A[k][k] + sign_val * norm
        v = [0.0] * (m - k)
        v[0] = 1.0
        for i in range(k + 1, m):
            v[i - k] = A[i][k] / u0
        beta = 2.0 / math.fsum(x * x for x in v)

        for j in range(k, n):
            dot = math.fsum(v[i - k] * A[i][j] for i in range(k, m))
            coeff = beta * dot
            for i in range(k, m):
                A[i][j] -= coeff * v[i - k]

        dot_b = math.fsum(v[i - k] * b[i] for i in range(k, m))
        coeff_b = beta * dot_b
        for i in range(k, m):
            b[i] -= coeff_b * v[i - k]

    sol = [0.0] * n
    for i in range(n - 1, -1, -1):
        rem = b[i] - math.fsum(A[i][j] * sol[j] for j in range(i + 1, n))
        sol[i] = rem / A[i][i]
    return sol


def qr_ridge_predict(train_rows: list[dict], test_rows: list[dict], feat_name: str) -> list[float]:
    """Augmented least-squares ridge fit using Householder QR."""
    n = len(train_rows)
    p = len(train_rows[0][feat_name])
    means = [math.fsum(r[feat_name][j] for r in train_rows) / n for j in range(p)]
    sds = []
    for j in range(p):
        v = math.fsum((r[feat_name][j] - means[j]) ** 2 for r in train_rows) / n
        sds.append(math.sqrt(v) if v > 0.0 else 1.0)

    sqrt_lam = math.sqrt(10.0)
    aug_a: list[list[float]] = []
    aug_b: list[float] = []
    for r in train_rows:
        aug_a.append([1.0] + [(r[feat_name][j] - means[j]) / sds[j] for j in range(p)])
        aug_b.append(float(r["y"]))
    for j in range(p):
        row = [0.0] * (p + 1)
        row[j + 1] = sqrt_lam
        aug_a.append(row)
        aug_b.append(0.0)

    theta = householder_lstsq(aug_a, aug_b)
    b0, coef = theta[0], theta[1:]
    preds = []
    for r in test_rows:
        val = b0 + math.fsum(((r[feat_name][j] - means[j]) / sds[j]) * coef[j] for j in range(p))
        preds.append(min(0.95, max(0.05, val)))
    return preds


def odds_shift(prob: float, delta: int) -> float:
    if delta == 0:
        return prob
    return 1.0 / (1.0 + (1.0 / prob - 1.0) * (2.0 ** (-delta)))


def eval_with_qr(target_rows: list[dict], train_rows: list[dict]) -> list[dict]:
    ph_list = qr_ridge_predict(train_rows, target_rows, "h")
    pc_list = qr_ridge_predict(train_rows, target_rows, "c")
    out = []
    for row, ph, pc in zip(target_rows, ph_list, pc_list):
        d = row["direction"]
        b_dir = 1 if row["h"][1] > 0 else (-1 if row["h"][1] < 0 else 0)
        gate = d if row["sound"] == "restart" else 0
        p_map = {
            "H": ph,
            "C": pc,
            "persistence": 0.5 + 0.25 * b_dir,
            "F": odds_shift(pc, gate),
            "U": odds_shift(pc, d),
            "mirror": odds_shift(pc, -gate),
        }
        if row["later"] is not None:
            p_map["future"] = odds_shift(pc, d if row["later"] == "restart" else 0)
        loss_map = {m: (pv - row["y"]) ** 2 for m, pv in p_map.items()}
        out.append({
            "row": row,
            "key": row["key"],
            "b": row["b"],
            "sound": row["sound"],
            "direction": d,
            "y": row["y"],
            "step": row["step"],
            "p": p_map,
            "losses": loss_map,
            "gain": loss_map["C"] - loss_map["F"],
        })
    return out


def pair_weighted(items: list[dict], models=ALL_MODELS) -> dict[str, float]:
    by_b: dict[str, list[dict]] = defaultdict(list)
    for it in items:
        by_b[it["b"]].append(it["losses"])
    if not by_b:
        return {}
    return {
        m: math.fsum(math.fsum(x[m] for x in grp) / len(grp) for grp in by_b.values()) / len(by_b)
        for m in models
    }


def summarize(items: list[dict]) -> dict:
    ls = pair_weighted(items)
    rs = [x for x in items if x["sound"] == "restart"]
    ct = [x for x in items if x["sound"] == "continued"]
    lrs = pair_weighted(rs)
    lct = pair_weighted(ct)
    confs = sum(1 for x in rs if (x["p"]["C"] >= 0.5) != (x["p"]["F"] >= 0.5))
    wins = sum(1 for x in items if x["gain"] > 0)
    losses_cnt = sum(1 for x in items if x["gain"] < 0)
    ties = sum(1 for x in items if x["gain"] == 0)
    dirs = Counter(x["b"] for x in items)
    return {
        "n": len(items),
        "n_restart": len(rs),
        "n_continued": len(ct),
        "dirs": dirs,
        "losses": ls,
        "gain": ls["C"] - ls["F"],
        "loss_rs": lrs,
        "gain_rs": lrs["C"] - lrs["F"],
        "loss_ct": lct,
        "conflicts": confs,
        "wins": wins,
        "losses_cnt": losses_cnt,
        "ties": ties,
        "deeper": sum(x["y"] for x in items),
        "flat": sum(1 for x in items if x["step"] == 0),
        "signs_rs": Counter(x["direction"] for x in rs),
    }


def sh(s: int) -> str:
    return f"{s:+d}" if s != 0 else "0"


def opt6(v: float | None) -> str:
    return "NA" if v is None else f"{v:+.6f}"


def med(vals: list[float]) -> float:
    arr = sorted(vals)
    k = len(arr)
    return arr[k // 2] if k % 2 else 0.5 * (arr[k // 2 - 1] + arr[k // 2])


def sd_pop(vals: list[float]) -> float:
    mu = math.fsum(vals) / len(vals)
    return math.sqrt(math.fsum((x - mu) ** 2 for x in vals) / len(vals))


def synth_verify() -> None:
    assert odds_shift(0.45, 1) > 0.5 and 0.45 < 0.5
    assert odds_shift(0.2, 1) < 0.5 and abs(odds_shift(0.45, 0) - 0.45) < 1e-15
    sp = [(0, 20_000, 2, 2), (75_000, 100_000, 3, 3)]
    assert scan_cue(sp, 40_000)[0] == "restart"
    assert scan_cue(sp, 105_000)[0] == "continued"
    assert scan_cue(sp, 90_000)[0] == "no_recent_pause"
    assert scan_cue(sp, 15_000)[0] == "no_recent_pause"
    assert scan_cue(sp, 75_000)[0] == "restart"


def decomp_shift(ev_a: list[dict], ev_b: list[dict], st_a: dict, st_b: dict, scope: str) -> dict:
    sa = ev_a if scope == "ALL" else [e for e in ev_a if e["b"] == scope]
    sb = ev_b if scope == "ALL" else [e for e in ev_b if e["b"] == scope]
    ma = {e["key"]: e for e in sa}
    mb = {e["key"]: e for e in sb}
    ca = Counter(e["b"] for e in sa)
    cb = Counter(e["b"] for e in sb)
    wa = {e["key"]: 1.0 / (len(ca) * ca[e["b"]]) for e in sa}
    wb = {e["key"]: 1.0 / (len(cb) * cb[e["b"]]) for e in sb}

    ka, kb = set(ma), set(mb)
    ret = sorted(ka & kb)
    ent = sorted(kb - ka)
    ext = sorted(ka - kb)

    tc = Counter()
    d_chg = 0
    a_chg = 0
    for k in ret:
        code = ("r" if ma[k]["sound"] == "restart" else "c") + ("r" if mb[k]["sound"] == "restart" else "c")
        tc[code] += 1
        d_chg += int(ma[k]["direction"] != mb[k]["direction"])
        a_chg += int(ma[k]["row"]["a_depth_row"] != mb[k]["row"]["a_depth_row"])

    def run_metric(fn):
        va = math.fsum(wa[k] * fn(ma[k]) for k in ka)
        vb = math.fsum(wb[k] * fn(mb[k]) for k in kb)
        tot = vb - va
        rv = {"rr": 0.0, "rc": 0.0, "cr": 0.0, "cc": 0.0}
        rw = 0.0
        for k in ret:
            code = ("r" if ma[k]["sound"] == "restart" else "c") + ("r" if mb[k]["sound"] == "restart" else "c")
            rv[code] += 0.5 * (wa[k] + wb[k]) * (fn(mb[k]) - fn(ma[k]))
            rw += (wb[k] - wa[k]) * 0.5 * (fn(ma[k]) + fn(mb[k]))
        rv_tot = math.fsum(rv.values())
        de = math.fsum(wb[k] * fn(mb[k]) for k in ent)
        dx = -math.fsum(wa[k] * fn(ma[k]) for k in ext)
        dc = de + dx + rw
        res = tot - (rv_tot + rw + de + dx)
        assert abs(res) < 1e-12
        return {"a": va, "b": vb, "tot": tot, "rv": rv_tot, "by": rv, "rw": rw, "de": de, "dx": dx, "dc": dc, "res": res}

    g_dec = run_metric(lambda e: e["gain"])
    lc_dec = run_metric(lambda e: e["losses"]["C"])
    lf_dec = run_metric(lambda e: e["losses"]["F"])

    if ret:
        la = pair_weighted([ma[k] for k in ret])
        lb = pair_weighted([mb[k] for k in ret])
        gc_a, gc_b = la["C"] - la["F"], lb["C"] - lb["F"]
    else:
        gc_a, gc_b = None, None

    return {
        "n_a": len(sa),
        "n_b": len(sb),
        "ret": len(ret),
        "ent": len(ent),
        "ext": len(ext),
        "tc": tc,
        "d_chg": d_chg,
        "a_chg": a_chg,
        "g": g_dec,
        "lc": lc_dec,
        "lf": lf_dec,
        "gc_a": gc_a,
        "gc_b": gc_b,
        "ext_r": Counter(st_b[k] for k in ext),
        "ent_r": Counter(st_a[k] for k in ent),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Independent verifier for Norway T01 clock decomposition.")
    parser.add_argument("--rdata", type=Path, default=None)
    args = parser.parse_args()

    synth_verify()
    raw_data, meta = load_all_inputs(find_rdata(args.rdata))

    issued_map = {}
    scored_map = {}
    status_map = {}
    prefix_total = 0
    for grp, pair in PAIRS:
        for s in SHIFT_GRID:
            iss, sc, st, pc = scan_collect_group(raw_data, grp, pair, s, verify_prefix=(s == 0))
            issued_map[(grp, s)] = iss
            scored_map[(grp, s)] = sc
            status_map[(grp, s)] = st
            prefix_total += pc

    grid_ev = {}
    grid_sm = {}
    tr_cnt = {}
    for s182 in SHIFT_GRID:
        for s186 in SHIFT_GRID:
            for s259 in SHIFT_GRID:
                t1, t2, t3 = scored_map[("182", s182)], scored_map[("186", s186)], scored_map[("259", s259)]
                pool = t1 + t2 + t3
                tr_cnt[(s182, s186, s259)] = (len(t1), len(t2), len(t3), len(pool))
                for s241 in SHIFT_GRID:
                    ev = eval_with_qr(scored_map[("241", s241)], pool)
                    grid_ev[(s241, s182, s186, s259)] = ev
                    grid_sm[(s241, s182, s186, s259)] = summarize(ev)

    expected: list[str] = []

    # [INPUTS]
    for name in (AUDIT_PATH, HEADINGS_PATH, "Supplementary_data.Rdata"):
        sz, dig = meta[name]
        expected.append(f"INPUT_FILE name={name} bytes={sz} sha256={dig}")
    expected.append("SELF_TEST synthetic_controls=PASS")
    expected.append(f"PREFIX_CAUSALITY shift0_issued_checked={prefix_total} status=PASS")

    # [MODULE_A_REPLAY]
    for s in SHIFT_GRID:
        sm = grid_sm[(s, s, s, s)]
        ls = sm["losses"]
        expected.append(
            f"A_DIAG_241 shift={sh(s)} n={sm['n']} n_restart={sm['n_restart']} n_continued={sm['n_continued']} "
            f"n_241a={sm['dirs']['sw19_241a']} n_241b={sm['dirs']['sw19_241b']} "
            f"H={ls['H']:.6f} C={ls['C']:.6f} persistence={ls['persistence']:.6f} "
            f"F={ls['F']:.6f} U={ls['U']:.6f} mirror={ls['mirror']:.6f} "
            f"gain={sm['gain']:+.6f} conflicts={sm['conflicts']} "
            f"wins={sm['wins']} losses={sm['losses_cnt']} ties={sm['ties']}"
        )

    nom_ev = grid_ev[(0, 0, 0, 0)]
    nom_sm = grid_sm[(0, 0, 0, 0)]
    blks = sorted({e["row"]["issue_ms"] // (30 * 60_000) for e in nom_ev})
    blk_gains = []
    for bk in blks:
        wl = pair_weighted([e for e in nom_ev if e["row"]["issue_ms"] // (30 * 60_000) != bk])
        blk_gains.append(wl["C"] - wl["F"])
    fut = [e for e in nom_ev if e["row"]["later"] is not None]
    fls = pair_weighted(fut, ("C", "F", "future"))
    c3_diag = (
        {e["key"] for e in grid_ev[(-20, -20, -20, -20)]}
        & {e["key"] for e in grid_ev[(0, 0, 0, 0)]}
        & {e["key"] for e in grid_ev[(20, 20, 20, 20)]}
    )
    fut_live = sum(1 for e in fut if e["sound"] == "restart")
    fut_later = sum(1 for e in fut if e["row"]["later"] == "restart")
    common_shift_ok = True
    for s_d in (-20, 20):
        sub_c = [e for e in grid_ev[(s_d, s_d, s_d, s_d)] if e["key"] in c3_diag]
        wl_c = pair_weighted(sub_c)
        if not wl_c or (wl_c["C"] - wl_c["F"]) <= 0.0:
            common_shift_ok = False
    nom_ls = nom_sm["losses"]
    gate_dir_support = (
        nom_sm["n_restart"] >= 10
        and nom_sm["n_continued"] >= 10
        and nom_sm["signs_rs"][1] >= 3
        and nom_sm["signs_rs"][-1] >= 3
        and len(nom_sm["dirs"]) == 2
        and nom_sm["conflicts"] >= 5
    )
    all_gates_5368 = (
        gate_dir_support
        and bool(nom_ls and nom_sm["gain"] >= 0.005)
        and bool(nom_ls and all(nom_ls["F"] < nom_ls[m] for m in ("H", "persistence", "U", "mirror")))
        and bool(blk_gains and min(blk_gains) > 0.0)
        and common_shift_ok
        and bool(fls and min(fut_live, fut_later) >= 5 and fls["F"] < fls["future"])
    )
    verdict_5368 = (
        "candidate"
        if all_gates_5368
        else "rejected"
        if gate_dir_support and nom_sm["gain"] <= 0.0
        else "unresolved"
    )
    expected.append(
        f"A_NOMINAL_241_DETAIL restart_C={nom_sm['loss_rs']['C']:.6f} "
        f"restart_F={nom_sm['loss_rs']['F']:.6f} restart_gain={nom_sm['gain_rs']:+.6f} "
        f"continued_C={nom_sm['loss_ct']['C']:.6f} continued_F={nom_sm['loss_ct']['F']:.6f} "
        f"n_blocks={len(blks)} block_min={min(blk_gains):+.6f} block_max={max(blk_gains):+.6f} "
        f"deeper={nom_sm['deeper']} flat={nom_sm['flat']} "
        f"signs_pos={nom_sm['signs_rs'][1]} signs_neg={nom_sm['signs_rs'][-1]} signs_zero={nom_sm['signs_rs'][0]} "
        f"common_3way_diag={len(c3_diag)} "
        f"future_n={len(fut)} future_marks_live={fut_live} "
        f"future_marks_later={fut_later} "
        f"future_C={fls['C']:.6f} future_F={fls['F']:.6f} future_later={fls['future']:.6f} "
        f"verdict_5368={verdict_5368}"
    )

    comp_sm = {}
    for g in COMP_IDS:
        loo = [r for o in COMP_IDS if o != g for r in scored_map[(o, 0)]]
        comp_sm[g] = summarize(eval_with_qr(scored_map[(g, 0)], loo))
        ls = comp_sm[g]["losses"]
        expected.append(
            f"A_COMP_GROUP group={g} depth_def=minute_min n={comp_sm[g]['n']} "
            f"n_restart={comp_sm[g]['n_restart']} n_continued={comp_sm[g]['n_continued']} "
            f"H={ls['H']:.6f} C={ls['C']:.6f} persistence={ls['persistence']:.6f} "
            f"F={ls['F']:.6f} U={ls['U']:.6f} mirror={ls['mirror']:.6f} "
            f"gain={comp_sm[g]['gain']:+.6f} conflicts={comp_sm[g]['conflicts']}"
        )
    cmean = {m: math.fsum(comp_sm[g]["losses"][m] for g in COMP_IDS) / 3.0 for m in ALL_MODELS}
    expected.append(
        f"A_COMP_MEAN depth_def=minute_min n_total={sum(comp_sm[g]['n'] for g in COMP_IDS)} "
        f"n_restart={sum(comp_sm[g]['n_restart'] for g in COMP_IDS)} "
        f"n_continued={sum(comp_sm[g]['n_continued'] for g in COMP_IDS)} "
        f"H={cmean['H']:.6f} C={cmean['C']:.6f} persistence={cmean['persistence']:.6f} "
        f"F={cmean['F']:.6f} U={cmean['U']:.6f} mirror={cmean['mirror']:.6f} "
        f"gain={cmean['C'] - cmean['F']:+.6f} conflicts={sum(comp_sm[g]['conflicts'] for g in COMP_IDS)}"
    )
    iss_tot = {s: sum(len(issued_map[(g, s)]) for g, _ in PAIRS) for s in SHIFT_GRID}
    replay_ok = (
        nom_sm["n"] == 11
        and f"{nom_sm['losses']['C']:.6f}" == "0.155889"
        and f"{nom_sm['losses']['F']:.6f}" == "0.131468"
        and f"{nom_sm['gain']:+.6f}" == "+0.024421"
        and f"{grid_sm[(-20, -20, -20, -20)]['gain']:+.6f}" == "+0.009426"
        and f"{grid_sm[(20, 20, 20, 20)]['gain']:+.6f}" == "-0.019491"
        and iss_tot == {-20: 48, 0: 47, 20: 56}
        and len(c3_diag) == 0
    )
    expected.append(
        f"A_REPLAY_CHECK exact_5368_match={int(replay_ok)} "
        f"issued_m20={iss_tot[-20]} issued_0={iss_tot[0]} issued_p20={iss_tot[20]}"
    )

    # [MODULE_B_CONTROL1_FIXED_241]
    base_pc = {e["key"]: e["p"]["C"] for e in grid_ev[(0, 0, 0, 0)]}
    for s182 in SHIFT_GRID:
        for s186 in SHIFT_GRID:
            for s259 in SHIFT_GRID:
                n1, n2, n3, nt = tr_cnt[(s182, s186, s259)]
                sm = grid_sm[(0, s182, s186, s259)]
                ls = sm["losses"]
                mdc = max(abs(e["p"]["C"] - base_pc[e["key"]]) for e in grid_ev[(0, s182, s186, s259)])
                expected.append(
                    f"B_C1_ROW s182={sh(s182)} s186={sh(s186)} s259={sh(s259)} "
                    f"n182={n1} n186={n2} n259={n3} n_train={nt} "
                    f"H={ls['H']:.6f} C={ls['C']:.6f} F={ls['F']:.6f} U={ls['U']:.6f} mirror={ls['mirror']:.6f} "
                    f"gain={sm['gain']:+.6f} gain_restarts={sm['gain_rs']:+.6f} "
                    f"conflicts={sm['conflicts']} wins={sm['wins']} losses={sm['losses_cnt']} ties={sm['ties']} "
                    f"max_abs_dC={mdc:.6f}"
                )

    nonpos_by_s241 = {}
    for s241 in SHIFT_GRID:
        sms = [grid_sm[(s241, a, b, c)] for a in SHIFT_GRID for b in SHIFT_GRID for c in SHIFT_GRID]
        gs = [x["gain"] for x in sms]
        np_cnt = sum(1 for g in gs if g <= 0.0)
        nonpos_by_s241[s241] = np_cnt
        r0 = grid_sm[(s241, 0, 0, 0)]
        expected.append(
            f"B_SLICE_SUMMARY s241={sh(s241)} n241={r0['n']} n_restart={r0['n_restart']} "
            f"n_continued={r0['n_continued']} n_models=27 "
            f"gain_min={min(gs):+.6f} gain_med={med(gs):+.6f} gain_max={max(gs):+.6f} "
            f"gain_mean={math.fsum(gs)/27.0:+.6f} gain_sd={sd_pop(gs):.6f} "
            f"n_pos={27 - np_cnt} n_nonpos={np_cnt} n_ge_005={sum(1 for g in gs if g >= 0.005)} "
            f"n_beats_H={sum(1 for x in sms if x['losses']['F'] < x['losses']['H'])} "
            f"n_beats_U={sum(1 for x in sms if x['losses']['F'] < x['losses']['U'])} "
            f"n_beats_mirror={sum(1 for x in sms if x['losses']['F'] < x['losses']['mirror'])} "
            f"max_conflicts={max(x['conflicts'] for x in sms)} "
            f"diag_minus20_gain={grid_sm[(s241, -20, -20, -20)]['gain']:+.6f} "
            f"diag_zero_gain={grid_sm[(s241, 0, 0, 0)]['gain']:+.6f} "
            f"diag_plus20_gain={grid_sm[(s241, 20, 20, 20)]['gain']:+.6f}"
        )

    for s241 in SHIFT_GRID:
        for pname, fn in (
            ("182", lambda v, s0=s241: grid_sm[(s0, v, 0, 0)]["gain"]),
            ("186", lambda v, s0=s241: grid_sm[(s0, 0, v, 0)]["gain"]),
            ("259", lambda v, s0=s241: grid_sm[(s0, 0, 0, v)]["gain"]),
        ):
            vs = [fn(v) for v in SHIFT_GRID]
            expected.append(
                f"B_SINGLE_PAIR_SWEEP s241={sh(s241)} pair={pname} gain_m20={vs[0]:+.6f} "
                f"gain_0={vs[1]:+.6f} gain_p20={vs[2]:+.6f} span={max(vs) - min(vs):.6f}"
            )

    # [MODULE_C_CONTROL2_FIXED_TRAIN000]
    for s241 in SHIFT_GRID:
        sm = grid_sm[(s241, 0, 0, 0)]
        ls = sm["losses"]
        expected.append(
            f"C_FIXED_TRAIN s241={sh(s241)} n={sm['n']} n_restart={sm['n_restart']} "
            f"n_continued={sm['n_continued']} n_241a={sm['dirs']['sw19_241a']} "
            f"n_241b={sm['dirs']['sw19_241b']} "
            f"H={ls['H']:.6f} C={ls['C']:.6f} persistence={ls['persistence']:.6f} "
            f"F={ls['F']:.6f} U={ls['U']:.6f} mirror={ls['mirror']:.6f} "
            f"gain={sm['gain']:+.6f} gain_restarts={sm['gain_rs']:+.6f} "
            f"conflicts={sm['conflicts']} wins={sm['wins']} losses={sm['losses_cnt']} ties={sm['ties']} "
            f"deeper={sm['deeper']} flat={sm['flat']}"
        )

    dcache = {}
    for lbl, sa, sb in (("0_to_-20", 0, -20), ("0_to_+20", 0, 20), ("-20_to_+20", -20, 20)):
        for sc in ("ALL", "sw19_241a", "sw19_241b"):
            d = decomp_shift(
                grid_ev[(sa, 0, 0, 0)],
                grid_ev[(sb, 0, 0, 0)],
                status_map[("241", sa)],
                status_map[("241", sb)],
                sc,
            )
            dcache[(lbl, sc)] = d
            tc = d["tc"]
            expected.append(
                f"C_TURNOVER_COUNTS pair_cmp={lbl} scope={sc} n_from={d['n_a']} n_to={d['n_b']} "
                f"retained={d['ret']} entered={d['ent']} exited={d['ext']} "
                f"ret_rr={tc['rr']} ret_cc={tc['cc']} ret_rc={tc['rc']} ret_cr={tc['cr']} "
                f"ret_cue_changed={tc['rc'] + tc['cr']} ret_dir_changed={d['d_chg']} "
                f"ret_anchor_changed={d['a_chg']}"
            )
            g = d["g"]
            expected.append(
                f"C_DECOMP_GAIN pair_cmp={lbl} scope={sc} "
                f"gain_from={g['a']:+.6f} gain_to={g['b']:+.6f} delta_total={g['tot']:+.6f} "
                f"delta_ret_val={g['rv']:+.6f} delta_ret_rr={g['by']['rr']:+.6f} "
                f"delta_ret_rc={g['by']['rc']:+.6f} delta_ret_cr={g['by']['cr']:+.6f} "
                f"delta_ret_cc={g['by']['cc']:+.6f} delta_ret_wt={g['rw']:+.6f} "
                f"delta_entered={g['de']:+.6f} delta_exited={g['dx']:+.6f} "
                f"delta_composition={g['dc']:+.6f} abs_residual={abs(g['res']):.6f} "
                f"gain_common_from={opt6(d['gc_a'])} gain_common_to={opt6(d['gc_b'])}"
            )

    for lbl in ("0_to_-20", "0_to_+20", "-20_to_+20"):
        for sc in ("ALL", "sw19_241a", "sw19_241b"):
            d = dcache[(lbl, sc)]
            for mn, md in (("L_C", d["lc"]), ("L_F", d["lf"])):
                expected.append(
                    f"C_DECOMP_LC_LF pair_cmp={lbl} scope={sc} metric={mn} "
                    f"val_from={md['a']:.6f} val_to={md['b']:.6f} delta_total={md['tot']:+.6f} "
                    f"delta_ret_val={md['rv']:+.6f} delta_ret_wt={md['rw']:+.6f} "
                    f"delta_entered={md['de']:+.6f} delta_exited={md['dx']:+.6f} "
                    f"delta_composition={md['dc']:+.6f} abs_residual={abs(md['res']):.6f}"
                )
            for fl, cnt in (("exited_at_to", d["ext_r"]), ("entered_was_at_from", d["ent_r"])):
                parts = " ".join(f"{gate}={cnt[gate]}" for gate in EXCLUSION_GATES)
                expected.append(
                    f"C_EXCLUSION_REASONS pair_cmp={lbl} scope={sc} flow={fl} "
                    f"total={sum(cnt.values())} {parts}"
                )

    c3 = (
        {e["key"] for e in grid_ev[(-20, 0, 0, 0)]}
        & {e["key"] for e in grid_ev[(0, 0, 0, 0)]}
        & {e["key"] for e in grid_ev[(20, 0, 0, 0)]}
    )
    expected.append(
        f"C_COMMON_3WAY n_m20={len(grid_ev[(-20, 0, 0, 0)])} n_0={len(grid_ev[(0, 0, 0, 0)])} "
        f"n_p20={len(grid_ev[(20, 0, 0, 0)])} n_common_3way={len(c3)} "
        f"gain_common_3way={'NA' if not c3 else 'DEFINED'}"
    )

    # [MODULE_D_GRID81_AND_ANOVA]
    all_gs = []
    all_sm = []
    for s241 in SHIFT_GRID:
        for s182 in SHIFT_GRID:
            for s186 in SHIFT_GRID:
                for s259 in SHIFT_GRID:
                    sm = grid_sm[(s241, s182, s186, s259)]
                    ls = sm["losses"]
                    all_gs.append(sm["gain"])
                    all_sm.append(sm)
                    expected.append(
                        f"D_GRID81 s241={sh(s241)} s182={sh(s182)} s186={sh(s186)} s259={sh(s259)} "
                        f"n241={sm['n']} n_train={tr_cnt[(s182, s186, s259)][3]} "
                        f"H={ls['H']:.6f} C={ls['C']:.6f} F={ls['F']:.6f} U={ls['U']:.6f} mirror={ls['mirror']:.6f} "
                        f"gain={sm['gain']:+.6f} conflicts={sm['conflicts']} "
                        f"wins={sm['wins']} losses={sm['losses_cnt']} ties={sm['ties']}"
                    )
    expected.append(
        f"D_GRID81_SUMMARY n_cells=81 n_pos={sum(1 for g in all_gs if g > 0.0)} "
        f"n_nonpos={sum(1 for g in all_gs if g <= 0.0)} n_ge_005={sum(1 for g in all_gs if g >= 0.005)} "
        f"gain_min={min(all_gs):+.6f} gain_med={med(all_gs):+.6f} gain_max={max(all_gs):+.6f} "
        f"gain_mean={math.fsum(all_gs)/81.0:+.6f} gain_sd={sd_pop(all_gs):.6f} "
        f"n_beats_H={sum(1 for x in all_sm if x['losses']['F'] < x['losses']['H'])} "
        f"n_beats_U={sum(1 for x in all_sm if x['losses']['F'] < x['losses']['U'])} "
        f"n_beats_mirror={sum(1 for x in all_sm if x['losses']['F'] < x['losses']['mirror'])} "
        f"n_zero_conflicts={sum(1 for x in all_sm if x['conflicts'] == 0)}"
    )

    g0 = grid_sm[(0, 0, 0, 0)]["gain"]
    p_info = {}
    for s in (-20, 20):
        gd = grid_sm[(s, s, s, s)]["gain"]
        dd = gd - g0
        to = grid_sm[(0, s, s, s)]["gain"] - g0
        go = grid_sm[(s, 0, 0, 0)]["gain"] - g0
        it = dd - to - go
        res = dd - (to + go + it)
        assert abs(res) < 1e-12
        p_info[s] = (to, go, it)
        expected.append(
            f"D_PATH_DECOMP shift={sh(s)} gain_0000={g0:+.6f} gain_diag={gd:+.6f} "
            f"diag_delta={dd:+.6f} train_only={to:+.6f} target_only={go:+.6f} "
            f"interaction={it:+.6f} abs_residual={abs(res):.6f}"
        )

    gm = math.fsum(all_gs) / 81.0
    m241 = {s: math.fsum(grid_sm[(s, a, b, c)]["gain"] for a in SHIFT_GRID for b in SHIFT_GRID for c in SHIFT_GRID) / 27.0 for s in SHIFT_GRID}
    mtr = {(a, b, c): math.fsum(grid_sm[(s, a, b, c)]["gain"] for s in SHIFT_GRID) / 3.0 for a in SHIFT_GRID for b in SHIFT_GRID for c in SHIFT_GRID}
    ss_tot = math.fsum((g - gm) ** 2 for g in all_gs)
    ss_241 = 27.0 * math.fsum((m241[s] - gm) ** 2 for s in SHIFT_GRID)
    ss_tr = 3.0 * math.fsum((v - gm) ** 2 for v in mtr.values())
    ss_int = math.fsum(
        (grid_sm[(s, a, b, c)]["gain"] - m241[s] - mtr[(a, b, c)] + gm) ** 2
        for s in SHIFT_GRID for a in SHIFT_GRID for b in SHIFT_GRID for c in SHIFT_GRID
    )
    a_res = ss_tot - (ss_241 + ss_tr + ss_int)
    assert abs(a_res) < 1e-12
    expected.append(
        f"D_ANOVA_81 grand_mean={gm:+.6f} ss_total={ss_tot:.8f} "
        f"ss_241={ss_241:.8f} pct_241={100.0 * ss_241 / ss_tot:.4f} "
        f"ss_train={ss_tr:.8f} pct_train={100.0 * ss_tr / ss_tot:.4f} "
        f"ss_interact={ss_int:.8f} pct_interact={100.0 * ss_int / ss_tot:.4f} "
        f"abs_residual={abs(a_res):.6f}"
    )

    m182 = {a: math.fsum(mtr[(a, b, c)] for b in SHIFT_GRID for c in SHIFT_GRID) / 9.0 for a in SHIFT_GRID}
    m186 = {b: math.fsum(mtr[(a, b, c)] for a in SHIFT_GRID for c in SHIFT_GRID) / 9.0 for b in SHIFT_GRID}
    m259 = {c: math.fsum(mtr[(a, b, c)] for a in SHIFT_GRID for b in SHIFT_GRID) / 9.0 for c in SHIFT_GRID}
    ss_182 = 27.0 * math.fsum((m182[a] - gm) ** 2 for a in SHIFT_GRID)
    ss_186 = 27.0 * math.fsum((m186[b] - gm) ** 2 for b in SHIFT_GRID)
    ss_259 = 27.0 * math.fsum((m259[c] - gm) ** 2 for c in SHIFT_GRID)
    ss_ti = ss_tr - (ss_182 + ss_186 + ss_259)
    t_res = ss_tr - (ss_182 + ss_186 + ss_259 + ss_ti)
    assert abs(t_res) < 1e-12
    expected.append(
        f"D_ANOVA_TRAIN_FACTORS ss_train={ss_tr:.8f} "
        f"ss_182={ss_182:.8f} pct_182={100.0 * ss_182 / ss_tot:.4f} "
        f"ss_186={ss_186:.8f} pct_186={100.0 * ss_186 / ss_tot:.4f} "
        f"ss_259={ss_259:.8f} pct_259={100.0 * ss_259 / ss_tot:.4f} "
        f"ss_train_int={ss_ti:.8f} pct_train_int={100.0 * ss_ti / ss_tot:.4f} "
        f"abs_residual={abs(t_res):.6f}"
    )

    pair_lookup = dict(PAIRS)
    for g in COMP_IDS:
        pr = pair_lookup[g]
        k0 = {r["key"] for r in scored_map[(g, 0)]}
        for s in SHIFT_GRID:
            rs = scored_map[(g, s)]
            ks = {r["key"] for r in rs}
            expected.append(
                f"D_COMP_SHIFT_INVENTORY group={g} depth_def=minute_min shift={sh(s)} "
                f"n={len(rs)} n_restart={sum(1 for r in rs if r['sound'] == 'restart')} "
                f"n_continued={sum(1 for r in rs if r['sound'] == 'continued')} "
                f"n_dir_a={sum(1 for r in rs if r['b'] == pr[0])} "
                f"n_dir_b={sum(1 for r in rs if r['b'] == pr[1])} "
                f"deeper_y={sum(r['y'] for r in rs)} "
                f"retained_vs_0={len(k0 & ks)} entered_vs_0={len(ks - k0)} exited_vs_0={len(k0 - ks)}"
            )

    # [VERDICT]
    tr_flip = nonpos_by_s241[0] > 0
    tr_diag_flip = grid_sm[(0, 20, 20, 20)]["gain"] <= 0.0
    tg_p20_flip = grid_sm[(20, 0, 0, 0)]["gain"] <= 0.0
    tg_m20_flip = grid_sm[(-20, 0, 0, 0)]["gain"] <= 0.0
    tg_flip = tg_p20_flip or tg_m20_flip
    if tr_flip and not tg_flip:
        pverd = "TRAINING_INSTABILITY_SUFFICIENT"
    elif tr_flip and tg_flip:
        pverd = "BOTH_TRAINING_AND_TARGET_FLIP_SIGN"
    elif not tr_flip and tg_flip:
        pverd = "TARGET_241_CLOCK_AND_TURNOVER_DRIVEN"
    else:
        pverd = "INTERACTION_ONLY_SIGN_FLIP"
    vdom = "TARGET_241" if ss_241 > ss_tr else ("TRAINING_SHIFTS" if ss_tr > ss_241 else "TIE")
    p20_tr, p20_tg, p20_it = p_info[20]
    p20_drv = max(
        (("TRAINING_ONLY", abs(p20_tr)), ("TARGET_241_ONLY", abs(p20_tg)), ("INTERACTION", abs(p20_it))),
        key=lambda x: x[1],
    )[0]
    dp20 = dcache[("0_to_+20", "ALL")]
    if dp20["ret"] == 0:
        p20_mech = "PURE_SAMPLE_TURNOVER"
    elif abs(dp20["g"]["dc"]) >= abs(dp20["g"]["rv"]):
        p20_mech = "COMPOSITION_DOMINANT"
    else:
        p20_mech = "RETAINED_SHIFT_DOMINANT"

    expected.append(
        f"V_FLAGS train_sign_flip_at_0={int(tr_flip)} "
        f"train_diag_flip_at_0={int(tr_diag_flip)} "
        f"target_sign_flip_at_000={int(tg_flip)} "
        f"target_plus20_flip_at_000={int(tg_p20_flip)} "
        f"target_minus20_flip_at_000={int(tg_m20_flip)} "
        f"n_nonpos_at_s241_0={nonpos_by_s241[0]} "
        f"n_nonpos_at_s241_m20={nonpos_by_s241[-20]} "
        f"n_nonpos_at_s241_p20={nonpos_by_s241[20]}"
    )
    expected.append(f"PRIMARY_VERDICT={pverd}")
    expected.append(f"VARIANCE_DOMINANT_FACTOR={vdom}")
    expected.append(f"PLUS20_PRIMARY_DRIVER={p20_drv}")
    expected.append(f"TARGET_PLUS20_MECHANISM={p20_mech}")
    expected.append("LISTENER_STATUS=UNRESOLVED_UNCHANGED")

    actual = [
        ln.strip()
        for ln in SUMMARY.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#") and not (ln.strip().startswith("[") and ln.strip().endswith("]"))
    ]
    if len(actual) != len(expected):
        raise SystemExit(f"RECOUNT FAIL: data line count mismatch (summary={len(actual)}, recount={len(expected)})")

    mismatches = 0
    for idx, (act, exp) in enumerate(zip(actual, expected), 1):
        if act != exp:
            mismatches += 1
            print(f"MISMATCH on data line {idx}:\n  summary: {act}\n  recount: {exp}", file=sys.stderr)
            if mismatches >= 10:
                break
    if mismatches:
        raise SystemExit(f"RECOUNT FAIL: {mismatches} mismatched data lines out of {len(actual)}")

    print(f"RECOUNT PASS: verified {len(actual)}/{len(actual)} data lines (100.0%, 0 skipped, 0 mismatches)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
