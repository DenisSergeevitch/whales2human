"""Enumerate equal-size deletions within each original list and masked list."""
from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from pathlib import Path
import csv
import json
import runpy
import sys
import numpy as np
from scipy.spatial.transform import Rotation

root = Path(sys.argv[1])
here = Path(__file__).parent
m = runpy.run_path(str(here/'id_bandnull_approach.py'))
screen = runpy.run_path(str(here/'id_landscreen.py'))['screen']
turn = runpy.run_path(str(here/'id_landturnfit.py'))
beam = turn['beam']
early = turn['read'](root/'roster.json', beam['DIGEST'])
late = turn['read'](root/'turn.json', turn['TURN'])
limit = turn['cutoff'](early)
with (here/'id-landcal.csv').open() as f:
    nested = {r['day']:float(r['cutoff_deg']) for r in csv.DictReader(f) if r['cutoff_deg']}
offsets = {(a,b,t):by for t,a,_,b,by in m['windows']()}
stored = {(q['a'], q['b']): q['edges'] for q in json.loads((root/'screen.json').read_text())}


def draw(d, target, edges, cut, hidden):
    ids = set(range(len(d))) - ({target} if hidden else set())
    delete = {j for i,j in edges if i in ids and j in ids}
    k = len(ids) - len(delete)

    def winner(group):
        order = sorted(group, key=d.__getitem__)
        if not order or d[order[0]] > cut:
            return 2
        if len(order)>1 and d[order[1]]-d[order[0]] <= 1e-10:
            return 2
        return int(order[0] != target)

    observed = np.eye(3)[winner(ids-delete)]
    trials = Counter(winner(g) for g in combinations(sorted(ids), k))
    expected = np.array([trials[i] for i in range(3)]) / comb(len(ids), k)
    # Independent check of probability of no in-range survivor.
    assert all(abs(d[i]-d[j]) > 1e-10 for i,j in combinations(ids,2))
    outside = sum(d[i] > cut for i in ids)
    assert abs(expected[2]-comb(outside,k)/comb(len(ids),k)) < 1e-12
    return observed, expected


panels = defaultdict(list)
for period, rows in [('early',early), ('late',late)]:
    seen = set()
    for day in sorted({r['day'] for r in rows}):
        held = [r for r in rows if r['day'] == day]
        excluded = turn['files'](held)
        train = [r for r in rows if turn['files']([r]).isdisjoint(excluded)]
        freq = Counter(map(beam['pair'],train))
        rot,_ = Rotation.align_vectors(beam['unit']([r['ys'][r['j']] for r in train]),
                                       beam['unit']([r['x'] for r in train]),
                                       weights=[1/freq[beam['pair'](r)] for r in train])
        for r in sorted(held, key=lambda x:(x['t'],x['i'])):
            pair = beam['pair'](r)
            if pair in seen or len(r['ys']) < 2:
                continue
            seen.add(pair)
            start = offsets[(*pair,r['t'])]
            groups = m['groups'](*m['early'](m['B'], r['b'], start))
            edges = screen(groups, m['link'])[0]['edges']
            if period == 'early':
                assert edges == stored[pair]
            d = np.degrees(2*np.arcsin(np.clip(np.linalg.norm(
                beam['unit'](r['ys'])-rot.apply(beam['unit'](r['x'])),axis=1)/2,0,1)))
            for gate, cut in [('calibrated',nested.get(day,limit)), ('wide',15.)]:
                intact, expected = draw(d, r['j'], edges, cut, False)
                masked, random = draw(d, r['j'], edges, cut, True)
                panels[period,gate].append([*intact, masked[1], *expected, random[1]])

with (here/'id-landrandom.csv').open('w', newline='') as f:
    out = csv.writer(f,lineterminator='\n')
    out.writerow(('period gate queries correct wrong held substitutes random_correct '
                  'random_wrong random_held random_substitutes prob_at_most_observed').split())
    for key, panel in panels.items():
        total = np.sum(panel,axis=0)
        mass = np.array([1.])
        for p in np.array(panel)[:,-1]:
            mass = np.convolve(mass, [1-p,p])
        assert abs(sum(mass)-1) < 1e-10
        out.writerow([*key,len(panel),*map(int,total[:4]),*(round(x,6) for x in total[4:]),
                      round(sum(mass[:int(total[3])+1]),6)])
