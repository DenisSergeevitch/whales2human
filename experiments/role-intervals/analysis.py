"""Reproduce the two plans in this directory. No event-level outputs."""

from fractions import Fraction as Q
from itertools import groupby

from labels import (changes, convolve, failure, law, mean, unrestricted)
from roster import Roster, admissible
import check


def f(q):
    return f'{float(q):.6f}'


def count(panel):
    return sum(len(p.rows) for p in panel)


def observed(panel):
    return sum(changes(p.roles) for p in panel)


def usual(panel):
    return sum((unrestricted(p.roles) for p in panel), Q(0))


def comparison(pieces, protected, tolerance=0, local=0):
    items = []
    for p in pieces:
        g, x = p.geometry(), p.roles
        lhs = law(g, x, protected, tolerance, local)
        rhs = law(g, x, (), tolerance, local)
        if not local:
            assert rhs.average == unrestricted(x)
        assert changes(x) in lhs.histogram
        items.append((p, lhs, rhs))
    return items


def sums(items):
    return (sum(changes(p.roles) for p, *_ in items),
            sum((u.average for p, v, u in items), Q(0)),
            sum((v.average for p, v, u in items), Q(0)))


def report(name, items):
    s, u, v = sums(items)
    pieces = [p for p, *_ in items]
    hist = convolve(lhs.histogram for p, lhs, rhs in items)
    tail = Q(sum(n for k, n in hist.items() if k >= s), hist.total())
    assert sum(k*n for k, n in hist.items()) == v*hist.total()
    nvar = sum(len(lhs.histogram) > 1 for p, lhs, rhs in items)
    active = {p.day for p in pieces if changes(p.roles)}
    print(name, 'days', len({p.day for p in pieces}), 'active', len(active),
          'pieces', len(pieces), 'variable', nvar, 'rows', count(pieces),
          'S U F', s, f(u), f(v), 'S-F', f(s-v),
          'fraction', f((v-u)/(s-u)) if s > u else 'NA',
          'half-margin', f(2*v-u-s), 'tail', f'{float(tail):.8g}',
          'range', min(hist), max(hist))


def robustness(items, days):
    print('Date rank / pieces / rows / active pieces / S / U / F / S-F')
    for i, d in enumerate(days, 1):
        kept = [it for it in items if it[0].day == d]
        s, u, v = sums(kept)
        print(i, len(kept), count([p for p, *_ in kept]),
              sum(changes(p.roles) > 0 for p, *_ in kept),
              s, f(u), f(v), f(s-v))
    runs = [set(d for i, d in group)
            for _, group in groupby(enumerate(days), lambda z: z[1].toordinal()-z[0])]
    for label, sets in [('date', [{d} for d in days]), ('run', runs)]:
        triplets = [sums([it for it in items if it[0].day not in block]) for block in sets]
        print('Drop', label, len(sets))
        for k, series in [
            ('S-F', [s-v for s, u, v in triplets]),
            ('fraction', [(v-u)/(s-u) for s, u, v in triplets if s > u]),
            ('half-margin', [2*v-u-s for s, u, v in triplets])]:
            print(' ', k, len(series), *(map(f, (min(series), max(series))) if series else []))


def split_edges(items):
    for overlap in (True, False):
        changes_obs = 0
        forced = fixed = pairs = 0
        v, u = Q(0), Q(0)
        for p, restricted, free in items:
            for i, (x, y) in enumerate(zip(p.rows, p.rows[1:])):
                if (x.end > y.t) == overlap:
                    pairs += 1
                    changes_obs += x.role != y.role
                    u += free.marginal[i]
                    v += restricted.marginal[i]
                    forced += restricted.marginal[i] == 1
                    fixed += restricted.marginal[i] == 0
        print('overlap', overlap, 'pairs', pairs, 'S U F', changes_obs, f(u), f(v),
              'forced changes repeats', forced, fixed, 'residual', f(changes_obs-v))


def sensitivity(items):
    s, u, v = sums(items)
    residual, margin = [], []
    for p, restricted, free in items:
        g, x = p.geometry(), p.roles
        for i in range(len(x)):
            q = x[:i] + x[i+1:]
            r = g[:i] + g[i+1:]
            a = s-changes(x)+changes(q)
            b = u-free.average+unrestricted(q)
            c = v-restricted.average+mean(r, q)
            residual.append(a-c)
            margin.append(2*c-b-a)
    print('Omit one row, cases', len(residual), 'S-F', f(min(residual)), f(max(residual)),
          'half-margin', f(min(margin)), f(max(margin)))


def main(path, tools='tools'):
    r = Roster(path, tools)
    assert observed(r.base) == 1278
    print('S19A', r.all_rows, 'rows', sum(map(len, r.views.values())),
          'views', len(r.views), 'dates')
    print('First views', dict(r.losses))
    print('Baseline', len(r.base), count(r.base), observed(r.base), f(usual(r.base)))
    print('Flags before union', {k: len(v) for k, v in r.flags.items()})
    print('Largest date rank', r.days.index(r.largest)+1)
    for mode in ('screen', 'valid', 'unlinked'):
        split = r.split(mode)
        print(mode, 'lost', count(r.base)-count(split), 'remaining',
              count(split), 'singleton pieces', sum(len(p.rows) == 1 for p in split))
        for roles in ((1,), (0, 1)):
            kept, dropped, bad = admissible(split, 0, roles)
            print('Roles', roles, 'rejected', len(dropped), count(dropped),
                  'changes lost', observed(dropped), 'conflicting pairs', dict(bad))
            items = comparison(kept, roles)
            report(mode, items)
            if roles == (0, 1):
                report('one on two-stream support', comparison(kept, (1,)))
            if mode != 'screen':
                continue
            reduced = [z for z in items if z[0].day != r.largest]
            report('reduced', reduced)
            for tag, subset in [('full', items), ('reduced', reduced)]:
                pieces = [p for p, *_ in subset]
                s, u, v = sums(subset)
                print(tag, 'exchanges to F (cost, before, after, pieces changed)',
                      failure(pieces, roles, v))
                print(tag, 'exchanges to U', failure(pieces, (), u))
            if roles == (1,):
                check.primary(items)
                robustness(items, r.days)
                split_edges(items)
                sensitivity(items)
    split = r.split('screen')
    for dt, local in ((Q(1, 50), 0), (0, 12)):
        kept, dropped, bad = admissible(split, dt, (1,))
        print('Sensitivity dt', f(dt), 'quota', local, 'rejected',
              len(dropped), count(dropped), dict(bad))
        items = comparison(kept, (1,), dt, local)
        report('sensitivity', items)
        report('reduced', [z for z in items if z[0].day != r.largest])
