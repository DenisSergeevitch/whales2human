"""Post hoc bound for unrestricted numbers of cuts with a minimum piece size."""
from collections import defaultdict
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stress import D, HASH, cohort, flags, options, pieces, rate, read, solve, table
from counter import boundary

INF = D('Infinity')


def marks(start, end, cues):
    # Two bits per cue. Contributions from different pieces combine by OR.
    return sum((2*int(start < t < end) + int(t < start <= t+4)) << (2*i)
               for i, t in enumerate(cues))


def add(d, mask, gap, path):
    if mask not in d or d[mask][0] < gap:
        d[mask] = (gap, path)


def segment(p, cues, k):
    """For each prefix length and pair of flag vectors retain widest bottleneck."""
    stages = [{} for _ in range(len(p)+1)]
    stages[0][0] = (INF, ())
    for stop in range(k, len(p)+1):
        for begin in range(stop-k+1):
            if not stages[begin]:
                continue
            mask = marks(p[begin], p[stop-1], cues)
            for prior, (width, cuts) in stages[begin].items():
                gap = min(width, p[begin]-p[begin-1]) if begin else INF
                add(stages[stop], prior | mask, gap, cuts+((begin,) if begin else ()))
    if len(p) < k:
        stages[-1][marks(p[0], p[-1], cues)] = (INF, ())
    return stages[-1]


def profiles(data, k):
    groups = []
    for rows, cues in data:
        for links, part in pieces(rows, cues):
            times = list(part.values())
            original = [(p[0], p[-1]) for i, p in rows.items() if i not in links]
            fixed = sum((2*x+y) << (2*i) for i, (x, y) in enumerate(
                flags(original, t) for t in times))
            states = {fixed: (INF, ())}
            for i in links:
                nxt = {}
                contrib = segment(rows[i], times, k)
                for a, (g, prev) in states.items():
                    for b, (h, cuts) in contrib.items():
                        path = prev+(((i, cuts),) if cuts else ())
                        add(nxt, a | b, min(g, h), path)
                states = nxt
            counts = {}
            for mask, (g, path) in states.items():
                v = table(divmod((mask >> (2*j)) & 3, 2) for j in range(len(times)))
                add(counts, v, g, path)
            groups.append(counts)
    return groups


def recount(data, edits, g, k):
    rows = []
    for series, cues in data:
        ranges = []
        for i, p in series.items():
            cuts = edits.get(i, ())
            stops = (0,)+cuts+(len(p),)
            assert all(p[j]-p[j-1] >= g for j in cuts)
            assert not cuts or min(b-a for a, b in zip(stops, stops[1:])) >= k
            ranges.extend((p[a], p[b-1]) for a, b in zip(stops, stops[1:]))
        rows.extend(flags(ranges, t) for t in cues.values())
    return table(rows)


def tests():
    count = 0
    for n in range(1, 13):
        p = tuple(i*i/8 for i in range(n))
        ts = [x/8 for x in (1, 3, 4, 9, 26, 43, 50, 85)]
        for k in (2, 3):
            brute = {}
            for mask in product((0, 1), repeat=n-1):
                cuts = tuple(i+1 for i, use in enumerate(mask) if use)
                seq = (0,)+cuts+(n,)
                if cuts and min(b-a for a, b in zip(seq, seq[1:])) < k:
                    continue
                spans = [(p[a], p[b-1]) for a, b in zip(seq, seq[1:])]
                v = tuple(flags(spans, t) for t in ts)
                g = min((p[j]-p[j-1] for j in cuts), default=INF)
                brute[v] = max(brute.get(v, 0), g)
                count += 1
            calc = {tuple(divmod((m >> (j*2)) & 3, 2) for j in range(len(ts))): g
                    for m, (g, _) in segment(p, ts, k).items()}
            assert calc == brute
    print('Exhaustive valid single-row segmentations', count)


def run(data):
    tests()
    gaps = sorted({g for s, _ in data for p in s.values() for g in options(p).values()})
    for k in (2, 3):
        groups = profiles(data, k)
        target = boundary(groups, gaps)
        print('minimum piece size, boundary', k, target)
        points = [0] if target is None else [0, target, gaps[gaps.index(target)+1]]
        for g in points:
            q, v, cuts, _, _ = solve(groups, g)
            assert v == recount(data, cuts, g, k)
            print('g, best points, table, rows changed, cuts', g, f'{float(q)*100:.6f}',
                  v, len(cuts), sum(map(len, cuts.values())))

    # First successful uniform rule, descending threshold, including all ties.
    changes = defaultdict(dict)
    for series, _ in data:
        for i, p in series.items():
            o = options(p)
            if o:
                j = max(o, key=o.get)
                changes[o[j]][i] = (j,)
    edits = {}
    for g in sorted(changes, reverse=True):
        edits.update(changes[g])
        v = recount(data, edits, g, 2)
        if sum(v[2:]) and rate(v) >= 0:
            print('First uniform success: g, points, table, edits', g,
                  f'{float(rate(v))*100:.6f}', v, len(edits))
            break


if __name__ == '__main__':
    run(list(cohort(read(Path(sys.argv[1]), HASH[0]), read(Path(sys.argv[2]), HASH[2]))))
