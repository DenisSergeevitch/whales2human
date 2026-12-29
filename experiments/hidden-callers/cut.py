"""End the affected record at 30,625 s after the original click screens."""
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assignments import bounded, changes, combine
from occupancy import matched
from roster import Roster, pieces
from verify import component_check, crossing, witness


def fmt(x):
    return '-' if x is None else f'{float(x):+.6f}'


def run(source, tools):
    view = Roster(source, tools)
    late = {x.line for x in view.target if x.t >= 30625 and x.role == 0}
    assert len(late) == 34
    rows = [p for q in view.kept for p in pieces(q.day, q.rows, late)]
    before = {x.line for p in view.kept for x in p.rows}
    assert before-late == {x.line for p in rows for x in p.rows}
    print('Late zero assignments, screened already, additional exclusions',
          len(late), len(late & view.screen), len(late & before))
    view.kept = rows

    for omit in (None, view.largest_rank):
        panel = [p for p in view.panel() if p.rank != omit]
        s = sum(changes(p.word) for p in panel)
        u = sum(Q(2*p.m*(p.n-p.m), p.n) for p in panel)
        print('Omit largest', omit is not None, '| N, pieces, dates, zeros',
              sum(p.n for p in panel), len(panel), len({p.rank for p in panel}),
              sum(p.m for p in panel), '| S, U, excess', s, fmt(u), fmt(s-u))
        controls = [component_check(p, max(2, p.width), True) for p in panel]
        for mode, build in enumerate((bounded, matched)):
            items = [(p, build(p, max(2, p.width))) for p in panel]
            result = combine(items)
            print('Ordinary' if not mode else 'Matched', '| first H, crossing H',
                  result.first, result.threshold, '| initial, before, minimum, paired high',
                  *map(fmt, (result.initial, result.before, result.low, result.high)))
            chosen = crossing([x[mode] for x in controls], result)
            if chosen is None:
                continue
            pairs = [witness(p, max(2, p.width), c, mode)
                     for p, c in zip(panel, chosen, strict=True)]
            x, y, a, b = map(sum, zip(*pairs))
            ref = b if mode else a
            assert x-ref == result.low and y-ref == result.high
            print('  Same counts | two S', x, y, '| U', fmt(ref),
                  '| opposite signs', x < ref < y)
        for usual in (False, True):
            active = [p for p in view.panel(True, usual) if p.rank != omit and 1 in p.labels]
            feasible = {p.rank for p in active if bounded(p, max(2, p.width))}
            print('  Strict links', usual, '| dates forcing a feasible partner', len(feasible),
                  '| unresolved', len(feasible) < 3)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parents[2]/'tools')
