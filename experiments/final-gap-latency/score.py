"""Test whether a caller's final-gap slowdown predicts the recipient's turn-transition latency.

Standard library only (Python 3.11+). See experiments/final-gap-latency/plan.md.
Usage:
    python3 -I experiments/final-gap-latency/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" [--details]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

S19A_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV_TAGS = ["sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090b"]
LATER_TAGS = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"]
SEPARATE_TAGS = ["sw103a"]

RECENT_B_WINDOW = 8.0
HISTORY_WINDOW = 30.0
HORIZON = 8.0
DUP_TOL = 0.002
DIGITS = 9
RIDGE_LAMBDA = 1.0
SHIFTS = 999
SEED = 2026


class Row:
    __slots__ = (
        "line", "tag", "date", "rec", "role", "focal", "nclicks",
        "start", "end", "duration", "gaps", "valid", "disputed", "log_ratio"
    )

    def __init__(self, line: int, tag: str, date: str, rec: str, role: int | None,
                 focal: float | None, nclicks: int | None, start: float | None,
                 gaps: list[float], valid: bool):
        self.line = line
        self.tag = tag
        self.date = date
        self.rec = rec
        self.role = role
        self.focal = focal
        self.nclicks = nclicks
        self.start = round(start, DIGITS) if start is not None else None
        self.gaps = gaps
        self.valid = valid
        self.disputed = False
        if valid and start is not None:
            self.duration = math.fsum(gaps)
            self.end = round(math.fsum([start, *gaps]), DIGITS)
            med_early = statistics.median(gaps[:-1])
            self.log_ratio = math.log(gaps[-1] / med_early)
        else:
            self.duration = 0.0
            self.end = None
            self.log_ratio = 0.0


def verify_sha256(path: Path) -> None:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != S19A_SHA256:
        raise SystemExit(f"SHA-256 mismatch for {path}: got {digest}, expected {S19A_SHA256}")


def parse_float(val: str) -> float | None:
    s = (val or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def parse_int(val: str) -> int | None:
    v = parse_float(val)
    if v is None or v != int(v):
        return None
    return int(v)


def load_s19a(path: Path) -> list[Row]:
    verify_sha256(path)
    rows: list[Row] = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for line_no, raw in enumerate(reader, start=2):
            tag = (raw.get("Tag") or "").strip()
            date = (raw.get("Date") or "").strip()
            rec = (raw.get("REC") or "").strip()
            role = parse_int(raw.get("Whale", ""))
            focal = parse_float(raw.get("Focal", ""))
            nclicks = parse_int(raw.get("nClicks", ""))
            start = parse_float(raw.get("TsTo", ""))
            gaps: list[float] = []
            valid = (
                bool(tag) and bool(rec) and role is not None and role > 0
                and nclicks is not None and nclicks >= 3 and start is not None
            )
            if valid:
                for i in range(1, nclicks):
                    g = parse_float(raw.get(f"ICI{i}", ""))
                    if g is None or g <= 0.0:
                        valid = False
                        break
                    gaps.append(g)
            rows.append(Row(line_no, tag, date, rec, role, focal, nclicks, start, gaps, valid))
    flag_cross_tag_duplicates(rows)
    return rows


def flag_cross_tag_duplicates(rows: list[Row]) -> int:
    """Flag role-1 marks that match another tag on the same tag day number (tag[:-1]) within 2 ms on every ICI."""
    by_day_k: dict[tuple[str, int], list[Row]] = defaultdict(list)
    for r in rows:
        if r.valid and r.role == 1 and len(r.tag) >= 2:
            by_day_k[(r.tag[:-1], r.nclicks)].append(r)
    for group in by_day_k.values():
        n = len(group)
        for i in range(n):
            ri = group[i]
            for j in range(i + 1, n):
                rj = group[j]
                if ri.tag == rj.tag:
                    continue
                if all(abs(a - b) <= DUP_TOL for a, b in zip(ri.gaps, rj.gaps)):
                    ri.disputed = True
                    rj.disputed = True
    return sum(1 for r in rows if r.disputed)


def extract_opportunities(rows: list[Row], selected_tags: list[str]) -> tuple[list[dict], Counter]:
    tag_set = set(selected_tags)
    by_rec: dict[tuple[str, str], list[Row]] = defaultdict(list)
    funnel: Counter = Counter()

    for r in rows:
        if r.tag in tag_set:
            funnel["candidate_rows"] += 1
            by_rec[(r.tag, r.rec)].append(r)

    opportunities: list[dict] = []
    for (tag, rec), rec_rows in sorted(by_rec.items()):
        # Sort valid rows by start time, keep invalid rows for tie/validity screening
        valid_rows = [r for r in rec_rows if r.valid]
        invalid_rows = [r for r in rec_rows if not r.valid]
        start_counts = Counter(r.start for r in valid_rows)

        # Sort all valid rows by (start, line)
        valid_rows.sort(key=lambda r: (r.start, r.line))

        for idx, a in enumerate(rec_rows):
            if not a.valid:
                funnel["invalid_or_tied_cue"] += 1
                continue
            if start_counts[a.start] > 1:
                funnel["invalid_or_tied_cue"] += 1
                continue
            if a.disputed:
                funnel["disputed_cue_or_history"] += 1
                continue

            # Check 30s history strictly before A.start
            hist_start = round(a.start - HISTORY_WINDOW, DIGITS)
            # Any invalid row in [hist_start, a.start] in this REC with known start?
            bad_hist = False
            for inv in invalid_rows:
                if inv.start is not None and hist_start <= inv.start <= a.start:
                    bad_hist = True
                    break
            if bad_hist:
                funnel["invalid_or_tied_cue"] += 1
                continue

            hist_rows = [r for r in valid_rows if hist_start <= r.start < a.start]
            if any(start_counts[r.start] > 1 for r in hist_rows):
                funnel["invalid_or_tied_cue"] += 1
                continue
            if any(r.disputed for r in hist_rows):
                funnel["disputed_cue_or_history"] += 1
                continue

            # Require all earlier marks in 30s history to finish strictly before A starts
            if any(r.end >= a.start for r in hist_rows):
                funnel["earlier_mark_active"] += 1
                continue

            # Choose B: most recent different role starting in [A.start - 8, A.start)
            recent_others = [
                r for r in hist_rows
                if r.role != a.role and round(a.start - RECENT_B_WINDOW, DIGITS) <= r.start < a.start
            ]
            if not recent_others:
                funnel["no_recent_B"] += 1
                continue
            recent_others.sort(key=lambda r: (r.start, r.line))
            b_prev = recent_others[-1]

            # Next annotated start strictly after A.start and within HORIZON of A.end
            deadline = round(a.end + HORIZON, DIGITS)
            after_start = [r for r in valid_rows if a.start < r.start <= deadline]
            # Check for invalid rows between A.start and deadline
            inv_after = [
                inv for inv in invalid_rows
                if inv.start is not None and a.start < inv.start <= deadline
            ]

            if not after_start and not inv_after:
                funnel["no_next_mark_by_deadline"] += 1
                continue

            # Check if earliest next mark starts at or before A.end (overlap)
            earliest_start = min(
                [r.start for r in after_start] + [inv.start for inv in inv_after]
            )
            if earliest_start <= a.end:
                funnel["next_at_or_before_A_end"] += 1
                continue

            # Earliest next mark(s) strictly after A.end
            next_valid = [r for r in after_start if r.start == earliest_start]
            next_inv = [inv for inv in inv_after if inv.start == earliest_start]
            if next_inv or len(next_valid) != 1 or next_valid[0].disputed:
                funnel["invalid_tied_or_disputed_next"] += 1
                continue

            nxt = next_valid[0]
            if nxt.role != b_prev.role:
                if nxt.role == a.role:
                    funnel["next_is_A_repeat"] += 1
                else:
                    funnel["next_is_third_role"] += 1
                continue

            dt = round(nxt.start - a.end, DIGITS)
            y = math.log(dt + 0.1)

            # History features known at A.end
            a_hist = [r for r in hist_rows if r.role == a.role]
            b_hist = [r for r in hist_rows if r.role == b_prev.role]
            b_hist.sort(key=lambda r: (r.start, r.line))
            if len(b_hist) >= 2:
                b_prev_iti = b_hist[-1].start - b_hist[-2].start
                b_prev_iti_missing = 0.0
            else:
                b_prev_iti = 0.0
                b_prev_iti_missing = 1.0

            b_immediately_preceded = 1.0 if (hist_rows and hist_rows[-1].line == b_prev.line) else 0.0
            n_roles_30s = float(len({r.role for r in hist_rows}))

            feats = [
                a.duration,
                float(a.nclicks),
                a.start - b_prev.start,
                b_prev.duration,
                float(len(a_hist)),
                float(len(b_hist)),
                n_roles_30s,
                b_immediately_preceded,
                b_prev_iti,
                b_prev_iti_missing,
            ]
            funnel["retained_B_returns"] += 1
            opportunities.append({
                "tag": tag,
                "date": a.date,
                "rec": rec,
                "a_line": a.line,
                "a_role": a.role,
                "a_focal": a.focal,
                "b_role": b_prev.role,
                "b_focal": b_prev.focal,
                "nxt_line": nxt.line,
                "nxt_focal": nxt.focal,
                "dt": dt,
                "y": y,
                "log_ratio": a.log_ratio,
                "ratio_ge_1_5": 1.0 if a.log_ratio >= math.log(1.5) else 0.0,
                "feats": feats,
            })
    return opportunities, funnel


def solve_linear_system(a_mat: list[list[float]], b_vec: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting."""
    n = len(b_vec)
    m = [row[:] + [b_vec[i]] for i, row in enumerate(a_mat)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[pivot][col]) < 1e-15:
            raise ValueError("Singular matrix in ridge solve")
        m[col], m[pivot] = m[pivot], m[col]
        div = m[col][col]
        for j in range(col, n + 1):
            m[col][j] /= div
        for r in range(n):
            if r != col:
                factor = m[r][col]
                for j in range(col, n + 1):
                    m[r][j] -= factor * m[col][j]
    return [m[i][n] for i in range(n)]


