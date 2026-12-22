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


def labels(path):
    out = defaultdict(list)
    excluded = Counter()
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            key = row['REC'][2:6]
            if not row['Focal'] or float(row['Focal']) not in (0, 1):
                excluded[key] += 1
                continue
            t = float(row['TsTo'])
            out[key].append((t, t+float(row['Duration']), int(float(row['Focal']))))
    print('unassigned', sum(excluded.values()), dict(excluded))
    return out


def starts(z, angle):
    # The window at s uses seconds s-30 through s+29, for outcomes only.
    pitch = np.full(len(z), np.nan)
    pitch[30:len(z)-29] = np.median(np.lib.stride_tricks.sliding_window_view(angle, 60), axis=1)
    ok = (z > 2) & (z < 40) & (np.abs(pitch) > 50)
    edges = np.diff(np.r_[0, ok, 0])
    a, b = np.where(edges == 1)[0], np.where(edges == -1)[0]
    return a[b-a >= 180]


def valid(z, angle):
    return np.isfinite(z).all() and np.isfinite(angle).all() and np.max(np.abs(np.diff(z))) <= 5


def cases(tag, z, angle, events):
    active = (z > 2) & (z < 40) & (np.abs(angle) > 50)
    truth, counts = starts(z, angle), Counter()
    for t in range(600, len(z), 60):
        if not valid(z[t-600:t+1], angle[t-600:t+1]):
            counts['history'] += 1
            continue
        if z[t] > 2 or (z[t-14:t+1] <= 2).sum() < 10:
            counts['deep'] += 1
            continue
        calls = Counter(f for s, end, f in events if s > t-120 and end <= t)
        cue = int(calls[0] > 0)
        x = [z[t]/2, (z[t]-z[t-15])/2, np.abs(angle[t-14:t+1]).mean()/30,
             np.mean(z[t-599:t+1] < 2), active[t-599:t+1].mean(), calls[1]/5]
        if t+328 >= len(z) or not valid(z[t:t+329], angle[t:t+329]):
            counts['censor', cue] += 1
            continue
        y = int(((truth > t) & (truth <= t+120)).any())
        counts['scored'] += 1
        yield tag, t, x, cue, y
    print(tag, dict(counts))


def forecast(rows):
    bytag = defaultdict(list)
    for date in sorted({k[:8] for k, *_ in rows}):
        train = [r for r in rows if r[0][:8] != date]
        tx = np.array([r[2] for r in train])
        rate = np.array([r[3:] for r in train], float)
        for tag, t, x, cue, y in rows:
            if tag[:8] != date:
                continue
            ix = np.argsort(((tx-x)**2).sum(1), kind='stable')[:30]
            freq, p = rate[ix].mean(0)
            q0, q1 = np.clip(p-.1*(np.arange(2)-freq), 0, 1)
            q = q1 if cue else q0
            bytag[tag].append((cue, y, p, q, q0, q1))
            if '--rows' in sys.argv:
                print('case', tag, t, cue, y, p, q, (q-y)**2)
    return bytag


def report(group):
    dates = defaultdict(list)
    for tag, block in group.items():
        f, y, p, q, u, v = np.array(block).T
        mix = (sum(f)-f)/(len(f)-1) if len(f) > 1 else f
        rotated = mix*(v-y)**2+(1-mix)*(u-y)**2
        if 0 < sum(f) < len(f) and sum(y) > 0:
            print('mixed tag', tag, len(f), sum(f), sum(y), f@y, ((p-y)**2-(q-y)**2).mean())
        dates[tag[:8]].extend(zip(f, y, f*y, (p-y)**2, (q-y)**2, rotated, (q >= .5) != y))
    losses, counts, mixed = [], [], 0
    for date, rows in dates.items():
        a = np.array(rows)
        counts.append([len(rows), *a[:, :3].sum(0), sum(a[:, 6])])
        losses.append(a[:, 3:6].mean(0))
        mixed += int(0 < counts[-1][1] < len(rows) and counts[-1][2] > 0)
        print('date', date, *map(int, counts[-1]), losses[-1])
    print('n cues starts both misses, mixed', np.sum(counts, axis=0), mixed)
    print('history cue rotation', np.mean(losses, axis=0))
    gains = np.array(losses)[:, [0, 2]]-np.array(losses)[:, [1]]
    loo = (gains.sum(0)-gains)/(len(gains)-1)
    print('drop one scoring day, fixed fits', loo.min(0), loo.max(0))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    bounds, versions = inventory(root)
    for f, sha in versions.items():
        checked(root/f, sha)
    events = labels(root/next(f for f in versions if f.endswith('.csv')))
    records = []
    for name in sorted(versions):
        if not name.endswith('.mat'):
            continue
        tag = Path(name).name[:9]
        e = events[tag[5:]]
        if not any(f == 0 for _, _, f in e):
            print('no nonfocal', tag)
            continue
        z, angle = samples(root, name, versions[name], bounds[tag])
        records.extend(cases(tag, z, angle, e))
    report(forecast(records))
