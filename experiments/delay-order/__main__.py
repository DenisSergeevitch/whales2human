"""Run from the root with python3 -I -B experiments/delay-order S19A.csv."""

from fractions import Fraction as Q
from itertools import groupby
import sys

from bounds import Series, SECOND, changes, critical, least, strict
from roster import Roster
import check
import duality
import mixed
import rebuild


def f(q):
    return f'{float(q):.6f}'


def seconds(t):
    return f'{t/SECOND:.4f}'


def dates(roster, blocks):
    days = roster.days
    runs = [set(d for i, d in g) for k, g in groupby(
        enumerate(days), lambda z: z[1].toordinal()-z[0])]
    subs = [(g.day, b) for g, b in zip(roster.base, blocks)]
    print('Date rank / rows / observed / U / minimum A at 0.2 / excess')
    scores = {}
    for i, d in enumerate(days, 1):
        p = [b for day, b in subs if day == d]
        s = sum(changes(b.x) for b in p)
        u = sum(b.u for b in p)
        m = sum(least(b, SECOND//5, 'A') for b in p)
        scores[d] = m-u
        print(i, sum(len(b.x) for b in p), s, f(u), m, f(m-u))
    for label, omissions in [('date', [{d} for d in days]), ('run', runs)]:
        excesses = [sum(v for d, v in scores.items() if d not in removed)
                    for removed in omissions]
        print('Drop', label, len(omissions), f(min(excesses)), f(max(excesses)))


def panel(blocks):
    U = sum(b.u for b in blocks)
    print('Roster', len(blocks), 'blocks', sum(len(g.x) for g in blocks),
          'starts U', f(U))
    for m in 'APMC':
        values = [sum(least(g, d, m, True) for g in blocks)
                  for d in (0, SECOND//50, SECOND//5, SECOND)]
        left, prev, edge, best = critical(blocks, m)
        assert prev > U >= best
        check.independent(blocks, m, (left, edge, SECOND//5))
        print(m, 'S at 0, 0.02, 0.2, 1', *values, 'prior', seconds(left), prev,
              'first', seconds(edge), best, 'residual', f(best-U))
        a, b, point, right = critical(blocks, m, True)
        at_edge = sum(strict(g, edge, m, verify=True) for g in blocks)
        at_inf = sum(strict(g, point, m, verify=True) for g in blocks)
        at_test = sum(strict(g, SECOND//5, m, verify=True) for g in blocks)
        assert b > U >= right and at_inf > U
        print(m, 'strict 0.2', at_test, 'weak threshold under strict rule', at_edge,
              'infimum', seconds(point), 'at', at_inf, 'just above', right)


def joint(blocks, keep):
    print('Joint errors under A. Each witness gives S, U, S-U.')
    for d, name in ((0, '0'), (SECOND//50, '0.02'), (SECOND//5, '0.2'),
                    (SECOND//5-1, '0.2 strict')):
        parts = [mixed.local(b, d) for b in blocks]
        price = Q(54, 25) if d <= SECOND//50 else Q(7, 3)
        lower = [duality.lower(b, d, price) for b in blocks]
        for tag, mask in [('full', [True]*len(blocks)), ('reduced', keep)]:
            p = [b for b, k in zip(blocks, mask) if k]
            m = [u for u, k in zip(parts, mask) if k]
            err, (s0, u0), (s1, u1) = mixed.threshold(p, d, m)
            dual = sum(v for v, k in zip(lower, mask) if k)-price*(err-1)
            assert s0-u0 >= dual > 0 >= s1-u1
            if tag == 'full' and d == 0:
                assert err == 104
            print(name, tag, 'errors', err, 'before', s0, f(u0), f(s0-u0),
                  'after', s1, f(u1), f(s1-u1), 'lower at one fewer', str(price), f(dual))


def controls(r):
    screened = r.screened()
    assert len(screened) == 335 and sum(len(g.rows) for g in screened) == 2393
    print('Flags before union', {k: len(v) for k, v in r.flags.items() if k != 'link'})
    for tag in ('full', 'reduced'):
        panel = [Series.from_piece(g) for g in screened if tag == 'full' or g.day != r.largest]
        counts = [sum(least(g, SECOND//5, m, True) for g in panel) for m in 'APMC']
        print('Screened', tag, len(panel), sum(len(g.x) for g in panel),
              'S U', sum(changes(g.x) for g in panel), f(sum(g.u for g in panel)),
              'A P M C at 0.2', *counts)
        runs = [Series.from_piece(p) for p in r.runs if tag == 'full' or p.day != r.largest]
        for d in (SECOND//5, SECOND):
            a, b, j, s, n = rebuild.minima(runs, d)
            print('Common delay per permanent run', tag, len(runs), seconds(d),
                  'fixed', f(a), 'rebuilt', f(b), 'joins', j, 'splits', s, 'probes', n)


def main(source, tools='tools'):
    check.tiny()
    check.rebuilt()
    r = Roster(source, tools)
    blocks = list(map(Series.from_piece, r.base))
    assert sum(changes(g.x) for g in blocks) == 1278
    print('S19A', r.all_rows, 'rows', sum(map(len, r.views.values())),
          'views', len(r.views), 'dates')
    print('First views', dict(r.losses), 'largest date rank', r.days.index(r.largest)+1)
    keep = [p.day != r.largest for p in r.base]
    dates(r, blocks)
    panel(blocks)
    panel([b for b, k in zip(blocks, keep) if k])
    joint(blocks, keep)
    controls(r)
    print('Independent A/P bin, M/C cone and label cost certificates passed.')


if not __debug__ or len(sys.argv) not in (2, 3):
    raise SystemExit('python3 -I -B experiments/delay-order S19A.csv [tools/]')
main(*sys.argv[1:])
