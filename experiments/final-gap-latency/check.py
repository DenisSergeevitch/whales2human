"""Independent verification script for experiments/final-gap-latency/score.py.

Re-parses S19A from scratch without importing score.py, uses an independent
Cholesky solver for ridge regression, and cross-checks retained/disputed counts,
all 6 per-date LATER gains, LODO bounds, binary >=1.5 variant, focal-B/nonfocal-A
subset, sw103a gain, and the 999-draw circular-shift control (both exact seed 2026
and an independent second seed stream).

Usage:
    python3 -I experiments/final-gap-latency/check.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
"""
from __future__ import annotations

import csv
import hashlib
import math
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = ("sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090b")
LATER = ("sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a")
SEP = ("sw103a",)

EXPECTED_COUNTS = {"dev": 266, "later": 112, "sep": 11, "disputed": 109}
EXPECTED_PER_TAG = {
    "sw091b": (29, -0.004333),
    "sw097a": (10, +0.001714),
    "sw100b": (28, +0.000778),
    "sw115b": (13, +0.016286),
    "sw133b": (21, +0.000356),
    "sw134a": (11, +0.011997),
}
EXPECTED_SLOPE = -0.058447
EXPECTED_BIN_SLOPE = -0.093775
EXPECTED_EQ_H = 0.960756
EXPECTED_EQ_A = 0.956290
EXPECTED_EQ_GAIN = 0.004466
EXPECTED_BIN_GAIN = 0.002938
EXPECTED_LODO_MIN = 0.002102
EXPECTED_LODO_MAX = 0.006226
EXPECTED_FOCAL_N = 32
EXPECTED_FOCAL_GAIN = 0.004687
EXPECTED_SEP_GAIN = -0.024398
EXPECTED_SEP_BIN_GAIN = -0.008342
EXPECTED_SHIFT_P95 = 0.005750
EXPECTED_SHIFT_TAIL = 0.3270


def cholesky_solve(a: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    l = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(l[i][k] * l[j][k] for k in range(j))
            l[i][j] = math.sqrt(a[i][i] - s) if i == j else (a[i][j] - s) / l[j][j]
    y = [0.0] * n
    for i in range(n):
        y[i] = (b[i] - sum(l[i][k] * y[k] for k in range(i))) / l[i][i]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - sum(l[k][i] * x[k] for k in range(i + 1, n))) / l[i][i]
    return x


def fit_ridge(train_x: list[list[float]], train_y: list[float]) -> tuple[list[float], list[float], list[float]]:
    n = len(train_x)
    p = len(train_x[0])
    mu = [sum(r[j] for r in train_x) / n for j in range(p)]
    sd = [math.sqrt(sum((r[j] - mu[j]) ** 2 for r in train_x) / n) or 1.0 for j in range(p)]
    z = [[1.0] + [(r[j] - mu[j]) / sd[j] for j in range(p)] for r in train_x]
    d = p + 1
    gram = [[sum(z[i][r] * z[i][c] for i in range(n)) for c in range(d)] for r in range(d)]
    for j in range(1, d):
        gram[j][j] += 1.0
    rhs = [sum(z[i][r] * train_y[i] for i in range(n)) for r in range(d)]
    w = cholesky_solve(gram, rhs)
    return mu, sd, w


def predict_ridge(model: tuple[list[float], list[float], list[float]], test_x: list[list[float]]) -> list[float]:
    mu, sd, w = model
    p = len(mu)
    return [w[0] + sum(w[j + 1] * ((r[j] - mu[j]) / sd[j]) for j in range(p)) for r in test_x]


def eq_date_gain(rows: list[dict], pred_h: list[float], pred_a: list[float], tags: tuple[str, ...]) -> tuple[dict[str, tuple[int, float]], float, float, float]:
    per = {}
    mh_list, ma_list = [], []
    for t in tags:
        idxs = [i for i, r in enumerate(rows) if r["tag"] == t]
        mh = sum(abs(rows[i]["y"] - pred_h[i]) for i in idxs) / len(idxs)
        ma = sum(abs(rows[i]["y"] - pred_a[i]) for i in idxs) / len(idxs)
        per[t] = (len(idxs), mh - ma)
        mh_list.append(mh)
        ma_list.append(ma)
    eq_h = sum(mh_list) / len(mh_list)
    eq_a = sum(ma_list) / len(ma_list)
    return per, eq_h, eq_a, eq_h - eq_a


