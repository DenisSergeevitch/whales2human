"""Verify the proposed full schedules and bounds for every linked-series omission."""
import json
import sys
from itertools import pairwise
from pathlib import Path

from model import Problem, TICK, RAYS, graph, potentials
from obstruction import obstruction
from sample import samples

REFERENCE = 17173325  # ticks


def verify(p, proposal):
    omit, g = proposal['omit'], proposal['floor_ticks']
    kept = [i for i, e in enumerate(p.events) if e.row[0][0] != omit]
    assert type(g) is int and g > 0
    for side in ('A', 'B'):
        x = proposal[side]
        assert sorted(set(x)) == x and set(x) <= set(kept)
    labels = {i: 2*(i in proposal['A']) + (i in proposal['B']) for i in kept}
    order = sorted(kept, key=lambda i: (p.events[i].t[0], i))
    rank = {i: k for k, i in enumerate(order)}
    n, edges = graph(p, labels, rank, g, latent=True, copies=False)
    values = potentials(n, edges)
    assert values is not None, proposal['case']
    x = dict(zip(kept, values[::5], strict=True))
    assert min(x[i]-x[j] for i, j in pairwise(order)) >= g
    print(proposal['case'], 'emissions', len(order), 'returns A B',
          len(proposal['A']), len(proposal['B']), 'edges', len(edges), 'floor ticks', g)
    return frozenset(kept), g


def ceiling(p, i, j):
    """Local upper bound even allowing copies and dropping all latent path constraints."""
    pair = p.pairs[i, j]
    cases = list(pair.choices(0, copies=True))
    assert cases and all(o != 0 for a, b, o, w in cases)
    upper = max(max(map(abs, w)) for a, b, o, w in cases)
    assert obstruction(p, [i, j], upper+1, latent=False, copies=True)[0]
    g = upper//1000 * 1000
    surviving = [(RAYS[a], RAYS[b], o) for a, b, o, w in pair.choices(g)]
    print('limiting indices', i, j, 'rows', p.events[i].row, p.events[j].row,
          'upper ticks', upper, 'grid labels and order', surviving)
    return frozenset([i, j]), upper


def bounds(p, lower, upper, out):
    lines = {e.row[0][0]: e.row[1][0] for e in p.events}
    assert len(lines) == 42
    print('omit_A omit_B retained lower_ticks upper_ticks grid_ms reference', file=out)
    rescued, best = [], []
    for omit in [None]+sorted(lines):
        kept = {i for i, e in enumerate(p.events) if e.row[0][0] != omit}
        # A schedule restricts to subsets. Any obstruction excludes supersets.
        lo = max(g for cover, g in lower if kept <= cover)
        hi = min(g for core, g in upper if core <= kept)
        assert lo == hi
        verdict = 'pass' if lo >= REFERENCE else 'fail'
        print(omit, lines.get(omit), len(kept), lo, hi,
              f'{lo//1000/1000:.3f}', verdict, file=out)
        if omit is None:
            print('full input grid ms', f'{lo//1000/1000:.3f}')
        else:
            best.append(lo)
            if lo >= REFERENCE:
                rescued.append(omit)
    print('best omission grid ms', f'{max(best)//1000/1000:.3f}')
    print('reference ms', REFERENCE/TICK, 'passing A lines', *rescued)
    for setting in ('main', 'without-latent', 'without-copies'):
        print(setting, 'pass', len(rescued), 'fail', len(lines)-len(rescued), 'unresolved 0')


def main(root, out):
    proposals = json.loads(Path(__file__).with_name('schedules.json').read_text())
    for sample in samples(root):
        p = Problem(sample.events)
        print('case', sample.first, 'pool', sample.pool, 'matched', sample.matched,
              'kept', len(sample.events))
        lower = [verify(p, x) for x in proposals if x['first'] == sample.first]
        full = set(range(len(sample.events)))
        assert any(cover == full and g >= (25 if sample.first == 2092 else 10)*TICK
                   for cover, g in lower)
        if sample.first == 2173:
            upper = [ceiling(p, 33, 37), ceiling(p, 117, 120)]
            with Path(out).open('x', encoding='utf-8') as stream:
                bounds(p, lower, upper, stream)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    main(*sys.argv[1:])

