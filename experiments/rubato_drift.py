"""Cross-whale coda-to-coda tempo drift (rubato) forecast on S19A.

Implements the frozen plan in experiments/rubato-drift-plan.md.
Standard library only.

Usage:
    python3 -I experiments/rubato_drift.py "$D" [--shuffles 1000] [--details]
"""
import argparse
import csv
import hashlib
import math
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
SHA_S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = ["sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090b"]
LATER = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a", "sw103a"]
DOMINANT = "sw061b"

CALLER_PREV_MAX = 15.0
RECIP_ACTIVE_MAX = 15.0
RECIP_HIST_MAX = 30.0
HORIZON = 15.0
FLOOR = 0.001
DIGITS = 9
SEED = 20261221


def checked_path(root: str) -> Path:
    path = Path(root) / S19A
    if not path.exists():
        raise SystemExit(f"missing input file: {path}")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != SHA_S19A:
        raise SystemExit(f"SHA-256 mismatch for {S19A}: got {digest}")
    return path


class Coda:
    __slots__ = ("row", "tag", "rec", "role", "start", "end", "dur", "clicks", "gaps", "pace", "valid")

    def __init__(self, row, tag, rec, role, start_raw, clicks, gaps_raw):
        self.row = row
        self.tag = tag
        self.rec = rec
        self.role = role
        self.clicks = clicks
        self.gaps = gaps_raw
        try:
            s = float(start_raw)
            if not math.isfinite(s):
                raise ValueError
            self.start = round(s, DIGITS)
        except (TypeError, ValueError):
            self.start = None
            self.end = None
            self.dur = None
            self.pace = None
            self.valid = False
            return

        if clicks < 2 or len(gaps_raw) != clicks - 1 or any(g is None or not math.isfinite(g) or g <= 0.0 for g in gaps_raw):
            self.end = None
            self.dur = None
            self.pace = None
            self.valid = False
            return

        dur = round(math.fsum(gaps_raw), DIGITS)
        if dur <= 0.0:
            self.end = None
            self.dur = None
            self.pace = None
            self.valid = False
            return

        self.dur = dur
        self.end = round(math.fsum([s, *gaps_raw]), DIGITS)
        self.pace = dur / (clicks - 1)
        self.valid = True


def parse_gaps(r: dict, n: int):
    gaps = []
    for k in range(1, n):
        v = r.get(f"ICI{k}", "")
        if v in ("", "NaN", "nan", None):
            gaps.append(None)
        else:
            try:
                gaps.append(float(v))
            except ValueError:
                gaps.append(None)
    return gaps


def load_s19a(root: str):
    path = checked_path(root)
    recs = defaultdict(list)
    by_date_role1 = defaultdict(list)
    tag_counts = Counter()
    with path.open(newline="", encoding="utf-8") as f:
        for row_num, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"]
            rec = r["REC"]
            role = r["Whale"]
            try:
                n_clicks = int(r["nClicks"])
            except (TypeError, ValueError):
                n_clicks = 0
            gaps = parse_gaps(r, n_clicks) if n_clicks >= 2 else []
            c = Coda(row_num, tag, rec, role, r.get("TsTo", ""), n_clicks, gaps)
            recs[(tag, rec)].append(c)
            tag_counts[tag] += 1
            if role == "1" and c.valid:
                date_key = tag[:-1]  # e.g. sw090a/sw090b -> sw090
                by_date_role1[date_key].append(c)

    # Disputed role-1 screen across simultaneous tags on the same date
    disputed = set()
    for date_key, items in by_date_role1.items():
        by_tag = defaultdict(list)
        for c in items:
            by_tag[c.tag].append(c)
        tags = sorted(by_tag)
        if len(tags) < 2:
            continue
        for i in range(len(tags)):
            for j in range(i + 1, len(tags)):
                for c1 in by_tag[tags[i]]:
                    for c2 in by_tag[tags[j]]:
                        if c1.clicks == c2.clicks and all(abs(g1 - g2) <= 0.002 for g1, g2 in zip(c1.gaps, c2.gaps)):
                            disputed.add(c1.row)
                            disputed.add(c2.row)

    return recs, disputed, tag_counts


