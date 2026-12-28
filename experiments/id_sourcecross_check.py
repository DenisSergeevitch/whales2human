"""Recount winners from raw gaps and check combinatorial controls by enumeration."""
import csv
from collections import Counter
from itertools import combinations
from math import dist
import runpy
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
env = runpy.run_path(str(here / 'id_sourcecross.py'))
with (Path(sys.argv[1]) / 'S19A/retagged.csv').open() as f:
    data = dict(enumerate(csv.DictReader(f), 2))
with (here / 'id-sourcecross-sessions.csv').open() as f:
    rows = list(csv.DictReader(f))
ledger = {r['tag']: r for r in env['ledger']}
panel = {r['tag'] for r in rows}


def vector(r):
    if not 3 <= int(r["nClicks"]) <= 41: return None
    v = [float(r[f'ICI{i}']) for i in range(1, int(r['nClicks']))]
    if 2 <= len(v) <= 40 and min(v) > 0:
        return [x/sum(v) for x in v]


for r in rows:
    if r['mode'] not in ('cross', 'original'):
        continue
    t = r['tag']
    first = min((i for i in data if data[i]['Tag']==t), key=lambda i: (float(data[i]['TsTo']), i))
    x = vector(data[first])
    candidates = []
    for line, event in data.items():
        s = event['Tag']
        if s not in panel or ledger[s]['date'] >= r['date']:
            continue
        if r['mode'] == 'cross' and ledger[s]['idn'] == ledger[t]['idn']:
            continue
        y = vector(event)
        if x and y and len(x) == len(y):
            candidates.append((dist(x, y), f'{s}/{line}'))
    assert (min(candidates)[1].split('/')[0] if candidates else '') == r['donor']
    if r['mode'] == 'cross':
        assert len(candidates) == int(r['codas'])-int(r['removed_codas'])
        assert sum(data[int(a.split('/')[1])]['Unit'] == r['target']
                   for d, a in candidates) == int(r['cross_target'])

tags = ['sw061b','sw078a','sw114b']
for distances in ((0,1,2,3,4,5), (0,0,1,1,2,2), (0,0,0,0,0,0)):
    pool = [(d, tags[i % 3], i) for i, d in enumerate(distances)]
    for count in range(4):
        for subset in combinations(tags, count):
            indices = [i for d, t, i in pool if t in subset]
            for k in range(len(indices)+1):
                direct = Counter(env['nearest']([a for a in pool if a[2] not in mask])
                                 for mask in combinations(indices, k))
                assert direct == env['delete_codas'](pool, subset, k)
print('Verified original and cross-ID donors, target availability and toy mask counts.')
