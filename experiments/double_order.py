"""See double-order-plan.md for the forecast and comparisons."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
from math import log
from pathlib import Path
from statistics import mean, median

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
    for i in range(len(seq)-2):
        a, b, c = seq[i:i+3]
        counts['triples'] += 1
        if a.role != b.role or a.role == c.role or max(b.t-a.t, c.t-b.t) > 8*S:
            counts['other sequences'] += 1
            continue
        d = next((r for r in seq[i+3:] if r.role == c.role), None)
        if not c.gap:
            counts['missing decision'] += 1
            continue
        t = c.marks[1]
        timely = d is not None and 100*MS <= d.t-t <= 8*S
        counts['loose'] += timely
        if (any(nt[r.t] > 1 for r in (a, b, c)) or not a.gap or not b.gap
                or a.end is None or b.end is None or a.end >= b.t or c.t-b.marks[1] < 100*MS):
            counts['history or timing'] += 1
            continue
        if i+3 < len(seq) and seq[i+3].t <= t:
            counts['intervening at decision'] += 1
            continue
        counts['issued'] += 1
        if not timely:
            counts['early' if d and d.t-t < 100*MS else 'missing timely return'] += 1
            continue
        if nt[d.t] != 1 or not d.gap or c.end is None or c.end >= d.t:
            counts['overlap, tie or incomplete'] += 1
            continue
        cue, target = log(b.gap/a.gap), log(d.gap/c.gap)
        past = [z for z in seq[:i+2] if z.role == c.role and c.t-z.t <= 30*S
                and z.gap and z.marks[1] <= t]
        prior = log(c.gap/past[-1].gap) if past else None
        history = median([log(z.gap/c.gap) for z in past[-2:]]+[0])
        stay, straight = abs(target), abs(target-.5*cue)
        flags = ['AABB' if d == seq[i+3] else 'intervening']
        if abs(b.gap-a.gap)*10 >= a.gap:
            flags.append('large')
        if b.end < c.t:
            flags.append('A_ended')
        yield Trial((a, b, c, d), (stay, straight, abs(target+.5*cue),
                                      abs(target-history), stay-straight),
                    flags, (cue, target, prior))


def report(trials):
    show(trials, ['stay', 'ordered', 'reverse', 'median', 'saving'])
    print('ordered vs reverse wins ties', sum(q.stats[1] < q.stats[2] for q in trials),
          sum(q.stats[1] == q.stats[2] for q in trials))
    groups = defaultdict(list)
    before, after = [], []
    for q in trials:
        a, _, b, _ = q.rows
        groups[q.day, a.rec, a.role, b.role].append(q)
        cue, target, prior = q.aux
        if prior is not None:
            before.append((q.day, abs(prior)-abs(prior-.5*cue)))
            after.append((q.day, q.stats[-1]))
    print('prior and actual change gain', len(before), equal_date(before), equal_date(after))
    real, shifted = [], []
    for group in groups.values():
        if len(group) < 2:
            continue
        for q in group:
            real.append((q.day, q.stats[1]))
            alt = [abs(q.aux[1]-.5*z.aux[0]) for z in group if z is not q]
            shifted.append((q.day, mean(alt)))
    print('rotatable real shifted', len(real), equal_date(real), equal_date(shifted))


def optimum(trials, fixed=None):
    # Absolute loss is linear between consecutive zero-residual weights.
    by_tag = defaultdict(list)
    weights = {0., 1.}
    for q in trials:
        x, y, _ = q.aux
        if x and 0 < y/x < 1:
            weights.add(y/x)
        by_tag[q.day].append((x, y))

    def gain(w):
        return mean(mean(abs(y)-abs(y-w*x) for x, y in rows) for rows in by_tag.values())

    best = max(sorted(weights), key=gain)
    print('post hoc best weight, saving', round(best, 8), round(gain(best), 8))
    if fixed is not None:
        print('development weight later', round(gain(fixed), 8))
    return best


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
    return trials


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    parser.add_argument('--details', action='store_true')
    opts = parser.parse_args()
    if sha256(opts.path.read_bytes()).hexdigest() != PIN:
        raise ValueError('Check S19A file version')
    first, second = [panel(opts.path, group, opts.details) for group in (DEV, LATER)]
    optimum(second, optimum(first))
