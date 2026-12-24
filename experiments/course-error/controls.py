"""Post hoc recovery check. Run from repo root with the same input directory."""
from pathlib import Path
from hashlib import sha256
from itertools import product
import sys

import numpy as np
import soundfile as sf
import xlrd

root = Path(sys.argv[1]) / 'S04'
pins = {s.split()[1]: s.split()[0] for s in
        Path('experiments/sensor-shape.sha256').read_text().splitlines() if s.strip()}


def load(stem):
    xls, audio = (root / f'sw140{stem}.{ext}' for ext in ('xls', 'flac'))
    for f in (xls, audio):
        if sha256(f.read_bytes()).hexdigest() != pins[f.name]:
            raise ValueError(f.name)
    tab = xlrd.open_workbook(str(xls)).sheet_by_index(0)
    rows = []
    for r in range(1, tab.nrows):
        n, _, _, _, *times = tab.row_values(r)
        t = np.array([float(s) for s in times if s != ''])
        if len(t) == n and n >= 4 and np.all(np.diff(t) > 0):
            rows.append(t)
    x, sr = sf.read(audio)
    assert sr == 60000 and x.ndim == 1
    delta = abs(np.diff(x, prepend=x[0]))
    bins = np.pad(delta, (0, -len(x)%300)).reshape(-1, 300)
    idx = np.arange(len(bins))*300 + bins.argmax(axis=1)
    return rows, idx[delta[idx] >= 10*np.median(delta)]/sr


def recover(peaks, template, start):
    for anchor in peaks[abs(peaks-start) <= .002]:
        q = anchor + (template-template[0])
        if np.all(peaks.searchsorted(q-.002) < peaks.searchsorted(q+.002, 'right')):
            return True
    return False


for i, j, lag in [(15, 19, 1.19), (16, 21, -18.28)]:
    a, x = load(f'a_Coda_{i}')
    b, y = load(f'b_Coda_{j}')
    links = []
    for t, u in product(a, b):
        if (len(t) != len(u) or abs(u[0]-t[0]-lag) > .1 or
                max(abs(np.diff(u-t))) > .002):
            continue
        on_a = recover(x, t, t[0])
        links.append((len(t), on_a and recover(y, t, u[0]),
                      on_a and recover(y, t, u[0]+1)))
    lengths, found, shifted = zip(*links)
    print(i, j, 'links', len(links), 'length range', min(lengths), max(lengths),
          'both', sum(found), 'shifted', sum(shifted))
