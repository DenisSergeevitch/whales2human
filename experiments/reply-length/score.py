import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np


TAGS = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
FLAGS = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485,
             sw106a=30655, sw106b=32175, sw114b=23390, sw119a=33470, sw119b=31620)
DIGEST = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'


class Call(NamedTuple):
    t: D
    line: int
    role: int
    gaps: tuple

    @property
    def end(self):
        return self.t + sum(self.gaps)

    @property
    def count(self):
        return len(self.gaps) + 1


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('Expected S01 dialogue CSV')
    groups = defaultdict(list)
    rivals = defaultdict(list)
    audit = Counter()
    with path.open(newline='') as source:
        for i, r in enumerate(csv.DictReader(source), 2):
            rec = r['REC']
            tag = rec[:6]
            if tag[:5] not in {s[:5] for s in TAGS}:
                continue
            gaps = tuple(D(r[f'ICI{k}']) for k in range(1, int(r['nClicks'])))
            c = Call(D(r['TsTo']), i, int(r['Whale']), gaps)
            assert c.role >= 1 and all(g > 0 for g in gaps)
            if tag in TAGS:
                audit['marks'] += 1
                audit['clicks'] += c.count
            if c.end >= FLAGS.get(tag, float('inf')) - 30:
                audit['excluded selected' if tag in TAGS else 'excluded alternate'] += 1
            elif tag in TAGS:
                groups[rec].append(c)
            elif c.role == 1:
                rivals[tag[:5], c.count].append(c.gaps)
    disputed = {c.line for rec, calls in groups.items() for c in calls if c.role == 1
                and any(all(abs(g-h) < D('.002') for g, h in zip(c.gaps, other))
                        for other in rivals[rec[:5], c.count])}
    print(audit, 'REC', len(groups), 'disputed B', len(disputed))
    return groups, disputed


def turns(groups, disputed, clearance):
    audit = Counter()
    for rec, calls in sorted(groups.items()):
        seq = sorted(calls)
        ties = Counter(c.t for c in seq)
        for i, a in enumerate(seq):
            if a.role == 1:
                continue
            before = seq[:i]
            history = [b for b in before if b.role == 1]
            if a.count < 3:
                audit['short'] += 1
                continue
            span = sum(a.gaps[:2])
            freeze = a.t + span
            if ties[a.t] > 1 or any(c.end >= a.t - D('.010') for c in before):
                audit['active or close'] += 1
                continue
            if not history or a.t - history[-1].t > 10:
                audit['no recent B'] += 1
                continue
            last = history[-1]
            if last.line in disputed or ties[last.t] > 1:
                audit['uncertain previous'] += 1
                continue
            if i+1 == len(seq) or seq[i+1].t > freeze + 5:
                audit['missing or late'] += 1
                continue
            b = seq[i+1]
            if b.t <= freeze:
                audit['already started'] += 1
                continue
            if b.role != 1:
                audit['intervening'] += 1
                continue
            if b.t <= max(a.end, freeze + clearance):
                audit['early or overlapping'] += 1
                continue
            if b.line in disputed or (i+2 < len(seq) and seq[i+2].t <= b.end):
                audit['disputed or competing target'] += 1
                continue
            counts = [c.count for c in history if c.line not in disputed and ties[c.t] == 1]
            features = [last.count, mean(counts[-5:]), mean(counts), last.end-last.t,
                        a.t-last.t, sum(a.t-c.t <= 10 for c in before), span]
            audit['scored'] += 1
            yield rec, (last.line, a.line, b.line), features, (a.gaps[0]-a.gaps[1])/span, b.count
    print('A', audit.total(), audit)


def ridge(x, y, test):
    train = x[~test]
    scale = train.std(axis=0)
    z = (x-train.mean(axis=0))/np.where(scale == 0, 1, scale)
    w = z[~test]
    center = y[~test].mean()
    slopes = np.linalg.solve(w.T@w + 10*np.eye(w.shape[1]), w.T@(y[~test]-center))
    return center + z[test]@slopes, slopes[-1]


def evaluate(rows, verbose=False):
    rec, lines, features, cue, target = zip(*rows)
    x = np.array(features, float)
    y = np.array(target) - x[:, 0]
    c = np.array(cue, float)
    rotated = c.copy()
    for name in set(rec):
        mask = np.array(rec) == name
        rotated[mask] = np.roll(c[mask], 1)
    if verbose:
        print('n REC changes rotated', len(rows), len(set(rec)), np.count_nonzero(y),
              np.count_nonzero(c != rotated))
    losses = []
    for tag in TAGS:
        test = np.array([r.startswith(tag) for r in rec])
        if not test.any():
            continue
        base, _ = ridge(x, y, test)
        full, slope = ridge(np.column_stack((x, c)), y, test)
        fake, _ = ridge(np.column_stack((x, rotated)), y, test)
        forecasts = np.column_stack((np.zeros(test.sum()), base, full, fake))
        loss = ((forecasts-y[test, None])**2).mean(axis=0)
        losses.append(loss)
        if verbose:
            print(tag, test.sum(), np.count_nonzero(y[test]), loss, 'slope', round(slope, 6))
            for i, preds in zip(np.flatnonzero(test), forecasts):
                print('turn', *lines[i], target[i], *(f'{p:.6f}' for p in preds+x[i, 0]))
    losses = np.array(losses)
    return losses.mean(axis=0), losses[:, 1]-losses[:, 2]


if __name__ == '__main__':
    groups, disputed = read(Path(sys.argv[1]))
    rows = list(turns(groups, disputed, D('.1')))
    losses, gains = evaluate(rows, True)
    print('repeat base full rotated', losses, 'gain', gains.mean())
    draws = np.random.default_rng(27).choice(gains, (10000, len(gains)))
    print('interval', np.quantile(draws.mean(axis=1), [.025, .975]))
    for tag in TAGS:
        print('omit', tag, evaluate([r for r in rows if not r[0].startswith(tag)])[1].mean())
    strict = list(turns(groups, disputed, D('.5')))
    print('strict', evaluate(strict))