def run_shifts(rows: list[dict], pred_h: list[float], model_a: tuple, tags: tuple[str, ...], seed: int) -> tuple[int, int, float, float]:
    blocks: dict[tuple[str, str, int], list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        blocks[(r["tag"], r["rec"], r["a_role"])].append(i)
    movable = [idxs for idxs in blocks.values() if len(idxs) >= 2]
    rng = random.Random(seed)
    gains = []
    for _ in range(999):
        shuf = [r["lr"] for r in rows]
        for idxs in movable:
            k = len(idxs)
            step = rng.randrange(1, k)
            vals = [rows[i]["lr"] for i in idxs]
            for pos, orig in enumerate(idxs):
                shuf[orig] = vals[(pos + step) % k]
        preds = predict_ridge(model_a, [r["x"] + [shuf[i]] for i, r in enumerate(rows)])
        _, _, _, g = eq_date_gain(rows, pred_h, preds, tags)
        gains.append(g)
    gains.sort()
    p95 = gains[int(math.ceil(0.95 * len(gains))) - 1]
    return sum(len(b) for b in movable), len(movable), p95, gains


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 -I experiments/final-gap-latency/check.py <S19A.csv>")
    csv_path = Path(sys.argv[1])
    if hashlib.sha256(csv_path.read_bytes()).hexdigest() != EXPECTED_SHA:
        raise SystemExit("SHA-256 mismatch")

    records = []
    with csv_path.open(newline="", encoding="utf-8-sig") as fh:
        for lineno, r in enumerate(csv.DictReader(fh), start=2):
            tag = (r.get("Tag") or "").strip()
            date = (r.get("Date") or "").strip()
            rec = (r.get("REC") or "").strip()
            try:
                role = int(float(r["Whale"])) if (r.get("Whale") or "").strip() else None
                if role is not None and float(r["Whale"]) != role:
                    role = None
            except ValueError:
                role = None
            try:
                focal = float(r["Focal"]) if (r.get("Focal") or "").strip() else None
            except ValueError:
                focal = None
            try:
                k = int(float(r["nClicks"])) if (r.get("nClicks") or "").strip() else None
                if k is not None and float(r["nClicks"]) != k:
                    k = None
            except ValueError:
                k = None
            try:
                t0 = float(r["TsTo"]) if (r.get("TsTo") or "").strip() else None
            except ValueError:
                t0 = None
            gaps = []
            ok = bool(tag and rec and role and role > 0 and k and k >= 3 and t0 is not None and math.isfinite(t0))
            if ok:
                for idx in range(1, k):
                    try:
                        g = float(r[f"ICI{idx}"])
                    except (ValueError, KeyError):
                        ok = False
                        break
                    if not (math.isfinite(g) and g > 0):
                        ok = False
                        break
                    gaps.append(g)
            t0_r = round(t0, 9) if t0 is not None and math.isfinite(t0) else None
            end_r = round(math.fsum([t0, *gaps]), 9) if ok else None
            lr = math.log(gaps[-1] / statistics.median(gaps[:-1])) if ok else 0.0
            records.append({
                "line": lineno, "tag": tag, "date": date, "rec": rec, "role": role, "focal": focal,
                "k": k, "t0": t0_r, "end": end_r, "dur": math.fsum(gaps) if ok else 0.0,
                "gaps": gaps, "ok": ok, "dup": False, "lr": lr, "ge15": 1.0 if lr >= math.log(1.5) else 0.0,
            })

    buckets = defaultdict(list)
    for rec in records:
        if rec["ok"] and rec["role"] == 1 and len(rec["tag"]) >= 2:
            buckets[(rec["tag"][:-1], rec["k"])].append(rec)
    for grp in buckets.values():
        for i in range(len(grp)):
            for j in range(i + 1, len(grp)):
                if grp[i]["tag"] != grp[j]["tag"] and all(abs(x - y) <= 0.002 for x, y in zip(grp[i]["gaps"], grp[j]["gaps"])):
                    grp[i]["dup"] = True
                    grp[j]["dup"] = True

    n_dup = sum(1 for r in records if r["dup"])
    assert n_dup == EXPECTED_COUNTS["disputed"], f"disputed={n_dup}"

    def collect(tags: tuple[str, ...]) -> list[dict]:
        tset = set(tags)
        by_rec = defaultdict(list)
        for r in records:
            if r["tag"] in tset:
                by_rec[(r["tag"], r["rec"])].append(r)
        out = []
        for (tag, rec_id), group in sorted(by_rec.items()):
            ok_rows = sorted([r for r in group if r["ok"]], key=lambda r: (r["t0"], r["line"]))
            bad_rows = [r for r in group if not r["ok"]]
            t_freq = defaultdict(int)
            for r in ok_rows:
                t_freq[r["t0"]] += 1
            for a in group:
                if not a["ok"] or t_freq[a["t0"]] > 1 or a["dup"]:
                    continue
                h0 = round(a["t0"] - 30.0, 9)
                if any(b["t0"] is not None and h0 <= b["t0"] <= a["t0"] for b in bad_rows):
                    continue
                hist = [r for r in ok_rows if h0 <= r["t0"] < a["t0"]]
                if any(t_freq[r["t0"]] > 1 or r["dup"] or r["end"] >= a["t0"] for r in hist):
                    continue
                b_cands = [r for r in hist if r["role"] != a["role"] and round(a["t0"] - 8.0, 9) <= r["t0"] < a["t0"]]
                if not b_cands:
                    continue
                b_prev = b_cands[-1]
                dl = round(a["end"] + 8.0, 9)
                nxt_ok = [r for r in ok_rows if a["t0"] < r["t0"] <= dl]
                nxt_bad = [b for b in bad_rows if b["t0"] is not None and a["t0"] < b["t0"] <= dl]
                if not nxt_ok and not nxt_bad:
                    continue
                t_min = min([r["t0"] for r in nxt_ok] + [b["t0"] for b in nxt_bad])
                if t_min <= a["end"]:
                    continue
                at_min_ok = [r for r in nxt_ok if r["t0"] == t_min]
                at_min_bad = [b for b in nxt_bad if b["t0"] == t_min]
                if at_min_bad or len(at_min_ok) != 1 or at_min_ok[0]["dup"]:
                    continue
                nxt = at_min_ok[0]
                if nxt["role"] != b_prev["role"]:
                    continue
                b_hist = [r for r in hist if r["role"] == b_prev["role"]]
                a_hist = [r for r in hist if r["role"] == a["role"]]
                b_iti = (b_hist[-1]["t0"] - b_hist[-2]["t0"]) if len(b_hist) >= 2 else 0.0
                b_miss = 0.0 if len(b_hist) >= 2 else 1.0
                feats = [
                    a["dur"], float(a["k"]), a["t0"] - b_prev["t0"], b_prev["dur"],
                    float(len(a_hist)), float(len(b_hist)), float(len({r["role"] for r in hist})),
                    1.0 if hist[-1]["line"] == b_prev["line"] else 0.0, b_iti, b_miss,
                ]
                dt = round(nxt["t0"] - a["end"], 9)
                out.append({
                    "tag": tag, "rec": rec_id, "a_role": a["role"],
                    "a_focal": a["focal"], "b_focal": b_prev["focal"], "nxt_focal": nxt["focal"],
                    "y": math.log(dt + 0.1), "lr": a["lr"], "ge15": a["ge15"], "x": feats,
                })
        return out

    dev, later, sep = collect(DEV), collect(LATER), collect(SEP)
    assert len(dev) == EXPECTED_COUNTS["dev"], f"dev={len(dev)}"
    assert len(later) == EXPECTED_COUNTS["later"], f"later={len(later)}"
    assert len(sep) == EXPECTED_COUNTS["sep"], f"sep={len(sep)}"

    mod_h = fit_ridge([r["x"] for r in dev], [r["y"] for r in dev])
    mod_a = fit_ridge([r["x"] + [r["lr"]] for r in dev], [r["y"] for r in dev])
    mod_b = fit_ridge([r["x"] + [r["ge15"]] for r in dev], [r["y"] for r in dev])

    assert abs(mod_a[2][-1] - EXPECTED_SLOPE) < 1e-6
    assert abs(mod_b[2][-1] - EXPECTED_BIN_SLOPE) < 1e-6

    pred_h = predict_ridge(mod_h, [r["x"] for r in later])
    pred_a = predict_ridge(mod_a, [r["x"] + [r["lr"]] for r in later])
    pred_b = predict_ridge(mod_b, [r["x"] + [r["ge15"]] for r in later])

    per, eq_h, eq_a, eq_g = eq_date_gain(later, pred_h, pred_a, LATER)
    _, _, _, bin_g = eq_date_gain(later, pred_h, pred_b, LATER)
    for t, (exp_n, exp_g) in EXPECTED_PER_TAG.items():
        got_n, got_g = per[t]
        assert got_n == exp_n and abs(got_g - exp_g) < 1e-6, f"{t}: {got_n}, {got_g}"
    assert abs(eq_h - EXPECTED_EQ_H) < 1e-6
    assert abs(eq_a - EXPECTED_EQ_A) < 1e-6
    assert abs(eq_g - EXPECTED_EQ_GAIN) < 1e-6
    assert abs(bin_g - EXPECTED_BIN_GAIN) < 1e-6

    lodos = [sum(per[k][1] for k in LATER if k != drop) / (len(LATER) - 1) for drop in LATER]
    assert abs(min(lodos) - EXPECTED_LODO_MIN) < 1e-6
    assert abs(max(lodos) - EXPECTED_LODO_MAX) < 1e-6

    focal_idx = [i for i, r in enumerate(later) if r["b_focal"] == 1.0 and r["a_focal"] == 0.0 and r["nxt_focal"] == 1.0]
    assert len(focal_idx) == EXPECTED_FOCAL_N
    f_g = sum(abs(later[i]["y"] - pred_h[i]) - abs(later[i]["y"] - pred_a[i]) for i in focal_idx) / len(focal_idx)
    assert abs(f_g - EXPECTED_FOCAL_GAIN) < 1e-6

    sp_h = predict_ridge(mod_h, [r["x"] for r in sep])
    sp_a = predict_ridge(mod_a, [r["x"] + [r["lr"]] for r in sep])
    sp_b = predict_ridge(mod_b, [r["x"] + [r["ge15"]] for r in sep])
    sep_g = sum(abs(r["y"] - ph) - abs(r["y"] - pa) for r, ph, pa in zip(sep, sp_h, sp_a)) / len(sep)
    sep_bg = sum(abs(r["y"] - ph) - abs(r["y"] - pb) for r, ph, pb in zip(sep, sp_h, sp_b)) / len(sep)
    assert abs(sep_g - EXPECTED_SEP_GAIN) < 1e-6
    assert abs(sep_bg - EXPECTED_SEP_BIN_GAIN) < 1e-6

    # Independent verification of 999 circular-shift null (frozen seed 2026 + second stream 7777)
    m_rows, m_blks, p95, gains_2026 = run_shifts(later, pred_h, mod_a, LATER, seed=2026)
    tail_2026 = (sum(1 for g in gains_2026 if g >= eq_g) + 1) / 1000.0
    assert (m_rows, m_blks) == (98, 33)
    assert abs(p95 - EXPECTED_SHIFT_P95) < 1e-6, f"p95={p95}"
    assert abs(tail_2026 - EXPECTED_SHIFT_TAIL) < 1e-6, f"tail={tail_2026}"

    _, _, p95_alt, gains_alt = run_shifts(later, pred_h, mod_a, LATER, seed=7777)
    tail_alt = (sum(1 for g in gains_alt if g >= eq_g) + 1) / 1000.0
    assert tail_alt > 0.20, f"unexpected alt shift tail={tail_alt}"

    print(
        f"Independent check passed: dev={len(dev)}, later={len(later)}, 103a={len(sep)}, "
        f"slope={mod_a[2][-1]:+.6f}, eq_gain={eq_g:+.6f}, focal={f_g:+.6f}, 103a={sep_g:+.6f}, "
        f"shift_p95={p95:+.6f}, tail={tail_2026:.4f} (alt_seed_tail={tail_alt:.4f})"
    )


if __name__ == "__main__":
    main()
