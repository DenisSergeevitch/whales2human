"""Reindex offer quartets independently for the line and constant clocks."""
from itertools import accumulate
from pathlib import Path
import runpy
import sys

source = sys.argv[2] if len(sys.argv) > 2 else str(Path(__file__).with_name('drop.py'))
line, constant = runpy.run_path(source), runpy.run_path(source)
params = runpy.run_path(str(Path(__file__).with_name('nearshift.py')))['CLOCKS']
for day, raw in params.items():
    anchor, base, ppm, offset = raw.split()
    assert line['near']['clock'][day] == (anchor, base, ppm)
    constant['near']['clock'][day] = (anchor, offset, '0')
    assert line['near']['clock'][day][2] == ppm

near = line['near']
rows, refs = near['catalog'](Path(sys.argv[1]))
ticks = {i: tuple(accumulate(r.gaps, initial=near['elapsed'](r))) for i, r in rows.items()}
print('day side position n changed_sets gained lost line_correct other hidden constant_correct other hidden')
print('day side every n line_correct constant_correct')
for day in params:
    for side in (0, 1):
        pairs = [(edge[side], edge[1-side]) for edge in refs if rows[edge[0]].tag[:-1] == day]
        pool = {i: ticks[i] for i, r in rows.items() if r.tag == day+'ba'[side]}
        methods = [(m['retrieve'], m['index'](pool, 1-side, day, True)) for m in (line, constant)]
        survivors = [set(q for q, _ in pairs) for _ in methods]
        for k in range(5):
            stats = []
            for q, truth in pairs:
                partial = ticks[q][:k]+ticks[q][k+1:]
                hits = [retrieve(partial, side, day, index) for retrieve, index in methods]
                outcomes = []
                for keep, offers in zip(survivors, hits):
                    correct = offers == {truth}
                    if not correct:
                        keep.discard(q)
                    outcomes.extend((correct, len(offers) == 1 and not correct,
                                     len(offers-{truth}) == 1))
                stats.append((hits[0] != hits[1], outcomes[3] and not outcomes[0],
                              outcomes[0] and not outcomes[3], *outcomes))
            print(day, 'AB'[side], k+1, len(pairs), *map(sum, zip(*stats)))
        print(day, 'AB'[side], 'every', len(pairs), *map(len, survivors))
