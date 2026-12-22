"""See tempo-turn-plan.md for the forecast and comparisons."""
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


def sign(x):
    return (x > 0)-(x < 0)


def select(seq, counts):
    starts = Counter(r.t for r in seq)
    for i in range(len(seq)-4):
        rows = tuple(seq[i:i+5])
        a, b, c, d, e = rows
        counts['windows'] += 1
        if (a.role != c.role or a.role != e.role or b.role != d.role or a.role == b.role
                or [r.focal for r in rows] != ['0.0', '1.0', '0.0', '1.0', '0.0']):
            counts['other labels'] += 1
            continue
        if not all(r.gap for r in rows) or any(y.t-x.t > 8*S for x, y in zip(rows, rows[1:])):
            counts['spacing or missing gap'] += 1
            continue
        u, v, w = c.gap-a.gap, d.gap-b.gap, e.gap-c.gap
        if u*w >= 0:
            counts['no turn'] += 1
            continue
        counts['loose'] += 1
        if any(starts[r.t] != 1 for r in rows) or any(
                y.t-x.marks[1] < 100*MS for x, y in zip(rows, rows[1:])):
            counts['timing'] += 1
            continue
        if any(x.end is None or x.end >= y.t for x, y in zip(rows, rows[2:])):
            counts['active or incomplete'] += 1
            continue
        early = (1+sign(u)*sign(v))/2
        flags = ['peak' if u > 0 else 'trough']
        if min(abs(u), abs(v), abs(w)) >= 5*MS:
            flags.append('hard')
        yield Trial(rows, (1-early, early), flags, (sign(u), sign(v)))


def report(trials):
    show(trials, ['future', 'earlier'])
    groups = defaultdict(list)
    for q in trials:
        a, b = q.rows[:2]
        groups[q.day, a.rec, a.role, b.role].append(q)
    real, shifted = [], []
    for group in groups.values():
        if len(group) < 2:
            continue
        for q in group:
            real.append((q.day, q.stats[-1]))
            alt = [(1+q.aux[0]*other.aux[1])/2 for other in group if q is not other]
            shifted.append((q.day, mean(alt)))
    print('votes earlier', Counter(q.stats[-1] for q in trials))
    print('rotatable real shifted', len(real), equal_date(real), equal_date(shifted))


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
