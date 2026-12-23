"""Does another start still locate a wearer return after matching time and prior movement?"""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import file_digest
from math import ceil
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from bisect import bisect_left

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
    data = loadmat(root / name, variable_names=['fs', 'p', 'pitch', 'roll', 'A'], squeeze_me=True)
    if data['fs'] != rate:
        raise ValueError('Unexpected rate')
    stop = len(data['p']) - int(60*rate)
    if tag in RELEASE:
        stop = min(stop, int((RELEASE[tag]-30)*rate))
    return rate, np.column_stack([data['p'], data['pitch'], data['roll'], data['A']])[:stop].astype(float)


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


def ending(t, r):
    n = int(r['nClicks'])
    if n > 41:
        return None
    intervals = [Fraction(r[f'ICI{j}'] or 0) for j in range(1, n)]
    if n < 2 or min(intervals) <= 0:
        return None
    return t+sum(intervals)


@dataclass
class Wait:
    line: int
    rec: str
    start: Fraction
    length: Fraction


def intervals(calls):
    own, starts, ends = [], [], []
    for t, line, r in calls:
        if r['Focal'] == '1.0':
            own.append((t, line, r))
        else:
            starts.append(t)
            last = ending(t, r)
            if last is not None:
                ends.append(last)
    history = [[t for t, _, r in own if not r['disputed']], starts, sorted(ends)]
    counts = Counter(rows=len(calls), clicks=sum(int(r['nClicks']) for _, _, r in calls),
                     wearer=len(own), adjacent=max(len(own)-1, 0))
    waits = []
    for (t, _, a), (u, line, b) in zip(own, own[1:]):
        end = ending(t, a)
        if a['disputed'] or b['disputed']:
            counts['disputed'] += 1
        elif a['REC'] != b['REC']:
            counts['segment'] += 1
        elif end is None or not 0 < u-end <= 30:
            counts['duration'] += 1
        else:
            waits.append(Wait(line, a['REC'], end, u-end))
    counts.update(waits=len(waits), segments=len({w.rec for w in waits}))
    return sorted(waits, key=lambda w: w.length), history, counts


def audit_motion(sensor, t):
    fs, z = sensor
    out = []
    for lag in (Fraction(1, 5), Fraction(1, 2), 1, 0):
        a, b, c = [ceil(fs*(t-lag-j)) for j in (2, 1, 0)]
        def level(x):
            if lag:
                step = np.linalg.norm(np.diff(x, axis=0), axis=1)
            else:
                step = np.abs(np.diff(np.linalg.norm(x, axis=1)))
            return np.log(step.mean()+1e-10)
        old, new = level(z[a:b, 3:]), level(z[b:c, 3:])
        out.extend([old, old-new])
    return out


def features(sensor, t, history):
    fs, z = sensor
    def since(series, left, right=0):
        return bisect_left(series, t-right)-bisect_left(series, t-left)
    def changes(now):
        a, b, c, d = [ceil(fs*(now-j)) for j in (4, 2, 1, 0)]
        if a < 1 or d > len(z) or not np.isfinite(z[a-1:d]).all():
            return None
        p0, p1, p2 = z[[a-1, b-1, d-1], 0]
        bank = abs(np.angle(np.exp(1j*z[[b-1, d-1], 2])))
        def motion_level(samples):
            return np.log(1e-10+np.linalg.norm(np.diff(samples, axis=0), axis=1).mean())
        old, new = motion_level(z[b:c, 3:]), motion_level(z[c:d, 3:])
        baseline = [p2, z[d-1, 1], abs(p1-p0)/2, bank[0], old]
        return baseline, [(abs(p1-p0)-abs(p2-p1))/2, bank[0]-bank[1], old-new]
    live, past = changes(t), changes(t-8)
    if live is None or past is None:
        return None
    own, starts, ends = history
    context = [since(own, 12), since(starts, 12, 1), since(ends, 2), since(ends, 12, 2)]
    return [*context, *live[0], *live[1], int(since(starts, 1)>0),
            *past[1], int(since(starts, 9, 8)>0), int(since(starts, 1, Fraction(1, 5))>0), *audit_motion(sensor, t)]


def races(calls, sensor):
    waits, history, counts = intervals(calls)
    multiplicity = Counter(w.length for w in waits)
    data = []
    reuse = Counter()
    for i, w in enumerate(waits):
        if multiplicity[w.length] > 1:
            counts['tied'] += 1
            continue
        if i+1 == len(waits):
            counts['no_alternative'] += 1
            continue
        rows = [features(sensor, other.start+w.length, history) for other in waits[i:]]
        if any(v is None for v in rows):
            counts['missing'] += 1
            continue
        data.append((w.line, np.array(rows)))
        reuse.update(u.line for u in waits[i:])
    counts.update(races=len(data), comparisons=sum(reuse.values()), distinct=len(reuse))
    return data, counts, max(reuse.values(), default=0)


def stack(blocks):
    sizes = np.array([len(x) for x in blocks])
    first = np.cumsum(sizes)-sizes
    return np.vstack(blocks), first, np.repeat(np.arange(len(blocks)), sizes)


