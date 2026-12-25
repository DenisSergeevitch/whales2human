"""Reconstruct missing interior marks using only the two endpoints and context."""
from statistics import mean, median
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path
from typing import NamedTuple

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
MS = 1_000_000  # nanoseconds
SEC = 1000 * MS


def ticks(x):
    return round(Decimal(x or '0') * SEC)


class Row(NamedTuple):
    line: int
    day: str
    tag: str
    start: int
    gaps: tuple

    @property
    def marks(self):
        return tuple(accumulate(self.gaps, initial=self.start))


def load():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    if sha256(args.csv.read_bytes()).hexdigest() != PIN:
        raise ValueError('Expected pinned S19A')
    tags = defaultdict(list)
    with args.csv.open(encoding='utf-8', newline='') as src:
        for line, r in enumerate(csv.DictReader(src), 2):
            n, tag = int(r['nClicks']), r['Tag']
            day = r['Date'][-4:] + '-' + tag[2:5]
            g = tuple(ticks(r[f'ICI{i}']) for i in range(1, min(n, 41)))
            if not g or min(g) <= 0 or len(g) != n-1:
                g = ()
            tags[tag].append(Row(line, day, tag, ticks(r['TsTo']), g))
    for tag in tags:
        tags[tag].sort(key=lambda x: (x.start, x.line))
    rows = [x for series in tags.values() for x in series]
    pairs = [(tags[a], tags[b]) for a, b in combinations(sorted(tags), 2)
             if tags[a][0].day == tags[b][0].day]
    print('rows complete >=4 tags dates tag-pairs', len(rows), sum(bool(x.gaps) for x in rows),
          sum(len(x.gaps) >= 3 for x in rows), len(tags), len({x.day for x in rows}), len(pairs))
    return pairs, args.details


def candidates(left, right, ms=2):
    return [(a, b) for a in left if len(a.gaps) >= 3 for b in right
            if len(a.gaps) == len(b.gaps)
            and all(abs(x-y) <= ms*MS for x, y in zip(a.gaps, b.gaps))]


def unique(edges):
    l, r = Counter(x for x, y in edges), Counter(y for x, y in edges)
    return [(x, y) for x, y in edges if l[x] == r[y] == 1]


def match(pairs, ms, decoy, details=False):
    groups, counts = defaultdict(list), Counter()
    for left, right in pairs:
        pool = candidates(left, right)
        trials = []
        for a in left:
            if len(a.gaps) < 3:
                continue
            for b in right:
                if len(b.gaps) != len(a.gaps) or abs(sum(a.gaps)-sum(b.gaps)) > ms*MS:
                    continue
                counts['span'] += 1
                # Neither hidden row can affect uniqueness of a reference.
                refs = unique([(x, y) for x, y in pool if x != a and y != b])
                earlier = [(x, y) for x, y in refs if a.start-x.start <= 60*SEC
                           and x.marks[-1] < a.start and y.marks[-1] < b.start]
                if not earlier:
                    continue
                counts['context'] += 1
                best = max(x.start for x, y in earlier)
                last = [(x, y) for x, y in earlier if x.start == best]
                if len(last) != 1:
                    counts['tied'] += 1
                    continue
                x, y = last[0]
                gap = (b.start-a.start)-(y.start-x.start)
                if abs(gap-decoy*SEC) <= 50*MS:
                    trials.append((a, b))
        counts['window'] += len(trials)
        for a, b in unique(trials):
            groups[a.day].append((a, b))
    if details:
        print('candidate counts', dict(counts))
    return groups


def errors(a, b, cap):
    x = a.marks
    lags = [v-u for u, v in zip(x, b.marks)]
    end = lags[-1]-lags[0]
    losses = []
    for i in range(1, len(x)-1):
        y = lags[i]-lags[0]
        frac = (x[i]-x[0])/(x[-1]-x[0])
        portions = (0.5, frac, i/(len(x)-1), 1-frac)
        losses.append([min(cap, abs(y-end*p)/MS) for p in portions])
    return tuple(map(mean, zip(*losses)))


def score(name, data, keep=lambda a,b: True, cap=float('inf'), details=False):
    daily, all_losses = [], []
    for day, group in sorted(data.items()):
        trials = [(a, b, errors(a, b, cap)) for a, b in group if keep(a, b)]
        if not trials:
            continue
        losses = [z for a, b, z in trials]
        all_losses.extend(losses)
        daily.append(tuple(map(mean, zip(*losses))))
        if details:
            print(day, len(losses), sum(len(a.gaps)-1 for a, b, z in trials), rounded(daily[-1]))
            for a, b, z in trials:
                print('row', a.line, b.line, len(a.gaps)+1, rounded(z))
    if not daily:
        print(name, 'empty')
        return
    print(name, len(all_losses), len(daily), rounded(map(mean, zip(*daily))),
          'wins ties', sum(x > y for x,y,*_ in all_losses), sum(x == y for x,y,*_ in all_losses),
          'medians', rounded(map(median, zip(*all_losses))))
    if details:
        print('date omission savings', rounded(mean(x-y for j,(x,y,*_) in enumerate(daily)
                                                    if j != i) for i in range(len(daily))))


def rounded(numbers):
    return tuple(round(x, 7) for x in numbers)


def main():
    pairs, details = load()
    data = match(pairs, 2, 0, True)
    print('rigid, elapsed, rank, reverse (ms)')
    score('primary', data, details=details)
    score('capped', data, cap=1)
    score('>=6', data, lambda a,b: len(a.gaps) >= 5)
    score('gaps', data, lambda a,b: max(abs(x-y) for x,y in zip(a.gaps,b.gaps)) <= 2*MS)
    for ms in (1, 4):
        score(f'{ms}ms', match(pairs, ms, 0))
    score('reversed tags', match([(b,a) for a,b in pairs], 2, 0))
    print('decoys', [(i, sum(map(len, match(pairs, 2, i).values())))
                     for i in range(-5, 6) if i])


if __name__ == '__main__':
    main()
