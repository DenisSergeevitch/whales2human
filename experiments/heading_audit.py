"""How often does replacing a 3D turn by projected heading reverse a winner?"""
import argparse
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import file_digest
from itertools import accumulate
from math import ceil
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recipient_turn import RELEASE, ridge

TABLE = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DEV = ('114b', '119b', '078a', '085a', '090b')
LATER = ('091a', '097a', '100b', '133a', '134a')
SHIFTS = (0, -30, 30)


def verify(path, sha):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != sha:
            raise ValueError(f'Wrong input version: {path.name}')


def load(root, tag):
    year = '14' if tag in DEV[:2] else '16' if tag in LATER[-2:] else '15'
    fs = F(25, 2) if tag == '134a' else F(10)
    name = f'S06/sw{year}_{tag}prh{ceil(fs)}.mat'
    versions = {}
    for source in ('inputs.sha256', 'recipient-pace.sha256'):
        for line in Path(__file__).with_name(source).read_text().splitlines():
            digest, file = line.split()
            versions[file] = digest
    verify(root / name, versions[name])
    keys = ['head', 'pitch', 'p']
    data = loadmat(root / name, variable_names=['fs', *keys], squeeze_me=True)
    if data['fs'] != fs:
        raise ValueError('Unexpected rate')
    stop = min(len(data['p']) - int(60*fs), int((RELEASE.get(tag, 10**7)-30)*fs))
    return fs, np.column_stack([data[k][:stop] for k in keys]).astype(float)


def turn(u, v):
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(u, v)), u @ v))


def segment(sensor, t, counts):
    fs, data = sensor
    if t < 21 or int((t+10)*fs) >= len(data):
        return None
    body, compass = {}, {}
    for delta in (-20, -10, -2, 0, 10):
        stop = int((t+delta)*fs)+1
        start = int((t+delta-1)*fs)+1
        h, p, d = data[start:stop].T
        if not np.isfinite([h, p, d]).all():
            return None
        v = np.array([np.cos(p)*np.cos(h), np.cos(p)*np.sin(h), np.sin(p)]).mean(axis=1)
        if np.hypot(*v[:2]) < 1e-10:
            return None
        body[delta] = v / np.linalg.norm(v)
        compass[delta] = np.array([v[0], v[1], 0.]) / np.hypot(*v[:2])
    i = int(t*fs)
    p, depth = data[i, 1:]
    extra = [p, abs(p), np.log1p(max(0, depth)),
             (depth-data[i-int(10*fs), 2])/10, *counts]
    vectors = []
    for axis in (body, compass):
        history = [turn(axis[a], axis[b]) for a, b in [(-10, 0), (-20, -10), (-2, 0)]]
        vectors.append((history+extra, turn(axis[0], axis[10])))
    return vectors, abs(np.degrees(np.arcsin(np.clip(body[0][2], -1, 1))))


@dataclass
class Case:
    tag: str
    line: int
    slow: bool
    panels: dict


def select(table, root, tags):
    calls = defaultdict(list)
    with table.open(newline='') as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r['Tag'][2:]
            n = int(r['nClicks'])
            if tag in tags:
                gaps = [F(r[f'ICI{k}']) for k in range(1, min(n, 41))]
                times = list(accumulate(gaps, initial=F(r['TsTo'])))
                calls[tag].append((i, r, times))
    events = []
    for tag in tags:
        sensor = load(root, tag)
        marks = sorted(t for _, _, times in calls[tag] for t in times)
        flow = Counter(rows=len(calls[tag]), clicks=len(marks))
        candidates = []
        excerpts = set()
        for i, r, ts in calls[tag]:
            if r['Whale'] == '1' or r['Focal'] != '0.0':
                flow['role'] += 1
            elif len(ts) < 5 or min(b-a for a, b in zip(ts, ts[1:5])) < F(15, 1000):
                flow['prefix'] += 1
            elif bisect_right(marks, ts[4]) - bisect_left(marks, ts[0]-F(1, 10)) != 5:
                flow['competing'] += 1
            else:
                candidates.append((ts[4], ts[0], i, r['REC']))
        resume = 0
        for fifth, start, i, rec in sorted(candidates):
            activity = Counter(r['Focal'] for _, r, ts in calls[tag] if start-20 <= ts[0] < start)
            counts = [activity['1.0'], activity['0.0']]
            panels = {s: segment(sensor, fifth+s, counts) for s in SHIFTS}
            if None in panels.values():
                flow['coverage'] += 1
            elif fifth < resume:
                flow['spacing'] += 1
            else:
                events.append(Case(tag, i, fifth-start >= F(1, 2), panels))
                resume = fifth+10
                flow['selected'] += 1
                excerpts.add(rec)
        print('selection', tag, dict(flow), 'REC', len(excerpts))
    return events