def fit_ridge(x_rows: list[list[float]], y_vals: list[float], lam: float) -> tuple[list[float], list[float], float, list[float]]:
    """Standardize features on training rows, fit ridge with free intercept."""
    n = len(x_rows)
    p = len(x_rows[0])
    means = [sum(row[j] for row in x_rows) / n for j in range(p)]
    stds = []
    for j in range(p):
        var = sum((row[j] - means[j]) ** 2 for row in x_rows) / n
        s = math.sqrt(var)
        stds.append(s if s > 1e-12 else 1.0)

    z = [[(row[j] - means[j]) / stds[j] for j in range(p)] for row in x_rows]
    # Design matrix with intercept in column 0 (unpenalized)
    dim = p + 1
    xtx = [[0.0] * dim for _ in range(dim)]
    xty = [0.0] * dim
    for i in range(n):
        v = [1.0] + z[i]
        yi = y_vals[i]
        for a in range(dim):
            xty[a] += v[a] * yi
            va = v[a]
            for b in range(dim):
                xtx[a][b] += va * v[b]
    for j in range(1, dim):
        xtx[j][j] += lam
    coef = solve_linear_system(xtx, xty)
    return means, stds, coef[0], coef[1:]


def predict_ridge(x_rows: list[list[float]], model: tuple[list[float], list[float], float, list[float]]) -> list[float]:
    means, stds, intercept, weights = model
    preds = []
    for row in x_rows:
        s = intercept
        for j, w in enumerate(weights):
            s += w * ((row[j] - means[j]) / stds[j])
        preds.append(s)
    return preds


