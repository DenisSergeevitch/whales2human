"""See finish-lead-plan.md for the forecast and comparisons."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from statistics import mean

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DEV = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
LATER = 'sw091a sw097a sw100b sw103a sw115b sw133a sw134a'.split()
S = 10**9
MS = S//1000


@dataclass(frozen=True)
class Row:
    line: int
    tag: str
    rec: str
    role: int
    focal: str
    marks: tuple
    complete: bool

    @property
    def t(self):
        return self.marks[0]

    @property
    def end(self):
        return self.marks[-1] if self.complete else None

    @property
    def gap(self):
        return self.marks[1]-self.t if len(self.marks) > 1 else None


def read(path, tags):
    by_rec, by_tag = defaultdict(list), defaultdict(list)
    with path.open(encoding='utf8', newline='') as f:
        for number, r in enumerate(csv.DictReader(f), 2):
            if r['Tag'] not in tags:
                continue
            n = int(r['nClicks'])
            gaps = []
            for j in range(1, n):
                v = round(Decimal(r.get(f'ICI{j}') or '0')*S)
                if v <= 0:
                    break
                gaps.append(v)
            ticks = tuple(accumulate(gaps, initial=round(Decimal(r['TsTo'])*S)))
            row = Row(number, r['Tag'], r['REC'], int(r['Whale']), r['Focal'],
                      ticks, len(ticks) == n)
            by_rec[row.tag, row.rec].append(row)
            by_tag[row.tag].extend((t, number) for t in ticks)
    # Retrospective check, including rows outside the chosen excerpt.
    crowded = set()
    for marks in by_tag.values():
        marks.sort()
        for i, (t, line) in enumerate(marks):
            for j in range(i+1, len(marks)):
                u, other = marks[j]
                if u-t > 2*MS:
                    break
                if line != other:
                    crowded.update((line, other))
    return by_rec, crowded


def equal_date(pairs):
    dates = defaultdict(list)
    for day, value in pairs:
        dates[day].append(value)
    if not dates:
        return None
    return round(mean(mean(values) for values in dates.values()), 6)


def show(rows, labels):
    print('columns', *labels)
    for label in ['all']+sorted({q.day for q in rows})+sorted({f for q in rows for f in q.flags}):
        group = [q for q in rows if label in ('all', q.day) or label in q.flags]
        print(label, len(group), len({q.day for q in group}),
              *(equal_date((q.day, x) for q in group for x in [q.stats[i]])
                for i in range(len(labels))))
    print('drop one date, last column',
          [(day, equal_date((q.day, q.stats[-1]) for q in rows if q.day != day))
           for day in sorted({q.day for q in rows})])


@dataclass
class Trial:
    rows: tuple
    stats: tuple
    flags: list
    aux: tuple

    @property
    def day(self):
        return self.rows[0].tag


def select(seq, counts):
    nt = Counter(r.t for r in seq)
    for i, (a, b) in enumerate(zip(seq, seq[1:])):
        counts['adjacent'] += 1
        if a.role == b.role or a.end is None or b.end is None or b.t >= a.end:
            counts['other or incomplete'] += 1
            continue
        if b.end < a.end-25*MS:
            counts['all reversed endings'] += 1
        decision = max(a.end, b.end)+300*MS
        h = [r for r in seq if a.t-30*S <= r.t < a.t]
        if (b.t-a.t <= 25*MS or nt[a.t] != 1 or nt[b.t] != 1 or
                any(z.end is None or z.end >= decision for z in h)):
            counts['close start, tie or unresolved'] += 1
            continue
        if i+2 < len(seq) and seq[i+2].t <= decision:
            counts['another start by decision'] += 1
            continue
        counts['issued'] += 1
        if i+3 >= len(seq) or seq[i+3].t-decision > 8*S:
            counts['no timely pair'] += 1
            continue
        c, d = seq[i+2:i+4]
        if c.t-decision < 100*MS or d.t-c.t <= 25*MS or nt[c.t] != 1 or nt[d.t] != 1:
            counts['return too early or tied'] += 1
            continue
        if {c.role, d.role} != {a.role, b.role}:
            counts['other order'] += 1
            continue
        if abs(b.end-a.end) <= 25*MS:
            counts['near ending tie'] += 1
            continue
        y = int(c.role == b.role)
        flip = b.end < a.end
        flags = ['reversed' if flip else 'preserved']
        earlier = {r.role: r for r in h}
        clock = None
        if a.role in earlier and b.role in earlier:
            ta, tb = (2*r.t-earlier[r.role].t for r in (a, b))
            clock = .5 if ta == tb else int((tb < ta) == y)
        dur = (b.end-b.t)-(a.end-a.t)
        yield Trial((a, b, c, d), (int(flip == y), y), flags, (dur, clock))


def report(trials):
    show(trials, ['finish correct', 'B first'])
    rev = [q for q in trials if 'reversed' in q.flags]
    print('reversed by date', [(d, sum(q.stats[1] for q in rev if q.day == d),
                               sum(q.day == d for q in rev)) for d in sorted({q.day for q in rev})])
    print('reversed B wins', sum(q.stats[1] for q in rev), 'of', len(rev))
    for label in ('disjoint', 'clear'):
        group = [q for q in rev if label in q.flags]
        print(label, 'reversed', len(group), equal_date((q.day, q.stats[1]) for q in group))
    print('reversed drop date', [(tag, equal_date((q.day, q.stats[1]) for q in rev
                                                 if q.day != tag)) for tag in sorted({q.day for q in rev})])
    for label, sample in [('all', trials), ('reversed', rev)]:
        shared = [q for q in sample if q.aux[1] is not None]
        print('clock', label, len(shared), equal_date((q.day, q.aux[1]) for q in shared),
              'vs finish', equal_date((q.day, q.stats[0]) for q in shared))
    groups = defaultdict(list)
    for q in trials:
        a, b = q.rows[:2]
        groups[q.day, a.rec, a.role, b.role].append(q)
    real, shifted = [], []
    for group in groups.values():
        if len(group) < 2:
            continue
        for q in group:
            a, b = q.rows[:2]
            if 'reversed' in q.flags:
                real.append((q.day, q.stats[1]))
            for z in group:
                if z != q and b.t-a.t+z.aux[0] < -25*MS:
                    shifted.append((q.day, q.stats[1]))
    common = {d for d, _ in real} & {d for d, _ in shifted}
    for label, sample in [('real', real), ('shifted', shifted)]:
        both = [(d, y) for d, y in sample if d in common]
        print(label, 'reversals on shared dates', len(both), equal_date(both))


def panel(path, tags, details):
    data, crowded = read(path, tags)
    counts, trials = Counter(), []
    for seq in data.values():
        seq.sort(key=lambda r: (r.t, r.line))
        counts['starts'] += len(seq)
        trials.extend(select(seq, counts))
    print(tags[0], len(data), 'recording keys', dict(counts))
    trials.sort(key=lambda q: (q.day, q.rows[0].t, q.rows[0].line))
    used = set()
    for trial in trials:
        ids = {r.line for r in trial.rows}
        if not ids & crowded:
            trial.flags.append('clear')
        if not ids & used:
            trial.flags.append('disjoint')
            used.update(ids)
    print('scored', len(trials), 'distinct rows', len({r.line for q in trials for r in q.rows}),
          'recording keys', len({(q.day, q.rows[0].rec) for q in trials}))
    report(trials)
    if details:
        for q in trials:
            print('rows', *(r.line for r in q.rows), 'stats', *(round(x, 8) for x in q.stats),
                  'flags', *q.flags)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    parser.add_argument('--details', action='store_true')
    opts = parser.parse_args()
    if sha256(opts.path.read_bytes()).hexdigest() != PIN:
        raise ValueError('Check S19A file version')
    for group in (DEV, LATER):
        panel(opts.path, group, opts.details)
