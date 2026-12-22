"""Compare two agreeing pulse votes with equally many single-recorder votes."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations, groupby
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

SOURCE = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
# Suspected release in tag seconds, as in dive.py.
RELEASE = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485,
               sw106a=30655, sw106b=32175, sw114b=23390, sw119a=33470, sw119b=31620)


class Call(NamedTuple):
    line: int
    day: str
    tag: str
    start: D
    end: D
    gaps: tuple
    focal: str
    pulse: D | None
    rec: str


def load(path):
    if sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError('Check S19A version and line endings')
    series = defaultdict(list)
    with path.open(encoding='utf-8', newline='') as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            n, tag = int(row['nClicks']), row['Tag']
            day = row['Date'][-4:] + '-' + tag[2:5]  # year and day of year
            start = D(row['TsTo'])
            gaps = tuple(D(row[f'ICI{k}'] or '0') for k in range(1, min(n, 41)))
            raw = [D(row[f'IPI{k}'] or '0') for k in range(1, min(n, 40)+1)]
            good = [x for x in raw if x.is_finite() and x > 0 and x != 65535]
            pulse = median(good) if len(good) >= 3 else None
            if len(gaps) != n-1 or not gaps or min(gaps) <= 0:
                gaps = ()
            series[tag].append(Call(i, day, tag, start, start+D(row['Duration']),
                                    gaps, row['Focal'], pulse, row['REC']))
    return series


def links(series, ms):
    # Build reciprocal timing links without either credit or pulse measurements.
    shapes, near, pairs = defaultdict(list), defaultdict(list), defaultdict(list)
    for group in series.values():
        for c in group:
            if len(c.gaps) >= 2:
                shapes[c.day, len(c.gaps)].append(c)
    tol = D(ms)/1000
    for group in shapes.values():
        for a, b in combinations(group, 2):
            if a.tag != b.tag and all(abs(x-y) <= tol for x, y in zip(a.gaps, b.gaps)):
                near[a.line].append(b)
                near[b.line].append(a)
    for group in series.values():
        for a in group:
            if len(a.gaps) < 3:
                continue
            for b in near[a.line]:
                if (a.tag < b.tag and sum(z.tag == b.tag for z in near[a.line]) == 1
                        and sum(z.tag == a.tag for z in near[b.line]) == 1):
                    pairs[a.tag, b.tag].append((a, b))
    return pairs, near


def early(c):
    return c.tag not in RELEASE or c.end < RELEASE[c.tag] - 30


def reference(a, b, series, near, buffer):
    # Only consult the partner's credit after checking its own clock.
    def conflict(p):
        return (p.tag != b.tag or
                (p.end <= b.start-buffer and p.focal == '1.0'))
    return [c for c in series[a.tag] if c.end <= a.start-buffer and c.focal == '1.0'
            and c.pulse is not None and c.gaps and early(c)
            and not any(conflict(p) for p in near[c.line])]


def vote(value, refs):
    x, y = (abs(value-r) for r in refs)
    return ('A' if x < y else 'B' if x > y else '-'), min(x, y), abs(x-y)


class Event(NamedTuple):
    day: str
    credit: str
    first: tuple
    second: tuple
    joint: str
    lines: tuple
    recs: tuple
    pulse_gap: D


def events(series, ms, buffer, details):
    pairs, near = links(series, ms)
    counts, result = Counter(), []
    for tags, group in sorted(pairs.items()):
        for a, b in group:
            counts['reciprocal'] += 1
            if any(p.tag not in tags for c in (a, b) for p in near[c.line]):
                counts['third tag'] += 1
                continue
            offsets = [(y.start-b.start)-(x.start-a.start) for x, y in group
                       if 0 < a.start-x.start <= 60 and 0 < b.start-y.start <= 60]
            for shift in [-5, 5]:
                counts[f'decoy {shift}'] += any(abs(t-shift) <= D('.1') for t in offsets)
            if not any(abs(t) <= D('.1') for t in offsets):
                counts['no anchor'] += 1
                continue
            if not early(a) or not early(b):
                counts['release'] += 1
                continue
            credit = {('1.0', '0.0'): 'A', ('0.0', '1.0'): 'B', ('0.0', '0.0'): 'N'}
            truth = credit.get((a.focal, b.focal))
            if truth is None:
                counts['double' if a.focal == b.focal == '1.0' else 'unclassified'] += 1
                continue
            if a.pulse is None or b.pulse is None:
                counts['missing pulse'] += 1
                continue
            histories = [reference(u, v, series, near, buffer) for u, v in [(a, b), (b, a)]]
            if min(map(len, histories)) < 3:
                counts['short history'] += 1
                continue
            refs = [median(c.pulse for c in history) for history in histories]
            first, second = (vote(c.pulse, refs) for c in (a, b))
            joint = first[0] if first[0] == second[0] and max(first[1], second[1]) <= D('.1') else '-'
            if '-' in (first[0], second[0]):
                counts['tie'] += 1
            elif first[0] != second[0]:
                counts['disagree'] += 1
            elif joint == '-':
                counts['too far'] += 1
            counts['events'] += 1
            counts['clicks'] += len(a.gaps)+1
            result.append(Event(a.day, truth, first, second, joint, (a.line, b.line),
                                (a.rec, b.rec), abs(a.pulse-b.pulse)))
            if details:
                print('event', a.day, a.line, b.line, truth, a.pulse, b.pulse, *refs,
                      first[0], second[0], joint,
                      *[','.join(str(c.line) for c in h) for h in histories])
    print(ms, 'ms', buffer, 's', dict(counts))
    return result


def precision(group, side, k, closest=False):
    # Score k strongest non-tied votes. Average uniformly over boundary ties.
    if side == 'both':
        votes = [(-max(e.first[1], e.second[1]), int(e.joint == e.credit))
                 for e in group if e.joint != '-']
    else:
        votes = [(-e[side][1] if closest else e[side][2], int(e[side][0] == e.credit))
                 for e in group if e[side][0] != '-']
    cut = sorted(v[0] for v in votes)[-k]
    tied = [hit for strength, hit in votes if strength == cut]
    high = [hit for strength, hit in votes if strength > cut]
    return (sum(high) + (k-len(high))*D(sum(tied))/len(tied))/k


def report(data, label):
    scores = []
    print(label, 'credit to decision', dict(Counter(e.credit+e.joint for e in data)))
    for day, batch in groupby(sorted(data, key=lambda e: e.day), key=lambda e: e.day):
        group = list(batch)
        chosen = [e for e in group if e.joint != '-']
        base = Counter(e.credit for e in group)
        k = len(chosen)
        print(label, day, 'A/B/neither', [base[x] for x in 'ABN'],
              'credit to answer', dict(Counter(e.credit+e.joint for e in chosen)))
        if not k:
            continue
        joint = D(sum(e.joint == e.credit for e in chosen))/k
        row = (joint, precision(group, 2, k), precision(group, 3, k),
               D(max(base['A'], base['B']))/len(group))
        print('precisions', *map(float, row))
        scores.append(row)
    if not scores:
        return
    print(label, 'equal dates', *[float(mean(column)) for column in zip(*scores)])
    if len(scores) > 1:
        for i in [1, 2]:
            delta = [s[0]-s[i] for s in scores]
            print('drop one gains vs', i,
                  *[float(mean(delta[:k]+delta[k+1:])) for k in range(len(scores))])


def followup(original, buffered):
    chosen = [e for e in original if e.joint != '-']
    for label, sample in [('issued', chosen), ('neither', [e for e in chosen if e.credit == 'N'])]:
        print(label, len(sample), 'equal and within .001 ms', sum(e.pulse_gap == 0 for e in sample),
              sum(e.pulse_gap <= D('.001') for e in sample))
    print('error counts', Counter(e.recs for e in chosen if e.joint != e.credit).most_common())
    common = {e.lines for e in original} & {e.lines for e in buffered}
    print('common eligible', len(common))
    by_day = defaultdict(list)
    for e in original:
        by_day[e.day].append(e)
    values = []
    for group in by_day.values():
        k = sum(e.joint != '-' for e in group)
        if k:
            values.append([precision(group, i, k, True) for i in (2, 3)])
    print('primary closest', *[float(mean(c)) for c in zip(*values)])
    for index in range(2):
        values = []
        for day in sorted(by_day):
            groups = [[e for e in s if e.day == day and e.lines in common]
                      for s in (original, buffered)]
            k = min(sum(e.joint != '-' for e in g) for g in groups)
            if not k:
                print('no common answers', day)
                continue
            g = groups[index]
            values.append([precision(g, 'both', k)] +
                          [precision(g, i, k, flag) for flag in [False, True] for i in (2, 3)])
            print('matched', day, k, *map(float, values[-1]))
        print('matched means', *[float(mean(c)) for c in zip(*values)])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('table', type=Path)
    ap.add_argument('--details', action='store_true')
    args = ap.parse_args()
    series = load(args.table)
    samples = []
    for ms, delay in [(2, 2), (2, 30), (1, 2)]:
        data = events(series, ms, delay, args.details)
        samples.append(data)
        report(data, 'all')
        if (ms, delay) == (2, 2):
            report([e for e in data if e.credit != 'N'], 'single-credit')
    followup(samples[0], samples[1])
