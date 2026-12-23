"""T-1329. Test the absolute difference between two three-click tempos."""
import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import replace
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from runpy import run_path
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parents[1] / "incoming"
reader = run_path(str(HERE / "score.py"))
DEV, LATER, ridge = (reader[k] for k in ("DEV", "LATER", "ridge"))
TENTH = Decimal(".1")


class Case(NamedTuple):
    a: object
    b: object
    wearer: str
    history: list
    log_a: float
    observed: float


def opening(a, references, marks, starts):
    """Return either a reason for abstaining or information by q."""
    i = bisect_left(references, a.t, key=lambda c: c.t)
    if not i or not 1 <= a.t - references[i-1].t <= 30:
        return "no_recent_B"
    b = references[i-1]
    for c, role in ((a, "A"), (b, "B")):
        g, h = c.gaps[:2]
        if min(g, h) < Decimal(".015") or g+h > 1:
            return "prefix_" + role
        lo = bisect_left(marks, (c.t-TENTH, 0))
        hi = bisect_right(marks, (c.t+1, float("inf")))
        if any(line != c.row for _, line in marks[lo:hi]):
            return "overlap_" + role
    context = reader["past"](starts, a.t) + [float(a.t-b.t)]
    log_a, log_b = (np.log(float(sum(c.gaps[:2]))) for c in (a, b))
    return b, context + [log_b], log_a


def motion(w):
    depth, _, pitch, roll = w.T
    k = np.sin(roll) * np.cos(pitch)

    def excursion(i):
        return np.log1p(10 * np.ptp(k[i:i+5]))

    history = [depth[8], pitch[8], k[8],
               depth[8]-depth[6], depth[8]-depth[0],
               pitch[8]-pitch[6], pitch[8]-pitch[0],
               *np.diff(k[:9]), excursion(0), excursion(4)]
    return history, excursion(8)


def select(root, tags):
    calls, ids, disputed = reader["calls_by_tag"](root, tags)
    panels = {shift: [] for shift in (0, -6, -TENTH, TENTH)}
    total = Counter()
    for tag in tags:
        fs, values = reader["sensors"](root, tag)
        seq = sorted(calls[tag], key=lambda c: (c.t, c.row))
        refs = defaultdict(list)
        for c in seq:
            if not c.other:
                refs[c.rec].append(c)
        starts = [[c.t for c in seq if c.other == other] for other in (False, True)]
        marks = sorted((s, c.row) for c in seq
                       for s in accumulate(filter(bool, c.gaps), initial=c.t))
        count = Counter(rows=len(seq), declared=sum(c.n for c in seq), marks=len(marks),
                        recs=len({c.rec for c in seq}), own=len(starts[0]))
        used = set()
        ready = 0
        for a in seq:
            if not a.other:
                continue
            q = a.t+1
            info = opening(a, refs[a.rec], marks, starts)
            # Remove every later arrival and start, conditional on the supplied
            # labels. A late third click must fail exactly as a missing one.
            cut = bisect_right(marks, (q, float("inf")))
            past = [s[:bisect_right(s, q)] for s in starts]
            prior = [b for b in refs[a.rec] if b.t <= q]
            prefix = a.gaps[:2] if sum(a.gaps[:2]) <= 1 else (0, 0)
            masked = replace(a, gaps=prefix)
            if info != opening(masked, prior, marks[:cut], past):
                raise ValueError(f"Future mark used on line {a.row}")
            if isinstance(info, str):
                count[info] += 1
                continue
            b, context, log_a = info
            lo, end, hi = (int(s*fs) for s in (a.t-13, q, q+4))
            if lo < 0 or end >= len(values) or not np.isfinite(values[lo:end+1]).all():
                count["past"] += 1
                count["outside_buffered_trace"] += lo < 0 or end >= len(values)
                continue
            if b.row in used or a.t < ready:
                count["spacing_or_reuse"] += 1
                continue
            used.add(b.row)
            ready = a.t+4
            if b.row in disputed:
                count["dispute"] += 1
                continue
            if hi >= len(values) or not np.isfinite(values[end:hi+1]).all():
                count["followup"] += 1
                continue
            count["kept"] += 1
            count["continues"] += sum(a.gaps) > 1
            count["new_start"] += any(q < c.t <= q+4 for c in seq)
            count["flagged_history"] += any(c.row in disputed and a.t-10 <= c.t < a.t for c in seq)
            for shift, cases in panels.items():
                ticks = [int((q+shift+k)*fs) for k in range(-8, 5)]
                if ticks[0] < 0 or ticks[-1] >= len(values) or not np.isfinite(values[ticks]).all():
                    count[f"lost_at_{shift}"] += 1
                    continue
                x, y = motion(values[ticks])
                cases.append(Case(a, b, ids[tag], x+context, log_a, y))
        kept = [c.a for c in panels[0] if c.a.tag == tag]
        count["used_recs"] = len({c.rec for c in kept})
        print(tag, ids[tag], fs, "Hz", "floor(q) range", min((int(c.t+1) for c in kept), default="-"),
              max((int(c.t+1) for c in kept), default="-"), dict(count))
        total.update(count)
    print("total", dict(total), "future masking passed")
    return panels


