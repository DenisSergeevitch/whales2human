"""End the affected record at 30,625 s. Compare both independent solvers."""
from dataclasses import replace
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import independent as check
from combine import Panel, critical
from moves import solve
from roster import Roster


def fmt(x):
    return f'{float(x):+.7f}'


def replay(rows, blocks):
    n = sum(map(len, blocks))
    assert [[(Q(t), x) for t, x in g] for g in rows] == [
        list(zip(b.times, b.word)) for b in blocks]
    print('N pieces S U E M', n, len(blocks), sum(b.changes for b in blocks),
          fmt(sum(b.mean for b in blocks)), n//100, n//20, flush=True)

    def verify(panel, delay, fixed, budget):
        tables = [check.block(g, panel.e, delay, fixed) for g in rows]
        x = check.combine(tables, n, budget, True)
        value = panel.attain(panel.e, panel.m).excess
        assert int(x) <= value*check.UNIT < int(x)+len(blocks)
        return tables

    outcomes = []
    for fixed, delay in ((False, Q()), (False, Q(1, 5)), (True, Q(1, 5))):
        work = [replace(b, fixed=fixed) for b in blocks]
        panel = Panel(work, delay, max_misses=check.LIMIT)
        print('Fixed ends', fixed, '| seconds', delay, '| E M | minimum | crossing')
        for e in (0, panel.e):
            k = panel.threshold(e)
            assert k and panel.attain(e, k-1).excess > 0 >= panel.attain(e, k).excess
            for m in (0, panel.m):
                a = panel.attain(e, m)
                print(e, m, fmt(a.excess), k)
                if not fixed:
                    outcomes.append((a.excess <= 0) == bool(delay and e and m))
        tables = verify(panel, delay, fixed, panel.m)
        print('Independent | N E M minimum_at_0 minimum_at_M crossing before at')
        check.combine(tables, n)

        if delay:
            edge, at, above = critical(work)
            next_gap = min(v-t for b in blocks for t in b.times for v in b.times if v-t > edge)
            for d, ref in ((edge, at), ((edge+next_gap)/2, above)):
                p = Panel(work, d)
                assert p.attain(p.e, p.m).excess == ref.excess
                verify(p, d, fixed, p.m)
            print('Edge in seconds', edge, '| at, above', fmt(at.excess), fmt(above.excess),
                  '| independently checked', flush=True)
    print('Only the three faults together erase', all(outcomes))
    solve(blocks)


def run(source, tools):
    r = Roster(source, tools)
    full = r.panel(both=True)
    assert sum(map(len, full)) == 2829
    # The independent input already removed 25 late ones. Remove the remaining
    # tail in the same registered date and compare the two lists in memory.
    other, omit = check.inputs(source, tools)
    (affected,) = [day for day, tags in r.views.items() if tags[0] == r.target[0].tag]
    tail = other[affected.isoformat()]
    removed = [bit for g in tail for t, bit in g if t >= 30625]
    assert removed == [0]*34
    tail[:] = [g for block in tail if (g := [(t, x) for t, x in block if t < 30625])]
    assert omit == r.largest.isoformat()
    for drop in (None, omit):
        rows = [g for day in sorted(other) if day != drop for g in other[day]]
        blocks = [b for b in full if r.days[b.rank-1].isoformat() != drop]
        replay(rows, blocks)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parents[2]/'tools')