def extract_events(recs, tags_to_use, disputed):
    counts = Counter()
    events = []
    tags_set = set(tags_to_use)

    for (tag, rec), codas in sorted(recs.items()):
        if tag not in tags_set:
            continue
        for a2 in codas:
            counts["total_rows"] += 1
            if not a2.valid:
                counts["invalid_timing"] += 1
                continue

            # Step 2: caller's immediately preceding valid coda A1
            a1 = None
            for c in codas:
                if c.row == a2.row or c.role != a2.role or not c.valid:
                    continue
                if c.end <= a2.start:
                    if a1 is None or (c.end, c.row) > (a1.end, a1.row):
                        a1 = c
            if a1 is None or (a2.start - a1.end) > CALLER_PREV_MAX:
                counts["no_caller_prev"] += 1
                continue

            t0 = a2.end

            # Step 3: active recipient B1 (other role ending latest at or before t0)
            b1 = None
            for c in codas:
                if c.role == a2.role or not c.valid:
                    continue
                if c.end <= t0:
                    if b1 is None or (c.end, c.row) > (b1.end, b1.row):
                        b1 = c
            if b1 is None:
                counts["no_recipient"] += 1
                continue
            if (t0 - b1.end) > RECIP_ACTIVE_MAX:
                counts["recipient_inactive"] += 1
                continue

            b_role = b1.role

            # Step 4: recipient prior history B0
            b0 = None
            for c in codas:
                if c.row == b1.row or c.role != b_role or not c.valid:
                    continue
                if c.end <= b1.start:
                    if b0 is None or (c.end, c.row) > (b0.end, b0.row):
                        b0 = c
            if b0 is None or (b1.start - b0.end) > RECIP_HIST_MAX:
                counts["recipient_history_short"] += 1
                continue

            # Step 5: response not already underway
            underway = False
            for c in codas:
                if c.role != b_role:
                    continue
                if c.start is None:
                    continue
                if not c.valid and c.start <= t0:
                    underway = True
                    break
                if c.valid and c.start <= t0 and c.end > t0:
                    underway = True
                    break
                if c.valid and a2.start < c.start <= t0:
                    underway = True
                    break
            if underway:
                counts["recipient_underway"] += 1
                continue

            # Step 6: recipient's next coda B2 in (t0, t0 + HORIZON]
            b2 = None
            for c in codas:
                if c.role != b_role or c.start is None:
                    continue
                if t0 < c.start <= round(t0 + HORIZON, DIGITS):
                    if b2 is None or (c.start, c.row) < (b2.start, b2.row):
                        b2 = c
            if b2 is None:
                counts["no_followup_15s"] += 1
                continue
            if not b2.valid:
                counts["invalid_followup_timing"] += 1
                continue

            # Optional future caller coda A3 starting strictly after B2.start
            a3 = None
            for c in codas:
                if c.role != a2.role or not c.valid:
                    continue
                if c.start > b2.start and 0.0 < (c.start - a2.end) <= HORIZON:
                    if a3 is None or (c.start, c.row) < (a3.start, a3.row):
                        a3 = c

            delta_a = math.log10(a2.pace / a1.pace)
            delta_b = math.log10(b2.pace / b1.pace)
            delta_b_prev = math.log10(b1.pace / b0.pace)
            delta_a_future = math.log10(a3.pace / a2.pace) if a3 is not None else None

            wait_b1 = max(t0 - b1.end, FLOOR)
            ibi_b = max(b1.start - b0.start, FLOOR)

            touches_disputed = any(x.row in disputed for x in (a1, a2, b0, b1, b2))
            wearer_recip = (b_role == "1") and (not touches_disputed)

            counts["scored"] += 1
            events.append({
                "tag": tag,
                "rec": rec,
                "a_role": a2.role,
                "b_role": b_role,
                "rows": (a1.row, a2.row, b0.row, b1.row, b2.row),
                "a3_row": a3.row if a3 else None,
                "y": delta_b,
                "delta_a": delta_a,
                "delta_a_future": delta_a_future,
                "delta_b_prev": delta_b_prev,
                "log_pace_b0": math.log10(b0.pace),
                "log_pace_b1": math.log10(b1.pace),
                "log_pace_a2": math.log10(a2.pace),
                "log_wait_b1": math.log10(wait_b1),
                "log_ibi_b": math.log10(ibi_b),
                "same_clicks": (a2.clicks == a1.clicks) and (b2.clicks == b1.clicks),
                "touches_disputed": touches_disputed,
                "wearer_recip": wearer_recip,
                "t0": t0,
                "b2_start": b2.start,
                "a2_clicks": a2.clicks,
                "b2_clicks": b2.clicks,
            })

    return counts, events


