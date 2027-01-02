"""Post hoc checks on the fixed set of outside cues. Python 3.11+."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stress import (D, HASH, cohort, draw, flags, options, pieces, plus,
                    profiles, rate, read, solve, table, verify)


def budgets(data, gap):
    """For each budget and count in 01, maximize 11.

    Check that the count in 00 never changes locally before using this
    compression. All tables also have fixed size per component.
    """
    init = (0, 0, 0, 0)
    groups = []
    for s, cues in data:
        for links, local in pieces(s, cues):
            choices = [[0]+[j for j, g in options(s[i]).items() if g >= gap]
                       for i in links]
            group = {}
            for cuts in product(*choices):
                edits = {i: j for i, j in zip(links, cuts) if j}
                v = draw(s, local, edits)
                if v not in group or len(group[v]) > len(edits):
                    group[v] = tuple(edits.items())
            assert len({v[0] for v in group}) == 1
            if len(group) == 1:
                init = plus(init, next(iter(group)))
            else:
                groups.append(group)
    a, b, c, d = init
    n = sum(init)
    states = {(0, b): (d, ())}
    for group in groups:
        n += sum(next(iter(group)))
        a += next(iter(group))[0]
        nxt = {}
        for (cost, outside), (inside, path) in states.items():
            for v, cuts in group.items():
                k = cost + len(cuts), outside + v[1]
                new = inside + v[3]
                if k not in nxt or new > nxt[k][0]:
                    nxt[k] = new, path+cuts
        states = nxt
    best = {}
    for (cost, b), (d, path) in states.items():
        v = (a, b, n-a-b-d, d)
        if sum(v[2:]) and (cost not in best or best[cost][0] < rate(v)):
            best[cost] = rate(v), v, dict(path), None, None
    win = min(cost for cost in best if best[cost][0] >= 0)
    for cost in (max((k for k in best if k < win), key=lambda k: best[k][0]), win):
        ans = best[cost]
        q, v, edits = ans[:3]
        verify(data, ans, gap)
        print('g, edits, best points, table', gap, cost, f'{float(q)*100:.6f}', v)
        if cost == win:
            print('R line: clicks before cut', ' '.join(f'{i}:{j}' for i, j in sorted(edits.items())))


def uniform(data):
    # Rebuild only the blocks whose longest-gap decisions change at this step.
    by_gap = defaultdict(list)
    blocks = {}
    for h, (s, c) in enumerate(data):
        blocks[h] = draw(s, c, {})
        for i, p in s.items():
            o = options(p)
            if o:
                j = max(o, key=o.get)
                by_gap[o[j]].append((h, i, j))
    cuts = {}

    def total():
        return tuple(map(sum, zip(*blocks.values())))

    best = worst = (rate(total()), total(), D('Infinity'), 0)
    for g in sorted(by_gap, reverse=True):
        for h, i, j in by_gap[g]:
            cuts[i] = j
            blocks[h] = draw(*data[h], cuts)
        v = total()
        if sum(v[2:]):
            t = (rate(v), v, g, len(cuts))
            best, worst = max(best, t), min(worst, t)
    print('Uniform rules including none', len(by_gap)+1)
    for q, v, g, m in [worst, best]:
        print('uniform points, table, g, edits', f'{float(q)*100:.6f}', v, g, m)


def boundary(groups, gaps):
    lo, hi = 0, len(gaps)
    if solve(groups, gaps[0])[0] < 0:
        return None
    while hi > lo+1:
        mid = (lo+hi)//2
        if solve(groups, gaps[mid])[0] < 0:
            hi = mid
        else:
            lo = mid
    return gaps[lo]


def replay(data, groups, g):
    q, v, edits, _, _ = solve(groups, g)
    tally = Counter()
    moves = Counter()
    edge = []
    rows = []
    for s, c in data:
        def ranges(cut):
            result = []
            for i, p in s.items():
                if i in cut:
                    j = cut[i]
                    result.extend([p[:j], p[j:]])
                else:
                    result.append(p)
            return [(p[0], p[-1]) for p in result]

        before, after = ranges({}), ranges(edits)
        for i, t in c.items():
            src, dst = flags(before, t), flags(after, t)
            moves[src, dst] += 1
            rows.append(dst)
        for i in s.keys() & edits.keys():
            tally[unit[i]] += 1
            j = edits[i]
            if s[i][j]-s[i][j-1] == g:
                edge.append((i, j))
    assert v == table(rows)
    print('Optimal cuts per unit', sorted(tally.items()))
    print('Transitions', sorted(moves.items()))
    print('Binding row and cut', edge)


if __name__ == '__main__':
    R = read(Path(sys.argv[1]), HASH[0])
    B = read(Path(sys.argv[2]), HASH[2])
    names = {r['tag'][:2]+r['tag'][5:]: r['tag'][2:8] for r in B.values()}
    unit = {i: names[r['Tag']].replace('15_091', '15_090') for i, r in R.items()}
    data = list(cohort(R, B))
    labels = [unit[next(iter(s))] for s, _ in data]
    parts = [profiles([item]) for item in data]
    groups = sum(parts, [])
    gaps = sorted({gap for s, _ in data for p in s.values() for gap in options(p).values()})
    g = boundary(groups, gaps)
    replay(data, groups, g)
    uniform(data)
    budgets(data, 0)
    budgets(data, g)
    print('Minimum three clicks per side', boundary(profiles(data, 3), gaps))
    for u in sorted(set(labels)):
        sub = [group for l, p in zip(labels, parts) if l != u for group in p]
        print('omit', u, 'cues', sum(len(c) for l, (_, c) in zip(labels, data) if l == u),
              'remaining boundary', boundary(sub, gaps))
