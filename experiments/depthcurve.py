"""Does a handover predict more vertical travel against body tilt?"""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import file_digest
from math import ceil
from itertools import accumulate
from pathlib import Path

import numpy as np
from scipy.io import loadmat

TABLE = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DEV = ('114b', '119b', '078a', '085a', '090b')
LATER = ('091a', '097a', '100b', '133a', '134a')
RELEASE = {'114b': 23390, '119b': 31620, '078a': 35600, '085a': 34260, '090b': 32485}


# T-207 dual-credit audit (including the five additional pairs).
DISPUTED = {*range(7284, 7289), *range(7452, 7455), *range(7564, 7570),
            *range(8533, 8545), *range(8566, 8574), *range(8610, 8627)}


def verify(path, sha):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != sha:
            raise ValueError(f'Wrong input version: {path.name}')


def motion(root, tag):
    year = '14' if tag in DEV[:2] else '16' if tag in LATER[-2:] else '15'
    rate = Fraction(25, 2) if tag == '134a' else Fraction(10)
    name = f'S06/sw{year}_{tag}prh{ceil(rate)}.mat'
    versions = {}
    for source in ('inputs.sha256', 'recipient-pace.sha256'):
        for line in Path(__file__).with_name(source).read_text().splitlines():
            digest, file = line.split()
            versions[file] = digest
    verify(root / name, versions[name])
    data = loadmat(root / name, variable_names=['fs', 'p', 'pitch'], squeeze_me=True)
    if data['fs'] != rate:
        raise ValueError('Unexpected rate')
    stop = len(data['p']) - int(60*rate)
    if tag in RELEASE:
        stop = min(stop, int((RELEASE[tag]-30)*rate))
    return rate, np.rad2deg(data['pitch'][:stop].astype(float)), data['p'][:stop].astype(float)


def read(path):
    verify(path, TABLE)
    rows = defaultdict(list)
    with path.open(newline='') as handle:
        for line, r in enumerate(csv.DictReader(handle), 2):
            tag = r['Tag'][2:]
            if tag in DEV + LATER:
                own = r['Focal'] == '1.0'
                if own != (r['Whale'] == '1') or r['Focal'] not in ('0.0', '1.0'):
                    raise ValueError(f'Role mismatch at line {line}')
                r['disputed'] = int(r['codaNUM2018']) in DISPUTED
                rows[tag].append((Fraction(r['TsTo']), line, r))
    return {tag: sorted(calls) for tag, calls in rows.items()}


H = 8


def cue_at(t, r, calls):
    prior = [(s, i, v) for s, i, v in calls if s < t and v['REC'] == r['REC']]
    if not prior:
        return 'no_previous'
    last, _, prev = prior[-1]
    if sum(s == last for s, _, v in prior) != 1 or t-last > 8:
        return 'late_or_tied'
    if prev['disputed']:
        return 'disputed'
    return t, prev['Focal'] == '1.0', [float(t-last)]


def measure(p, pitch, i, alt):
    steps = np.diff(p[i:i+H+1])
    end_pitch = pitch[i+1:i+H+1]
    use = steps * end_pitch > 0
    if alt:
        use &= (np.abs(steps) >= .05) & (np.abs(end_pitch) >= 10)
    return np.abs(steps[use]).sum()


@dataclass
class Case:
    time: Fraction
    line: int
    rec: str
    history: list
    cue: int
    y: float
    busy: bool


