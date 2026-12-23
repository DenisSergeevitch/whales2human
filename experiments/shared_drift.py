"""See shared-drift-plan.md for the forecast and comparisons."""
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
    issued = defaultdict(list)
    queries = []
    for a in seq:
        decision = a.t+600*MS
        h = [r for r in seq if a.t-30*S <= r.t < a.t]
        recent = {r.role: r for r in h if r.role != a.role}
        if len(recent) < 2:
            counts['few roles'] += 1
            continue
        if len({r.t for r in h}) < len(h) or any(
                not r.complete or not r.gap or r.end >= a.t for r in h):
            counts['history'] += 1
            continue
        if not a.gap or a.marks[1] > decision or any(
                a.t <= r.t <= decision and r != a for r in seq):
            counts['cue or concurrent start'] += 1
            continue
        b, c = sorted(recent.values(), key=lambda r: -r.t)[:2]
        counts['issued'] += 1
        issued[a.role].append(a)
        d, e = [next((r for r in seq if r.t > decision and r.role == z.role), None)
                for z in (b, c)]
        if any(r and r.t-decision < 100*MS for r in (d, e)):
            counts['early'] += 1
            continue
        if not d or not e or max(d.t, e.t)-decision > 12*S:
            counts['missing pair'] += 1
            continue
        if abs(d.t-e.t) <= 25*MS or not d.gap or not e.gap:
            counts['close or missing opening'] += 1
            continue
        queries.append((a, b, c, d, e, h))

    for a, b, c, d, e, h in queries:
        base = (log(b.gap)+log(c.gap))/2
        target = (log(d.gap)+log(e.gap))/2
        past = mean(median([log(z.gap) for z in h if z.role == r.role][-3:]) for r in (b, c))

        def error(z):
            return abs(.75*base+.25*log(z.gap)-target)

        stay, cue = abs(base-target), error(a)
        shifted = [error(r) for r in issued[a.role] if r != a]
        flags = ['outside' if (a.gap-b.gap)*(a.gap-c.gap) > 0 else 'inside']
        early, late = sorted((d, e), key=lambda r: r.t)
        flags.append('concurrent' if late.t < early.marks[1] else 'separate')
        if shifted:
            flags.append('rotatable')
        closer = sum(abs(log(y.gap/a.gap)) < abs(log(x.gap/a.gap))
                     for x, y in ((b, d), (c, e)))
        yield Trial((a, b, c, d, e), (stay, cue, abs(past-target), stay-cue),
                    flags, (mean(shifted) if shifted else None, closer))


def report(trials):
    show(trials, ['stay', 'cue', 'median', 'saving'])
    print('closer counts', Counter(q.aux[1] for q in trials))
    print('outside closer counts', Counter(q.aux[1] for q in trials if 'outside' in q.flags))
    print('shifted', equal_date((q.day, q.aux[0]) for q in trials if q.aux[0] is not None))
    print('distinct returns', len({r.line for q in trials for r in q.rows[-2:]}))
    # Force one forecast per unordered pair. Extremes need not be attainable online.
    pairs = defaultdict(list)
    for q in trials:
        pairs[q.day, tuple(sorted(r.line for r in q.rows[-2:]))].append(q.stats[-1])
    print('distinct pairs and gain bounds', len(pairs),
          *(equal_date((day, fn(values)) for (day, _), values in pairs.items())
            for fn in (min, max)))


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
        ids = {r.line for r in trial.rows[-2:]}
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
