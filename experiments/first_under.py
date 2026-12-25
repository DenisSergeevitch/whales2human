import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat


def checked(path, expected):
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != expected:
            raise ValueError(f'Check version of {path.name}')


def inventory(root):
    mask = root/'deployments.csv'
    checked(mask, 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee')
    with mask.open() as f:
        bounds = {r['tag']: (int(r['on_whale_s']), int(r['off_whale_s'])) for r in csv.DictReader(f)}
    manifest = Path(__file__).with_name('called-off-dives.sha256')
    return bounds, {name: sha for sha, name in map(str.split, manifest.read_text().splitlines())}


def samples(root, name, sha, bounds):
    checked(root/name, sha)
    mat = loadmat(root/name, variable_names=['p', 'pitch', 'fs'])
    fs = float(mat['fs'].item())
    n = len(mat['p'].ravel())
    lo, hi = bounds
    ix = np.rint(np.arange(min(int(n/fs), hi))*fs).astype(int)
    z = mat['p'].ravel()[ix].astype(float)
    angle = np.degrees(mat['pitch'].ravel()[ix].astype(float))
    z[:lo] = np.nan
    angle[:lo] = np.nan
    return z, angle


PAIRS = {'sw15_078': 1224.22, 'sw15_090': 1449.7, 'sw15_100': 2751}


def ok(z, t, horizon):
    if t < 60 or t+horizon >= len(z):
        return False
    part = z[t-60:t+horizon+1]
    return np.isfinite(part).all() and np.abs(np.diff(part)).max() <= 5


def compare(x, y, lag, tag, details):
    count, pairs = Counter(), []
    for i in np.flatnonzero((x[:-1] <= 2) & (x[1:] > 2))+1:
        if i < 15 or not (x[i-15:i] <= 2).all():
            count['brief'] += 1
            continue
        j = math.floor(i-lag)
        if not ok(x, i, 0) or not ok(y, j, 0):
            count['history'] += 1
            continue
        if y[j] > 2:
            count['already'] += 1
            continue
        if not ok(y, j, 30):
            count['censor'] += 1
            continue
        hit = (y[j+1:j+31] > 2).any()
        count['hit' if hit else 'miss'] += 1
        controls = []
        for dt in (-180, -120, -60, 60, 120, 180):
            k = j+dt
            if (ok(y, k, 30) and y[k] <= 2 and abs(y[k]-y[j]) <= 1
                    and (y[k] > y[k-5]) == (y[j] > y[j-5])):
                controls.append(int((y[k+1:k+31] > 2).any()))
        if controls:
            pairs.append((int(hit), sum(controls)/len(controls)))
        else:
            count['no control'] += 1
        if details:
            print('trial', tag, i, j, int(hit), controls)
    print(tag, dict(count))
    return pairs


if __name__ == '__main__':
    root = Path(sys.argv[1])
    bounds, versions = inventory(root)
    z = {Path(f).name[:9]: samples(root, f, sha, bounds[Path(f).name[:9]])[0]
         for f, sha in versions.items() if Path(f).name[:8] in PAIRS}
    for delta in [0, -5, 5]:
        print('clock', delta)
        gains = []
        for day, lag in PAIRS.items():
            ab, ba = day+'a', day+'b'
            show = '--rows' in sys.argv and delta == 0
            pairs = compare(z[ab], z[ba], lag+delta, ab, show)
            pairs += compare(z[ba], z[ab], -lag-delta, ba, show)
            if pairs:
                hit, control = np.sum(pairs, axis=0)
                gains.append((hit-control)/len(pairs))
                print(day, 'paired, hits, expected, difference', len(pairs), hit, control, gains[-1])
            else:
                print(day, 'no pairs')
        if len(gains) == 3:
            print('average', np.mean(gains), 'omit each', (np.sum(gains)-np.array(gains))/2)