def eval_by_tag(opps: list[dict], pred_h: list[float], pred_a: list[float], tags: list[str]) -> tuple[dict[str, dict], float, float, float]:
    per_tag: dict[str, dict] = {}
    for t in tags:
        idxs = [i for i, o in enumerate(opps) if o["tag"] == t]
        if not idxs:
            per_tag[t] = {"n": 0, "mae_h": float("nan"), "mae_a": float("nan"), "gain": float("nan")}
            continue
        mae_h = sum(abs(opps[i]["y"] - pred_h[i]) for i in idxs) / len(idxs)
        mae_a = sum(abs(opps[i]["y"] - pred_a[i]) for i in idxs) / len(idxs)
        per_tag[t] = {"n": len(idxs), "mae_h": mae_h, "mae_a": mae_a, "gain": mae_h - mae_a}
    scorable = [per_tag[t] for t in tags if per_tag[t]["n"] > 0]
    eq_h = sum(d["mae_h"] for d in scorable) / len(scorable)
    eq_a = sum(d["mae_a"] for d in scorable) / len(scorable)
    return per_tag, eq_h, eq_a, eq_h - eq_a


def circular_shift_control(opps: list[dict], pred_h: list[float], model_a: tuple, tags: list[str], extra_key: str) -> dict:
    """999 within-REC, within-A-role nonzero circular shifts of extra_key."""
    blocks: dict[tuple[str, str, int], list[int]] = defaultdict(list)
    for i, o in enumerate(opps):
        blocks[(o["tag"], o["rec"], o["a_role"])].append(i)
    movable_blocks = [idxs for idxs in blocks.values() if len(idxs) >= 2]
    varying_blocks = [
        idxs for idxs in movable_blocks
        if len({opps[i][extra_key] for i in idxs}) >= 2
    ]

    rng = random.Random(SEED)
    null_gains: list[float] = []
    for _ in range(SHIFTS):
        shifted = [o[extra_key] for o in opps]
        for idxs in movable_blocks:
            k = len(idxs)
            shift = rng.randrange(1, k)
            vals = [opps[i][extra_key] for i in idxs]
            for pos, orig_idx in enumerate(idxs):
                shifted[orig_idx] = vals[(pos + shift) % k]
        x_s = [o["feats"] + [shifted[i]] for i, o in enumerate(opps)]
        pred_s = predict_ridge(x_s, model_a)
        _, _, _, g_s = eval_by_tag(opps, pred_h, pred_s, tags)
        null_gains.append(g_s)

    null_gains.sort()
    p95 = null_gains[int(math.ceil(0.95 * len(null_gains))) - 1]
    return {
        "n_movable_blocks": len(movable_blocks),
        "n_movable_rows": sum(len(b) for b in movable_blocks),
        "n_varying_blocks": len(varying_blocks),
        "n_varying_rows": sum(len(b) for b in varying_blocks),
        "null_gains": null_gains,
        "median": statistics.median(null_gains),
        "p95": p95,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("s19a_csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()

    rows = load_s19a(args.s19a_csv)
    n_disputed = sum(1 for r in rows if r.disputed)
    dev_opps, dev_funnel = extract_opportunities(rows, DEV_TAGS)
    later_opps, later_funnel = extract_opportunities(rows, LATER_TAGS)
    sep_opps, sep_funnel = extract_opportunities(rows, SEPARATE_TAGS)

    print(f"S19A rows: {len(rows)} | cross-tag disputed role-1 rows: {n_disputed}")
    print("\n=== Selection funnel ===")
    keys = [
        "candidate_rows", "invalid_or_tied_cue", "disputed_cue_or_history",
        "earlier_mark_active", "no_recent_B", "no_next_mark_by_deadline",
        "next_at_or_before_A_end", "invalid_tied_or_disputed_next",
        "next_is_A_repeat", "next_is_third_role", "retained_B_returns"
    ]
    print(f"{'Stage':<32} {'DEV':>6} {'LATER':>6} {'103a':>6}")
    for k in keys:
        print(f"{k:<32} {dev_funnel[k]:>6} {later_funnel[k]:>6} {sep_funnel[k]:>6}")

    # Fit models on DEV only
    y_dev = [o["y"] for o in dev_opps]
    x_dev_h = [o["feats"] for o in dev_opps]
    x_dev_a = [o["feats"] + [o["log_ratio"]] for o in dev_opps]
    x_dev_b = [o["feats"] + [o["ratio_ge_1_5"]] for o in dev_opps]

    model_h = fit_ridge(x_dev_h, y_dev, RIDGE_LAMBDA)
    model_a = fit_ridge(x_dev_a, y_dev, RIDGE_LAMBDA)
    model_b = fit_ridge(x_dev_b, y_dev, RIDGE_LAMBDA)

    print(f"\nFitted slope on DEV (standardized log_ratio): {model_a[3][-1]:+.6f}")
    print(f"Fitted slope on DEV (standardized ratio>=1.5): {model_b[3][-1]:+.6f}")

    # Evaluate on LATER
    x_lat_h = [o["feats"] for o in later_opps]
    x_lat_a = [o["feats"] + [o["log_ratio"]] for o in later_opps]
    x_lat_b = [o["feats"] + [o["ratio_ge_1_5"]] for o in later_opps]
    pred_lat_h = predict_ridge(x_lat_h, model_h)
    pred_lat_a = predict_ridge(x_lat_a, model_a)
    pred_lat_b = predict_ridge(x_lat_b, model_b)

    per_tag, eq_h, eq_a, eq_gain = eval_by_tag(later_opps, pred_lat_h, pred_lat_a, LATER_TAGS)
    per_tag_b, _, eq_b, eq_gain_b = eval_by_tag(later_opps, pred_lat_h, pred_lat_b, LATER_TAGS)

    print("\n=== LATER evaluation (equal-date MAE on log(dt + 0.1)) ===")
    print(f"{'Tag':<8} {'n':>4} {'Hist MAE':>10} {'+Ratio MAE':>11} {'Gain':>10} {'+Ge1.5 Gain':>12}")
    for t in LATER_TAGS:
        d = per_tag[t]
        db = per_tag_b[t]
        print(f"{t:<8} {d['n']:>4} {d['mae_h']:>10.6f} {d['mae_a']:>11.6f} {d['gain']:>+10.6f} {db['gain']:>+12.6f}")
    print(f"{'Equal':<8} {len(later_opps):>4} {eq_h:>10.6f} {eq_a:>11.6f} {eq_gain:>+10.6f} {eq_gain_b:>+12.6f}")

    # Leave-one-date-out
    lodo = []
    for drop_t in LATER_TAGS:
        kept = [t for t in LATER_TAGS if t != drop_t and per_tag[t]["n"] > 0]
        g = sum(per_tag[t]["gain"] for t in kept) / len(kept)
        lodo.append((drop_t, g))
    print("\nLeave-one-date-out equal-date gains (LATER):")
    for drop_t, g in lodo:
        print(f"  omit {drop_t}: {g:+.6f}")

    # Circular shift control
    ctrl = circular_shift_control(later_opps, pred_lat_h, model_a, LATER_TAGS, "log_ratio")
    ge_count = sum(1 for v in ctrl["null_gains"] if v >= eq_gain)
    upper_tail = (ge_count + 1) / (SHIFTS + 1)
    print(
        f"\nCircular shift control ({SHIFTS} draws, seed {SEED}): "
        f"movable={ctrl['n_movable_rows']} rows in {ctrl['n_movable_blocks']} blocks "
        f"(varying={ctrl['n_varying_rows']} in {ctrl['n_varying_blocks']})"
    )
    print(f"  null median={ctrl['median']:+.6f}, p95={ctrl['p95']:+.6f}, upper_tail={upper_tail:.4f} ({ge_count}/{SHIFTS} >= obs)")

    # Focal-B / nonfocal-A subset (fixed predictions)
    focal_idxs = [
        i for i, o in enumerate(later_opps)
        if o["b_focal"] == 1.0 and o["a_focal"] == 0.0 and o["nxt_focal"] == 1.0
    ]
    if focal_idxs:
        f_h = sum(abs(later_opps[i]["y"] - pred_lat_h[i]) for i in focal_idxs) / len(focal_idxs)
        f_a = sum(abs(later_opps[i]["y"] - pred_lat_a[i]) for i in focal_idxs) / len(focal_idxs)
        print(f"\nFocal-B / nonfocal-A subset on LATER (n={len(focal_idxs)}): Hist MAE={f_h:.6f}, +Ratio MAE={f_a:.6f}, Gain={f_h - f_a:+.6f}")
    else:
        print("\nFocal-B / nonfocal-A subset on LATER: n=0")

    # Separate sw103a
    if sep_opps:
        pred_s_h = predict_ridge([o["feats"] for o in sep_opps], model_h)
        pred_s_a = predict_ridge([o["feats"] + [o["log_ratio"]] for o in sep_opps], model_a)
        pred_s_b = predict_ridge([o["feats"] + [o["ratio_ge_1_5"]] for o in sep_opps], model_b)
        s_h = sum(abs(o["y"] - p) for o, p in zip(sep_opps, pred_s_h)) / len(sep_opps)
        s_a = sum(abs(o["y"] - p) for o, p in zip(sep_opps, pred_s_a)) / len(sep_opps)
        s_b = sum(abs(o["y"] - p) for o, p in zip(sep_opps, pred_s_b)) / len(sep_opps)
        print(f"\nSeparate sw103a (n={len(sep_opps)}): Hist MAE={s_h:.6f}, +Ratio MAE={s_a:.6f} (Gain={s_h - s_a:+.6f}), +Ge1.5 Gain={s_h - s_b:+.6f}")

    # Gates & verdict
    n_supported = sum(1 for t in LATER_TAGS if per_tag[t]["n"] >= 5)
    n_pos_dates = sum(1 for t in LATER_TAGS if per_tag[t]["n"] > 0 and per_tag[t]["gain"] > 0)
    all_lodo_pos = all(g > 0 for _, g in lodo)
    beats_p95 = eq_gain > ctrl["p95"]

    print("\n=== Frozen gates ===")
    print(f"  Support (>=4 LATER dates with n>=5): {n_supported}/6 -> {'PASS' if n_supported >= 4 else 'FAIL'}")
    print(f"  Equal-date MAE gain >= 0.01:         {eq_gain:+.6f} -> {'PASS' if eq_gain >= 0.01 else 'FAIL'}")
    print(f"  Positive dates >= 4/6:               {n_pos_dates}/6 -> {'PASS' if n_pos_dates >= 4 else 'FAIL'}")
    print(f"  All LODO gains > 0:                  {all_lodo_pos} -> {'PASS' if all_lodo_pos else 'FAIL'}")
    print(f"  Gain > shift p95 ({ctrl['p95']:+.6f}):       {beats_p95} -> {'PASS' if beats_p95 else 'FAIL'}")

    if n_supported < 4:
        verdict = "INCONCLUSIVE (insufficient date support)"
    elif eq_gain >= 0.01 and n_pos_dates >= 4 and all_lodo_pos and beats_p95:
        verdict = "PASS"
    else:
        verdict = "RETIRE (failed frozen gates)"
    print(f"\nVERDICT: {verdict}")

    if args.details:
        print("\n=== Detailed LATER rows ===")
        print("tag,rec,a_line,nxt_line,a_role,b_role,dt,y,log_ratio,pred_h,pred_a,err_h,err_a,delta_err")
        for o, ph, pa in zip(later_opps, pred_lat_h, pred_lat_a):
            eh = abs(o["y"] - ph)
            ea = abs(o["y"] - pa)
            print(
                f"{o['tag']},{o['rec']},{o['a_line']},{o['nxt_line']},{o['a_role']},{o['b_role']},"
                f"{o['dt']:.6f},{o['y']:.6f},{o['log_ratio']:+.6f},{ph:.6f},{pa:.6f},{eh:.6f},{ea:.6f},{eh - ea:+.6f}"
            )


if __name__ == "__main__":
    main()
