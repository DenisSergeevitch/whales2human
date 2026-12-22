"""T-1010. Count possible forecasts without reading any acoustic outcome labels."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations, permutations, product
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
HASH = {name: h for h, name in (line.split() for line in
                               (HERE / 'calf-stay.sha256').read_text().splitlines())}
S19A = 'dswp-2014-2016-retagged-maor-2025.csv'
# T-297 release limits plus T-429 sensor breaks, in individual file seconds.
STOP = {'119a': 33470, '119b': 31620, '078a': 35600, '090b': 32485, '078c': 16346}
START = {'091a': 6432.1}
TAGS = {n[5:9]: n for n in HASH if n.endswith('.mat')}


def checked(path, expected):
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024**2), b''):
            digest.update(chunk)
    if digest.hexdigest() != expected:
        raise ValueError(f'Check SHA-256 for {path.name}')
    return path


def clocks(folder):
    # T01 / #332 prefix rule. S19A already has the corrected 133a time.
    rows = defaultdict(list)
    with checked(folder / S19A, HASH[S19A]).open(newline='') as f:
        for r in csv.DictReader(f):
            n = int(r['nClicks'])
            if n >= 5:
                gaps = [Decimal(r[f'ICI{i}']) for i in range(1, 5)]
                rows[r['REC'][2:6]].append((n, gaps, Decimal(r['TsTo'])))
    for a, b in combinations(TAGS, 2):
        if a[:3] != b[:3]:
            continue
        bins = defaultdict(list)
        for (m, g, t), (n, h, u) in product(rows[a], rows[b]):
            if m == n and all(abs(x-y) < Decimal('.002') for x, y in zip(g, h)):
                bins[round(t-u)].append((t, t-u))
        peaks = sorted(bins.values(), key=len, reverse=True) + [[], []]
        best = peaks[0]
        if len(best) < 5 or len(best) == len(peaks[1]):
            print(a, b, 'excluded, peak', len(best))
            continue
        delta = float(median(d for _, d in best))
        anchors = float(min(best)[0]), float(max(best)[0])
        print(a, b, 'links', len(best), 'add to second', delta, 'anchors', anchors)
        yield a, b, delta, anchors


def track(folder, tag):
    f = TAGS[tag]
    m = loadmat(checked(folder / f, HASH[f]), variable_names=['p', 'fs'], squeeze_me=True)
    hz, p = float(m['fs']), m['p'].astype(float)
    if hz != (12.5 if tag == '133b' else 10) or p.ndim != 1:
        raise ValueError(f'Check pressure for {tag}')
    return hz, p


def grid(tracks, offsets, phase=0, limits=(-np.inf, np.inf)):
    # Last available sample. Require both records throughout the joint window.
    lo, hi = limits
    for tag, (hz, p) in tracks.items():
        lo = max(lo, START.get(tag, 0) + offsets[tag])
        hi = min(hi, min(len(p)/hz, STOP.get(tag, np.inf)) + offsets[tag])
    t = np.arange(phase, hi, 60, dtype=int)
    t = t[t >= lo]
    return t, {tag: p[np.floor((t-offsets[tag])*hz+1e-8).astype(int)]
               for tag, (hz, p) in tracks.items()}


def windows(t, depth):
    # Relative to t, A needs [-5,-1], B [-3,+1] in whole minutes.
    for a, b in permutations(depth, 2):
        x, y = depth[a], depth[b]
        j = np.arange(5, len(t)-1)
        keep = np.ones(len(j), dtype=bool)
        for k in range(5):
            keep &= np.isfinite(x[j-5+k]) & np.isfinite(y[j-3+k])
        gap = y[j] - x[j-1]
        s = np.sign(gap)
        keep &= (np.minimum(y[j], x[j-1]) >= 20) & (abs(gap) >= 20) & (abs(gap) <= 200)
        keep &= s * (x[j-1]-x[j-2]) >= 10
        keep &= (s * (y[j]-y[j-1]) <= 5) & (s * (y[j]-y[j-2]) <= 10)
        away = s * (y[j+1]-y[j]) >= 10
        for time, outcome in zip(t[j[keep]], away[keep]):
            yield a, b, int(time), int(outcome)


def tally(rows):
    n = len(rows)
    yes = sum(r[-1] for r in rows)
    return np.array([n, yes, n-yes, int(n >= 10 and min(yes, n-yes) >= 3)])


def motion(tracks, offsets, rows, end=0, cutoff=3, detail=False):
    def at(tag, when):
        hz, p = tracks[tag]
        return p[int((when-offsets[tag])*hz+1e-8)]

    kept = []
    for a, b, t, y in rows:
        sign = 1 if at(b, t) > at(a, t-60) else -1
        travel = sign * (at(b, t+end) - at(b, t+end-15))
        if not np.isfinite(travel):
            raise ValueError('Missing prior motion')
        if travel < cutoff:
            kept.append((a, b, t, y))
        elif detail:
            print('outward', a, b, t, 'retreat', y)
    return tally(kept)


def recount(t, depth):
    # Reuse the frozen selector with a finite placeholder for coverage only.
    # No marks, features or scores from this cross-check leave the function.
    import runpy
    base = runpy.run_path(str(HERE / 'buzz_vertical_retreat.py'))
    tags = {tag: [base['Minute'](int(sec*10), i, value, 0, True)
                  for i, (sec, value) in enumerate(zip(t, p))]
            for tag, p in depth.items()}
    for a, b in permutations(tags, 2):
        cases, excluded = base['select_direction'](a[:3], a, b, tags[a], tags[b])
        print(a, b, 'selected / B boundaries', len(cases), len(t), dict(excluded))
        for c in cases:
            yield a, b, c.decision.tick//10, c.outcome


def audit(folder, output):
    totals, labels, sensitivity = [], Counter(), defaultdict(list)
    print('Counts are cases, retreats, other, days potentially balanced')
    for a, b, delta, anchors in clocks(folder):
        tracks = {tag: track(folder, tag) for tag in (a, b)}
        offsets = {a: 0, b: delta}
        t, d = grid(tracks, offsets)
        rows = list(windows(t, d))
        if sorted(rows) != sorted(recount(t, d)):
            raise ValueError('Different forecast keys or outcomes')
        for src, dst, time, _ in rows:
            for tag, minutes in [(src, range(-5, -1)), (dst, range(-3, 0))]:
                for k in minutes:
                    labels[tag, time + k*60 - offsets[tag]] += 1
        variants = []
        for shift in (0, -1, 1):
            adjusted = {a: 0, b: delta+shift}
            for phase in range(60):
                group = list(windows(*grid(tracks, adjusted, phase)))
                variants.append([tally(group), motion(tracks, adjusted, group)])
        variants = np.array(variants)
        inside = tally(list(windows(*grid(tracks, offsets, limits=anchors))))
        print(a, b, 'nominal', tally(rows), 'anchored', inside, 'min / max',
              variants[:, 0].min(0), variants[:, 0].max(0), 'balanced grids', variants[:, 0, 3].sum())
        for end, cutoff in [(0, 3), (-120, 3), (-3, 3), (0, 5)]:
            remaining = motion(tracks, offsets, rows, end, cutoff, detail=(end, cutoff) == (0, 3))
            print('retained', end, cutoff, remaining)
            sensitivity[end, cutoff].append(remaining)
        totals.append(variants)
    counts = np.sum(totals, axis=0)
    for i, label in enumerate(['full', 'below 3 m']):
        print(label, 'common grids', counts[0, i], counts[:, i].min(0), counts[:, i].max(0))
        possible = np.all(counts[:, i] >= [120, 20, 20, 3], axis=1)
        print('grids meeting necessary counts', possible.sum(), '/', len(possible))
    for key, values in sensitivity.items():
        print('total retained', key, np.sum(values, axis=0))
    print('labels, unique and requested', len(labels), sum(labels.values()))
    with output.open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['tag', 'file_second_start_inclusive', 'duration_s', 'uses', 'buzz_start'])
        for (tag, start), count in sorted(labels.items()):
            w.writerow([tag, f'{start:.6f}', 60, count, ''])


if __name__ == '__main__':
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('folder', type=Path)
    arg.add_argument('output', type=Path)
    args = arg.parse_args()
    audit(args.folder, args.output)
