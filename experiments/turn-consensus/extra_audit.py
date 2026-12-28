"""Bound the extra-edit thresholds by optimizing against fixed U alone."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import combinations, permutations, product
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import histories, inputs, repair, score, screen


@cache
def equality_patterns(n, starts):
    """Test all equality bits on V-W (+1) and U-W (-1) edges."""
    edges = [(h+i, h+2, sign) for h in starts for i, sign in [(1, 1), (0, -1)]]
    valid = []
    for bits in product([0, 1], repeat=len(edges)):
        # Collapse required equalities, then check all required inequalities.
        ids = list(range(n))
        gain = 0
        for same, (a, b, sign) in zip(bits, edges):
            if same:
                first, second = ids[a], ids[b]
                ids = [first if t == second else t for t in ids]
                gain += sign
        if any(not same and ids[i] == ids[j] for same, (i, j, _) in zip(bits, edges)):
            continue
        names = sorted(set(ids))
        classes = tuple(tuple(i for i, t in enumerate(ids) if t == h) for h in names)
        diff = {tuple(sorted((names.index(ids[i]), names.index(ids[j]))))
                for same, (i, j, _) in zip(bits, edges) if not same}
        valid.append((gain, classes, tuple(sorted(diff))))
    return valid


def label(classes, diff, left, right, offset, bound):
    """Maximize the number of retained labels on inequality-constrained classes."""
    choices = []
    for group in classes:
        freq = Counter(v[i] for i in group for v in (left, right))
        choices.append(freq.most_common()+[(('new', offset+group[0]), 0)])
    rank = [0]*len(choices)
    best, witness = bound, None

    def branch():
        nonlocal best, witness
        now = [c[r] for c, r in zip(choices, rank)]
        saved = sum(y for x, y in now)
        if saved <= best:
            return
        for i, j in diff:
            if now[i][0] == now[j][0]:
                # At least one of the endpoints must give up this label.
                for which in (i, j):
                    rank[which] += 1
                    branch()
                    rank[which] -= 1
                return
        best, witness = saved, now

    branch()
    if witness:
        out = [None]*len(left)
        for group, (name, _) in zip(classes, witness):
            for i in group:
                out[i] = name
        return best, out


@cache
def component(left, right, starts, offset):
    """For each gain keep one realization retaining as many labels as possible."""
    best = {}
    cap = len(left)+sum(x == y for x, y in zip(left, right))
    for gain, classes, diff in equality_patterns(len(left), starts):
        previous = best[gain][0] if gain in best else -1
        if previous == cap:
            continue
        answer = label(classes, diff, left, right, offset, previous)
        if answer:
            best[gain] = answer
    return [(g, 2*len(left)-v, t) for g, (v, t) in best.items()]


def maps(left, right):
    a, b = sorted(set(left)), sorted(set(right))
    # Enumerate the partial maps in the opposite direction from audit.py.
    for size in range(min(len(a), len(b)), -1, -1):
        for ids in combinations(a, size):
            for target in permutations(b, size):
                name = dict(zip(ids, target))
                yield tuple(name.get(x, -x) for x in left)


def block(left, right, windows):
    # These windows alone can contribute a gain over fixed U.
    runs = []
    for h, choice in windows:
        if choice == 1:
            if not runs or h > runs[-1][-1]+2:
                runs.append([])
            runs[-1].append(h)
    slices = [(r[0], r[-1]+3, tuple(j-r[0] for j in r)) for r in runs]
    outside = set(range(len(left))) - {h for i, j, _ in slices for h in range(i, j)}
    best = {}
    base, count, _ = repair(left, right, False)
    visited = 0
    for a in maps(left, right):
        visited += 1
        cost = sum(a[t] != right[t] for t in outside)
        options = [component(a[i:j], right[i:j], starts, i) for i, j, starts in slices]
        for parts in product(*options):
            gain = sum(g for g, c, seq in parts)
            edits = cost+sum(c for g, c, seq in parts)
            if gain in best and edits > best[gain][0]:
                continue
            seq = list(right)
            for (i, j, _), (_, _, values) in zip(slices, parts):
                seq[i:j] = values
            assert edits == sum((z != x)+(z != y) for z, x, y in zip(seq, a, right))
            d = [(seq[h] == seq[h+2])-(seq[h+1] == seq[h+2]) for h, p in windows]
            assert gain == -sum(v for v, (_, p) in zip(d, windows) if p)
            other = sum(v for v, (_, p) in zip(d, windows) if not p)
            if gain not in best or (edits, -other) < best[gain]:
                best[gain] = edits, -other
    assert visited == count and min(e for e, x in best.values()) == base
    # Among zero-extra histories use the best companion score already
    # witnessed by the full field enumeration. Only tied choices change.
    free, _ = histories(left, right, tuple(h for h, _ in windows), False)
    for history in free:
        x, y, *_ = score(history, [p for h, p in windows])
        assert best[y][0] == base
        best[y] = min(best[y], (base, -x))
    return base, sorted((e-base, g, -x) for g, (e, x) in best.items())


def curve(parts, equal):
    counts = Counter()
    for date, line, n, base, options in parts:
        counts[date] += n
    scale = lcm(*counts.values()) if equal else 1
    denom = scale*len(counts) if equal else sum(counts.values())
    weights = {d: scale//n if equal else 1 for d, n in counts.items()}
    # Keep just one realization maximizing gU per total cost. Its gV
    # serves as a lower-bound witness and a tie breaker.
    states = {0: (0, 0, ())}
    for date, line, n, base, options in parts:
        w = weights[date]
        nxt = {}
        for price, (y, x, path) in states.items():
            for extra, dy, dx in options:
                k = price+extra
                if k > 32:
                    continue
                item = y+w*dy, x+w*dx, path+((line, extra, dx, dy),)
                if k not in nxt or item > nxt[k]:
                    nxt[k] = item
        states = nxt
    print('dates', len(counts), 'equal', int(equal), 'base', sum(z[3] for z in parts))
    results = []
    for budget in range(33):
        y, x, path = max(item for k, item in states.items() if k <= budget)
        assert sum(row[1] for row in path) <= budget
        assert all(line == i and (c, dy, dx) in options
                   for (d, i, n, base, options), (line, c, dx, dy) in zip(parts, path, strict=True))
        for axis, expected in ((2, x), (3, y)):
            assert sum(weights[z[0]]*row[axis] for z, row in zip(parts, path)) == expected
        results.append((F(y, denom), F(x, denom), path))
    exact = [k for k, (y, x, path) in enumerate(results) if x >= y]
    print('both bounds meet at budgets', *exact)
    for tag, test in [('zero', lambda z: z >= 0), ('positive', lambda z: z > 0),
                      ('five_points', lambda z: z >= F(1, 20))]:
        k = next(k for k, (y, x, path) in enumerate(results) if test(y))
        y, x, path = results[k]
        assert k > 0 and not test(results[k-1][0]) and x >= y
        print(tag, k, 'previous_ceiling', results[k-1][0], 'gV', x, 'gU', y,
              'paid', *(v for v in path if v[1]))
    return results


def run(folder):
    main, blocks, labels, data = inputs(folder)
    parts = []
    counts = Counter()
    for (pair, line), record in sorted(blocks.items()):
        date = pair[0][:-1]
        if pair != main[date]:
            continue
        windows, _ = screen(record, data)
        left, right = [tuple(labels[i] for i in ids) for ids in record]
        base, options = block(left, right, windows)
        counts[date] += len(windows)
        parts.append((date, line, len(windows), base, options))
    for sample in (parts, [z for z in parts if counts[z[0]] > 1]):
        for equal in (True, False):
            curve(sample, equal)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
