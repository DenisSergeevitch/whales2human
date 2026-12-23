"""T-1581. Forecast motion along the depth axis of two tags."""
import csv
import hashlib
import math
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import median

import numpy as np

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
S = 10**9
# T-429 via T-775. Add centiseconds to the second tag.
PAIRS = {
    "sw14_119": ("ab", 187017), "sw15_061": ("bc", 383384),
    "sw15_090": ("ab", 144972), "sw18_140": ("ab", 209346),
    "sw19_241": ("ab", 423011), "sw21_215": ("ab", 1357005),
}


def load(path):
    tags = {f'"{day}{c}"'.encode(): day + c
            for day, (pair, _) in PAIRS.items() for c in pair}
    records = defaultdict(list)
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Check S429C release")
        f.seek(0)
        next(f)
        for line in f:
            row, sec, tag, z = line.split()
            if tag in tags:
                records[tags[tag]].append((round(Decimal(sec.decode()) * S),
                                           math.nan if z == b"NA" else float(z),
                                           int(row.strip(b'"'))))
    for tag in sorted(records):
        marks = records[tag]
        marks.sort()
        print(tag, len(marks), marks[0][0]/S, marks[-1][0]/S,
              "repeated times", len(marks) - len({t for t, _, _ in marks}))
    return records


def bins(marks, start, count):
    left = bisect_left(marks, (start,))
    for k in range(1, count + 1):
        right = bisect_left(marks, (start + k*10*S,), left)
        yield marks[left:right]
        left = right


def motion(marks):
    t, z, _ = marks[0]
    u, w, _ = marks[-1]
    return (w - z) * (10*S) / (u - t)


def regular(marks):
    if len(marks) < 6 or marks[-1][0] - marks[0][0] < 6*S:
        return None
    gaps = [b[0] - a[0] for a, b in zip(marks, marks[1:])]
    if min(gaps) < S//4 or max(gaps) > 3*S//2:
        return None
    if all(math.isfinite(z) for _, z, _ in marks):
        return median(gaps)/S
    return None


