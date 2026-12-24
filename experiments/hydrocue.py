"""Does uncertainty about the next click forecast a second whale’s movement?"""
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
    data = loadmat(root / name, variable_names=['fs', 'p', 'pitch', 'head', 'A'], squeeze_me=True)
    if data['fs'] != rate:
        raise ValueError('Unexpected rate')
    stop = len(data['p']) - int(60*rate)
    if tag in RELEASE:
        stop = min(stop, int((RELEASE[tag]-30)*rate))
    return rate, np.column_stack([data['p'], data['pitch'], data['head'], data['A']])[:stop].astype(float)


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


UPPER = [180, 1, 1]


def opening(t, r, calls):
    gaps = [Fraction(r[f'ICI{i}'] or 0) for i in (1, 2, 3)]
    if int(r['nClicks']) < 4 or min(gaps) <= 0 or sum(gaps) > Fraction(3, 2):
        return 'prefix'
    fourth = float(r['ICI4'] or 0)
    y = np.log(fourth) if int(r['nClicks']) >= 5 and fourth > 0 else np.nan
    return t+sum(gaps), y, np.log(list(map(float, gaps))).tolist()


def library(rows):
    # Acoustic library independent of sensor coverage and outcome selection.
    out = {}
    for tag in DEV:
        examples = []
        for t, _, r in rows[tag]:
            hit = opening(t, r, rows[tag])
            if r['Focal'] == '0.0' and not isinstance(hit, str) and np.isfinite(hit[1]):
                examples.append([*hit[2], hit[1]])
        out[tag] = np.array(examples)
    print('library', [len(out[tag]) for tag in DEV])
    return out


def columns(events, donors, tag, held):
    # Training queries exclude the outer test date AND their own date.
    bank = np.vstack([donors[k] for k in DEV if k not in (tag, held)])
    if len(bank) < 24:
        raise ValueError('Not enough neighbours')
    x = np.array([e.x for e in events])
    prefix = x[:, -3:]
    distance = np.linalg.norm(prefix[:, None, :]-bank[None, :, :3], axis=2)
    span = np.log(np.exp(prefix).sum(axis=1))
    simple = np.abs(span[:, None]-np.log(np.exp(bank[:, :3]).sum(axis=1)))
    def lookup(dist):
        idx = np.argsort(dist, axis=1, kind='stable')[:, :24]
        q = np.quantile(bank[idx, 3], [.1, .5, .9], axis=1)
        return q[2]-q[0], q[1]
    width, median = lookup(distance)
    x = np.column_stack([x, median, np.partition(distance, 23, axis=1)[:, 23], lookup(simple)[0]])
    return x, width, np.abs(np.array([e.mark for e in events])-median)


def outcomes(sensor, zero):
    fs, z = sensor
    # At each integer time use the previous half second of forward vectors.
    right = [ceil(fs*(zero+j)) for j in range(-8, 7)]
    left = [ceil(fs*(zero+j-Fraction(1, 2))) for j in range(-8, 7)]
    if left[0] < 1 or right[-1] > len(z) or not np.isfinite(z[left[0]:right[-1]]).all():
        return 'coverage'
    pitch, head = z[left[0]:right[-1], 1:3].T
    v = np.column_stack([np.cos(pitch)*np.cos(head), np.cos(pitch)*np.sin(head), np.sin(pitch)])
    axes = np.array([v[a-left[0]:b-left[0]].mean(axis=0) for a, b in zip(left, right)])
    length = np.linalg.norm(axes, axis=1)
    if min(length) < 1e-10:
        return 'undefined'
    axes /= length[:, None]
    def arc(dot):
        return np.arccos(np.clip(dot, -1, 1))
    result = []
    for i in (2, 8):
        start, back = axes[i], axes[i-2]
        angle = arc(start@back)
        if angle > np.pi-1e-10:
            return 'undefined'
        tangent = start*np.cos(angle)-back
        projected = start if angle < 1e-10 else (
            start*np.cos(3*angle) + tangent*np.sin(3*angle)/np.sin(angle))
        miss = np.rad2deg(arc(projected@axes[i+6]))
        a = z[right[i]:right[i+6], 3:6]
        changes = np.linalg.norm(np.diff(a, axis=0), axis=1)
        split = right[i+3]-right[i]-1
        late = changes[split:].sum()/changes.sum() if changes.sum() else .5
        departures = arc(axes[i+1:i+7]@start)
        recovery = 1-departures[-1]/departures.max() if departures.max() else 0.
        result.append([miss, late, recovery])
    history = [np.rad2deg(arc(axes[8]@axes[6])), np.rad2deg(arc(axes[8]@axes[7])),
               arc((axes[3:9]*axes[2:8]).sum(axis=1)).sum(),
               np.linalg.norm(np.diff(z[right[2]:right[8], 3:6], axis=0), axis=1).sum()]
    return *result, history


@dataclass
class Case:
    line: int
    rec: str
    time: Fraction
    x: list
    mark: float
    y: list
    busy: bool


