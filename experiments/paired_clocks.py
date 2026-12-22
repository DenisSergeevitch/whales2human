"""See paired-clocks-plan.md for the predictions and comparisons."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path
from statistics import mean

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DEV = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
LATE = 'sw091a sw097a sw100b sw103a sw115b sw133a sw134a'.split()
MS = 10**6
S = 1000*MS


@dataclass(frozen=True)
class Call:
    line: int
    tag: str
    rec: str
    role: int
    focal: str
    marks: tuple
    n: int

    @property
    def t(self):
        return self.marks[0]

    @property
    def end(self):
        return self.marks[-1] if self.n == len(self.marks) else None

    @property
    def gap(self):
        return self.marks[1]-self.t if len(self.marks) >= 2 else None

    @property
    def wearer(self):
        return self.role == 1 and self.focal == '1.0'

    @property
    def other(self):
        return self.role != 1 and self.focal == '0.0'


def read(path, tags):
    days = {tag[2:5] for tag in tags}  # unique in this version
    streams, focal, marks = defaultdict(list), defaultdict(list), defaultdict(list)
    with path.open(encoding='utf8', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            day = r['Tag'][2:5]
            if day not in days:
                continue
            n = int(r['nClicks'])
            gaps = []
            for j in range(1, n):
                g = round(Decimal(r.get(f'ICI{j}') or '0')*S)
                if g <= 0:
                    break
                gaps.append(g)
            t = round(Decimal(r['TsTo'])*S)
            z = Call(i, r['Tag'], r['REC'], int(r['Whale']), r['Focal'],
                     tuple(accumulate(gaps, initial=t)), n)
            if z.focal == '1.0' and n >= 4 and z.end is not None:
                focal[day, n].append((z, gaps))
            if z.tag in tags:
                streams[z.tag, z.rec].append(z)
                marks[z.tag].extend((t, i) for t in z.marks)
    contested, close = set(), set()
    for group in focal.values():
        for (u, x), (v, y) in combinations(group, 2):
            if u.tag != v.tag and max(abs(a-b) for a, b in zip(x, y)) <= 2*MS:
                contested.update((u.line, v.line))
    for events in marks.values():
        events.sort()
        for i, (t, row) in enumerate(events):
            for j in range(i+1, len(events)):
                u, other = events[j]
                if u-t > 2*MS:
                    break
                if row != other:
                    close.update((row, other))
    return streams, contested, close


@dataclass
class Test:
    key: str
    time: int
    rows: tuple
    values: tuple  # target, unchanged forecast, candidate, rival
    flags: tuple

    @property
    def day(self):
        return self.rows[0].tag

    @property
    def losses(self):
        return tuple(abs(x-self.values[0])
                     for x in self.values[1:])


def clip(t, decision):
    return min(8*S, max(100*MS, t-decision))/MS


def following(seq, r):
    return next((q for q in seq if q.role == r.role and q.t > r.t), None)


def select(seq, bad, counts):
    nt = Counter(r.t for r in seq)
    for u, v in zip(seq, seq[1:]):
        counts['adjacent'] += 1
        a, b = (u, v) if v.wearer else (v, u)
        if not a.other or not b.wearer or v.t-u.t > 1500*MS or nt[u.t]+nt[v.t] > 2:
            counts['pair gate'] += 1
            continue
        pa, pb = [next((r for r in reversed(seq) if r.role == z.role
                        and 0 < z.t-r.t <= 12*S), None) for z in (a, b)]
        if (not pa or not pb or not pa.other or not pb.wearer or
                nt[pa.t]+nt[pb.t] > 2 or not pa.end or not pb.end or
                pa.end >= a.t or pb.end >= b.t):
            counts['prior gate'] += 1
            continue
        if bad & {b.line, pb.line}:
            counts['history disputed'] += 1
            continue
        counts['issued'] += 1
        x, y = following(seq, a), following(seq, b)
        if not x or not y or max(x.t, y.t)-v.t > 8*S:
            counts['missing pair'] += 1
            continue
        if (min(x.t, y.t)-v.t < 100*MS or nt[x.t]+nt[y.t] > 2 or not x.other or not y.wearer
                or not a.end or not b.end or a.end >= x.t or b.end >= y.t):
            counts['early, tied, active or labels'] += 1
            continue
        if y.line in bad:
            counts['target disputed'] += 1
            continue
        rows = pa, pb, a, b, x, y
        raw = 2*a.t-pa.t, 2*b.t-pb.t
        f, g = (clip(t, v.t) for t in raw)
        flags = ('unclipped',) if all(100*MS <= t-v.t <= 8*S for t in raw) else ('clipped',)
        flags += ('active',) if a.end >= y.t or b.end >= x.t else ('ended',)
        gap, mid = abs(f-g), (f+g)/2
        yield Test('H1', v.t, rows, (abs(x.t-y.t)/MS, gap, gap/2, abs(a.t-b.t)/MS), flags)
        yield Test('H2', v.t, rows, ((x.t+y.t-2*v.t)/(2*MS), mid, mid-gap/4, mid+gap/4), flags)
        decision = max(x.t, y.t)
        for key, previous, first, other in [('H3', pb, y, x), ('swapped', pa, x, y)]:
            z = following(seq, first)
            if not z or z.t-decision > 8*S:
                counts[key+' missing'] += 1
                continue
            if (z.t-decision < 100*MS or nt[z.t] > 1 or not first.end or first.end >= z.t
                    or (key == 'H3' and (not z.wearer or z.line in bad))
                    or (key == 'swapped' and not z.other)):
                counts[key+' timing or credit'] += 1
                continue
            t = first.t+(first.t-previous.t)/2
            shift = (other.t-first.t)/2
            scores = tuple(clip(p, decision) for p in (t, t+shift, t-shift))
            yield Test(key, decision, rows+(z,), ((z.t-decision)/MS, *scores), flags)


def summary(rows):
    by_tag = defaultdict(list)
    for day, values in rows:
        by_tag[day].append(values)
    if not rows:
        return (0, 0)
    return (len(rows), len(by_tag),
            *(round(mean(mean(row[i] for row in records) for records in by_tag.values()), 7)
              for i in range(len(rows[0][1]))))


def challenge(groups):
    by_key, results = defaultdict(list), defaultdict(list)
    for q in groups['H2']:
        pa, pb, a, b, x, y = q.rows
        by_key[q.day, a.rec, b.t < a.t].append(q)
    # Forecasts and observations relative to the later onset in milliseconds.
    for qs in by_key.values():
        for q in qs:
            pa, pb, a, b, x, y = q.rows
            t = q.time
            f, g = clip(2*a.t-pa.t, t), clip(2*b.t-pb.t, t)
            leader, laggard = sorted([f, g])
            u, v = ((x.t-t)/MS, (y.t-t)/MS) if f <= g else ((y.t-t)/MS, (x.t-t)/MS)
            move = (laggard-leader)/2

            def pair(left, right):
                return (abs(left-u)+abs(right-v))/2

            def pooled(period):
                return (clip(a.t+period, t)+clip(b.t+period, t))/2

            actual, base, updated, _ = q.values
            lag_first = pair(leader, laggard-move)
            check = (pair(leader, laggard), lag_first, pair(leader-move, laggard),
                     pair(leader-move/2, laggard-move/2), int(v < laggard), int(v < u),
                     abs(base-actual), abs(updated-actual),
                     abs(pooled(min(a.t-pa.t, b.t-pb.t))-actual), abs(pooled(2*S)-actual))
            for label in ('full', 'B_lags' if f <= g else 'A_lags', q.day, *q.flags):
                results[label].append((q.day, check))
            if len(qs) > 1:
                control = mean(abs(actual-base+z.values[1]-z.values[2]) for z in qs if z != q)
                results['substitute'].append((q.day, (abs(updated-actual), control)))
    print('post hoc cases dates pair errors (base laggard leader both), early, switched,',
          'midpoint errors (base update shorter fixed). substitute shows update and control')
    for label, rows in sorted(results.items()):
        print('extra', label, *summary(rows))
    for date in sorted({d for d, _ in results['full']}):
        print('extra delete', date, *summary([(d, vals) for d, vals in results['full'] if d != date]))


def metrics(qs):
    per_date = defaultdict(list)
    for q in qs:
        per_date[q.day].append(q.losses)
    if not qs:
        return (0, 0)
    losses = [mean(mean(t[i] for t in group) for group in per_date.values()) for i in range(3)]
    return (len(qs), len(per_date), *(round(x, 7) for x in losses+[losses[0]-losses[1]]))


def run(path, tags, details):
    streams, contested, close = read(path, tags)
    groups = defaultdict(list)
    counts = Counter()
    for seq in streams.values():
        counts['starts'] += len(seq)
        counts['flagged starts'] += sum(r.line in contested for r in seq)
        seq.sort(key=lambda r: (r.t, r.line))
        for q in select(seq, contested, counts):
            groups[q.key].append(q)
    print('panel', tags[0], len(streams), 'recording keys', dict(counts))
    print('cases dates baseline candidate rival saving')
    for key, qs in sorted(groups.items()):
        qs.sort(key=lambda q: (q.day, q.time, q.rows[0].line))
        used = set()
        for q in qs:
            ids = {r.line for r in q.rows}
            if not ids & used:
                used.update(ids)
                q.flags += ('disjoint',)
            if not ids & close:
                q.flags += ('clear',)
        dates = sorted({q.day for q in qs})
        print(key, 'all', *metrics(qs), 'distinct rows', len({r.line for q in qs for r in q.rows}),
              'keys', len({(q.day, q.rows[0].rec) for q in qs}))
        for tag in dates:
            print(key, tag, *metrics([q for q in qs if q.day == tag]))
        if len(dates) > 1:
            print(key, 'delete', [(t, metrics([q for q in qs if q.day != t])[-1]) for t in dates])
        for flag in sorted({f for q in qs for f in q.flags} | {'clear', 'disjoint'}):
            print(key, flag, *metrics([q for q in qs if flag in q.flags]))
        if details:
            for q in qs:
                print('row', key, *(r.line for r in q.rows), 'values',
                      *(round(x, 8) for x in q.values), 'flags', *q.flags)

    challenge(groups)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    if sha256(args.path.read_bytes()).hexdigest() != PIN:
        raise ValueError('Check pinned S19A file')
    for panel in (DEV, LATE):
        run(args.path, panel, args.details)
