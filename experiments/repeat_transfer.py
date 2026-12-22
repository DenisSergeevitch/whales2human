"""See repeat-transfer-plan.md for the predictions and comparisons."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations
from math import log
from pathlib import Path
from statistics import mean, median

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
        return tuple(abs(x-self.values[0])**(2 if self.key.startswith('H4') else 1)
                     for x in self.values[1:])


def stretch(q):
    gaps = [y-x for x, y in zip(q.marks, q.marks[1:])]
    return log(gaps[-1]/median(gaps[:-1]))


def select(seq, bad, counts):
    nt = Counter(r.t for r in seq)
    for i, b in enumerate(seq):
        if not b.wearer:
            continue
        counts['B'] += 1
        if not i or not seq[i-1].other or nt[b.t] > 1:
            counts['not preceded or tied'] += 1
            continue
        v = seq[i-1]
        h = [r for r in seq[:i] if b.t-r.t <= 20*S]
        source, prior = [list(q for q in h if q.role == role) for role in (v.role, 1)]
        if len(source) < 2 or not prior:
            counts['missing history'] += 1
            continue
        u, p = source[-2], prior[-1]
        rows = u, v, p, b
        if (not u.other or not p.wearer or any(not q.end or nt[q.t] > 1 for q in (u, v, p))
                or u.end >= v.t or max(p.end, v.end) >= b.t):
            counts['timing or labels'] += 1
            continue
        if {p.line, b.line} & bad:
            counts['disputed P or B'] += 1
            continue
        flags = ('P_between',) if u.t < p.t else ('P_before',)
        counts['eligible'] += 1
        if b.end:
            counts['complete'] += 1
            if u.n == v.n and p.n != v.n:
                history = [r for r in prior if r.end][-3:]
                if all(r.wearer and r.line not in bad and r.end < b.t for r in history):
                    rival = round(median(q.n for q in history))
                    extra = tuple(z for z in history if z != p)
                    yield Test('H1', b.t, rows+extra, (b.n, p.n, v.n, rival), flags)
                else:
                    counts['H1 extra history'] += 1
            if (p.gap-u.gap)*(p.gap-v.gap) > 0:
                base = log(p.gap/MS)
                near, far = sorted([log(u.gap/MS), log(v.gap/MS)], key=lambda x: abs(x-base))
                entered = min(u.gap, v.gap) <= b.gap <= max(u.gap, v.gap)
                values = log(b.gap/MS), base, .75*base+.25*near, .75*base+.25*far
                yield Test('H2', b.t, rows, values, flags+('entered' if entered else 'outside',))
            if min(q.n for q in rows) >= 4:
                counts['H3 long enough'] += 1
                x, y, old, goal = map(stretch, rows)
                if min(x, y) > 0 and old <= 0:
                    yield Test('H3', b.t, rows, (goal, old, (old+min(x, y))/2, 0.), flags)
        counts['H4 changed before target'] += u.n != v.n
        if i+1 == len(seq) or seq[i+1].t-b.t > 8*S:
            counts['H4 missing'] += 1
            continue
        z = seq[i+1]
        if (z.t-b.t < 100*MS or nt[z.t] != 1 or not (z.wearer or (z.other and z.role == v.role))
                or z.line in bad):
            counts['H4 early, disputed or other'] += 1
            continue
        aa, bb = max(2*v.t-u.t, b.t), 2*b.t-p.t
        base = .75 if bb < aa else .25 if aa < bb else .5
        values = int(z.wearer), base, base/(2-base), 2*base/(1+base)
        group = 'H4' if u.n != v.n else 'H4_same'
        if z.wearer and b.end and b.end >= z.t:
            flags += ('self_overlap',)
        yield Test(group, b.t, rows+(z,), values, flags)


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
    changed, unchanged = groups['H4'], groups['H4_same']
    print('post hoc H4. cases dates rates (changed same) gains (changed same)')
    for local in (False, True):
        result = []
        for q in changed:
            controls = [r for r in unchanged if r.day == q.day and r.values[1] == q.values[1]
                        and ('P_between' in q.flags) == ('P_between' in r.flags)
                        and (not local or r.rows[0].rec == q.rows[0].rec)]
            if controls:
                result.append((q.day, (q.values[0], mean(r.values[0] for r in controls),
                                      q.losses[0]-q.losses[1],
                                      mean(r.losses[0]-r.losses[1] for r in controls))))
        print('matched same REC' if local else 'matched date', *summary(result))
    policies = [(q.day, (q.losses[0], q.losses[1] if q.key == 'H4' else q.losses[0],
                         q.losses[1])) for q in changed+unchanged]
    print('policies base changed-only all', *summary(policies))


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
