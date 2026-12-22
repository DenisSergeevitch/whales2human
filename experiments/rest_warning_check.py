"""Independent rest-window recount via component lengths and ordered calls."""
from pathlib import Path
from collections import defaultdict
import csv
import sys

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import label, find_objects
import pandas as pd

base = Path(sys.argv[1])
with (base/'deployments.csv').open() as f:
    masks = {r['tag']: (int(r['on_whale_s']), int(r['off_whale_s'])) for r in csv.DictReader(f)}
events = defaultdict(list)
with next((base/'S19A').glob('*retagged-maor-2025.csv')).open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if float(r['Focal'] or -1) == 0:
            s = float(r['TsTo'])
            events[r['REC'][2:6]].append((s, s+float(r['Duration'])))
counts = np.zeros(4, int)
for file in sorted((base/'S06').glob('sw*prh*.mat')):
    tag = file.name[:9]
    calls = events[tag[5:]]
    if not calls:
        continue
    a, b = masks[tag]
    data = loadmat(file, variable_names=['p', 'pitch', 'fs'])
    fs = data['fs'].item()
    times = np.arange(min(b, int(data['p'].size/fs)))
    ix = np.round(times*fs).astype(int)
    z = data['p'].ravel()[ix].astype(float)
    angle = np.degrees(data['pitch'].ravel()[ix].astype(float))
    z[:a] = angle[:a] = np.nan
    steep = np.abs(pd.Series(angle).rolling(60, center=True).median().values) > 50
    components = find_objects(label(steep & (z > 2) & (z < 40))[0])
    onsets = [seg.start for (seg,) in components if seg.stop-seg.start >= 180]
    seen, missed = set(), []
    for t in range(600, len(z)-328, 60):
        if z[t] > 2 or (z[t-14:t+1] <= 2).sum() < 10:
            continue
        chunk = slice(t-600, t+329)
        if not (np.isfinite(angle[chunk]).all() and np.abs(np.diff(z[chunk])).max() <= 5):
            continue
        cue = any(t-120 < s and e <= t for s, e in calls)
        actual = [u for u in onsets if 0 < u-t <= 120]
        seen.update(actual)
        counts += [1, int(cue), int(bool(actual)), int(cue and bool(actual))]
    if onsets:
        print(tag, 'starts, within scored windows', len(onsets), len(seen))
        for u in set(onsets)-seen:
            markers = [t for t in range(600, len(z)-328, 60) if 0 < u-t <= 120]
            print('not represented', u, 'candidate shallow seconds / 15',
                  [int((z[t-14:t+1] <= 2).sum()) for t in markers])
print(counts)
