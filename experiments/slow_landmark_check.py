"""Second pass by labelled runs of depth samples. Verify hashes with main script first."""
import csv
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import find_objects, label

base = Path(sys.argv[1])
starts = defaultdict(list)
with next((base/'S19A').glob('*retagged-maor-2025.csv')).open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if float(r['Focal'] or -1) == 0:
            starts[r['REC'][2:6]].append(float(r['TsTo']))
dives = []
for path in sorted((base/'S06').glob('sw*prh*.mat')):
    tag = path.name[5:9]
    d = loadmat(path, variable_names=['p', 'fs'], squeeze_me=True)
    p = np.nan_to_num(d['p'])
    for (run,) in find_objects(label(p > 10)[0]):
        if not run.start or run.stop >= len(p) or p[run].max() <= 30:
            continue
        elapsed = np.flatnonzero(p[run] > 30)[0]/d['fs']
        if elapsed >= 4:
            begin = run.start/d['fs']
            flag = any(0 <= t-begin < elapsed for t in starts[tag])
            dives.append((tag, 20/elapsed, p[run].max(), flag))
limit = np.quantile([v for _, v, d, _ in dives if d > 300], .05)
for flag in (False, True):
    rows = [(k, d < 150) for k, v, d, x in dives if v < limit and starts[k] and x == flag]
    print(flag, len(rows), sum(int(b) for k, b in rows), sorted({k for k, b in rows}))
