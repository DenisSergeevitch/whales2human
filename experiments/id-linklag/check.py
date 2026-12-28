"""Intersect all optimal strict chains and recount targeted losses."""
from contextlib import redirect_stdout
from decimal import Decimal
from pathlib import Path
import runpy
import sys


def mandatory(edges, t):
    # Each state stores only the intersection of all best paths ending here.
    states = []
    order = sorted(edges, key=lambda e: t[e[0]])
    for k, (a, b) in enumerate(order):
        size = common = 0
        for x, y, length, mask in states:
            if x < t[a] and y < t[b]:
                if length > size:
                    size, common = length, mask
                elif length == size:
                    common &= mask
        states.append((t[a], t[b], size+1, common | (1 << k)))
    longest = max((s[2] for s in states), default=0)
    common = (1 << len(order)) - 1
    for _, _, length, mask in states:
        if length == longest:
            common &= mask
    return {e for i, e in enumerate(order) if common & (1 << i)}


def veto(e, forced, t):
    if e not in forced or len(forced) < 4:
        return False
    near = sorted(forced - {e}, key=lambda z: (abs(t[z[0]]-t[e[0]]), t[z[0]]))
    median = sorted(t[b]-t[a] for a, b in near[:3])[1]
    return abs(t[e[1]]-t[e[0]]-median) <= Decimal('0.100')


def losses(ref, edges, t, side):
    owner = {e[1-side]: e[side] for e in ref}
    single = passed = trials = forced = kept = 0
    queries = set()
    for e in ref:
        rivals = {z for z in edges if z[side] == e[side] and z != e}
        if not rivals:
            continue
        left = {z for z in edges if e[1-side] not in z}
        one = mandatory(left, t)
        single += bool(rivals & one)
        passed += any(veto(z, one, t) for z in rivals)
        for z in rivals:
            other = owner.get(z[1-side])
            if other is None:
                continue
            trials += 1
            two = mandatory({p for p in left if other not in p}, t)
            forced += z in two
            if veto(z, two, t):
                kept += 1
                queries.add(z[side])
    return single, passed, trials, forced, kept, len(queries)


parent = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                            'coda-sequence-links/four_marks.py'))
with redirect_stdout(None):
    rows, refs, _, _ = parent['panel'].rebuild(Path(sys.argv[1]))
times = {i: row.start for i, row in rows.items()}
print('day intact references forced kept other_forced other_kept')
print('day side single_forced single_kept targeted_trials forced kept kept_queries')
for day in parent['DAYS']:
    graphs, ref, _ = parent['gates'](rows, refs, day)
    edges = set(graphs['four'])
    forced = mandatory(edges, times)
    assert forced == parent['ordered'](edges, times).forced
    kept = {e for e in forced if veto(e, forced, times)}
    print(day, 'intact', len(ref), len(forced & ref), len(kept & ref),
          len(forced - ref), len(kept - ref))
    for side in (0, 1):
        print(day, 'AB'[side], *losses(ref, edges, times, side))
