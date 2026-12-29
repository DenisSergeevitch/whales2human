"""Run from the root with python -IB experiments/joint-order S19A.csv."""
from fractions import Fraction as Q
import sys

from combine import END, Panel, critical, budgets
from roster import Roster
import tiny


def fixed(x):
    return f'{float(x):.6f}'


def summary(p, r):
    print('Eligible date ranks, starts, pieces, S and U')
    for day in sorted({b.rank for b in p}):
        rows = [b for b in p if b.rank == day]
        print(day, sum(map(len, rows)), len(rows), sum(g.changes for g in rows),
              fixed(sum(g.mean for g in rows)))
    print('Largest original date by rank', r.days.index(r.largest)+1)


def main_panel(blocks, full):
    print('Panel', 'full' if full else 'omit largest', 'N blocks S U E M',
          sum(map(len, blocks)), len(blocks), sum(g.changes for g in blocks),
          fixed(sum(g.mean for g in blocks)), *budgets(blocks))
    outcome = {}
    print('D cap E | minimum at zero and at M | threshold, minimum before and at',
          '| witness E, m, S and U at threshold')
    omission = None
    for d in (Q(0), Q(1, 5)):
        for cap in (1, 3, END):
            panel = Panel(blocks, d, cap, END)
            for e in (0, panel.e):
                k = panel.threshold(e)
                if not k:
                    raise AssertionError('Check search bounds')
                for m in (0, panel.m, k-1, k):
                    z = panel.attain(e, m)
                    score = panel.excess(e, m)
                    assert abs(float(z.excess)-score) < 1e-6
                    if cap == 1 and m in (0, panel.m):
                        outcome[d, e, m] = z.excess
                print(float(d), 'none' if cap == END else cap, e,
                      fixed(panel.excess(e, 0)), fixed(panel.excess(e, panel.m)), k,
                      fixed(panel.excess(e, k-1)), fixed(panel.excess(e, k)),
                      z.errors, z.misses, z.s, fixed(z.u), flush=True)
            if full and d and cap == 1:
                omission = dict((day, (e, m, score)) for day, e, m, score in panel.omissions())
    if omission:
        print('Omit rank, E, M, minimum excess at 0.2 with cap one')
        for d in sorted(omission):
            e, m, v = omission[d]
            print(d, e, m, fixed(v))
    assert len(outcome) == 8
    for (d, e, m), v in sorted(outcome.items()):
        print('Subset', float(d), e, m, 'minimum excess', fixed(v))
    decision = all((v <= 0) == all(key) for key, v in outcome.items())
    print('All three allowances uniquely erase the excess', decision)
    edge, at, above = critical(blocks)
    if at is None:
        print('Infimum outside search or zero', edge)
    else:
        print('Strict reversal boundary in seconds', fixed(edge), 'exact', edge,
              'excess at and just above', fixed(at.excess), fixed(above.excess))
    return decision


def main(source, tools='tools'):
    tiny.test()
    tiny.long_test()
    r = Roster(source, tools)
    print('Source rows, views, dates', r.all_rows, sum(map(len, r.views.values())), len(r.days))
    print('First views and exclusions', dict(r.losses))
    print('Pre-cut screen flags', {k: len(v) for k, v in r.flags.items() if k != 'link'})
    assert sum(sum(x != y for x, y in zip(q.roles, q.roles[1:])) for q in r.base) == 1278
    data = r.panel()
    assert sum(map(len, data)) == 2863
    summary(data, r)
    biggest = r.days.index(r.largest)+1
    verdicts = [main_panel(data, True), main_panel([b for b in data if b.rank != biggest], False)]
    print('Both panels held', all(verdicts))
    print('Sensitivity cut-both-screen reduced N blocks S U E M minimum_at_all_three')
    for opts in ((30598, False, False), (30655, False, False),
                 (30625, True, False), (30625, False, True)):
        keep = r.panel(*opts)
        for omit in (False, True):
            p = [b for b in keep if not omit or b.rank != biggest]
            panel = Panel(p, Q(1, 5))
            result = panel.attain(panel.e, panel.m)
            print(*opts, omit, sum(map(len, p)), len(p), sum(b.changes for b in p),
                  fixed(sum(b.mean for b in p)), panel.e, panel.m,
                  fixed(result.excess), flush=True)


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) not in (2, 3):
        raise SystemExit('Use python -IB experiments/joint-order source.csv [tools]')
    main(*sys.argv[1:])
