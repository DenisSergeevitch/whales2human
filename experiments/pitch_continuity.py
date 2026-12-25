"""Does second-click placement predict reduced pitch continuity? No downloads."""
import argparse
import csv
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction
from hashlib import file_digest
from math import ceil
from pathlib import Path

import numpy as np
from scipy.io import loadmat

TABLE = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DEV = ('114b', '119b', '078a', '085a', '090b')
LATER = ('091a', '097a', '100b', '133a', '134a')
RELEASE = {'114b': 23390, '119b': 31620, '078a': 35600, '085a': 34260, '090b': 32485}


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


def residual(y):
    t = np.arange(len(y)) - (len(y)-1)/2
    return y - y.mean() - t * ((y @ t) / (t @ t))


def window(sensor, onset):
    fs, pitch, depth = sensor
    lo, zero, decision, end = [ceil((onset+shift)*fs) for shift in (-12, 0, 1, 6)]
    if lo < 0 or end > len(pitch):
        return 'coverage'
    y = pitch[lo:end]
    if not np.isfinite(y).all() or not np.isfinite(depth[lo:zero]).all():
        return 'missing'
    n, k = zero-lo, decision-lo
    t = np.arange(lo, end)/float(fs) - float(onset)
    pre = residual(y[:n])
    if pre @ pre < 1e-12:
        return 'flat'
    # Fit only earlier pitch. The trend is a nuisance parameter.
    best = None
    for hz in np.arange(15, 46)/100:
        phase = 2*np.pi*hz*t
        design = np.column_stack([np.ones(len(t)), t, np.sin(phase), np.cos(phase)])
        beta = np.linalg.lstsq(design[:n], y[:n], rcond=None)[0]
        wave = design @ beta
        diff = wave[:n] - y[:n]
        if best is None or diff @ diff < best[0]:
            best = diff @ diff, hz, beta, wave
    loss, hz, (_, slope, sine, cosine), wave = best
    amplitude = np.hypot(sine, cosine)
    quality = 1 - loss/(pre @ pre)
    if amplitude < .5 or quality < .4:
        return 'weak'
    obs, pred = residual(y[k:]), residual(wave[k:])
    norm = np.linalg.norm(obs) * np.linalg.norm(pred)
    if norm < 1e-12:
        return 'flat'
    target = 1 - (obs @ pred) / norm
    rms = np.sqrt(np.mean((wave[n:k] - y[n:k])**2))
    return [hz, amplitude, quality, slope, sine, cosine, y[n-1],
            depth[zero-1], depth[zero-1]-depth[zero-1-int(fs*4)], rms], target


@dataclass(frozen=True)
class Case:
    tag: str
    name: str
    line: int
    start: Fraction
    history: list
    cue: float
    target: float


def select(root, tags, rows):
    found = defaultdict(list)
    counts = {shift: Counter() for shift in (0, -20)}
    for tag in tags:
        sensor = motion(root, tag)
        calls = sorted(rows[tag])
        for t, line, r in calls:
            for c in counts.values():
                c['rows'] += 1
                c['clicks'] += int(r['nClicks'])
            a, b = Fraction(r['ICI1']), Fraction(r['ICI2'])
            if r['Focal'] != '0.0' or r['Whale'] == '1':
                skip = 'role'
            elif int(r['nClicks']) < 3 or min(a, b) <= 0 or a+b > 1:
                skip = 'prefix'
            elif any(i != line and t <= s <= t+a+b for s, i, _ in calls):
                skip = 'collision'
            else:
                skip = None
            for shift, c in counts.items():
                result = skip or window(sensor, t+shift)
                if isinstance(result, str):
                    c[result] += 1
                    continue
                history, target = result
                prior = Counter(v['Focal'] for s, _, v in calls if t-12 <= s < t)
                history.extend([prior['1.0'], prior['0.0'], float(a+b)])
                found[shift].append(Case(tag, r['Name'], line, t, history,
                                         float(abs(a-b)/(a+b)), target))
                c['included'] += 1
    for shift, c in counts.items():
        print('flow', tags[0], shift, dict(c))
    return found