def conditional(data, test, omit=None, shift=None, audit=None, mask_h4=False):
    features = list(range(13))
    if audit == 4:
        features.remove(8)
    elif audit is not None:
        features[8], features[11] = 18+2*audit, 19+2*audit
    if omit is not None:
        features.remove(19+2*audit if audit in range(4) and omit == 2 else 9+omit)
    if shift is not None:
        j, index = shift
        features[9+j] = index
    a, first, group = data
    b, start, labels = test
    x, z = a[:, features], b[:, features]
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale < 1e-12] = 1
    x, z = (x-mean)/scale, (z-mean)/scale
    def logprob(scores, first, group):
        relative = scores-np.maximum.reduceat(scores, first)[group]
        return relative-np.log(np.add.reduceat(np.exp(relative), first))[group]
    def objective(w):
        lp = logprob(x@w, first, group)
        loss = -lp[first].sum()+5*(w@w)
        gradient = x.T@np.exp(lp)-x[first].sum(axis=0)+10*w
        return loss, gradient
    fit = minimize(objective, np.zeros(len(features)), jac=True, method='L-BFGS-B',
                   options={'ftol': 1e-14, 'gtol': 1e-9, 'maxiter': 500})
    if not fit.success or max(abs(fit.jac)) > 1e-4:
        raise ArithmeticError(fit.message)
    if mask_h4:
        z[:, features.index(12)] = 0
    return -logprob(z@fit.x, start, labels)[start], fit.x[-4:]


def fmt(vector):
    return ' '.join(f'{v:.9f}' for v in vector)


def score(data, tags, details):
    stats, checks = [], []
    for tag in tags:
        if not data[tag]:
            continue
        train = stack([x for k in DEV if k != tag for _, x in data[k]])
        lines, blocks = zip(*data[tag])
        test = stack(blocks)
        full, weights = conditional(train, test)
        losses = [np.log([len(x) for x in blocks]), full]
        losses.extend(conditional(train, test, omit=j)[0] for j in range(4))
        losses.extend(conditional(train, test, shift=(j, 13+j))[0] for j in range(4))
        losses.append(conditional(train, test, shift=(3, 17))[0])
        values = np.column_stack(losses)
        stats.append(values.mean(axis=0))
        varied = sum(np.ptp(x[:, 9:13], axis=0)>0 for x in blocks)
        print('date', tag, len(lines), 'varies', *varied, 'slopes', fmt(weights),
              'loss', fmt(stats[-1]))
        checks.append([])
        for j in range(5):
            altered, slopes = conditional(train, test, audit=j)
            drop, _ = conditional(train, test, omit=2, audit=j)
            checks[-1].append((drop-altered).mean())
            print('audit', tag, j, fmt([slopes[-2], altered.mean(), drop.mean()]))
        if details:
            for line, x, costs in zip(lines, blocks, values):
                print('case', tag, line, len(x), fmt(x[0, 9:13]), fmt(costs))
    risks = np.array(stats)
    print('audit_gains', fmt(np.mean(checks, axis=0)))
    print('mean', fmt(risks.mean(axis=0)))
    for j in range(4):
        gain = risks[:, j+2]-risks[:, 1]
        omit = [np.delete(gain, i).mean() for i in range(len(gain))]
        print('H'+str(j+1), fmt([gain.mean(), min(omit), max(omit)]), int(sum(gain>0)))


def sensitivity(data):
    """Omit a development date everywhere, including training standardization."""
    def evaluate(training, tests):
        results, components = [], []
        varying = np.zeros(3)
        total = 0
        for tag in tests:
            train = stack([x for k in training if k != tag for _, x in data[k]])
            blocks = [x for _, x in data[tag]]
            test = stack(blocks)
            total += len(blocks)
            varying += sum(np.ptp(x[:, [11, 23, 12]], axis=0) > 0 for x in blocks)
            full, slopes = conditional(train, test)
            delayed, _ = conditional(train, test, audit=2)
            h3 = conditional(train, test, omit=2)[0] - full
            lag = conditional(train, test, omit=2, audit=2)[0] - delayed
            h4 = conditional(train, test, omit=3)[0] - full
            if training == DEV:
                fixed = conditional(train, test, mask_h4=True)[0] - full
                varied = np.array([np.ptp(x[:, 12]) > 0 for x in blocks])
                if np.any(np.abs(fixed[~varied]) > 1e-10):
                    raise ArithmeticError("constant H4 changed a probability")
                parts = [fixed.mean(), (h4-fixed).mean()]
                print('H4 parts', tag, 'varies', sum(varied), 'of', len(blocks), fmt(parts))
                components.append(parts)
            results.append([h3.mean(), lag.mean(), h4.mean(), slopes[-2] < 0])
        if len(tests) < 3 or total < 20 or min(varying) < 10:
            raise ValueError("insufficient date deletion support")
        if components:
            print('H4 fixed and refitting', fmt(np.mean(components, axis=0)))
        return np.array(results)

    def report(label, scores):
        gains = scores[:, :3].mean(axis=0)
        print('refit', label, fmt(gains), 'negative H3', int(scores[:, 3].sum()), 'of', len(scores))

    print('refit order: H3 H3_lag1 H4')
    original = evaluate(DEV, DEV)
    report('all dev', original)
    report('all later', evaluate(DEV, LATER))
    for i, removed in enumerate(DEV):
        keep = DEV[:i]+DEV[i+1:]
        report(removed+' score_only', np.delete(original, i, axis=0))
        report(removed+' dev', evaluate(keep, keep))
        report(removed+' later', evaluate(keep, LATER))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('table', type=Path)
    ap.add_argument('root', type=Path)
    ap.add_argument('--details', action='store_true')
    ap.add_argument('--refits', action='store_true')
    args = ap.parse_args()
    rows = read(args.table)
    data = {}
    print('loss order: uniform full omit1..4 earlier1..4 buffer')
    for tags in (DEV, LATER):
        counts, maximum = Counter(), 0
        for tag in tags:
            data[tag], info, uses = races(rows[tag], motion(args.root, tag))
            counts.update(info)
            maximum = max(maximum, uses)
        print('selection', dict(counts), 'max_reuse', maximum)
        score(data, tags, args.details)
    if args.refits:
        sensitivity(data)


if __name__ == '__main__':
    main()