def composition(rows, reference):
    """Post-score checks on fixed winners. Columns are indicators."""
    x = np.vstack(rows)
    print('audit totals', *map(int, x.sum(axis=0)))
    rates = [x[x[:, 0] == i, 1].mean() for i in (0, 1)]
    mix = x[:, 0].mean()
    print('pooled steep fraction, switch rate below and above threshold',
          *(f'{v:.6f}' for v in [mix, *rates]))
    if reference:
        (r0, r1), old = reference
        print('standardized dev at later mix, later at dev mix',
              f'{(1-mix)*r0+mix*r1:.6f}', f'{(1-old)*rates[0]+old*rates[1]:.6f}')
    return rates, mix


def score(events, later, shift, details, reference):
    tags = np.array([e.tag for e in events])
    slow = np.array([e.slow for e in events])
    tilt = np.array([e.panels[shift][1] for e in events])
    steep = tilt >= 60
    X, Y = [], []
    for method in (0, 1):
        x, y = zip(*(e.panels[shift][0][method] for e in events))
        X.append(np.array(x))
        Y.append(np.array(y))
    summary, rows = [], []
    for tag in (LATER if later else DEV):
        train = np.isin(tags, DEV) & (tags != tag)
        test = tags == tag
        if not test.any():
            print('no cases', tag)
            continue
        predictions = []
        for x, y in zip(X, Y):
            pair = [ridge(z[train], y[train], z[test])[0] for z in (x, np.c_[x, slow])]
            predictions.append(np.array(pair).T)
        pred, refit = predictions
        axis, heading = (v[test] for v in Y)
        err = [abs(p-y[:, None]) for p, y in [(pred, axis), (pred, heading), (refit, heading)]]
        ab, ah, hh = (a[:, 0]-a[:, 1] for a in err)
        changed = ab*ah < 0
        large = (heading >= 45) & (axis <= 15)
        columns = np.c_[changed, changed & steep[test], large, ab*hh < 0, *err]
        summary.append(columns.mean(axis=0))
        if shift == 0:
            mid = pred.mean(axis=1)
            robust = ((abs(mid-axis) >= 1) & (abs(mid-heading) >= 1) & (abs(pred[:, 0]-pred[:, 1]) >= 1))
            rows.append(np.c_[steep[test], changed, changed & steep[test], ab > 0,
                              changed & (ah > 0), changed & (ah < 0), changed & robust,
                              large & changed])
            print('audit', tag, 'to cue, to history, robust', *map(int, rows[-1].sum(axis=0)[4:7]))
        print('date', shift, tag, len(pred), sum(slow[test]), sum(steep[test]),
              sum(large), sum(large & steep[test]), sum(changed), sum(changed & steep[test]),
              sum(ab*hh < 0), sum(ab == 0), sum(ah == 0), sum(hh == 0),
              *(f'{x:.5f}' for x in summary[-1][4:]))
        if details:
            for j, data in zip(np.flatnonzero(test), np.c_[tilt[test], axis, heading, pred, refit]):
                print('row', shift, tag, events[j].line, int(slow[j]), *(f'{x:.8f}' for x in data))
    if rows:
        result = composition(rows, reference)
        for j in [6, 8]:
            print('date switches', 'target' if j == 6 else 'refit',
                  sum((v[4]-v[5])*(v[j]-v[j+1]) < 0 for v in summary))
    if summary:
        m = np.mean(summary, axis=0)
        print('later' if later else 'dev', shift, *(f'{v:.6f}' for v in m),
              'steep share', f'{m[1]/m[0]:.6f}' if m[0] else 'undefined')
    if len(summary) > 1:
        omit = [np.mean(summary[:j]+summary[j+1:], axis=0) for j in range(len(summary))]
        for k, v in [('switch', [a[0] for a in omit]),
                     ('share', [a[1]/a[0] for a in omit if a[0]])]:
            print('omit', shift, k, (float(min(v)), float(max(v))) if v else 'undefined')

    return result if rows else None


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('csv', type=Path)
    ap.add_argument('root', type=Path)
    ap.add_argument('--details', action='store_true')
    ap.add_argument('--later', action='store_true')
    args = ap.parse_args()
    verify(args.csv, TABLE)
    events = select(args.csv, args.root, DEV)
    reference = None
    for panel in ([False, True] if args.later else [False]):
        if panel:
            events += select(args.csv, args.root, LATER)
        for shift in SHIFTS:
            rates = score(events, panel, shift, args.details, reference)
            if shift == 0:
                reference = rates
