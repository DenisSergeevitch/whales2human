"""Post hoc upper bound over unsupported within-row splits."""
import argparse
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import D, HASH, flags, plus, rate, read, sequence, table


def cohort(R, B):
    data = {}
    for r in B.values():
        name = r['tag']
        data[name[:2]+name[5:]] = (D(r['on_whale_s']), D(r['off_whale_s']))
    starts = Counter((r['Tag'], D(r['TsTo'])) for r in R.values())
    blocks = defaultdict(dict)
    for i, r in R.items():
        blocks[r['Tag'], r['REC'], r['Bout']][i] = r
    for (tag, _, _), block in blocks.items():
        on, off = data[tag]
        series = {i: sequence(r) for i, r in block.items() if r['Focal'] == '1.0'}
        if not all(series.values()):
            continue
        times = sorted(t for p in series.values() for t in p)
        cues = {i: t for i, r in block.items() if r['Focal'] == '0.0'
                and starts[tag, (t := D(r['TsTo']))] == 1
                and on <= t-7 and t+4 < off and any(t-7 < tt < t for tt in times)}
        if cues:
            yield series, cues


def options(p):
    return {j: p[j]-p[j-1] for j in range(2, len(p)-1)}


def parts(p, j):
    if j:
        return [(p[0], p[j-1]), (p[j], p[-1])]
    return [(p[0], p[-1])]


def draw(series, cues, cuts):
    spans = [s for i, p in series.items() for s in parts(p, cuts.get(i))]
    return table(flags(spans, t) for t in cues.values())


def pieces(series, cues):
    # A later row adds a start only when its original start already
    # supplied Y. An earlier finished row cannot change either flag.
    # Connect all cues that can share a decision, including ties at the end.
    groups = []
    for k, t in cues.items():
        links = {i for i, p in series.items() if p[0] < t <= p[-1] and len(p) >= 4}
        keys = {k}
        if not links:
            yield [], {k: t}
            continue
        keep = []
        for old, who in groups:
            if old & links:
                links.update(old)
                keys.update(who)
            else:
                keep.append((old, who))
        groups = keep + [(links, keys)]
    for links, keys in groups:
        yield sorted(links), {k: cues[k] for k in keys}


def profiles(data, width=2):
    """Within each component keep widest valid spacing for each table."""
    out = []
    for series, cues in data:
        for links, local in pieces(series, cues):
            opts = {i: {j: v for j, v in options(series[i]).items()
                        if width <= j <= len(series[i])-width} for i in links}
            unique = {}
            for pos in product(*[[None, *opts[i]] for i in links]):
                edits = {i: j for i, j in zip(links, pos) if j}
                min_gap = min((opts[i][j] for i, j in edits.items()), default=D('Infinity'))
                v = draw(series, local, edits)
                if v not in unique or min_gap > unique[v][0]:
                    unique[v] = (min_gap, tuple(edits.items()))
            out.append(unique)
    return out


def prune(cases):
    # At equal X count and sample size, more successes inside and
    # fewer outside cannot lower the contrast even after adding other blocks.
    out = {}
    best = {}
    for v in sorted(cases, key=lambda v: (v[1], -v[3])):
        size = v[2]+v[3]
        if v[3] > best.get(size, -1):
            out[v] = cases[v]
            best[size] = v[3]
    return out


def solve(groups, threshold):
    base = (0, 0, 0, 0)
    varying = []
    for g in groups:
        options_here = {v: edits for v, (gap, edits) in g.items() if gap >= threshold}
        if len(options_here) == 1:
            base = plus(base, next(iter(options_here)))
        else:
            varying.append(options_here)
    total = {base: ()}
    for options_here in varying:
        merged = {}
        for a, old in total.items():
            for b, more in options_here.items():
                row = plus(a, b)
                if row not in merged or len(old)+len(more) < len(merged[row]):
                    merged[row] = old+more
        total = prune(merged)
    valid = [v for v in total if sum(v[2:]) and sum(v[:2])]
    value = max(valid, key=rate)
    return rate(value), value, dict(total[value]), len(varying), len(total)


def verify(data, answer, g):
    _, v, edits, _, _ = answer
    check = (0, 0, 0, 0)
    all_rows = {}
    for series, cues in data:
        all_rows.update(series)
        check = plus(check, draw(series, cues, edits))
    assert check == v
    assert all(options(all_rows[i])[j] >= g for i, j in edits.items())


def exhaustive():
    # Test the component decomposition and pruning with overlapping rows,
    # an internal tie, a fixed cue in each group and a shared decision.
    s = {3: (1, 2, 4, 6, 7), 4: (3, 4, 5, 9, 10, 11), 5: (8, 12, 15)}
    c = dict(enumerate((0, 2, 3.5, 5, 7, 8.5, 11, 16)))
    for g in range(6):
        choices = [[None] + [k for k, gap in options(p).items() if gap >= g]
                   for p in s.values()]
        expected = max(rate(draw(s, c, dict(zip(s, cuts)))) for cuts in product(*choices))
        assert expected == solve(profiles([(s, c)]), g)[0]


def run(data):
    exhaustive()
    groups = profiles(data)
    gaps = sorted({gap for series, _ in data for p in series.values()
                   for gap in options(p).values()})
    print('Components by number of distinct tables', sorted(Counter(map(len, groups)).items()))
    print('Distinct cut gaps', len(gaps))
    infinity = D('Infinity')
    gaps.append(infinity)

    def point(k, report=False):
        g = gaps[k]
        ans = solve(groups, g)
        verify(data, ans, g)
        q, v, edits, varying, size = ans
        if report:
            print('g, components changing, states retained', g, varying, size)
            print('maximum, points, table, edit count', q, f'{float(q)*100:.6f}', v, len(edits))
            print('R line: clicks before cut', ' '.join(f'{i}:{j}' for i, j in sorted(edits.items())))
        return q

    lo, hi = 0, len(gaps)-1
    assert point(hi) < 0
    if point(lo) < 0:
        print('No reversal even without a spacing limit')
        point(lo, True)
        return
    while hi > lo + 1:
        mid = (lo+hi)//2
        if point(mid) < 0:
            hi = mid
        else:
            lo = mid
    point(lo, True)
    point(hi, True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('R', type=Path)
    p.add_argument('bounds', type=Path)
    a = p.parse_args()
    run(list(cohort(read(a.R, HASH[0]), read(a.bounds, HASH[2]))))
