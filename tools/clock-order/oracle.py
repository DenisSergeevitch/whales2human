"""Independent bounded half-plane intersection by enumerating pairs of lines."""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
from random import Random
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import Trial, Anchor, Query
from joint import evaluate


def vertices(lines):
    # x*offset + y*drift <= z
    for (x, y, z), (u, v, w) in combinations(lines, 2):
        det = x*v - y*u
        if det:
            s, d = Q(z*v - y*w, det), Q(x*w - z*u, det)
            if all(a*s + b*d <= c for a, b, c in lines):
                yield s, d


def lag(row, p):
    return row.b * (1 + p[1] / 1000000) + p[0] - row.a


def audit(t):
    result = evaluate(t)
    constraints = [(1, 0, t.offset[1]), (-1, 0, -t.offset[0]),
                   (0, 1, t.drift[1]), (0, -1, -t.drift[0])]

    def add(row, low, high):
        k = Q(row.b, 1000000)
        constraints.extend([(1, k, row.a - row.b + high), (-1, -k, row.b - row.a - low)])

    for a in t.anchors:
        add(a, *a.residual)
    initial = set(vertices(constraints))
    if not initial:
        assert result['joint'] == 'inconsistent_anchors'
        return
    all_certain = True
    for q, answer in zip(t.queries, result['cases'], strict=True):
        values = [lag(q, p) + error - delay for p in initial
                  for error in (-q.error, q.error) for delay in q.travel]
        low, high = min(values), max(values)
        assert (low, high) == (Q(answer['lo_s']), Q(answer['hi_s']))
        label = ('too_early' if high <= 0 else 'too_late' if low > q.horizon
                 else 'guaranteed' if low > 0 and high <= q.horizon else 'possible')
        assert answer['status'] == label
        all_certain &= label == 'guaranteed'
        add(q, q.travel[0] - q.error, q.horizon + q.error + q.travel[1])
    closed = set(vertices(constraints))
    # For each strict edge, at least one feasible vertex must have slack.
    # Averaging these vertices then satisfies all strict edges at once.
    ok = all(any(lag(q, p) + q.error > q.travel[0] for p in closed) for q in t.queries)
    assert result['joint'] == ('guaranteed' if all_certain else 'possible' if ok else 'impossible')
    if ok:
        c = result['witness']
        point = Q(c['offset_s']), Q(c['drift_ppm'])
        assert all(x*point[0] + y*point[1] <= z for x, y, z in constraints)
        for q in t.queries:
            value = Q(c['lag_s'][q.name])
            assert 0 < value <= q.horizon
            assert q.travel[0] - q.error <= lag(q, point) - value <= q.travel[1] + q.error


def generated(seed=1092, count=500):
    r = Random(seed)
    for _ in range(count):
        anchors, queries = [], []
        for j in range(r.randrange(3)):
            b = Q(r.randrange(-2, 3)*500000)
            e = r.choice([0, 1, 2])
            anchors.append(Anchor(str(j), b + r.randrange(-2, 3), b, (-e, e)))
        for j in range(r.randrange(1, 4)):
            b = Q(r.randrange(-2, 3)*500000)
            queries.append(Query(f'x{j}', b + Q(r.randrange(-5, 6), 2), b,
                                 (Q(0), Q(r.randrange(3), 4)), Q(r.randrange(2), 4), Q(1)))
        yield Trial((-1, 1), (-1, 1), anchors, queries)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('enable assertions')
    for trial in generated():
        audit(trial)
    print('500 independently checked clock families')
