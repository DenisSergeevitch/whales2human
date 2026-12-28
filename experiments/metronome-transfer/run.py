"""Conditional repeat counts and next-role scores. Standard library only."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import permutations
from math import erfc, exp, log, prod, sqrt
from pathlib import Path
from statistics import mean, median

TAGS = '061b 091b 097a 100b 103a 115b 133a 134a'.split()
DIGEST = {
    'S01': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
    'S19A': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
}


def load(path, source):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST[source]:
        raise ValueError('Wrong input for ' + source)
    groups = defaultdict(list)
    with path.open(encoding='utf-8') as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            tag = row.get('Tag', row['REC'])[2:6]
            if tag in TAGS:
                groups[tag, row['REC'], row.get('Bout', '')].append(
                    (Decimal(row['TsTo']), i, int(row['Whale'])))
    return {key: sorted(seq) for key, seq in groups.items()}


def openings(seq, k):
    """Emit histories using only marks through the decision and onset ties."""
    freq = Counter(t for t, _, _ in seq)
    previous = {}
    histories = []
    for j, (t, _, role) in enumerate(seq):
        past = []
        if role in previous:
            h = previous[role]
            u = seq[h][0]
            if freq[t] == freq[u] == 1 and t-u <= 30:
                past = [t-u] + histories[h][:4]
        histories.append(past)
        previous[role] = j
        if j+1 < k:
            continue
        first = seq[j+1-k:j+1]
        roles = [r for _, _, r in first]
        if t-first[0][0] <= 10 and len(set(roles)) == k and all(histories[-k:]):
            yield j, roles, [t-x for x, _, _ in first], histories[-k:]


def conditional(ages, histories, times, actual):
    last = [h[0] for h in histories]
    centers = [median(h) for h in histories]
    delays = {p: [ages[r]+x for r, x in zip(p, times)] for p in permutations(range(3))}
    signs = {p: {(v > last[r])-(v < last[r]) for r, v in zip(p, xs)}
             for p, xs in delays.items()}
    if signs[actual] not in ({1}, {-1}):
        return None
    options = [p for p in delays if signs[p] == signs[actual]]
    abc = (0, 1, 2)

    def prob(m, width):
        logw = {p: sum(-0.5*(log(x/m[r])/width)**2-log(x)
                       for r, x in zip(p, delays[p])) for p in options}
        peak = max(logw.values())
        w = {p: exp(x-peak) for p, x in logw.items()}
        return w.get(abc, 0)/sum(w.values())

    return (int(actual == abc), int(abc in options and len(options) > 1),
            int(abc in options)/len(options), prob(centers, .35),
            prob([median(centers)]*3, .35), prob(centers, .15), prob(centers, .70))


def race(ages, centers):
    # At t after cutoff, integrate each arrival density times all other
    # survivals. Common factors (bin width, normalizer) cancel.
    mass = [0.0]*len(ages)
    for h in range(10000):
        delay = (h+.5)/1000
        xs = [a+delay for a in ages]
        z = [log(x/m)/.35 for x, m in zip(xs, centers)]
        survive = [.5*erfc(v/sqrt(2)) for v in z]
        for r, v in enumerate(z):
            mass[r] += exp(-.5*v*v)/xs[r]*prod(survive[:r]+survive[r+1:])
    return mass[0]/sum(mass)


def forecast(ages, histories):
    a = list(map(float, ages))
    m = [float(median(h)) for h in histories]
    own = race(a, m)
    return own, race(a, [median(m)]*len(m)), 1/len(a), .75*own+.25


def fmt(values):
    return ' '.join(f'{v:.7f}' for v in values)


def challenge(blocks):
    # A full rotation average pairs each prediction with every outcome once.
    ref = [(p, y) for key, rows in blocks.items() if key[0] == '061b'
           for _, p, y in rows]
    rate = mean(y for _, y in ref)
    print('reference rate', sum(y for _, y in ref), len(ref), rate)
    for disjoint in (False, True):
        scores = defaultdict(list)
        mixed = Counter()
        for (tag, _, _), cases in blocks.items():
            if tag in ('061b', '091b'):
                continue
            group = 'May' if tag in ('133a', '134a') else tag
            rows = [(p, y) for keep, p, y in cases if keep or not disjoint]
            if not rows:
                continue
            base = mean(y for _, y in rows)
            if 0 < base < 1:
                mixed[group] += len(rows)
            for p, y in rows:
                scores[group].append(((p-y)**2, (rate-y)**2, p*p-2*p*base+base))
        means = []
        for g, rows in sorted(scores.items()):
            means.append(list(map(mean, zip(*rows))))
            print('rivals', disjoint, g, len(rows), mixed[g], fmt(means[-1]))
        print('rivals', disjoint, 'overall', sum(mixed.values()), fmt(map(mean, zip(*means))))


def fixed_clock(pairs):
    period = median(m for tag, _, m, *_ in pairs if tag == '061b')
    ref = mean(y for tag, _, _, y, *_ in pairs if tag == '061b')
    print('fixed period', period)
    by_group = defaultdict(list)
    for tag, age, _, y, shared, keep in pairs:
        if tag in ('061b', '091b'):
            continue
        p = race([age, 0.0], [period, period])
        g = 'May' if tag in ('133a', '134a') else tag
        by_group[g].append((keep, [(p-y)**2, (ref-y)**2, (shared-y)**2]))
    for disjoint in (False, True):
        group_loss = {}
        for g, rows in sorted(by_group.items()):
            v = [scores for keep, scores in rows if keep or not disjoint]
            group_loss[g] = list(map(mean, zip(*v)))
            print('fixed', disjoint, g, fmt(group_loss[g]))
        for omit in [None, *group_loss]:
            rows = [v for g, v in group_loss.items() if g != omit]
            print('fixed', disjoint, 'omit', omit, fmt(map(mean, zip(*rows))))


def run(groups, source):
    pairs = []
    blocks = defaultdict(list)
    flow = defaultdict(Counter)
    repeats = defaultdict(list)
    losses = defaultdict(list)
    for key, seq in sorted(groups.items()):
        tag = key[0]
        counts = flow[tag]
        counts['marks'] += len(seq)
        counts['six'] += max(0, len(seq)-5)
        freq = Counter(t for t, _, _ in seq)
        for k in ([3] if source == 'S01' else [3, 2]):
            free = 0
            for j, roles, ages, histories in openings(seq, k):
                counts['open', k] += 1
                future = seq[j+1:j+1+k]
                now, line, _ = seq[j]
                if (k == 3 and {r for _, _, r in future} == set(roles)
                        and future[-1][0]-now <= 10 and all(freq[t] == 1 for t, _, _ in future)):
                    counts['complete'] += 1
                    order = tuple(roles.index(r) for _, _, r in future)
                    values = conditional(ages, histories, [t-now for t, _, _ in future], order)
                    if values is not None:
                        repeats[tag].append(values)
                        print('order', source, key, seq[j-2][1], order, fmt(values))
                if source == 'S01':
                    continue
                # Recompute features after deleting all strictly later marks.
                assert list(openings(seq[:j+1], k))[-1] == (j, roles, ages, histories)
                predictions = forecast(ages, histories)
                if not future or future[0][0]-now > 10:
                    counts['unobserved', k] += 1
                    continue
                t, target, label = future[0]
                if freq[t] != 1 or label not in roles:
                    counts['tie' if freq[t] > 1 else 'outside', k] += 1
                    continue
                outcome = int(label == roles[0])
                keep = j-k+1 >= free
                if keep:
                    free = j+2
                group = 'May' if tag in ('133a', '134a') else tag
                if k == 2:
                    blocks[key].append((keep, predictions[1], outcome))
                    period = float(median(map(median, histories)))
                    pairs.append((tag, float(ages[0]), period, outcome, predictions[1], keep))
                loss = [(p-outcome)**2 for p in predictions]
                losses[k, group].append((keep, loss))
                print('next', k, tag, line, target, outcome, fmt(predictions), keep)
    if blocks:
        challenge(blocks)
        fixed_clock(pairs)
    for tag in sorted(flow):
        print('flow', source, tag, dict(flow[tag]))
        print('conditional', source, tag, len(repeats[tag]), fmt(map(sum, zip(*repeats[tag]))))
    for k in (3, 2):
        for disjoint in (False, True):
            outside = {}
            for (size, group), scores in sorted(losses.items()):
                if size != k:
                    continue
                rows = [v for keep, v in scores if keep or not disjoint]
                avg = list(map(mean, zip(*rows)))
                print('loss', k, disjoint, group, len(rows), fmt(avg))
                if group not in ('061b', '091b'):
                    outside[group] = avg
            for omit in [None, *outside]:
                rows = [v for g, v in outside.items() if g != omit]
                if rows:
                    avg = list(map(mean, zip(*rows)))
                    print('outside', k, disjoint, 'omit', omit, fmt(avg), 'gain', avg[0]-avg[1])


if __name__ == '__main__':
    for source, arg in zip(DIGEST, sys.argv[1:], strict=True):
        run(load(Path(arg), source), source)