def select(calls, sensor):
    counts = Counter(rows=len(calls), clicks=sum(int(r['nClicks']) for _, _, r in calls))
    clicks = []
    for t, line, r in calls:
        gaps = (Fraction(r[f'ICI{j}'] or 0) for j in range(1, min(int(r['nClicks']), 41)))
        clicks.extend((x, line) for x in accumulate(gaps, initial=t))
    selected = defaultdict(list)
    for t, line, r in calls:
        if r['Focal'] != '0.0':
            counts['wearer'] += 1
            continue
        hit = opening(t, r, calls)
        if isinstance(hit, str):
            counts[hit] += 1
            continue
        decision, mark, extra = hit
        start = t-Fraction(1, 10)
        if any(i != line and start <= s <= decision for s, i, _ in calls):
            counts['other_start'] += 1
            continue
        busy = any(i != line and start <= s <= decision for s, i in clicks)
        past = Counter(v['Focal'] for s, _, v in calls if t-12 <= s < t and not v['disputed'])
        for mode, zero in [('main', decision), ('before', decision-24)]:
            result = outcomes(sensor, zero)
            if isinstance(result, str):
                counts[mode+'_'+result] += 1
                continue
            previous, target, features = result
            fs, z = sensor
            end = ceil(zero*fs)
            p, q = z[end-1, :2]
            change = z[end-1, :2]-z[ceil((zero-4)*fs)-1, :2]
            x = [*previous, *features, p, q, *change, past['1.0'], past['0.0'], *extra]
            selected[mode].append(Case(line, r['REC'], decision, x, mark, target, busy))
    for v in selected.values():
        v.sort(key=lambda e: (e.time, e.line))
    selected['clean'] = [e for e in selected['main'] if not e.busy]
    for e in selected['main']:
        if not selected['thin'] or e.time-selected['thin'][-1].time >= 6:
            selected['thin'].append(e)
    counts.update(used=len(selected['main']), segments=len({e.rec for e in selected['main']}))
    return selected, counts


def forecast(x, y, test):
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd < 1e-12] = 1
    a = (x-mu)/sd
    b = np.linalg.solve(a.T@a+10*np.eye(a.shape[1]), a.T@(y-y.mean(axis=0)))
    return np.clip(y.mean(axis=0)+((test-mu)/sd)@b, 0, UPPER), b[-1]


def display(values):
    return ' '.join(f'{v:.10f}' for v in values)


def review_width(tag, width, miss):
    # Post hoc descriptive checks. The forecast stays fixed during deletions.
    from scipy.stats import rankdata
    pearson = np.corrcoef(width, miss)[0, 1]
    rank = np.corrcoef(rankdata(width), rankdata(miss))[0, 1]
    weakest = min(np.corrcoef(np.delete(width, i), np.delete(miss, i))[0, 1]
                  for i in range(len(miss)))
    print('review', tag, len(miss), 'Pearson Spearman min-Pearson',
          display([pearson, rank, weakest]))


def score(events, donors, tags, mode, details):
    losses, counts = [], Counter()
    for tag in tags:
        test = events[tag]
        if not test:
            continue
        train = [k for k in DEV if k != tag and events[k]]
        parts, widths, rotated = [], [], []
        for k in train+[tag]:
            x, cue, diagnostic = columns(events[k], donors, k, tag)
            parts.append(x)
            widths.append(cue)
            rotated.append(np.roll(cue, 1))
        y = np.array([e.y for k in train for e in events[k]])
        new = np.array([e.y for e in test])
        x = np.vstack(parts[:-1])
        base, _ = forecast(x, y, parts[-1])
        def add(c):
            return forecast(np.column_stack((x, np.concatenate(c[:-1]))), y,
                            np.column_stack((parts[-1], c[-1])))
        pred, slope = add(widths)
        decoy, _ = add(rotated)
        forecasts = np.array([parts[-1][:, :3], base, pred, decoy])
        error = np.square(forecasts-new)
        losses.append(error.mean(axis=1))
        counts['n'] += len(test)
        if mode != 'main':
            continue
        print('date', tag, len(test), f'{widths[-1].mean():.6f}',
              'slopes', display(slope), 'mse', display(losses[-1].ravel()),
              'wins', *(error[2] < error[1]).sum(axis=0))
        if diagnostic is not None:
            keep = np.isfinite(diagnostic)
            review_width(tag, widths[-1][keep], diagnostic[keep])
            print('check', tag, sum(keep), f'{np.corrcoef(widths[-1][keep], diagnostic[keep])[0, 1]:.6f}')
        if details:
            for i, e in enumerate(test):
                print('case', tag, e.line, display([widths[-1][i], *e.y, *forecasts[:, i].ravel()]))
    costs = np.array(losses)
    def gains(arr):
        mean = arr.mean(axis=0)
        return 100*(1-mean[2]/mean[1])
    omit = np.array([gains(np.delete(costs, j, axis=0)) for j in range(len(costs))])
    for j, result in enumerate(costs.mean(axis=0).T):
        print(mode, 'H'+str(j+1), counts['n'], display(result),
              display([gains(costs)[j], omit[:, j].min(), omit[:, j].max()]))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('table', type=Path)
    ap.add_argument('root', type=Path)
    ap.add_argument('--details', action='store_true')
    args = ap.parse_args()
    rows = read(args.table)
    donors = library(rows)
    data = defaultdict(dict)
    print('loss order: prior history cue rotated')
    for tags in (DEV, LATER):
        totals = Counter()
        for tag in tags:
            found, counts = select(rows[tag], motion(args.root, tag))
            totals.update(counts)
            for mode in ('main', 'before', 'thin', 'clean'):
                data[mode][tag] = found[mode]
        print('selection', dict(totals))
        for mode in data:
            score(data[mode], donors, tags, mode, args.details)


if __name__ == '__main__':
    main()
