"""Compare wearer history and opening imbalance for yaw versus pitch."""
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

PARENT = Path(__file__).resolve().parents[1]
base = run_path(str(PARENT / "incoming" / "score.py"))
DEV, LATER, ridge = (base[key] for key in ("DEV", "LATER", "ridge"))
TENTH = Decimal(".1")
FLAGGED = {"114b", "119b", "134a"}


def steps(samples):
    head, pitch = samples[:, 1:3].T
    dh = np.diff(head)
    yaw = np.arctan2(np.sin(dh), np.cos(dh)) * np.cos((pitch[1:] + pitch[:-1]) / 2)
    return np.degrees(np.column_stack((yaw, np.diff(pitch))))


def components(delta):
    h, v = np.sqrt(np.mean(delta**2, axis=0))
    return h, v, np.log1p(h) - np.log1p(v)


@dataclass
class Case:
    call: object
    wearer: str
    history: tuple
    cue: float
    target: tuple
    prior: tuple


def competing(marks, row, t, q):
    lo = bisect_left(marks, (t-TENTH, 0))
    hi = bisect_right(marks, (q, float("inf")))
    return any(i != row for _, i in marks[lo:hi])


def select(root, tags, shift=0, verbose=False):
    calls, ids, disputed = base["calls_by_tag"](root, tags)
    result = []
    for tag in tags:
        fs, values = base["sensors"](root, tag)
        seq = sorted(calls[tag], key=lambda c: (c.t, c.row))
        starts = [[c.t for c in seq if c.other == role] for role in (False, True)]
        marks = sorted((u, c.row) for c in seq
                       for u in accumulate(filter(bool, c.gaps), initial=c.t))
        count = Counter(rows=len(seq), marks=len(marks), excerpts=len({c.rec for c in seq}))
        credit_history = [c.t for c in seq if c.row in disputed]
        ready = 0
        for c in seq:
            t, q = c.t, c.t+1
            a, b = c.gaps[:2]
            if not c.other:
                count["own"] += 1
                continue
            span = a+b
            if min(a, b) < Decimal(".015") or span > 1:
                count["prefix"] += 1
                continue
            # Later arrivals must not affect the competition or history guards.
            cut = bisect_right(marks, (q, float("inf")))
            changed = marks[:cut] + [(q+Decimal(".0001"), -1)]
            blocked = competing(marks, c.row, t, q)
            assert blocked == competing(changed, c.row, t, q)
            if blocked:
                count["competition"] += 1
                continue
            if t < 15 or int(q*fs) >= len(values) or not np.isfinite(
                    values[int((t-15)*fs):int(q*fs)+1]).all():
                count["history"] += 1
                continue
            if t < ready:
                count["spacing"] += 1
                continue
            ready = t+4
            count["issued"] += 1
            cue = float(abs(a-b)/span)
            category = "uneven" if cue >= 1/3 else "other"
            count[f"issued_{category}"] += 1
            count[f"continues_{category}"] += sum(c.gaps) > 1
            count[f"nearby_start_{category}"] += any(
                bisect_right(role, q) < bisect_right(role, t+6) for role in starts)
            if int((q+5)*fs) >= len(values) or not np.isfinite(
                    values[int(q*fs):int((q+5)*fs)+1]).all():
                count["followup"] += 1
                count[f"lost_{category}"] += 1
                continue
            ticks = [int((q+shift+k)*fs) for k in range(-8, 6)]
            if ticks[0] < 0 or ticks[-1] >= len(values) or not np.isfinite(values[ticks]).all():
                count["shift_loss"] += 1
                continue
            history = values[ticks[:9]]
            motion = steps(history)
            prior = components(motion[4:])
            d, _, pitch, roll = history[-1]
            context_time = t-8 if shift == -8 else t
            context = base["past"](starts, context_time)
            prior_only = [role[:bisect_right(role, q)] for role in starts]
            assert context == base["past"](prior_only, context_time)
            x = (d, pitch, np.sin(roll), np.cos(roll),
                 d-history[-3, 0], pitch-history[-3, 2], d-history[0, 0], pitch-history[0, 2],
                 *motion.ravel(), components(motion[:4])[2], prior[2], *context, float(span))
            result.append(Case(c, ids[tag], x, cue, components(steps(values[ticks[9:]])), prior))
            count["kept"] += 1
            index = bisect_left(credit_history, t-10)
            count["disputed_history"] += index < len(credit_history) and credit_history[index] < t
        if verbose or count["shift_loss"]:
            print(tag, ids[tag], dict(count))
    return result


