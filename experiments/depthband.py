"""Can short pressure fluctuations locate a nonwearer start?"""
import argparse
import csv
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import file_digest
from math import ceil
from itertools import product, accumulate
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
    data = loadmat(root / name, variable_names=['fs', 'p'], squeeze_me=True)
    if data['fs'] != rate:
        raise ValueError('Unexpected rate')
    stop = len(data['p']) - int(60*rate)
    if tag in RELEASE:
        stop = min(stop, int((RELEASE[tag]-30)*rate))
    return rate, data['p'][:stop].astype(float)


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


def roughness(p, fs, start):
    edges = [ceil(fs*(start+Fraction(i, 2))) for i in range(5)]
    if edges[0] < 1 or edges[-1] > len(p):
        return np.nan
    means = [p[a:b].mean() for a, b in zip(edges, edges[1:])]
    return np.abs(np.diff(means, n=2)).mean()


def contest(p, fs, t):
    prior = np.array([roughness(p, fs, t+d-2) for d in (-5, 0, 5)])
    after = np.array([roughness(p, fs, t+d) for d in (-5, 0, 5)])
    return prior, after-prior


def credit(values):
    top = values == values.max()
    return top/top.sum()


def select(calls, sensor, tag, own, details):
    fs, p = sensor
    counts = Counter()
    fraction, records = [], set()
    others = []
    for t, line, r in calls:
        gaps = (Fraction(r[f'ICI{j}'] or 0) for j in range(1, min(int(r['nClicks']), 41)))
        others.extend((s, line) for s in accumulate(gaps, initial=t))
    last = None
    for t, line, r in calls:
        if (r['Focal'] == '1.0') != own:
            continue
        counts['starts'] += 1
        counts['clicks'] += int(r['nClicks'])
        if r['disputed']:
            counts['disputed'] += 1
            continue
        if any(j != line and abs(s-t) <= Fraction(1, 4) for s, j, _ in calls):
            counts['other_start'] += 1
            continue
        prior, rise = contest(p, fs, t)
        before = contest(p, fs, t-15)[1]
        early = contest(p, fs, t-Fraction(1, 5))[1]
        late = contest(p, fs, t+Fraction(1, 5))[1]
        if not np.isfinite([prior, rise, before, early, late]).all():
            counts['coverage'] += 1
            continue
        clean = not any(i != line and abs(s-t) <= Fraction(1, 4) for s, i in others)
        thin = last is None or t-last >= 14
        if thin:
            last = t
        scores = [*credit(rise), *(credit(v)[1] for v in (prior, before, early, late))]
        fraction.append([*scores, scores[1] if thin else np.nan, scores[1] if clean else np.nan])
        counts.update(used=1, thin=int(thin), clean=int(clean), ties=int(0 < scores[1] < 1))
        records.add(r['REC'])
        if details:
            print('case', int(own), tag, line, *(f'{x:.11f}' for x in [*prior, *rise, *scores]))
    counts['segments'] = len(records)
    if fraction:
        print('date', int(own), tag, len(fraction), *(f'{x:.5f}' for x in np.nansum(fraction, axis=0)[:7]))
        return counts, np.nanmean(fraction, axis=0)
    return counts, None


def summary(dates, counts, own):
    print('selection', int(own), dict(counts))
    matrix = np.array(dates)
    print('means', int(own), *(f'{x:.7f}' for x in np.nanmean(matrix, axis=0)))
    observed = matrix[:, 1].mean()
    null = [np.mean(combo) for combo in product(*matrix[:, :3])]
    omit = [np.delete(matrix[:, 1], i).mean() for i in range(len(matrix))]
    print('omissions', f'{min(omit):.7f}', f'{max(omit):.7f}',
          'at_least_observed', sum(v >= observed-1e-12 for v in null), len(null))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('table', type=Path)
    ap.add_argument('root', type=Path)
    ap.add_argument('--details', action='store_true')
    args = ap.parse_args()
    rows = read(args.table)
    print('order: early choice, centre, late choice, prior, displaced, -0.2, +0.2, thin, clean')
    for tags in (DEV, LATER):
        totals, dates = [Counter(), Counter()], [[], []]
        for tag in tags:
            sensor = motion(args.root, tag)
            for own in (False, True):
                counts, rates = select(rows[tag], sensor, tag, own, args.details)
                totals[own].update(counts)
                if rates is not None:
                    dates[own].append(rates)
        for own in (False, True):
            summary(dates[own], totals[own], own)


if __name__ == '__main__':
    main()