def cases(tag, calls, sensor, mode):
    fs, pitch, depth = sensor
    out, counts = [], Counter(rows=len(calls), clicks=sum(int(r['nClicks']) for _, _, r in calls))
    # Other annotated clicks are a stricter sensitivity screen than other starts.
    clicks = []
    for t, line, r in calls:
        gaps = (Fraction(r[f'ICI{j}'] or 0) for j in range(1, min(int(r['nClicks']), 41)))
        clicks.extend((x, line) for x in accumulate(gaps, initial=t))
    for t, line, r in calls:
        if r['Focal'] != '0.0':
            counts['wearer'] += 1
            continue
        opening = cue_at(t, r, calls)
        if isinstance(opening, str):
            counts[opening] += 1
            continue
        decision, cue, extra = opening
        begin = t-Fraction(1, 10)
        if any(i != line and begin <= s <= decision for s, i, _ in calls):
            counts['other_start'] += 1
            continue
        busy = any(i != line and begin <= s <= decision for s, i in clicks)
        if mode == 'clean' and busy:
            counts['other_click'] += 1
            continue
        zero = decision - (24 if mode == 'before' else 0)
        # Median over [zero+j-1, zero+j) for j=-12,...,H.
        edges = [ceil(fs*(zero+j)) for j in range(-13, H+1)]
        if edges[0] < 1 or edges[-1] > len(depth):
            counts['coverage'] += 1
            continue
        if any(not np.isfinite(a[edges[0]:edges[-1]]).all() for a in (depth, pitch)):
            counts['missing'] += 1
            continue
        p, q = [np.array([np.median(a[l:u]) for l, u in zip(edges, edges[1:])])
                for a in (depth, pitch)]
        alt = mode == 'alternate'
        old = measure(p, q, 12-H, alt)
        y = measure(p, q, 12, alt)
        history = [old]
        for series in (p, q):
            history.extend([series[12], series[12]-series[11], series[12]-series[8],
                            np.abs(np.diff(series[8:13])).sum()])
        activity = Counter(v['Focal'] for s, _, v in calls if t-12 <= s < t and not v['disputed'])
        history.extend([activity['1.0'], activity['0.0'], *extra])
        out.append(Case(decision, line, r['REC'], history, int(cue), y, busy))
    keep = []
    for event in sorted(out, key=lambda e: (e.time, e.line)):
        if mode == 'thin' and keep and event.time < keep[-1].time+H:
            continue
        keep.append(event)
    if mode == 'main':
        counts.update(eligible=len(out), busy=sum(e.busy for e in out),
                      segments=len({e.rec for e in out}))
        return keep, counts
    return keep, None


def design(events, shift):
    x = np.array([e.history for e in events])
    if shift is not None:
        x = np.column_stack((x, np.roll([e.cue for e in events], shift)))
    return x, np.array([e.y for e in events])


def predict(train, test, shift):
    parts, values = zip(*(design(events, shift) for events in train))
    x, y = np.vstack(parts), np.concatenate(values)
    new, _ = design(test, shift)
    centre, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale < 1e-12] = 1
    x = (x-centre)/scale
    w = np.linalg.solve(x.T@x + 10*np.eye(x.shape[1]), x.T@(y-y.mean()))
    forecast = y.mean() + ((new-centre)/scale)@w
    return forecast, w[-1]


def score(data, mode, tags, details):
    results = []
    for tag in tags:
        test = data[tag]
        if not test:
            continue
        train = [data[k] for k in DEV if k != tag and data[k]]
        predictions, slopes = zip(*(predict(train, test, s) for s in (None, 0, 1, -1)))
        old = np.array([e.history[0] for e in test])
        y = np.array([e.y for e in test])
        loss = np.square(np.vstack([old, *predictions])-y)
        results.append(loss.mean(axis=1))
        if mode == 'main':
            print('date', tag, len(y), sum(e.cue for e in test), f'{slopes[1]:.7f}',
                  *(f'{z:.8f}' for z in results[-1]), int(sum(loss[2] < loss[1])))
            if details:
                for event, values in zip(test, np.vstack(predictions).T):
                    print('case', tag, event.line, event.cue,
                          *(f'{v:.11f}' for v in [event.history[0], event.y, *values]))
    losses = np.array(results)
    def gain(a):
        return 100*(1-a[:, 2].mean()/a[:, 1].mean())
    omit = [gain(np.delete(losses, i, axis=0)) for i in range(len(results))]
    print(mode, sum(len(data[t]) for t in tags), len(results),
          *(f'{x:.8f}' for x in losses.mean(axis=0)),
          *(f'{v:.4f}' for v in (gain(losses), min(omit), max(omit))))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('table', type=Path)
    ap.add_argument('root', type=Path)
    ap.add_argument('--details', action='store_true')
    args = ap.parse_args()
    rows = read(args.table)
    data = defaultdict(dict)
    print('MSE order: persistence, history, cue, previous cue, next cue')
    for tags in (DEV, LATER):
        count = Counter()
        for tag in tags:
            sensor = motion(args.root, tag)
            for mode in ('main', 'before', 'alternate', 'thin', 'clean'):
                data[mode][tag], c = cases(tag, rows[tag], sensor, mode)
                if c:
                    count.update(c)
        print('selection', dict(count))
        for mode in data:
            score(data[mode], mode, tags, args.details)


if __name__ == '__main__':
    main()
