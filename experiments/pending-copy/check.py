"""Recount with a second parser. Eliminate latent schedules by linear inequalities."""
from collections import Counter, defaultdict
from csv import reader
from decimal import Decimal
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pending


def records(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = reader(f)
        head = next(rows)
        return [dict(zip(head, r)) for r in rows]


def recount(args):
    """Rebuild the four times in seconds before forming differences."""
    inventory = records(args.root / 'experiments/behaviour-labels/deployments.csv')
    cross = records(args.root / 'tools/coda-pairs.csv')
    linked = set()
    for r in cross:
        if r['table'] == 'S19A':
            linked.update((int(r['line']), int(r['other_line'])))
    marks, series = Counter(), defaultdict(list)
    for i, record in enumerate(records(args.source), 2):
        time = Decimal(record['TsTo'])
        device = record['Tag']
        marks[device, time] += 1
        series[device, record['REC'], record['Bout']].append((time, i, record))
    out = []
    for (device, rec, bout), rr in series.items():
        ids = [r for r in inventory if r['tag'][:2]+r['tag'][-4:] == device]
        if not (rec and bout and len(ids) == 1):
            continue
        lower, upper = [Decimal(ids[0][k]) for k in ('on_whale_s', 'off_whale_s')]
        day = ids[0]['tag'][2:-1]
        rr.sort()
        for k in range(1, len(rr)):
            u, i, a = rr[k-1]
            v, j, b = rr[k]
            if a['Focal'] != '0.0' or b['Focal'] != '1.0':
                continue
            if marks[device, u] != 1 or marks[device, v] != 1:
                continue
            counts = [Decimal(r['nClicks']) for r in (a, b)]
            if min(counts) < 2 or not all(n == int(n) for n in counts):
                continue
            p, q = u + Decimal(a['ICI1']), v + Decimal(b['ICI1'])
            if not (lower <= u < v < p <= upper and v < q <= upper):
                continue
            intervals = [[Decimal(r[f'ICI{m}'] or '0') for m in range(1, int(n))]
                         for r, n in zip((a, b), counts)]
            times = [[u], [v]]
            for history, lengths in zip(times, intervals):
                for delta in lengths:
                    history.append(history[-1] + delta)
            shared = min(abs(s-t) for s in times[0] for t in times[1]) <= Decimal('.002')
            echo = sum(abs(s-t) <= Decimal('.002') for s, t in
                       zip(intervals[0][:2], intervals[1][:2])) == 2
            clean = not (shared or echo or i in linked or j in linked or
                         min(map(min, intervals)) < Decimal('.015'))
            out.append((day, device, Q(v-u)*1000, Q(q-p)*1000,
                        Q(min(v-u, p-v, q-v))*1000, clean, Q(p-u)*1000, Q(q-v)*1000))
    return out


# A row is (coefficients, upper limit, strict). Remove the first variable
# by combining every lower bound with every upper bound.
def eliminate(rows):
    shorter = [(a[1:], h, strict) for a, h, strict in rows if not a[0]]
    for a, h, lt in rows:
        if a[0] >= 0:
            continue
        for b, k, rt in rows:
            if b[0] > 0:
                coeff = tuple(b[0]*i-a[0]*j for i, j in zip(a[1:], b[1:]))
                shorter.append((coeff, b[0]*h-a[0]*k, lt or rt))
    return shorter


def possibility(d, D, b, e):
    """Project three admissible mechanisms onto latency. Variables S,D,d,t.

    S is the scheduled B second time minus A's second time. An already fired
    or long-enough schedule can just equal the observed one. In the short,
    pending branch require S >= t, S < d and S+b*(d-S) <= D <= d.
    """
    box = [((0, -1, 0, 0), 2*e-D, False), ((0, 1, 0, 0), 2*e+D, False),
           ((0, 0, -1, 0), 2*e-d, False), ((0, 0, 1, 0), 2*e+d, False)]
    branches = [
        [((0, 1, 0, -1), 0, True)],
        [((0, -1, 1, 0), 0, False)],
        [((-1, 0, 0, 1), 0, False), ((1, 0, -1, 0), 0, True),
         ((1-b, -1, b, 0), 0, False), ((0, 1, -1, 0), 0, False)]
    ]
    return [eliminate(eliminate(eliminate(box+branch))) for branch in branches]


def feasible(family, t):
    return any(all(a[0]*t < h if strict else a[0]*t <= h for a, h, strict in branch)
               for branch in family)


def project(family, top):
    """Piecewise-constant truth set on a closed latency interval."""
    edges = {Q(0), Q(top)}
    for branch in family:
        for a, h, _ in branch:
            if a[0] and 0 <= Q(h)/a[0] <= top:
                edges.add(Q(h)/a[0])
    return edges


def sweep(rows, b, e, top):
    return count((possibility(row.d, row.D, b, e) for row in rows), top)


def count(families, top):
    # Evaluate the projected inequalities only at their own breakpoints.
    # Accumulate separate changes AT an edge and immediately AFTER it.
    changes = Counter()
    each = 0
    for family in families:
        edges = sorted(project(family, top))
        prev, forced = 0, True
        for i, edge in enumerate(edges):
            now = int(not feasible(family, edge))
            changes[edge, 0] += now-prev
            forced = forced and now
            prev = now
            if i+1 < len(edges):
                after = int(not feasible(family, (edge+edges[i+1])/2))
                changes[edge, 1] += after-now
                prev = after
                forced = forced and after
        each += int(forced)
    value = 0
    values = []
    for position in sorted(changes):
        value += changes[position]
        values.append(value)
    return min(values, default=0), max(values, default=0), each


def examples():
    # d = 100, t = 20, b = .5. The forbidden lag runs from 20 up to 60.
    tests = [(19, 1, True), (20, 0, True), (20, Q(1, 2), False),
             (59, Q(1, 2), False), (60, Q(1, 2), True), (60, 1, False),
             (100, 1, True), (111, 1, True)]
    for D, b, outcome in tests:
        assert feasible(possibility(100, D, Q(b), 0), 20) == outcome
    # Two individually feasible pairs require mutually incompatible latencies.
    rows = [pending.Pair('', '', Q(100), Q(D), Q(50), True) for D in (30, 65)]
    for b in (Q(0), Q(1, 2), Q(1)):
        for e in (0, 1, 10):
            for top in (0, 30, 50):
                assert sweep(rows, b, e, top) == pending.clashes(rows, b, e, top)
    assert sweep(rows, Q(1, 2), 0, 50) == (1, 1, 0)
    assert pending.cap(rows, 0, 50) == (Q(1, 2), False, Q(13, 20))
    print('synthetic endpoint, no update, full update and incompatible clocks passed')


def main():
    examples()
    if len(sys.argv) == 1:
        return
    args = pending.arguments()
    rows = pending.select(args, verbose=False)
    other = recount(args)
    assert sorted(other) == sorted((p.day, p.view, p.d, p.D, p.clearance, p.restricted, p.x, p.y)
                                   for p in rows)
    print('second parser agrees on all', len(other), 'time and screen tuples')
    tests = 0
    for strict in (False, True):
        for e in (0, 1, 5, 10):
            v = pending.eligible(rows, strict, e)
            for top in (50, 100):
                c, attainable, free = pending.cap(v, e, top)
                step = Q(1, 10**10)
                checks = {Q(3, 20), Q(3, 10), Q(1, 2), Q(1), c, free,
                          max(Q(0), c-step), min(Q(1), c+step), min(Q(1), free+step)}
                for b in checks:
                    result = sweep(v, b, e, top)
                    assert result == pending.clashes(v, b, e, top)
                    assert (result[0] == 0) == (b < c or b == c and attainable)
                    assert (result[2] == 0) == (b <= free)
                    tests += 1
            for t in (0, 25, 50, 100):
                count = sum(not feasible(possibility(p.d, p.D, Q(3, 10), e), t) for p in v)
                assert count == pending.fixed(v, Q(3, 10), e, t)
    print('projections agree in', tests, 'settings including exact caps and nearby fractions')


if __name__ == '__main__':
    main()