def solve_ols(X, y):
    """Exact OLS via normal equations with partial pivoting."""
    p = len(X[0])
    A = [[0.0] * (p + 1) for _ in range(p)]
    for row, yi in zip(X, y):
        for i in range(p):
            ri = row[i]
            A[i][p] += ri * yi
            for j in range(i, p):
                A[i][j] += ri * row[j]
    for i in range(p):
        for j in range(i):
            A[i][j] = A[j][i]

    # Gaussian elimination with partial pivoting
    for col in range(p):
        piv = max(range(col, p), key=lambda r: abs(A[r][col]))
        if abs(A[piv][col]) < 1e-12:
            # Tiny ridge fallback only if strictly singular
            A[col][col] += 1e-9
            piv = col
        if piv != col:
            A[col], A[piv] = A[piv], A[col]
        div = A[col][col]
        for j in range(col, p + 1):
            A[col][j] /= div
        for r in range(p):
            if r == col:
                continue
            fac = A[r][col]
            if fac != 0.0:
                for j in range(col, p + 1):
                    A[r][j] -= fac * A[col][j]
    return [A[i][p] for i in range(p)]


def predict(beta, x):
    return sum(b * xi for b, xi in zip(beta, x))


def feats_hist(e):
    return [1.0, e["log_pace_b1"], e["delta_b_prev"], e["log_wait_b1"], e["log_ibi_b"]]


def feats_full(e, cue_key="delta_a"):
    return feats_hist(e) + [e[cue_key]]


def feats_level_drift(e):
    return feats_hist(e) + [e["log_pace_a2"], e["delta_a"]]


def run_lodo(events, feature_fn_base, feature_fn_full, target_key="y", cue_idx=-1):
    by_tag = defaultdict(list)
    for e in events:
        by_tag[e["tag"]].append(e)
    tags = sorted(by_tag)
    per_tag = {}
    all_err_rep, all_err_base, all_err_full = [], [], []
    preds_detail = []

    for test_tag in tags:
        train = [e for t in tags if t != test_tag for e in by_tag[t]]
        test = by_tag[test_tag]
        if len(train) <= len(feature_fn_full(test[0])):
            continue
        Xb_tr = [feature_fn_base(e) for e in train]
        Xf_tr = [feature_fn_full(e) for e in train]
        y_tr = [e[target_key] for e in train]

        beta_b = solve_ols(Xb_tr, y_tr)
        beta_f = solve_ols(Xf_tr, y_tr)

        err_rep, err_b, err_f = [], [], []
        for e in test:
            yi = e[target_key]
            pb = predict(beta_b, feature_fn_base(e))
            pf = predict(beta_f, feature_fn_full(e))
            er = abs(yi)
            eb = abs(yi - pb)
            ef = abs(yi - pf)
            err_rep.append(er)
            err_b.append(eb)
            err_f.append(ef)
            preds_detail.append((e, pb, pf, eb, ef))

        mae_rep = statistics.fmean(err_rep)
        mae_b = statistics.fmean(err_b)
        mae_f = statistics.fmean(err_f)
        per_tag[test_tag] = {
            "n": len(test),
            "mae_rep": mae_rep,
            "mae_base": mae_b,
            "mae_full": mae_f,
            "gain": mae_b - mae_f,
            "beta_cue": beta_f[cue_idx],
        }
        all_err_rep.extend(err_rep)
        all_err_base.extend(err_b)
        all_err_full.extend(err_f)

    eq_gain = statistics.fmean(v["gain"] for v in per_tag.values()) if per_tag else float("nan")
    eq_rep = statistics.fmean(v["mae_rep"] for v in per_tag.values()) if per_tag else float("nan")
    eq_base = statistics.fmean(v["mae_base"] for v in per_tag.values()) if per_tag else float("nan")
    eq_full = statistics.fmean(v["mae_full"] for v in per_tag.values()) if per_tag else float("nan")
    pooled_gain = (statistics.fmean(all_err_base) - statistics.fmean(all_err_full)) if all_err_base else float("nan")
    pos_dates = sum(1 for v in per_tag.values() if v["gain"] > 0.0)
    pos_betas = sum(1 for v in per_tag.values() if v["beta_cue"] > 0.0)
    return {
        "per_tag": per_tag,
        "eq_rep": eq_rep,
        "eq_base": eq_base,
        "eq_full": eq_full,
        "eq_gain": eq_gain,
        "pooled_gain": pooled_gain,
        "pos_dates": pos_dates,
        "pos_betas": pos_betas,
        "n_dates": len(per_tag),
        "n_events": len(all_err_base),
        "details": preds_detail,
    }


