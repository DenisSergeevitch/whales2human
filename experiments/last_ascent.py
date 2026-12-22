"""Can a quiet tag still record a dive? See last-ascent-plan.md."""
import argparse
from collections import Counter, defaultdict
import hashlib
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# W02 flags in file seconds. Only the terminal diagnostic goes beyond them.
FLAG = {'061b': 26830, '078a': 35600, '085a': 34260, '090b': 32485,
        '106a': 30655, '106b': 32175, '114b': 23390, '119a': 33470, '119b': 31620}


def records(root, pins=None, extra_fields=()):
    if pins is None:
        pins = Path(__file__).with_name('last-ascent.sha256').read_text().splitlines()
    for line in pins:
        digest, rel = line.split()
        path = root/rel
        with path.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError(path.name)
        m = loadmat(path, squeeze_me=True, variable_names=['fs', 'p', 'pitch', 'A', *extra_fields])
        if m['fs'] != 10 or m['A'].shape != (len(m['p']), 3):
            raise ValueError('expected 10 Hz triaxial acceleration')
        yield (path.stem[5:9], m['p'], np.degrees(m['pitch']), m['A'],
               *(m[name] for name in extra_fields))


def shallow(p, pitch, j):
    """Recipient side only. Same windows as PR 509."""
    if not np.isfinite(p[j-309:j+1]).all() or p[j-300:j+1].max() > 10:
        return False
    for k in (j, j-250):
        angle = pitch[k-9:k+1].mean()
        increase = np.median(p[k-9:k+1])-np.median(p[k-59:k-49])
        if not np.isfinite(angle) or angle < -5 or increase >= 1:
            return False
    return True


def crossing(p, j, depth, horizon):
    segment = p[j+1:j+horizon+101]
    if not np.isfinite(segment).all():
        return None
    for k in np.flatnonzero(segment[:horizon] >= depth):
        if segment[k+1:k+101].min() > 20:
            return j+1+int(k)
    return 0


def spread(a):
    return np.sqrt(a.var(axis=0).sum())


def features(p, pitch, acc, i, j):
    block = acc[i-3000:i+1]
    if i < 3000 or not np.isfinite(block).all() or not np.isfinite(pitch[i-3000:i+1]).all():
        return None
    return np.array([spread(block), np.ptp(p[j-300:j+1]), pitch[i-3000:i+1].std(),
                     spread(block[-601:])])


def compare(tag, p, pitch, acc, ticks, positive):
    """Terminal episode vs the first crossing-positive minute per earlier ascent."""
    deep = np.flatnonzero(p > 30)
    if not len(deep):
        print('no deep samples', tag)
        return
    last = deep[-1]
    if tag in FLAG and last-3000 < FLAG[tag]*10:
        print('terminal span not beyond flag', tag, last/10)
        return
    terminal = [j for j in ticks if j > last and (tag in FLAG or 225600 <= j <= 229200)]
    if not terminal:
        print('no terminal minute', tag)
        return
    test = features(p, pitch, acc, last, terminal[0])
    first = {}
    for j in positive:
        k = np.searchsorted(deep, j)
        if k and deep[k-1] != last:
            first.setdefault(deep[k-1], j)
    controls = []
    for i, j in first.items():
        x = features(p, pitch, acc, i, j)
        if x is not None:
            controls.append(x)
            print('earlier', tag, i/10, j/10, *x)
    print('terminal', tag, last/10, terminal[0]/10, 'minutes', len(terminal),
          'controls', len(controls), 'missing', len(first)-len(controls), 'features', test)
    if len(controls) and test is not None:
        x = np.array(controls)
        rank = ((x > test)+.5*(x == test)).mean(axis=0)
        print('rank', tag, len(controls), *rank)
        return rank


def audit(tag, p, pitch, acc, depth, seconds):
    horizon = 10*seconds
    cut = 10*(min(len(p)//10, FLAG.get(tag, len(p)//10))-30)
    ticks = [j for j in range(6000, len(p), 600) if shallow(p, pitch, j)]
    n = flat = missing = short = 0
    by_crossing = defaultdict(list)
    positive = []
    for j in ticks:
        if j >= cut:
            break
        if j+horizon+100 >= cut:
            short += 1
            continue
        i = crossing(p, j, depth, horizon)
        if i is None:
            missing += 1
            continue
        span = np.ptp(p[j-300:j+1])
        n += 1
        flat += int(span <= .25)
        if i:
            by_crossing[i].append((j, span))
            positive.append(j)
    counts = Counter(eligible=n, missing=missing, short=short, flat=flat, positive=len(positive),
                     crossings=len(by_crossing))
    for i, warnings in by_crossing.items():
        low = [(j/10, float(s)) for j, s in warnings if s <= .25]
        if low:
            counts['any_flat'] += 1
            counts['flat_positives'] += len(low)
            first = warnings[0][1] <= .25
            counts['first_flat'] += int(first)
            print('counterexample', tag, depth, 'crossing', i/10, 'first', warnings[0][0]/10,
                  'flat warnings (second, range)', low)
    print('flow', tag, depth, dict(counts))
    rank = None
    if depth == 30 and (tag in FLAG or tag == '061c'):
        rank = compare(tag, p, pitch, acc, ticks, positive)
    return counts, rank


def main(root):
    summary = defaultdict(Counter)
    ranks = defaultdict(list)
    for tag, p, pitch, acc in records(root):
        for depth, seconds in [(30, 180), (100, 600)]:
            counts, rank = audit(tag, p, pitch, acc, depth, seconds)
            summary[depth, tag[:3]].update(counts)
            if tag in FLAG and rank is not None:
                ranks[tag[:3]].append(rank)
    for depth in (30, 100):
        total = Counter()
        for (d, day), counts in sorted(summary.items()):
            if depth == d:
                print('date', depth, day, dict(counts))
                total.update(counts)
        print('total', depth, dict(total))
        for (d, day), removed in sorted(summary.items()):
            if d == depth:
                left = total-removed
                print('omit date', depth, day, 'first flat / crossings', left['first_flat'], left['crossings'])
    print('W02 support', sum(map(len, ranks.values())), 'tags', len(ranks), 'dates')
    print('order A / pressure range / pitch / A last minute')
    days = {day: np.mean(rows, axis=0) for day, rows in ranks.items()}
    for day, values in days.items():
        print('date rank', day, len(ranks[day]), *values)
    for skip in [None, *days]:
        keep = [v for k, v in days.items() if k != skip]
        if keep:
            print('W02 omit', skip, *np.mean(keep, axis=0))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    main(parser.parse_args().data)