def evaluate(cases, later, primary=False, rows=None):
    tags = np.array([c.a.tag for c in cases])
    ids = np.array([c.wearer for c in cases])
    x = np.array([c.history for c in cases])
    a = np.array([c.log_a for c in cases])
    b = x[:, -1]
    y = np.array([c.observed for c in cases])
    dev = np.isin(tags, DEV)
    dates = [tag for tag in (LATER if later else DEV) if tag in tags]

    def folds(drop=None):
        for tag in dates:
            if tag != drop:
                test = tags == tag
                train = dev & (ids != ids[test][0])
                if drop:
                    train &= tags != drop
                yield train, test

    def predict(features, pairs):
        out = np.full(len(y), np.nan)
        for train, test in pairs:
            out[test] = ridge(features, y, train, test)[0]
        return out

    def comparison(span, pairs):
        full = np.column_stack((x, span, abs(span-b)))
        c = predict(full[:, :-1], pairs)
        m = predict(full, pairs)
        gain = np.mean([np.mean((c[t]-y[t])**2 - (m[t]-y[t])**2) for _, t in pairs])
        return c, m, gain

    pairs = list(folds())
    c, m, gain = comparison(a, pairs)
    h = predict(x, pairs)
    repeat = x[:, -7]  # followed by counts/ages, B age, B log span
    losses = np.array([(p-y)**2 for p in (h, c, m, repeat)]).T
    means = np.array([losses[t].mean(0) for _, t in pairs])
    print("H C C+M repeat", means.mean(0), f"saved {gain:+.9f} ({100*gain/means[:,1].mean():+.5f}%)")
    if not primary:
        return
    full = np.column_stack((x, a, abs(a-b)))
    print("development M coefficient", ridge(full, y, dev, dev)[1])
    gains = losses[:, 1] - losses[:, 2]
    valid = np.isin(tags, dates)
    print("wins/losses", sum(gains[valid] > 0), sum(gains[valid] < 0))
    print("tag n wins distinct_M H C C+M repeat")
    for tag, (_, test), scores in zip(dates, pairs, means):
        print(tag, sum(test), sum(gains[test] > 0), len(set(full[test, -1])), scores)
    for k in (np.nanargmin(gains), np.nanargmax(gains)):
        print("A B observed C C+M M gain", cases[k].a.row, cases[k].b.row, y[k],
              c[k], m[k], full[k, -1], gains[k])
    deletes = [comparison(a, list(folds(tag)))[2] for tag in dates]
    print("delete date", np.array(deletes), "SE", np.std(deletes)*np.sqrt(len(deletes)-1))
    if rows:
        with rows.open("x", newline="", encoding="utf-8") as dest:
            writer = csv.writer(dest)
            writer.writerow("tag row ref observed history both mismatch repeat gain M".split())
            for k in np.flatnonzero(valid):
                writer.writerow((tags[k], cases[k].a.row, cases[k].b.row, y[k], h[k],
                                 c[k], m[k], repeat[k], gains[k], full[k, -1]))
    if later:
        return
    groups = defaultdict(list)
    for k, case in enumerate(cases):
        groups[case.a.tag, case.a.rec].append(k)
    recs = [np.array(groups[g]) for g in sorted(groups)]
    print("rotation groups", len(recs), "with variation", sum(np.ptp(a[g]) > 0 for g in recs))
    rng = np.random.default_rng(327)
    shuffled = a.copy()
    tail = 0
    for _ in range(999):
        for g in recs:
            shuffled[g] = np.roll(a[g], rng.integers(len(g)))
        tail += comparison(shuffled, pairs)[2] >= gain-1e-12
    print("rotation tail", tail, "/ 999, add-one", (tail+1)/1000)
    # The published T-688 audit also prints its own shorter interference
    # window. Only the two-tag links and shifted decoys are used here.
    forecasts = {case.a.row: (y[k], c[k], m[k]) for k, case in enumerate(cases)}
    return forecasts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--later", action="store_true")
    parser.add_argument("--rows", type=Path, help="a new external CSV")
    args = parser.parse_args()
    np.set_printoptions(precision=9)
    panels = select(args.data, DEV + LATER if args.later else DEV)
    forecasts = evaluate(panels[0], args.later, primary=True, rows=args.rows)
    if forecasts:
        print("T-688 audit on development only. Linked history = C, source = C+M.")
        run_path(str(HERE / "audit.py"))["paired"](args.data / "retag.csv", forecasts, {})
    print("drop 119b and 090b")
    evaluate([c for c in panels[0] if c.a.tag not in ("119b", "090b")], args.later)
    for shift in (-6, -TENTH, TENTH):
        print("sensor shift", shift, "changed histories",
              sum(a.history != b.history for a, b in zip(panels[0], panels[shift])
                  if a.a.row == b.a.row))
        evaluate(panels[shift], args.later)


if __name__ == "__main__":
    main()