def compare(cases, later, rows=None, detailed=False):
    tags = np.array([c.call.tag for c in cases])
    ids = np.array([c.wearer for c in cases])
    x = np.array([c.history for c in cases])
    cue = np.array([c.cue for c in cases])
    y = np.array([c.target[2] for c in cases])
    repeat = np.array([c.prior[2] for c in cases])
    full = np.column_stack((x, cue))
    dev = np.isin(tags, DEV)
    dates = [d for d in (LATER if later else DEV) if d in tags]

    def folds(drop=None):
        for d in dates:
            if d != drop:
                test = tags == d
                train = dev & (ids != ids[test][0]) & (tags != drop)
                yield train, test

    def forecast(features, pairs):
        out = np.full(len(y), np.nan)
        for train, test in pairs:
            out[test] = ridge(features, y, train, test)[0]
        return out

    def mean_loss(pred, pairs):
        return np.mean([np.mean((pred[test]-y[test])**2) for _, test in pairs])

    pairs = list(folds())
    if not pairs:
        print("No eligible dates")
        return
    h, s = forecast(x, pairs), forecast(full, pairs)
    r, m, n = [mean_loss(p, pairs) for p in (repeat, h, s)]
    gain = (m-n)/m
    print(f"n={sum(test.sum() for _, test in pairs)} dates={len(pairs)} repeat={r:.9f} "
          f"H={m:.9f} added={n:.9f} saved={m-n:+.9f} gain={100*gain:+.5f}%")
    if not detailed:
        return
    loss_h, loss_s = (h-y)**2, (s-y)**2
    delta = loss_h - loss_s
    horizons = [(c.prior[2] > 0, c.target[2] > 0) for c in cases]
    print("tag n distinct better worse H V prior_H future_H prior_and_future_H | repeat H added")
    for tag, (_, test) in zip(dates, pairs):
        selected = np.flatnonzero(test)
        prior_h, future_h = np.array([horizons[i] for i in selected]).T
        print(tag, test.sum(), len(set(cue[test])), (delta[test] > 0).sum(),
              (delta[test] < 0).sum(), *np.mean([cases[i].target[:2] for i in selected], axis=0),
              prior_h.sum(), future_h.sum(), (prior_h & future_h).sum(),
              *[f"{np.mean((p[test]-y[test])**2):.9f}" for p in (repeat, h, s)])
    print("supported dates", sum(test.sum() >= 5 and np.ptp(cue[test]) > 0 for _, test in pairs))
    print("standardized development slope", ridge(full, y, dev, dev)[1])
    if rows:
        with rows.open("x", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow("tag row observed history source repeat imbalance yaw_rms pitch_rms saved loss_history loss_added".split())
            for i in np.flatnonzero(np.isin(tags, dates)):
                writer.writerow([tags[i], cases[i].call.row, y[i], h[i], s[i], repeat[i], cue[i],
                                 *cases[i].target[:2], delta[i], loss_h[i], loss_s[i]])

    deleted = []
    for d in dates:
        sub = list(folds(d))
        p, z = forecast(x, sub), forecast(full, sub)
        deleted.append(mean_loss(p, sub) - mean_loss(z, sub))
    print("omit in date order", np.array(deleted), "jackknife SE",
          np.std(deleted) * np.sqrt(len(deleted)-1))
    if later:
        return

    groups = defaultdict(list)
    for i, c in enumerate(cases):
        groups[c.call.tag, c.call.rec].append(i)
    blocks = [np.array(groups[k]) for k in sorted(groups)]
    print("rotation blocks", len(blocks), "cases in variable blocks",
          sum(len(g) for g in blocks if np.ptp(cue[g]) > 0))
    rng = np.random.default_rng(1307)
    tail = 0
    for _ in range(999):
        for g in blocks:
            full[g, -1] = np.roll(cue[g], rng.integers(len(g)))
        rotated = forecast(full, pairs)
        tail += mean_loss(rotated, pairs) <= n + 1e-12
    print(f"rotations at least as good {tail}/999, add-one {(1+tail)/1000:.3f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--rows", type=Path)
    parser.add_argument("--later", action="store_true")
    args = parser.parse_args()
    tags = DEV + LATER if args.later else DEV
    cases = select(args.data, tags, verbose=True)
    compare(cases, args.later, args.rows, detailed=True)
    if args.later:
        sequential = select(args.data, DEV)
        frozen = {c.call.row: (c.history, c.target) for c in cases if c.call.tag in DEV}
        assert frozen == {c.call.row: (c.history, c.target) for c in sequential}
        print("Adding later files did not change development cases")
    print("omit flagged headings")
    compare([c for c in cases if c.call.tag not in FLAGGED], args.later)
    for shift in (-8, -TENTH, TENTH):
        print("sensor offset", shift)
        shifted = select(args.data, tags, shift=shift)
        keys = {c.call.row for c in cases}
        shifted_keys = {c.call.row for c in shifted}
        print("changed membership", len(keys ^ shifted_keys))
        compare(shifted, args.later)
        if keys != shifted_keys:
            print("unshifted same subset")
            compare([c for c in cases if c.call.row in shifted_keys], args.later)


if __name__ == "__main__":
    main()
