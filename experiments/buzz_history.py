"""Incremental Brier score of the T-246 cue over a recipient forecast."""
import sys
from collections import Counter, defaultdict
from math import isfinite
from pathlib import Path
from statistics import mean

from .buzz_ends import ORIGIN, SPAN, decisions, read


def histories(marks, bins):
    """All in-window B landmarks, whether or not another tag was active."""
    pool = defaultdict(list)
    for tag, series in marks.items():
        day = tag[:3]
        lo, hi = (s * 1000 for s in SPAN[day])
        grid = bins[tag]
        for start, end, b in series:
            for t in range(start + 5000, end, 5000):
                if start < lo or t + 5000 > hi:
                    continue
                u = next((i for i in range(t, t - 500, -1) if i in grid), None)
                if u is None or u - 2000 < start:
                    continue
                keys = range(u - 1500, u + 1, 500)
                if not all(i in grid and all(map(isfinite, grid[i])) for i in keys):
                    continue
                rates, depths = zip(*(grid[i] for i in keys))
                now, before = mean(rates[2:]), mean(rates[:2])
                x = (now / 50, (now - before) / 50, depths[-1] / 100,
                     (depths[-1] - depths[0]) / 2)
                pool[(t - start) // 1000].append((day, b, x, end <= t + 5000))
    return pool


def forecast(day, rows, pool):
    own = {(b, age): x for age, cases in pool.items()
           for d, b, x, _ in cases if d == day}
    probs, missing = {}, Counter()
    for r in rows:
        x = own.get((r.b, r.age))
        if x is None:
            missing['bins'] += 1
            continue
        candidates = [(sum((a - c)**2 for a, c in zip(x, z)), b, y)
                      for d, b, z, y in pool[r.age] if d != day]
        if len(candidates) < 20:
            missing['pool'] += 1
            continue
        probs[r] = (1 + sum(y for _, _, y in sorted(candidates)[:20])) / 22
    return probs, missing


def gain(r, p, cue):
    q = p + 0.2 * (1 - p) * cue
    return (r.hit - p)**2 - (r.hit - q)**2


def average(ps):
    return mean(gain(r, p, r.cue) for r, p in ps.items())


def strata(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r.b[:9], r.a[:9], r.age, r.old].append(r)
    return groups.values()


def report(day, rows, ps, verbose):
    omitted = [r for r in rows if r not in ps]
    if verbose:
        for r in omitted:
            print('omitted', r.b, r.a, r.age, int(r.cue), int(r.hit))
    print('missing (cue, end)', Counter((int(r.cue), int(r.hit)) for r in omitted))
    upper = .36 * sum(r.cue and r.hit for r in omitted)
    print('full-sample upper bound', (average(ps) * len(ps) + upper) / len(rows))
    for mixed in (True, False):
        part = {r: ps[r] for g in strata(ps) if (len({x.cue for x in g}) == 2) == mixed
                for r in g}
        print('mixed', mixed, len(part), sum(r.cue for r in part),
              average(part) if part else None)
    counts = Counter()
    for group in strata(rows):
        for a in group:
            for b in group:
                if not a.cue or b.cue or a.hit == b.hit:
                    continue
                if a not in ps or b not in ps:
                    counts['missing'] += 1
                else:
                    delta = (ps[a] - ps[b]) * (a.hit - b.hit)
                    counts['correct' if delta > 0 else 'wrong' if delta < 0 else 'tie'] += 1
                print('rank', a.b, ps.get(a), b.b, ps.get(b))
    print('history ranks', counts)
    for r, p in ps.items():
        if verbose:
            print('row', day, r.b, r.a, r.age, int(r.old), int(r.cue), int(r.hit),
                  round(p * 22), p + .2 * (1 - p) * r.cue)
    print('distinct B, A, both', len({r.b for r in ps}), len({r.a for r in ps}),
          len({r.b for r in ps} & {r.a for r in ps}))
    for flag in (True, False, None):
        subset = {r: p for r, p in ps.items() if flag is None or r.cue == flag}
        print('cue', flag, 'ends', sum(r.hit for r in subset), '/', len(subset))
        for alpha in (0, .2):
            q = {r: p + alpha * (1 - p) * r.cue for r, p in subset.items()}
            print(alpha, 'Brier', mean((r.hit - v)**2 for r, v in q.items()),
                  'FP', sum(v >= .5 and not r.hit for r, v in q.items()),
                  'FN', sum(v < .5 and r.hit for r, v in q.items()))
    shuffled = [gain(r, ps[r], True) * mean(x.cue for x in g)
                for g in strata(ps) for r in g]
    print('gain, permuted gain', average(ps), mean(shuffled))
    # Gain(alpha) = 2*alpha*L - alpha**2*Q.
    linear = mean(r.cue * (1 - p) * (r.hit - p) for r, p in ps.items())
    quad = mean(r.cue * (1 - p)**2 for r, p in ps.items())
    best = max(0, min(1, linear / quad))
    print('L Q optimal fraction and gain', linear, quad, best,
          2 * best * linear - best**2 * quad)
    marks = {m for r in ps for m in (r.a, r.b)}
    drops = [average({r: p for r, p in ps.items() if m not in (r.a, r.b)})
             for m in marks]
    first = {r.b: r for r in sorted(ps, key=lambda r: -r.age)}
    print('drop range', min(drops), max(drops), 'first', len(first),
          average({r: ps[r] for r in first.values()}))


def run(path, verbose):
    marks, bins = read(path)
    pool = histories(marks, bins)
    scores = {}
    for day in SPAN:
        rows, counts = decisions(day, marks, bins)
        ps, missing = forecast(day, rows, pool)
        print(day, counts, 'eligible', len(rows), 'missing', missing)
        report(day, rows, ps, verbose)
        scores[day] = average(ps)
        for k in ORIGIN:
            if not k.startswith(day):
                continue
            for dt in (-1000, 1000):
                moved = dict(marks)
                moved[k] = [(s + dt, e + dt, b) for s, e, b in marks[k]]
                grid = dict(bins)
                grid[k] = {u + dt: v for u, v in bins[k].items()}
                shifted, _ = decisions(day, moved, grid)
                # Only test-day histories can change. The two training days stay fixed.
                qs, _ = forecast(day, shifted, histories(moved, grid))
                print('clock', k, dt, len(qs), sum(r.cue for r in qs), average(qs))
    print('mean', mean(scores.values()), 'omit one',
          {d: mean(v for k, v in scores.items() if k != d) for d in scores})


if __name__ == '__main__':
    run(Path(sys.argv[1]), '--rows' in sys.argv)