def shuffle_test(events, n_shuffles, seed=SEED):
    rng = random.Random(seed)
    by_rec = defaultdict(list)
    for idx, e in enumerate(events):
        by_rec[(e["tag"], e["rec"])].append(idx)
    rec_groups = [idxs for idxs in by_rec.values() if len(idxs) > 1]

    # Pre-copy event dicts for fast mutation of delta_a
    work = [dict(e) for e in events]
    orig_vals = [e["delta_a"] for e in events]
    gains = []
    for _ in range(n_shuffles):
        for i, v in enumerate(orig_vals):
            work[i]["delta_a"] = v
        for idxs in rec_groups:
            vals = [orig_vals[i] for i in idxs]
            rng.shuffle(vals)
            for i, v in zip(idxs, vals):
                work[i]["delta_a"] = v
        res = run_lodo(work, feats_hist, feats_full)
        gains.append(res["eq_gain"])
    gains.sort()
    return gains


def date_bootstrap_ci(per_tag, n_boot=2000, seed=SEED):
    rng = random.Random(seed)
    gains = [v["gain"] for v in per_tag.values()]
    k = len(gains)
    if k == 0:
        return (float("nan"), float("nan"))
    draws = sorted(statistics.fmean(rng.choices(gains, k=k)) for _ in range(n_boot))
    lo = draws[int(0.025 * n_boot)]
    hi = draws[int(0.975 * n_boot)]
    return lo, hi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", help="External data directory containing S19A/...")
    ap.add_argument("--shuffles", type=int, default=1000)
    ap.add_argument("--details", action="store_true")
    args = ap.parse_args()

    recs, disputed, tag_counts = load_s19a(args.root)
    dev_counts, dev_events = extract_events(recs, DEV, disputed)
    later_counts, later_events = extract_events(recs, LATER, disputed)

    print("=== S19A DISPUTED ROLE-1 SCREEN ===")
    print(f"Total disputed role-1 rows across all S19A tags: {len(disputed)}")
    print(f"DEV scored events touching disputed rows: {sum(e['touches_disputed'] for e in dev_events)}/{len(dev_events)}")
    print(f"LATER scored events touching disputed rows: {sum(e['touches_disputed'] for e in later_events)}/{len(later_events)}")

    print("\n=== EXCLUSION ACCOUNTING (DEV, 7 PRIMARY TAGS) ===")
    for k in ["total_rows", "invalid_timing", "no_caller_prev", "no_recipient", "recipient_inactive",
              "recipient_history_short", "recipient_underway", "no_followup_15s", "invalid_followup_timing", "scored"]:
        print(f"  {k:25s}: {dev_counts[k]}")
    reconciled = sum(dev_counts[k] for k in ["invalid_timing", "no_caller_prev", "no_recipient", "recipient_inactive",
                                             "recipient_history_short", "recipient_underway", "no_followup_15s",
                                             "invalid_followup_timing", "scored"])
    assert reconciled == dev_counts["total_rows"], f"Reconciliation error: {reconciled} != {dev_counts['total_rows']}"

    print("\n=== PRIMARY LODO RESULT (DEV, 7 DATES) ===")
    res = run_lodo(dev_events, feats_hist, feats_full)
    res_ld = run_lodo(dev_events, feats_hist, feats_level_drift)
    print(f"{'Tag':8s} {'N':>5s} {'Repeat':>9s} {'History':>9s} {'Full':>9s} {'Gain':>10s} {'Beta_dA':>9s} {'Lvl+Drft':>9s}")
    for tag in DEV:
        if tag in res["per_tag"]:
            v = res["per_tag"][tag]
            vld = res_ld["per_tag"][tag]
            print(f"{tag:8s} {v['n']:5d} {v['mae_rep']:9.5f} {v['mae_base']:9.5f} {v['mae_full']:9.5f} "
                  f"{v['gain']:+10.5f} {v['beta_cue']:+9.4f} {vld['mae_full']:9.5f}")
    lo, hi = date_bootstrap_ci(res["per_tag"])
    print(f"Equal-date: N={res['n_events']} ({res['n_dates']} dates) | Repeat={res['eq_rep']:.5f} | "
          f"History={res['eq_base']:.5f} | Full={res['eq_full']:.5f} | Gain={res['eq_gain']:+.5f} "
          f"(date-boot 95% CI [{lo:+.5f}, {hi:+.5f}])")
    print(f"Pooled Gain={res['pooled_gain']:+.5f} | Positive dates={res['pos_dates']}/{res['n_dates']} | "
          f"Positive beta_dA folds={res['pos_betas']}/{res['n_dates']}")
    print(f"Secondary Level+Drift equal-date MAE={res_ld['eq_full']:.5f} (Gain vs History={res_ld['eq_gain']:+.5f})")

    shuf = shuffle_test(dev_events, args.shuffles, SEED)
    p95 = shuf[int(0.95 * len(shuf))]
    ge_count = sum(1 for g in shuf if g >= res["eq_gain"])
    pval = (ge_count + 1) / (len(shuf) + 1)
    print(f"Within-(Tag,REC) shuffle ({args.shuffles}x): 95th pct={p95:+.5f}, >=obs={ge_count}/{len(shuf)}, p={pval:.4f}")

    # Dominant date omission
    dev_nodom = [e for e in dev_events if e["tag"] != DOMINANT]
    res_nodom = run_lodo(dev_nodom, feats_hist, feats_full)
    shuf_nodom = shuffle_test(dev_nodom, args.shuffles, SEED)
    p95_nodom = shuf_nodom[int(0.95 * len(shuf_nodom))]
    ge_nodom = sum(1 for g in shuf_nodom if g >= res_nodom["eq_gain"])
    p_nodom = (ge_nodom + 1) / (len(shuf_nodom) + 1)
    print(f"\n=== WITHOUT DOMINANT DATE ({DOMINANT}) ===")
    print(f"N={res_nodom['n_events']} ({res_nodom['n_dates']} dates) | Gain={res_nodom['eq_gain']:+.5f} | "
          f"Pos dates={res_nodom['pos_dates']}/{res_nodom['n_dates']} | Pos beta={res_nodom['pos_betas']}/{res_nodom['n_dates']} | "
          f"Shuffle 95th={p95_nodom:+.5f}, p={p_nodom:.4f}")

    # Future-drift placebo
    fut_events = [e for e in dev_events if e["delta_a_future"] is not None]
    print(f"\n=== FUTURE-DRIFT PLACEBO (N={len(fut_events)}) ===")
    res_fut_heard = run_lodo(fut_events, feats_hist, lambda e: feats_full(e, "delta_a"))
    res_fut_plac = run_lodo(fut_events, feats_hist, lambda e: feats_full(e, "delta_a_future"))
    print(f"Heard delta_A   : Gain={res_fut_heard['eq_gain']:+.5f} (pos dates {res_fut_heard['pos_dates']}/{res_fut_heard['n_dates']}, pos beta {res_fut_heard['pos_betas']}/{res_fut_heard['n_dates']})")
    print(f"Future delta_A3 : Gain={res_fut_plac['eq_gain']:+.5f} (pos dates {res_fut_plac['pos_dates']}/{res_fut_plac['n_dates']}, pos beta {res_fut_plac['pos_betas']}/{res_fut_plac['n_dates']})")

    # Pre-cue placebo (predicting delta_b_prev which already happened before t0)
    print("\n=== PRE-CUE PLACEBO (predicting delta_B_prev before t0) ===")
    res_pre = run_lodo(
        dev_events,
        lambda e: [1.0, e["log_pace_b0"], e["log_ibi_b"]],
        lambda e: [1.0, e["log_pace_b0"], e["log_ibi_b"], e["delta_a"]],
        target_key="delta_b_prev",
    )
    print(f"Pre-cue Gain={res_pre['eq_gain']:+.5f} | Pos dates={res_pre['pos_dates']}/{res_pre['n_dates']} | Pos beta={res_pre['pos_betas']}/{res_pre['n_dates']}")

    # Sensitivity 1: Same-click-count rubato
    same_ev = [e for e in dev_events if e["same_clicks"]]
    res_same = run_lodo(same_ev, feats_hist, feats_full)
    print(f"\n=== SENSITIVITY: SAME-CLICK-COUNT RUBATO (N={len(same_ev)}) ===")
    print(f"Equal-date Gain={res_same['eq_gain']:+.5f} (Repeat={res_same['eq_rep']:.5f}, Hist={res_same['eq_base']:.5f}, Full={res_same['eq_full']:.5f}) | "
          f"Pos dates={res_same['pos_dates']}/{res_same['n_dates']} | Pos beta={res_same['pos_betas']}/{res_same['n_dates']}")

    # Sensitivity 2: Uncontested wearer as recipient
    wear_ev = [e for e in dev_events if e["wearer_recip"]]
    res_wear = run_lodo(wear_ev, feats_hist, feats_full)
    print(f"\n=== SENSITIVITY: UNCONTESTED WEARER AS RECIPIENT (N={len(wear_ev)}) ===")
    print(f"Equal-date Gain={res_wear['eq_gain']:+.5f} (Repeat={res_wear['eq_rep']:.5f}, Hist={res_wear['eq_base']:.5f}, Full={res_wear['eq_full']:.5f}) | "
          f"Pos dates={res_wear['pos_dates']}/{res_wear['n_dates']} | Pos beta={res_wear['pos_betas']}/{res_wear['n_dates']}")

    # Sensitivity 3: Later transfer dates (fit once on all 7 DEV dates)
    print(f"\n=== EXPLORATORY TRANSFER (LATER 7 TAGS, N={len(later_events)}) ===")
    Xb_dev = [feats_hist(e) for e in dev_events]
    Xf_dev = [feats_full(e) for e in dev_events]
    y_dev = [e["y"] for e in dev_events]
    beta_b_all = solve_ols(Xb_dev, y_dev)
    beta_f_all = solve_ols(Xf_dev, y_dev)
    print(f"Full-DEV fitted beta_delta_A = {beta_f_all[-1]:+.5f}")
    by_later = defaultdict(list)
    for e in later_events:
        by_later[e["tag"]].append(e)
    later_gains = []
    for tag in LATER:
        evs = by_later[tag]
        if not evs:
            print(f"  {tag:8s}: N=0")
            continue
        er = statistics.fmean(abs(e["y"]) for e in evs)
        eb = statistics.fmean(abs(e["y"] - predict(beta_b_all, feats_hist(e))) for e in evs)
        ef = statistics.fmean(abs(e["y"] - predict(beta_f_all, feats_full(e))) for e in evs)
        g = eb - ef
        later_gains.append(g)
        print(f"  {tag:8s}: N={len(evs):4d} | Repeat={er:.5f} | Hist={eb:.5f} | Full={ef:.5f} | Gain={g:+.5f}")
    if later_gains:
        print(f"  Later equal-date Gain = {statistics.fmean(later_gains):+.5f} ({sum(g > 0 for g in later_gains)}/{len(later_gains)} positive)")

    # Decision rule evaluation
    print("\n=== FROZEN DECISION RULE ===")
    dates_ge5 = sum(1 for v in res["per_tag"].values() if v["n"] >= 5)
    if res["n_events"] < 40 or dates_ge5 < 4:
        verdict = "EVIDENCE GAP"
    else:
        cond_a = (res["eq_gain"] > 0.0) and (res["eq_gain"] > p95)
        cond_b = res["pos_dates"] >= 5
        cond_c = res["pos_betas"] >= 5
        cond_d = (res_nodom["eq_gain"] > 0.0) and (res_nodom["eq_gain"] > p95_nodom)
        cond_e = True if len(fut_events) < 30 else (res_fut_heard["eq_gain"] > res_fut_plac["eq_gain"])
        print(f"  (a) eq_gain > 0 & > shuffle 95th : {cond_a} ({res['eq_gain']:+.5f} vs {p95:+.5f})")
        print(f"  (b) pos_dates >= 5/7             : {cond_b} ({res['pos_dates']}/{res['n_dates']})")
        print(f"  (c) pos_betas >= 5/7             : {cond_c} ({res['pos_betas']}/{res['n_dates']})")
        print(f"  (d) holds without sw061b         : {cond_d} ({res_nodom['eq_gain']:+.5f} vs {p95_nodom:+.5f})")
        print(f"  (e) heard > future placebo       : {cond_e} ({res_fut_heard['eq_gain']:+.5f} vs {res_fut_plac['eq_gain']:+.5f})")
        verdict = "SUPPORTED" if (cond_a and cond_b and cond_c and cond_d and cond_e) else "FAILED"
    print(f"VERDICT: {verdict}")

    if args.details:
        print("\n=== TOP 5 WORST CUE MISSES (Full worse than History) ===")
        ranked = sorted(res["details"], key=lambda t: t[4] - t[3], reverse=True)
        for e, pb, pf, eb, ef in ranked[:5]:
            print(f"  {e['tag']} REC={e['rec']} rows(A1,A2,B0,B1,B2)={e['rows']} "
                  f"dA={e['delta_a']:+.4f} y={e['y']:+.4f} hist_err={eb:.4f} full_err={ef:.4f} diff={ef-eb:+.4f}")


if __name__ == "__main__":
    main()
