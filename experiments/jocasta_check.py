"""Recount at native sample indices and compare the drawn paths in page space."""
import csv
import re
import sys
from pathlib import Path
from statistics import mean

import numpy as np
import pymupdf
from scipy.io import loadmat

base = Path(sys.argv[1])
raw, corrected = Path(sys.argv[2]).read_text().split('Circle correction 16.')
with open(base/'sperm-whale-dialogues.csv') as f:
    rows = [r for r in csv.DictReader(f) if r['REC'].startswith('sw133')
            and int(r['nClicks']) >= 4]
offsets = []
for x in rows:
    for y in rows:
        if (x['REC'][5] == 'a' and y['REC'][5] == 'b' and x['Whale'] == '1'
                and y['Whale'] != '1' and y['nClicks'] == x['nClicks']):
            keys = ['ICI'+str(i) for i in range(1, int(x['nClicks']))]
            if all(abs(float(x[k])-float(y[k])) <= .002 for k in keys):
                offsets.append(float(x['TsTo'])-float(y['TsTo']))
assert len(offsets) == 9 and all(round(z-7446.3355) == 109 for z in offsets)
print('S01 witnesses', len(offsets), f'{min(offsets):.4f} to {max(offsets):.4f} s')

with pymupdf.open(base/'calves.pdf') as doc:
    paths = doc[3].get_drawings()
adult, calf = [next(d for d in paths if len(d['items']) == n)['items']
               for n in (1621, 1184)]
x, y = np.array([v[1] for v in adult]+[adult[-1][-1]]).T
centres = np.array([np.mean([i[1] for i in d['items']], axis=0)
                    for d in paths if 270 < d['rect'].y0 < 322 and
                    d['color'] == (0, 0, 0) and d['items'][0][0] == 'c'])
assert centres.shape == (119, 2)
for dx in [0, .229]:
    px, py = (centres+dx).T
    misses = abs(np.interp(px, x, y)-py)*800/(318.600-270.185)
    print(f'path-only offset {dx:g} pt MAE {mean(misses):.3f} m max {max(misses):.3f} m')
    metadata = []
    for side in 'ab':
        mat = loadmat(next(base.glob('sw16_133'+side+'*.mat')), squeeze_me=True,
                      variable_names=['p', 'fs'])
        metadata.append((mat['p'], mat['fs']))

    def measure(i, end):
        series, rate = metadata[i]
        start = int(np.ceil(rate*(end-1)))
        return mean(map(float, series[start:int(np.ceil(rate*end))]))

    # Use the first x of the pressure stroke, within .002 pt of zero tick.
    events = 1 + (px-x[0])*21600/305.8
    scored, gains, down = [], [], []
    for t in range(2550, 16380, 30):
        u = t-109
        a, b = measure(0, t), measure(1, u)
        if b < 20 or a < b+100:
            continue
        v, truth = b-measure(1, u-30), measure(1, u+60)
        context = max(-10, min(10, (a-measure(0, t-60))*.2))
        issued = [s for s in events if 10 < t-s <= 70]
        age = t-max(issued) if issued else None
        pred = b+v+context
        err = truth-max(pred, 0)
        updated = truth-max(pred+10*bool(issued), 0)
        if issued:
            scored.append((t, age, err, updated))
            if v <= 0:
                down.append(abs(err)-abs(updated))
        gains.append([abs(truth-max(0, z)) for z in
                      (b+v, b+2*v, b+v+10*(v > 0), b+v+10*bool(issued),
                       b+2*v+10*bool(issued))])
    log = corrected if dx else raw
    printed = re.findall(r'^  (\d+) (\d+\.\d+) ([+-]\S+) ([+-]\S+)$', log, re.M)
    assert len(gains) == 86 and len(printed) == len(scored)
    for (t, age, err, updated), line in zip(scored, printed):
        assert int(line[0]) == t and abs(float(line[1])-age) < .11
        assert max(abs(float(a)-b) for a, b in zip(line[2:], (err, updated))) <= .00501
    print('matched rows', len(scored), 'non-descents', len(down),
          f'gain {mean(down):.3f} m')
    print('all-grid MAE motion, full, every descent, motion+cue, full+cue',
          ' '.join(f'{mean(col):.3f}' for col in zip(*gains)))
