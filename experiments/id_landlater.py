"""Apply the pre-turn 705 filter to the four dates with later competition."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import runpy
import sys
import numpy as np

here = Path(__file__).parent
root = Path(sys.argv[1])
m = runpy.run_path(str(here/'id_bandnull_approach.py'))
screen = runpy.run_path(str(here/'id_landscreen.py'))['screen']
turn = runpy.run_path(str(here/'id_landturnfit.py'))
beam = turn['beam']
early = turn['read'](root/'roster.json', beam['DIGEST'])
late = turn['read'](root/'turn.json', turn['TURN'])
limit = turn['cutoff'](early)
files = turn['files']
assert files(early).isdisjoint(files(late))
offsets = {(a,b,t):by for t,a,_,b,by in m['windows']()}
counts = defaultdict(Counter)
seen = set()


def decide(distances, edges, hidden, threshold):
    removed = {hidden} | {j for i,j in edges if i != hidden and j != hidden}
    keep = [i for i in range(len(distances)) if i not in removed]
    if not keep:
        return None
    best, deg, _ = beam['nearest'](distances[keep])
    return keep[best] if best is not None and deg <= threshold else None


for day in sorted({r['day'] for r in late}):
    held = [r for r in late if r['day'] == day]
    omit = files(held)
    rot = beam['fit']([r for r in late if files([r]).isdisjoint(omit)])
    assert rot is not None
    for r in sorted(held, key=lambda x: (x['t'],x['i'])):
        pair = beam['pair'](r)
        if len(r['ys']) < 2 or pair in seen:
            continue
        seen.add(pair)
        groups = m['groups'](*m['early'](m['B'], r['b'], offsets[(*pair, r['t'])]))
        np.testing.assert_allclose([v for v,_ in groups], r['ys'], atol=1e-9, rtol=0)
        edges = screen(groups, m['link'])[0]['edges']
        d = np.degrees(np.arccos(np.clip(beam['unit'](r['ys']) @ (rot @ beam['unit'](r['x'])), -1, 1)))
        target = r['j']
        for gate, cut in [('early',limit),('wide',15.)]:
            c = counts[gate,day]
            c.update(queries=1, edges=len(edges), with_edge=int(bool(edges)))
            for prefix, paths in [('base',[]), ('screen',edges)]:
                chosen = decide(d, paths, None, cut)
                sub = decide(d, paths, target, cut)
                outcome = 'held' if chosen is None else 'correct' if chosen == target else 'wrong'
                c[prefix+'_'+outcome] += 1
                c[prefix+'_sub'] += int(sub is not None)
                if prefix == 'base':
                    original = chosen
                else:
                    c['lost'] += int(original == target and chosen != target)
                    c['gained'] += int(original != target and chosen == target)
assert len(seen) == 30
cols = ('queries with_edge edges base_correct base_wrong base_held base_sub '
        'screen_correct screen_wrong screen_held screen_sub lost gained').split()
with (here/'id-landlater.csv').open('w', newline='') as f:
    out = csv.writer(f, lineterminator='\n')
    out.writerow(['gate','day',*cols])
    for gate in ('early','wide'):
        rows = [(d,c) for (g,d),c in counts.items() if g==gate]
        for day,c in [('all',sum([c for d,c in rows],Counter())), *rows]:
            out.writerow([gate, day, *(c[k] for k in cols)])
