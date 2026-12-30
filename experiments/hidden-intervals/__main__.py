"""Reproduce the two panels and check all attainable thresholds."""

from fractions import Fraction as Q
import sys

import check
import relocate
import concentration as cc
from geometry import MINIMUM, MODES, graph, deciles, changes, value
from roster import Roster
from solver import SCALE, Solver
from witness import verify

CAP = 300


def f(x):
    return f'{float(x):.6f}'


def run(runs, mode, d, cap=CAP, limit=None):
    solver = Solver(graph(runs, d, mode, cap, limit), cap)
    return solver, solver.solve()


def table(runs, mode, d, tag, budget, days=None):
    solver, out = run(runs, mode, d)
    k = solver.threshold(out)
    assert 0 < k <= CAP
    selected = solver.witness(out, k)
    n, j, h, e, use, scores = verify(selected, runs, mode)
    assert n == k and sum(scores.values()) <= 0
    before = solver.witness(out, k-1)
    assert sum(verify(before, runs, mode)[-1].values()) > 0
    print(tag, mode, 'failure', k, 'before at', f(Q(int(out[0, k-1]), SCALE)),
          f(sum(scores.values())), 'joins mandatory ends', j, h, e, 'at budget',
          f(Q(int(out[0, budget]), SCALE)))
    if days:
        print('Rank / blocks / listed / S / baseline S-U / additions in witness / new S-U / threshold omitting date')
        for i, day in enumerate(days, 1):
            pieces = [v[0] for v in solver.branches if v[0].day == day]
            s = sum(changes(g.roles) for g in pieces)
            base = sum(value(len(g.rows), sum(g.roles), changes(g.roles)) for g in pieces)
            delete = solver.threshold(solver.solve(omit=day))
            print(i, len(pieces), sum(len(g.rows) for g in pieces), s,
                  f(base), use[day], f(scores[day]), delete)
    return k


def grid(runs, mode, budget):
    def test(ms, witness=False):
        lengths = {g.day: Q(ms, 1000) for g in runs}
        solver, out = run(runs, mode, lengths, budget)
        sign = solver.sign(out, budget)
        if witness:
            verify(solver.witness(out, budget), runs, mode)
        return not sign, f(Q(int(out[0, budget]), SCALE))

    lo, hi = 30, 2000
    if not test(lo)[0]:
        print('Grid', mode, 'fails at 30 ms', test(lo, True)[1])
        return
    if test(hi)[0]:
        print('Grid', mode, 'holds at 2000 ms', test(hi, True)[1])
        return
    while hi-lo > 1:
        mid = (lo+hi)//2
        if test(mid)[0]:
            lo = mid
        else:
            hi = mid
    print('Grid', mode, 'ms', lo, test(lo, True)[1], hi, test(hi, True)[1])


def edges(runs, mode, d, tag, budget, limit):
    left = limit-1
    table(runs, 'InnerEnds', d, tag, budget)
    table(runs, 'OuterEnds', d, tag, budget)
    for k in (left, limit):
        solver, out = run(runs, mode, d, budget, k)
        assert solver.sign(out, budget) == (k == left)
        selected = solver.witness(out, budget)
        extra = verify(selected, runs, mode, k)
        length = cc.concentrations(selected, runs)
        if k == limit:
            assert length == k and extra[0] == budget
        print(tag, 'outer limit', k, 'at budget', f(sum(extra[-1].values())),
              'longest opposite prefix or suffix', length)


def panel(r, source, tools, reduced):
    omit, budget, limit = (r.largest, 115, 20) if reduced else (None, 195, 14)
    days = [d for d in r.days if d != omit]
    runs = [p for p in r.runs if p.day != omit]
    screened = [p for p in r.screened(False) if p.day != omit]
    sizes = {p.day: MINIMUM for p in runs}
    short = deciles(screened, days)
    print('Original days runs rows budget', len(days), len(runs),
          sum(len(p.rows) for p in runs), budget)
    print('Screened runs rows', len(screened), sum(len(p.rows) for p in screened))
    print('Other-date lower decile range in ms',
          f(1000*min(short.values())), f(1000*max(short.values())))
    assert table(runs, 'Unlimited', sizes, 'free', budget) == budget
    table(screened, 'Unlimited', sizes, 'screened-free', budget)
    table(runs, 'InfiniteInside', sizes, 'edges', budget)
    for tag, d in [('30ms', sizes), ('decile', short)]:
        for mode in MODES[:-1]:
            omit_check = (tag == '30ms' and mode == 'Inside' and not reduced)
            table(runs, mode, d, tag, budget, days if omit_check else None)
        table(screened, 'Inside', d, 'screened-'+tag, budget)
        edges(runs, 'Ends', d, tag, budget, limit)
    copy = relocate.original_runs(source, tools, reduced)
    assert [[(r.t, r.role) for r in p.rows] for p in runs] == copy
    # Lower certificates are independent of duration.
    unrestricted = cc.certify(runs, budget-1, budget)
    assert unrestricted > 0
    print('Lower at budget minus one without concentration limits',
          f'{unrestricted/cc.DEN:.9f}')
    for k in (limit-1, limit):
        lower = cc.certify(runs, budget, k)
        second = relocate.by_relocation(copy, budget, k)
        print('Cap on opposite run', k, 'lower bounds', f'{lower/cc.DEN:.9f}',
              f'{float(second):.9f}')
        if k < limit:
            assert min(lower, second) > 0
    for mode in MODES[:-1]:
        grid(runs, mode, budget)


def main(source, tools='tools'):
    check.tiny()
    check.concentration()
    r = Roster(source, tools)
    assert sum(changes(g.roles) for g in r.base) == 1278
    print('S19A', r.all_rows, 'rows', sum(map(len, r.views.values())),
          'views', len(r.days), 'dates')
    print('First views', dict(r.losses), 'largest date rank', r.days.index(r.largest)+1)
    print('Screening flags', {k: len(v) for k, v in r.flags.items() if k != 'link'})
    assert len(r.screened()) == 335 and sum(len(g.rows) for g in r.screened()) == 2393
    for reduced in (False, True):
        panel(r, source, tools, reduced)
    print('All witness, interval, partition and lower-bound checks passed.')


if not __debug__ or len(sys.argv) not in (2, 3):
    raise SystemExit('python3 -I -B experiments/hidden-intervals S19A.csv [tools/]')
main(*sys.argv[1:])
