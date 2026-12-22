import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import accumulate, combinations
from pathlib import Path
from typing import NamedTuple

import numpy as np


class Call(NamedTuple):
    start: float
    line: int
    role: int
    clicks: tuple


class Window(NamedTuple):
    group: tuple
    lines: tuple
    features: list
    event: bool
    flags: list


def milliseconds(seconds):
    return round(float(seconds) * 10_000_000) / 10000


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
        raise ValueError('Expected pinned S01 dialogue file')
    records = defaultdict(list)
    views = Counter()
    with path.open(newline='') as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            rec = row['REC']
            views[rec[:6]] += 1
            gaps = [milliseconds(row[f'ICI{i}']) for i in range(1, 29)]
            clicks = tuple(accumulate([milliseconds(row['TsTo'])] + [g for g in gaps if g]))
            records[rec].append(Call(clicks[0], line, int(row['Whale']), clicks))
    chosen = {min((v for v in views if v.startswith(day)), key=lambda v: (-views[v], v))
              for day in {v[:5] for v in views}}
    return {r: sorted(c) for r, c in records.items() if r[:6] in chosen}


def allocate(calls):
    ends = []
    for call in calls:
        track = next((i for i, end in enumerate(ends) if end <= call.start), len(ends))
        ends[track:track+1] = [call.clicks[-1]]
        yield call._replace(role=track)


def history(calls, t):
    gaps = [(t - calls[-1].start) / 1000, (t - max(c.clicks[-1] for c in calls)) / 1000,
            (calls[-1].start - calls[-2].start) / 1000 if len(calls) > 1 else 20]
    return gaps + [x*x for x in gaps] + [sum(t-c.start <= 5000 for c in calls), len(calls)]


def forecast(past, t, a):
    others = {c.role for c in past} - {a}
    if len(others) != 1:
        return 'other count'
    b, = others
    own = [c for c in past if c.role == a]
    partner = [c for c in past if c.role == b]
    if not own or t - own[-1].start > 10000:
        return 'no recent A'
    p = own[-1]
    prior = [c for c in partner if c.start < p.start]
    if not prior or not 50 < p.start - prior[-1].start <= 10000:
        return 'no qualified B'
    if any(t-c.clicks[-1] <= 600 for c in past):
        return 'recent click'
    q = prior[-1]
    phase = (p.start-q.start)/1000
    features = history(partner, t) + history(own, t) + [phase, phase**2,
                (p.clicks[-1]-p.start)/1000, (q.clicks[-1]-q.start)/1000,
                partner[-1].start > p.start, q.clicks[-1] > p.start+50]
    return b, q.line, p.line, features


def windows(records, artificial=False):
    rejected = Counter()
    for rec, calls in records.items():
        if artificial:
            calls = list(allocate(calls))
        stop = -1
        starts = Counter(c.start for c in calls)
        end = max(c.clicks[-1] for c in calls)
        for current in calls:
            t, _, a, clicks = current
            if t <= stop or starts[t] > 1:
                rejected['reserved or tied'] += 1
                continue
            previous = [c for c in calls if t-20000 <= c.start < t]
            result = forecast([c._replace(clicks=tuple(x for x in c.clicks if x < t))
                               for c in previous], t, a)
            if isinstance(result, str):
                rejected[result] += 1
                continue
            stop = t+800
            if end < stop:
                rejected['censored'] += 1
                continue
            b, q, p, features = result
            future = [c for c in calls if t < c.start <= stop]
            hits = [c.line for c in future if c.role == b and t+50 < c.start < clicks[-1]]
            local = previous + [current] + future
            flags = []
            if any(c.start <= t+50 for c in future):
                flags.append('early')
            if any(c.role != b for c in future):
                flags.append('competitor')
            if any(c.clicks[-1] >= t for c in previous):
                flags.append('ongoing')
            if any(abs(x-y) <= 2 for c, d in combinations(local, 2) if c.role != d
                   and c.clicks[-1]+2 >= d.start for x in c.clicks for y in d.clicks):
                flags.append('collision')
            yield Window((rec, a, b), (q, p, current.line, *hits), features, bool(hits), flags)
    print('excluded', rejected)


