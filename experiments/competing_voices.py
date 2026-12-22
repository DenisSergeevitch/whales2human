"""See competing-voices-plan.md for the predictions and comparisons."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations
from math import log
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


def select(seq, bad, counts, any_pair=False):
    nt = Counter(r.t for r in seq)
    for b in seq:
        if not b.wearer:
            continue
        counts['B'] += 1
        h = [q for q in seq if b.t-20*S <= q.t < b.t]
        # Keep the last row per label even when the label and focal flag disagree.
        recent = {q.role: q for q in h if q.role != 1}
        if len(recent) < 2:
            counts['few roles'] += 1
            continue
        ordered = sorted(recent.values(), key=lambda q: -q.t)
        pairs = [(ordered[1], ordered[0])]
        if any_pair:
            pairs = [(a, c) for a, c in combinations(h, 2) if a.role != c.role]
        for a, c in pairs:
            if (not a.other or not c.other or not a.gap or not c.gap
                    or nt[a.t]+nt[c.t]+nt[b.t] > 3 or max(a.marks[1], c.marks[1])+100*MS > b.t):
                counts['two cues unavailable'] += 1
                continue
            earlier_last = a.t+4*a.gap > c.t+4*c.gap
            counts['H1 before P'] += earlier_last
            p = next((q for q in reversed(h) if q.role == 1), None)
            if not p or not p.wearer or not p.end or p.end >= b.t or nt[p.t] > 1:
                counts['no usable P'] += 1
                continue
            if {p.line, b.line} & bad:
                counts['credit'] += 1
                continue
            if not b.end:
                counts['incomplete target'] += 1
                continue
            rows = a, c, p, b
            flags = ('both_recent',) if a.t > p.t else ('older_cue',)
            if b.t-p.t <= 5*S:
                flags += ('recent_P',)
            counts['eligible'] += 1
            if earlier_last:
                stay = log(p.gap/MS)
                delta = [(log(q.gap/MS)-stay)/4 for q in (a, c)]
                yield Test('H1', b.t, rows, (log(b.gap/MS), stay, stay+delta[0], stay+delta[1]), flags)
            if p.n >= 3 and b.n >= 3:
                counts['H2 long enough'] += 1
                when = b.t+p.marks[2]-p.t
                projected = [r.t+i*r.gap for r in (a, c) for i in range(1, 5)
                             if r.t+i*r.gap > b.t]
                if projected:
                    counts['H2 future mark'] += 1
                    nearest = min(projected, key=lambda t: (abs(t-when), t))
                    if abs(nearest-when) <= 50*MS:
                        base = (p.marks[2]-p.marks[1])/MS
                        delta = 25 if when >= nearest else -25
                        values = ((b.marks[2]-b.marks[1])/MS, base, base+delta, base-delta)
                        near = any(abs(t-b.marks[2]) <= 50*MS for r in (a, c) for t in r.marks)
                        yield Test('H2', b.t, rows, values, flags+('observed_near' if near else 'far',))

            prev = [next((q for q in reversed(h) if q.role == r.role and q.t < r.t), None)
                    for r in (a, c)]
            if not all(q and q.other and nt[q.t] == 1 for q in prev):
                continue
            counts['H3 periods'] += 1
            low, high = sorted((2*r.t-q.t-b.t)/MS for r, q in zip((a, c), prev))
            duration = (p.end-p.t)/MS
            if 0 < low < duration:
                values = (b.end-b.t)/MS, duration, (low+duration)/2, (min(high, duration)+duration)/2
                occupied = any(b.t < r.t < b.end and r.role in (a.role, c.role) for r in seq)
                yield Test('H3', b.t, rows+tuple(prev), values, flags+('occupied' if occupied else 'open',))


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
    # Multiple cue assignments at a fixed B. Score only one choice per B.
    for key in ('H1', 'H2', 'H3'):
        entries = defaultdict(list)
        for q in groups[key]:
            entries[q.day, q.rows[3].line].append(q)
        panel = []
        for (tag, _), cases in entries.items():
            base = cases[0].losses[0]
            losses = [q.losses[1] for q in cases]
            panel.append((tag, (base, min(losses), max(losses))))
        print('any cues', key, 'assignments', len(groups[key]), 'cases dates base best worst',
              *summary(panel), 'per tag', dict(Counter(d for d, _ in panel)))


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
    groups, generous = defaultdict(list), defaultdict(list)
    counts = Counter()
    for seq in streams.values():
        counts['starts'] += len(seq)
        counts['flagged starts'] += sum(r.line in contested for r in seq)
        seq.sort(key=lambda r: (r.t, r.line))
        for q in select(seq, contested, counts):
            groups[q.key].append(q)
        for q in select(seq, contested, Counter(), any_pair=True):
            generous[q.key].append(q)
    print('panel', tags[0], len(streams), 'recording keys', dict(counts))
    print('cases dates baseline candidate rival saving')
    for key in ('H1', 'H2', 'H3'):
        if not groups[key]:
            print(key, 'no eligible cases')
    for key, qs in sorted(groups.items()):
        if not qs:
            continue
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

    challenge(generous)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    if sha256(args.path.read_bytes()).hexdigest() != PIN:
        raise ValueError('Check pinned S19A file')
    for panel in (DEV, LATE):
        run(args.path, panel, args.details)
