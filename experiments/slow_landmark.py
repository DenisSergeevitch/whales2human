"""Reconstruct #1398, then truncate the annotation window at 30 m."""
import csv
import hashlib
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat


def load(root):
    listing = Path(__file__).with_name('called-off-dives.sha256')
    calls, dives = defaultdict(list), []
    for line in listing.read_text().splitlines():
        sha, name = line.split()
        path = root/name
        with path.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != sha:
                raise ValueError(name)
        if name.endswith('.csv'):
            with path.open(encoding='utf-8-sig', newline='') as f:
                for i, row in enumerate(csv.DictReader(f), 2):
                    if row['Focal'] and float(row['Focal']) == 0:
                        calls[row['REC'][2:6]].append((float(row['TsTo']), float(row['Duration']), i))
            continue
        rec = loadmat(path, variable_names=['p', 'fs'])
        raw, fs = rec['p'].flatten().astype(float), rec['fs'].item()
        p = np.nan_to_num(raw)
        starts = np.where((p[:-1] <= 10) & (p[1:] > 10))[0]+1
        stops = np.where((p[:-1] > 10) & (p[1:] <= 10))[0]+1
        counts = [0]*4
        for a in starts:
            j = np.searchsorted(stops, a)
            if j == len(stops):
                counts[0] += 1
                continue
            b = stops[j]
            depth = p[a:b]
            if depth.max() <= 30:
                counts[1] += 1
                continue
            step = np.argmax(depth > 30)
            if step < 4*fs:
                counts[2] += 1
                continue
            counts[3] += 1
            far = np.argmax(depth > 150) if depth.max() > 150 else depth.argmax()
            x = raw[a-1:b+1]
            bad = not np.isfinite(x).all() or np.max(np.abs(np.diff(x))) > 5
            dives.append((path.name[:9], a/fs, (a+step)/fs, (a+far)/fs,
                          depth.max(), 20*fs/step, bad))
        print(path.name[:9], 'open shallow jump complete', *counts)
    return dives, calls


def score(rows, col):
    arms = [[int(r[1]) for r in rows if r[col] == group] for group in (False, True)]
    rates = [sum(a)/len(a) if a else None for a in arms]
    delta = rates[0]-rates[1] if None not in rates else None
    return [(sum(a), len(a)) for a in arms], delta


def run(dives, calls):
    cut = np.percentile([v for _, _, _, _, d, v, _ in dives if d > 300], 5)
    print('dives, speed limit', len(dives), cut)
    rows, slow = [], []
    for tag, start, cross, far, deep, v, bad in dives:
        if v >= cut:
            continue
        slow.append(deep < 150)
        events = calls.get(tag[5:])
        if not events:
            continue
        old = [i for t, _, i in events if start <= t < far]
        early = [i for t, _, i in events if start <= t < cross]
        full = [i for t, dur, i in events if start <= t < cross and t+dur <= cross]
        print('trial', tag, round(start, 1), round(v, 3), 'back', bool(deep < 150),
              'old, early, complete, flag', old, early, full, bool(bad))
        rows.append((tag, deep < 150, bool(old), bool(early), bool(full), bad))
    print('slow and returns', len(slow), sum(slow))
    for j in (2, 3, 4):
        print(('old', 'early', 'complete')[j-2], score(rows, j))
    print('unflagged', score([r for r in rows if not r[5]], 3))
    for day in sorted({r[0][:-1] for r in rows}):
        print('omit', day, score([r for r in rows if r[0][:-1] != day], 3))
    for tag in sorted({r[0] for r in rows}):
        print('within', tag, score([r for r in rows if r[0] == tag], 3))


if __name__ == '__main__':
    run(*load(Path(sys.argv[1])))
