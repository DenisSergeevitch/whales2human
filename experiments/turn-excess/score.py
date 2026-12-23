"""T-1307. Forecast how much of a turn is missed by its endpoints."""
import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from runpy import run_path

import numpy as np

# Reuse T-688's source pins, tag calendar, release buffers and train-only ridge.
INCOMING = Path(__file__).resolve().parents[1] / "incoming"
base = run_path(str(INCOMING / "score.py"))
DEV, LATER, ridge = (base[key] for key in ("DEV", "LATER", "ridge"))
TENTH = Decimal(".1")


def angle(a, b):
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(a, b), axis=-1),
                                 (a*b).sum(axis=-1)))


def excess(v):
    path = angle(v[:-1], v[1:]).sum()
    return np.log1p(max(0., path - angle(v[0], v[-1])))


def axes(samples):
    h, p = samples[:, 1:3].T
    return np.column_stack((np.cos(p)*np.cos(h), np.cos(p)*np.sin(h), np.sin(p)))


def history(samples, activity, span):
    v = axes(samples)
    d, _, pitch, roll = samples[-1]
    return [d, pitch, np.sin(roll), np.cos(roll),
            d-samples[-3, 0], pitch-samples[-3, 2], d-samples[0, 0], pitch-samples[0, 2],
            *angle(v[:-1], v[1:]), excess(v[:5]), excess(v[4:]), *activity, float(span)]


@dataclass
class Case:
    call: object
    wearer: str
    x: list
    cue: float
    y: float


def select(root, tags, shift=0, verbose=False):
    calls, ids, _ = base["calls_by_tag"](root, tags)
    cases = []
    for tag in tags:
        fs, values = base["sensors"](root, tag)
        seq = sorted(calls[tag], key=lambda c: (c.t, c.row))
        starts = [[c.t for c in seq if c.other == role] for role in (False, True)]
        marks = sorted((u, c.row) for c in seq
                       for u in accumulate(filter(bool, c.gaps), initial=c.t))
        times = [u for u, _ in marks]
        count = Counter(rows=len(seq), marks=len(marks), recs=len({c.rec for c in seq}))
        ready = 0
        for c in seq:
            t = c.t
            a, b = c.gaps[:2]
            if not c.other:
                count["own"] += 1
                continue
            if min(a, b) < Decimal(".015") or a+b > 1:
                count["prefix"] += 1
                continue
            left, right = bisect_left(times, t-TENTH), bisect_right(times, t+1)
            if any(row != c.row for _, row in marks[left:right]):
                count["competition"] += 1
                continue
            # Set spacing from eligible issues even if their outcome is missing.
            q = t + 1
            if t < 15 or int(q*fs) >= len(values) or not np.isfinite(
                    values[int((t-15)*fs):int(q*fs)+1]).all():
                count["past"] += 1
                continue
            if t < ready:
                count["spacing"] += 1
                continue
            ready = t+4
            if int((q+5)*fs) >= len(values) or not np.isfinite(
                    values[int(q*fs):int((q+5)*fs)+1]).all():
                count["followup"] += 1
                continue
            # Stress tests use the same scheduled calls. Shift only sensor
            # samples except in the backward check, which moves activity too.
            ticks = [int((q+shift+k)*fs) for k in range(-8, 6)]
            if ticks[0] < 0 or ticks[-1] >= len(values) or not np.isfinite(values[ticks]).all():
                count["shift_loss"] += 1
                continue
            prior = base["past"](starts, t-8 if shift == -8 else t)
            x = history(values[ticks[:9]], prior, a+b)
            y = excess(axes(values[ticks[9:]]))
            cases.append(Case(c, ids[tag], x, float(abs(a-b)/(a+b)), y))
            count["kept"] += 1
        if verbose or count["shift_loss"]:
            print(tag, ids[tag], dict(count))
    return cases


