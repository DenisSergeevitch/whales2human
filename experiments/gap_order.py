"""Chronological vs sorted three-gap predictions on Dominica dialogues."""
import csv
import hashlib
import heapq
import math
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

DEV = '106 114 119 061 078 085 090'.split()
DIGEST = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'


def read(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError('Expected the pinned S01 dialogue file')
    rows = list(enumerate(csv.DictReader(data.decode('utf-8-sig').splitlines()), 2))
    tags = Counter(r['REC'][:6] for _, r in rows)
    keep = {}
    for tag in sorted(tags, key=lambda x: (-tags[x], x)):
        keep.setdefault(tag[2:5], tag)
    if len(keep) != 13:
        raise ValueError('Expected 13 recording dates')
    starts = Counter((r['REC'][:6], float(r['TsTo'])) for _, r in rows)
    groups = {day: [] for day in keep}
    excluded = Counter()
    for i, r in rows:
        tag = r['REC'][:6]
        day = tag[2:5]
        if tag != keep[day]:
            excluded['other_tag'] += 1
        elif starts[tag, float(r['TsTo'])] > 1:
            excluded['shared_onset'] += 1
        elif int(r['nClicks']) < 4:
            excluded['short'] += 1
        else:
            gaps = [float(r['ICI'+str(k)]) for k in (1, 2, 3)]
            if not all(math.isfinite(x) and x >= .015 for x in gaps):
                excluded['invalid_gap'] += 1
                continue
            x = tuple(map(math.log, gaps))
            groups[day].append((i, int(r['nClicks']) >= 7, tuple(sorted(x)), x))
    print('Input', len(rows), 'excluded', dict(excluded))
    return groups, keep


def probability(train, x):
    a,b,c = x
    near = heapq.nsmallest(25, (((a-u)**2 + (b-v)**2 + (c-w)**2, i, y)
                                for (u,v,w),i,y in train))
    return (1 + sum(y for _,_,y in near)) / 27


def score(groups, keep, days, threshold, required):
    gains, misses, daily, pooled = [], [], [], []
    print('tag       n hits   sorted   ordered     gain')
    for day in days:
        train = [r for d in DEV if d != day for r in groups[d]]
        features = [[(r[k], r[0], r[1]) for r in train] for k in (2,3)]
        losses = []
        for i,y,x,z in groups[day]:
            p = probability(features[0], x)
            q = probability(features[1], z)
            a,b = (p-y)**2, (q-y)**2
            losses.append((a,b))
            misses.append((b-a, i, int(y), p, q))
        a,b = map(mean, zip(*losses))
        daily.append((a,b))
        pooled.extend(losses)
        gains.append(a-b)
        print(f'{keep[day]} {len(losses):4} {sum(r[1] for r in groups[day]):4} '
              f'{a:.6f} {b:.6f} {a-b:+.6f}')
    drop = [mean(gains[:i]+gains[i+1:]) for i in range(len(days))]
    wins = sum(g > 0 for g in gains)
    print(f'Mean gain {mean(gains):+.6f}, wins {wins}/{len(days)}, '
          f'drop-one range {min(drop):+.6f} to {max(drop):+.6f}')
    for label, rows in [('Dates',daily), ('Events',pooled)]:
        print(label, len(rows), *(f'{mean(col):.6f}' for col in zip(*rows)))
    print('Largest loss increase, row, outcome, sorted, ordered', *max(misses))
    return mean(gains) > 0 and mean(gains) >= threshold and wins >= required


if __name__ == '__main__':
    groups, keep = read(Path(sys.argv[1]))
    a = score(groups, keep, DEV, .002, 5)
    b = score(groups, keep, sorted(set(groups)-set(DEV)), 0, 4)
    print('Pass both checks', a and b)