def possible_copy(a, b, strict):
    delays = sorted(x-y for x, _, _ in a for y, _, _ in b if abs(x-y) <= 3*S)
    n = min(len(a), len(b))
    need = max(3, math.ceil(n/10)) if strict else max(4, math.ceil(n/5))
    return any(hi-lo <= S//250 for lo, hi in zip(delays, delays[need-1:]))


def decide(streams, start, strict):
    # No target marks or future continuation test enters this function.
    past = [list(bins(s, start, 3)) for s in streams]
    pace = [[regular(group) for group in track] for track in past]
    if any(None in p for p in pace):
        return "history"
    if possible_copy(*(sum(track, []) for track in past), strict):
        return "copies"
    depth = [track[-1][-1][1] for track in past]
    if min(depth) < 100 or abs(depth[0] - depth[1]) < 10:
        return "depth"
    choices = []
    for i, j in [(0, 1), (1, 0)]:
        sign = 1 if depth[i] > depth[j] else -1
        g, h, k = pace[i]
        cue = max(-1, min(1, math.log(g/h)/math.log(1.2)))
        features = [sign*motion(group) for r in (i, j) for group in past[r]]
        features.extend([depth[i], depth[j], abs(depth[i]-depth[j]), sign,
                         *pace[j], min(g, h), max(g, h), k])
        choices.append((i, j, sign, cue, features, past[i][-1][-1][2], past[j][-1][-1][2]))
    return choices


def cases(records, shift=0, strict=False, audit=False):
    for day, (pair, cs) in PAIRS.items():
        delta = cs*(S//100) + shift*S
        streams = [records[day + pair[0]],
                   [(t+delta, z, row) for t, z, row in records[day + pair[1]]]]
        first = max(s[0][0] for s in streams) // (40*S)
        last = min(s[-1][0] for s in streams) // (40*S)
        counts = Counter()
        for block in range(first, last+1):
            t = block*40*S
            decisions = decide(streams, t, strict)
            if isinstance(decisions, str):
                counts[decisions] += 2
                continue
            if audit:
                cropped = [s[bisect_left(s, (t,)):bisect_left(s, (t+30*S,))] for s in streams]
                if decisions != decide(cropped, t, strict):
                    raise AssertionError((day, block))
            for i, j, sign, q, x, arow, brow in decisions:
                label = "faster" if q > 0 else "slower" if q < 0 else "same"
                future = next(bins(streams[j], t+30*S, 1))
                if (len(future) < 2 or future[-1][0]-future[0][0] < 6*S or
                        not all(math.isfinite(future[r][1]) for r in (0, -1))):
                    counts["lost_" + label] += 1
                    continue
                counts[label] += 1
                yield (day, pair[i]+pair[j], block*40, arow, brow,
                       future[0][2], future[-1][2], q, sign*motion(future), *x)
        if audit:
            print(day, sum(counts.values()), dict(counts))


def forecast(x, y, q, train, test):
    center = x[train].mean(axis=0)
    scale = x[train].std(axis=0)
    z = (x-center)/np.where(scale > 0, scale, 1)
    a = z[train]
    intercept = y[train].mean()
    slope = np.linalg.solve(a.T @ a + 10*np.eye(a.shape[1]), a.T @ (y[train]-intercept))
    base = intercept + z @ slope
    u = q[train]
    beta = max(0, u @ (y[train]-base[train]) / (u @ u))
    return base[test], beta


def diagnostics(rows, records):
    """Look at B before either cue bin. Keep the axis fixed at issue."""
    for faster in (True, False):
        pre = []
        for day, order, start, _, _, _, _, q, _, *features in rows:
            sign = features[9]
            if (q > 0) != faster:
                continue
            pair, cs = PAIRS[day]
            offset = cs*(S//100) if order[1] == pair[1] else 0
            prior = next(bins(records[day+order[1]], (start-10)*S-offset, 1))
            if (len(prior) >= 2 and prior[-1][0]-prior[0][0] >= 6*S
                    and math.isfinite(motion(prior))):
                pre.append(sign*motion(prior))
        print("faster" if faster else "slower", "B before, n / mean", len(pre), np.mean(pre))


def evaluate(rows, output=None):
    days, pairs = np.array([r[:2] for r in rows]).T
    q, y, *cols = np.array([r[7:] for r in rows]).T
    x = np.array(cols).T
    base, learned = np.empty_like(y), np.empty_like(y)
    groups = [days == d for d in PAIRS]
    for day, test in zip(PAIRS, groups):
        base[test], beta = forecast(x, y, q, ~test, test)
        learned[test] = base[test] + beta*q[test]
        if output:
            print(day, "n, fitted weight", test.sum(), round(beta, 5))
    scores = np.stack([x[:, 5], base, base+0.5*q, base-0.5*q, learned])
    losses = (scores-y)**2
    table = np.array([losses[:, g].mean(axis=1) for g in groups])
    print("n, MSE continued / history / fixed / reverse / fitted", len(y), table.mean(axis=0))
    if not output:
        return
    with output.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow("date direction start A B first last q outcome history fixed fitted".split())
        for row, preds in zip(rows, scores.T):
            w.writerow([*row[:9], preds[1], preds[2], preds[4]])
    print("MSE by date", table)
    print("correct directions, history / fixed", (base*y > 0).sum(), (scores[2]*y > 0).sum())
    for i in np.flatnonzero(base*scores[2] < 0):
        print("direction changed", rows[i][:9], base[i], scores[2, i])
    print("distinct blocks", len({(r[0], r[2]) for r in rows}))
    gain = table[:, 1] - table[:, 2]
    print("mean saving, fraction, delete one", gain.mean(), gain.mean()/table[:, 1].mean(),
          (gain.sum()-gain)/(len(gain)-1))
    # Enumerate every ordered bootstrap resample of six dates.
    indices = np.indices((len(gain),)*len(gain)).reshape(len(gain), -1)
    print("95% date interval", np.quantile(gain[indices].mean(axis=0), [.025, .975]))
    for mask in (q > 0, q < 0, q == 0):
        if mask.any():
            diff = losses[1, mask]-losses[2, mask]
            print("n, B1 B2 B3 target, better/worse/tie, toward", mask.sum(),
                  np.column_stack((x[:, 3:6], y))[mask].mean(axis=0),
                  (diff > 0).sum(), (diff < 0).sum(), (diff == 0).sum(), (y[mask] > 0).sum())
    for i in [np.argmax(losses[2]-losses[1]), np.argmax(losses[1]-losses[2])]:
        print("example", rows[i][:9], scores[:, i])
    late = np.logical_or.reduce(groups[3:])
    base_late, _ = forecast(x, y, q, ~late, late)
    err = y[late]-base_late
    forward = [[np.mean((err[g[late]]-v*q[g])**2) for v in (0, .5)] for g in groups[3:]]
    print("forward", np.array(forward), np.mean(forward, axis=0))
    rng = np.random.default_rng(429)
    null = np.zeros(999)
    for g in groups:
        for order in sorted(set(pairs[g])):
            use = g & (pairs == order)
            u = q[use]
            residual = y[use]-base[use]
            shifts = rng.integers(1, len(u), size=len(null))
            moved = u[(np.arange(len(u))-shifts[:, None]) % len(u)]
            # Saving = residual² minus (residual - 0.5 * shifted cue)².
            null += (moved*residual-.25*moved**2).sum(axis=1)/g.sum()/len(groups)
    count = np.count_nonzero(null >= gain.mean())
    print("shift mean, >= actual, tail", null.mean(), count, (1+count)/1000)


if __name__ == "__main__":
    data = load(Path(sys.argv[1]))
    primary = list(cases(data, audit=True))
    evaluate(primary, Path(sys.argv[2]))
    diagnostics(primary, data)
    for shift, stricter in [(-2, False), (2, False), (0, True)]:
        print("second clock shift, strict", shift, stricter)
        alternate = list(cases(data, shift, stricter))
        print("lost / new keys", *(len({r[:3] for r in a} - {r[:3] for r in b})
                                  for a, b in [(primary, alternate), (alternate, primary)]))
        evaluate(alternate)