def score(cases, later, *, primary=False, rows=None):
    tags = np.array([a.call.tag for a in cases])
    ids = np.array([a.wearer for a in cases])
    x = np.array([a.x for a in cases])
    cue = np.array([a.cue for a in cases])
    y = np.array([a.y for a in cases])
    repeat = x[:, -6]  # latest E precedes four call-history fields and span
    full = np.column_stack((x, cue))
    dev = np.isin(tags, DEV)
    dates = [d for d in (LATER if later else DEV) if d in tags]

    def folds(drop=None):
        for d in dates:
            if d != drop:
                test = tags == d
                train = dev & (ids != ids[test][0])
                if drop:
                    train &= tags != drop
                yield train, test

    def forecast(features, splits):
        out = np.full(len(y), np.nan)
        for train, test in splits:
            out[test] = ridge(features, y, train, test)[0]
        return out

    def mse(p, test):
        return np.mean((y[test]-p[test])**2)

    pairs = list(folds())
    h, s = forecast(x, pairs), forecast(full, pairs)
    losses = np.array([[mse(p, test) for p in (repeat, h, s)] for _, test in pairs])
    r, m, n = losses.mean(axis=0)
    print(f"n={sum(t.sum() for _, t in pairs)} dates={len(pairs)} repeat={r:.9f} "
          f"H={m:.9f} added={n:.9f} saved={m-n:+.9f} gain={100*(1-n/m):+.5f}%")
    if not primary:
        return

    print("tag n distinct-cues better worse | repeat H added")
    delta = (y-h)**2 - (y-s)**2
    for tag, (_, test), loss in zip(dates, pairs, losses):
        print(tag, test.sum(), len(set(cue[test])), (delta[test] > 0).sum(),
              (delta[test] < 0).sum(), *[f"{p:.9f}" for p in loss])
    print("standardized development slope", ridge(full, y, dev, dev)[1])
    if rows:
        with rows.open("x", newline="") as f:
            w = csv.writer(f)
            w.writerow("tag row observed history source repeat imbalance saved".split())
            for i in np.flatnonzero(np.isin(tags, dates)):
                w.writerow([tags[i], cases[i].call.row, y[i], h[i], s[i],
                            repeat[i], cue[i], delta[i]])

    deleted = []
    for d in dates:
        sub = list(folds(d))
        p, z = forecast(x, sub), forecast(full, sub)
        deleted.append(np.mean([mse(p, t)-mse(z, t) for _, t in sub]))
    print("omit in date order", np.array(deleted),
          "jackknife SE", np.std(deleted)*np.sqrt(len(deleted)-1))
    if later:
        return

    groups = defaultdict(list)
    for i, a in enumerate(cases):
        groups[a.call.tag, a.call.rec].append(i)
    blocks = [np.array(groups[k]) for k in sorted(groups)]
    print("blocks", len(blocks), "rows in varying blocks",
          sum(len(g) for g in blocks if np.ptp(cue[g]) > 0))
    rng = np.random.default_rng(688)
    tail = 0
    for _ in range(999):
        for g in blocks:
            full[g, -1] = np.roll(cue[g], rng.integers(len(g)))
        rotated = forecast(full, pairs)
        tail += np.mean([mse(rotated, t) for _, t in pairs]) <= n + 1e-12
    print(f"rotations at least as good {tail}/999, add-one {(1+tail)/1000:.3f}")


def audit_history(root, cases):
    """After both panels: check source conflicts and replay without future marks."""
    calls, _, disputed = base["calls_by_tag"](root, DEV + LATER)
    affected = set()
    for tag in DEV + LATER:
        seq = calls[tag]
        starts = [sorted(c.t for c in seq if c.other == role) for role in (False, True)]
        marks = sorted((u, c.row) for c in seq
                       for u in accumulate(filter(bool, c.gaps), initial=c.t))
        issued = [a.call for a in cases if a.call.tag == tag]
        print(tag, "scored excerpts", len({c.rec for c in issued}),
              "issue seconds", min(int(c.t+1) for c in issued), max(int(c.t+1) for c in issued),
              "disputed wearer labels", sum(c.row in disputed for c in seq))
        for c in seq:
            if not c.other:
                continue
            t, q = c.t, c.t+1
            # Replace every later arrival by one decoy just past issue.
            def blocked(stream):
                lo = bisect_left(stream, (t-TENTH, 0))
                hi = bisect_right(stream, (q, float("inf")))
                return any(j != c.row for _, j in stream[lo:hi])

            cut = bisect_right(marks, (q, float("inf")))
            masked = marks[:cut] + [(q+Decimal(".0001"), -1)]
            past = [times[:bisect_right(times, q)] for times in starts]
            if blocked(marks) != blocked(masked) or base["past"](starts, t) != base["past"](past, t):
                raise ValueError(f"Later marks changed history on line {c.row}")
        for c in issued:
            if any(p.row in disputed and c.t-10 <= p.t < c.t for p in seq):
                affected.add(c.row)
    print("no future-mark changes, histories touching disputed credits", sorted(affected))
    clean = [a for a in cases if a.call.row not in affected]
    for panel in (False, True):
        score(clean, panel)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--rows", type=Path, help="write to a new external CSV")
    parser.add_argument("--later", action="store_true")
    args = parser.parse_args()
    tags = DEV + LATER if args.later else DEV
    cases = select(args.data, tags, verbose=True)
    score(cases, args.later, primary=True, rows=args.rows)
    print("omit flagged headings")
    score([a for a in cases if a.call.tag not in ("114b", "119b", "134a")], args.later)
    for shift in (-8, -TENTH, TENTH):
        print("shift", shift)
        shifted = select(args.data, tags, shift)
        print("changed membership", len({a.call.row for a in cases} ^
                                        {a.call.row for a in shifted}))
        print("changed histories", sum(not np.array_equal(a.x, b.x)
                                       for a, b in zip(cases, shifted)
                                       if a.call.row == b.call.row))
        score(shifted, args.later)
    if args.later:
        audit_history(args.data, cases)


if __name__ == "__main__":
    main()