def predict(x, y, test):
    train = x[~test]
    scale = train.std(axis=0)
    z = (x-train.mean(axis=0))/np.where(scale > 1e-10, scale, 1)
    design = np.column_stack((np.ones(len(y)), z))
    train = design[~test]
    penalty = np.diag([0]+[5]*x.shape[1])
    beta = np.zeros(design.shape[1])
    for _ in range(60):
        prob = 1/(1+np.exp(-train@beta))
        gradient = train.T@(prob-y[~test])+penalty@beta
        if max(abs(gradient)) < 1e-7:
            break
        beta -= np.linalg.solve((train.T*(prob*(1-prob)))@train+penalty, gradient)
    else:
        raise ArithmeticError('fit')
    return 1/(1+np.exp(-design[test]@beta)), beta[-1]


def score(rows, detail=False):
    x = np.array([r.features for r in rows], float)
    y = np.array([r.event for r in rows], int)
    tags = np.array([r.group[0][:6] for r in rows])
    dates = np.unique(tags)
    losses, slopes = [], []
    for tag in dates:
        mask = tags == tag
        fits = [predict(model, y, mask) for model in (x[:, :8], x[:, :-1], x)]
        probs = np.array([f[0] for f in fits])
        losses.append(((probs-y[mask])**2).mean(axis=1))
        slopes.append(fits[-1][1])
        if detail:
            for i, values in zip(np.flatnonzero(mask), probs.T):
                r = rows[i]
                print('window', *r.group, r.lines, int(x[i,-1]), y[i], *values, r.flags,
                      'miss' if (values[-1] >= .5) != y[i] else 'ok')
            print(tag, mask.sum(), y[mask].sum(), int(x[mask,-1].sum()),
                  int(y[mask]@x[mask,-1]), *losses[-1], slopes[-1])
    own, joint, full = np.array(losses).T
    gain = joint-full
    if detail:
        print('mean', len(rows), sum(y), own.mean(), joint.mean(), full.mean(),
              gain.mean(), np.mean(slopes), 'SE', gain.std(ddof=1)/np.sqrt(len(dates)))
        print('refits', [(str(tag), float(score([r for r in rows if r.group[0][:6] != tag])))
                         for tag in dates])
        groups = defaultdict(list)
        for i, r in enumerate(rows):
            groups[r.group].append(i)
        rng = np.random.default_rng(31)
        shifted = x.copy()
        null = []
        for _ in range(499):
            for ids in groups.values():
                shifted[ids,-1] = np.roll(x[ids,-1], rng.integers(len(ids)))
            errors = []
            for tag in dates:
                mask = tags == tag
                errors.append(np.mean((predict(shifted, y, mask)[0]-y[mask])**2))
            null.append(joint.mean()-np.mean(errors))
        print('null', np.percentile(null, [50, 95]), sum(null >= gain.mean()))
    return gain.mean()


if __name__ == '__main__':
    data = read(Path(sys.argv[1]))
    print('records calls clicks', len(data), sum(map(len, data.values())),
          sum(len(c.clicks) for calls in data.values() for c in calls))
    for fake in (False, True):
        rows = list(windows(data, fake))
        print('artificial', fake, len(rows), sum(r.event for r in rows),
              Counter(f for r in rows for f in r.flags))
        print('gain', score(rows, not fake))
        if not fake:
            clean = [r for r in rows if not r.flags]
            print('clean', len(clean), sum(r.event for r in clean), score(clean))
            for label, subset in (
                ('roles12', [r for r in rows if set(r.group[1:]) == {1, 2}]),
                ('later onset', [r for r in rows if max(c.start for c in data[r.group[0]]) >=
                                 next(c.start for c in data[r.group[0]] if c.line == r.lines[2])+800])
            ):
                print(label, len(subset), sum(r.event for r in subset),
                      len({r.group[0][:6] for r in subset}), score(subset))
