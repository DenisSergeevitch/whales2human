"""Check alignment of background changes between paired marks."""
import argparse
import subprocess
from collections import Counter, defaultdict
from hashlib import file_digest
from itertools import product
from pathlib import Path
from statistics import median

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent


def archive(root):
    calls, audio = {}, {}
    for line in (HERE / 'sensor-shape.sha256').read_text().splitlines():
        digest, name = line.split()
        path = root / 'S04' / name
        with path.open('rb') as f:
            if file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError(name)
        if path.suffix == '.flac':
            raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path),
                                           '-f', 's16le', '-'])
            audio[path.stem] = np.frombuffer(raw, '<i2').astype(float)
        else:
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            for i in range(1, sheet.nrows):
                marks = [round(t*60000) for t in sheet.row_values(i)[4:] if t != '']
                if not marks or any(b <= a for a, b in zip(marks, marks[1:])):
                    raise ValueError((name, i+1))
                calls[path.stem, i+1] = np.array(marks)
    assert len(audio) == 7
    return calls, audio


def links(calls):
    gaps = {k: np.diff(v) for k, v in calls.items() if len(v) >= 4}
    a = [k for k in gaps if k[0].startswith('sw140a')]
    b = [k for k in gaps if k[0].startswith('sw140b')]
    groups, deg = defaultdict(list), Counter()
    for x, y in product(a, b):
        if len(gaps[x]) == len(gaps[y]) and max(abs(gaps[y]-gaps[x])) <= 120:
            groups[x[0], y[0]].append((x, y, int(calls[y][0]-calls[x][0])))
            deg.update((x, y))
    print('rows, rows >=4, candidates', len(calls), len(gaps), sum(map(len, groups.values())))
    for key, pool in sorted(groups.items()):
        unique = [(x, y, lag) for x, y, lag in pool if deg[x] == deg[y] == 1]
        batch = []
        if len(unique) >= 4:
            for x, y, lag in unique:
                if abs(lag-median(v for u, _, v in unique if x != u)) <= 900:
                    batch.append((x, y))
        print('candidates unique kept', *key, len(pool), len(unique), len(batch))
        if batch:
            yield sorted(batch, key=lambda p: calls[p[0]][0])


def segment(x, i, margin, raw, calls, audio, marks):
    t, u = calls[x][i:i+2]
    start = t + margin*60
    stop = u - 30*60
    n = (stop-start)//120
    if n < 30:
        return None
    bins = audio[x[0]][start:start+n*120].reshape(n, 120)
    values = bins if raw else np.diff(bins, axis=1)
    return np.log1p(np.mean(values**2, axis=1)), start, marks[x[0]]


def compare(a, b, trim):
    if a is None or b is None:
        return None
    n = min(len(a[0]), len(b[0]))
    for _, t, marks in (a, b):
        if np.any((marks >= t-1200) & (marks <= t+n*120-1+1200)):
            return None
    x, y = a[0][:n], b[0][:n]
    scores = []
    for step in (0, -5, 5, -10, 10):
        z = np.roll(y, step)
        valid = np.ones(n, dtype=bool)
        if trim:
            k = (n+9)//10
            for seq in (x, z):
                valid[np.argsort(seq, kind='stable')[-k:]] = False
        if min(np.ptp(x[valid]), np.ptp(z[valid])) == 0:
            return None
        scores.append(np.corrcoef(x[valid], z[valid])[0, 1])
    return np.array([scores[0], np.mean(scores[1:])])


def analyze(batch, calls, audio, marks, label):
    if label == 'rotate':
        batch = [(v[0], w[1]) for v, w in zip(batch, batch[1:]+batch[:1])]
    rows, gaps = [], 0
    for x, y in batch:
        group = []
        for i in range(3):
            a, b = [segment(k, i, 50 if label == 'late' else 30, label == 'raw',
                            calls, audio, marks) for k in (x, y)]
            pair = compare(a, b, label == 'trim')
            if pair is not None:
                group.append(pair)
        if group:
            rows.append(np.mean(group, axis=0))
            gaps += len(group)
        if label == 'main':
            out = np.round(rows[-1], 5) if group else []
            print('pair', *x, *y, len(group), *out)
    if rows:
        zero, shifted = np.mean(rows, axis=0)
        print(label, len(rows), gaps, *np.round([zero, shifted, zero-shifted], 5))
    else:
        print(label, 0)


def rotations(batch, calls, audio, marks):
    for i in range(3):
        groups = []
        for x, y in batch:
            pair = [segment(k, i, 30, False, calls, audio, marks) for k in (x, y)]
            if any(not v or len(v[0]) < 30 for v in pair):
                continue
            if any(np.any((m >= t-1200) & (m <= t+4799)) for _, t, m in pair):
                continue
            groups.append([v[0][:30] for v in pair])
        n = len(groups)
        if n < 3:
            print('few', i+1, n)
            continue
        levels = np.array(groups)
        residual = levels-np.median(levels, axis=0)
        if np.any(np.ptp(residual, axis=2) == 0):
            print('constant', i+1, n)
            continue
        for label, data in [('original', levels), ('residual', residual)]:
            centered = data-data.mean(axis=2, keepdims=True)
            unit = centered/np.linalg.norm(centered, axis=2, keepdims=True)
            scores = [np.sum(unit[:, 0]*np.roll(unit[:, 1], -k, axis=0))/n
                      for k in range(n)]
            print(label, i+1, n, 'lead', round(float(scores[0]-max(scores[1:])), 5),
                  'scores', *np.round(scores, 5))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    calls, audio = archive(parser.parse_args().root)
    marks = {name: np.concatenate([v for k, v in calls.items() if k[0] == name])
             for name in audio}
    print('rows, gaps, zero shift, displaced average, difference')
    for batch in links(calls):
        for label in ('main', 'raw', 'trim', 'late', 'rotate'):
            analyze(batch, calls, audio, marks, label)
        rotations(batch, calls, audio, marks)


if __name__ == '__main__':
    main()