def isolated(cases, rows):
    """Post-score check for other listed clicks around the opening."""
    markers = {}
    for tag in {c.tag for c in cases}:
        marks = []
        for t, line, row in rows[tag]:
            marks.append((t, line))
            for j in range(1, min(int(row['nClicks']), 41)):
                t += Fraction(row[f'ICI{j}'])
                marks.append((t, line))
        markers[tag] = sorted(marks)
    kept = []
    for c in cases:
        marks = markers[c.tag]
        lo = bisect_left(marks, (c.start-Fraction(1, 10),))
        hi = bisect_left(marks, (c.start+1, float('inf')))
        if all(line == c.line for t, line in marks[lo:hi]):
            kept.append(c)
    return kept


def variant(cases, mode):
    result = []
    for tag in DEV+LATER:
        part = [c for c in cases if c.tag == tag]
        for i, c in enumerate(part):
            if mode == 'disjoint' and result and tag == result[-1].tag:
                if c.start-result[-1].start < 18:
                    continue
            result.append(replace(c, cue=part[i-1].cue) if mode == 'rotate' else c)
    return result


def fit(train, test, augmented):
    def design(part):
        return np.array([c.history + ([c.cue] if augmented else []) for c in part])
    x = design(train)
    mean, sd = x.mean(axis=0), x.std(axis=0)
    scale = np.divide(1., sd, out=np.zeros_like(sd), where=np.ptp(x, axis=0) > 0)
    x = (x-mean)*scale
    y = np.array([c.target for c in train])
    beta = np.linalg.solve(x.T@x + np.eye(x.shape[1]), x.T@(y-y.mean()))
    return np.clip(y.mean()+((design(test)-mean)*scale)@beta, 0, 2), beta[-1]


def evaluate(train, test, mode, later, details):
    losses, constants = [], []
    for tag in (LATER if later else DEV):
        held = [c for c in test if c.tag == tag]
        if not held:
            print(mode, tag, 'no cases')
            continue
        pool = [c for c in train if c.tag != tag]
        if mode == 'name':
            pool = [c for c in pool if c.name != held[0].name]
        if not pool:
            print(mode, tag, 'no training')
            continue
        base, _ = fit(pool, held, False)
        add, slope = fit(pool, held, True)
        if mode != 'free' and slope <= 0:
            add = base
        y = np.array([c.target for c in held])
        errors = np.column_stack([(base-y)**2, (add-y)**2])
        losses.append(errors.mean(axis=0))
        constants.append(np.mean((y - np.mean([c.target for c in pool]))**2))
        if details:
            for c, u, v in zip(held, base, add):
                print('row', mode, tag, c.line, *[f'{z:.9f}' for z in
                      [*c.history, c.cue, c.target, u, v]])
        print(mode, tag, len(held), len(pool), f'{slope:.6f}',
              *(f'{x:.6f}' for x in losses[-1]), 'better', sum(errors[:, 1] < errors[:, 0]))
    if not losses:
        return
    if mode == 'main':
        print('training-mean check', f'{np.mean(constants):.6f}')
    base, add = np.mean(losses, axis=0)
    print(mode, 'later' if later else 'dev', 'mean', f'{base:.6f}', f'{add:.6f}',
          'gain', f'{100*(1-add/base):.4f}%', 'wins', sum(a<b for b, a in losses))
    if len(losses) > 1:
        omit = [np.mean(losses[:i]+losses[i+1:], axis=0) for i in range(len(losses))]
        gains = [100*(1-a/b) for b, a in omit]
        print(mode, 'omit %', f'{min(gains):.4f}', f'{max(gains):.4f}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('root', type=Path)
    parser.add_argument('--later', action='store_true')
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    verify(args.csv, TABLE)
    rows = defaultdict(list)
    with args.csv.open(newline='') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            rows[row['Tag'][2:]].append((Fraction(row['TsTo']), i, row))
    train = select(args.root, DEV, rows)
    for later in ([False, True] if args.later else [False]):
        test = select(args.root, LATER, rows) if later else train
        selected = {c.line for c in test[0]}
        calls = [r for tag in rows for _, i, r in rows[tag] if i in selected]
        print('primary REC labels', len({r['REC'] for r in calls}),
              'reported clicks', sum(int(r['nClicks']) for r in calls))
        for mode in ('main', 'rotate', 'prior', 'disjoint', 'name'):
            shift = -20 if mode == 'prior' else 0
            evaluate(variant(train[shift], mode), variant(test[shift], mode),
                     mode, later, args.details)
        evaluate(train[0], test[0], 'free', later, args.details)
        evaluate(isolated(train[0], rows), isolated(test[0], rows),
                 'isolated', later, args.details)
