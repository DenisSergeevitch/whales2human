"""See pause-anchor-plan.md for the forecast and comparisons."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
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


def clip(x):
    return max(100*MS, min(8*S, x))


def select(seq, counts):
    nt = Counter(r.t for r in seq)
    for i in range(len(seq)-2):
        a, b, c = seq[i:i+3]
        counts['triples'] += 1
        if a.role != c.role or a.role == b.role or max(c.t-b.t, b.t-a.t) > 8*S:
            counts['other sequences'] += 1
            continue
        if any(nt[r.t] > 1 or r.end is None for r in (a, b, c)):
            counts['tie or incomplete'] += 1
            continue
        decision = c.end+200*MS
        if a.end >= c.t or b.end >= decision or (i+3 < len(seq) and seq[i+3].t <= decision):
            counts['active or intervening'] += 1
            continue
        counts['issued'] += 1
        if i+3 == len(seq) or seq[i+3].t-decision > 8*S:
            counts['missing'] += 1
            continue
        d = seq[i+3]
        if d.role != b.role or nt[d.t] > 1 or d.t-decision < 100*MS:
            counts['other, tied or early'] += 1
            continue
        raw = c.t+(b.t-a.t)-decision
        pause = c.end+(b.t-a.end)-decision
        y = d.t-decision
        left, right = clip(raw), clip(pause)
        onset = abs(left-y)/MS
        end = abs(right-y)/MS
        midpoint = abs((left+right)/2-y)/MS
        prior = [r for r in seq[:i] if r.role == b.role and b.t-r.t <= 30*S]
        clock, overdue = None, False
        if prior:
            projection = 2*b.t-prior[-1].t-decision
            clock, overdue = abs(clip(projection)-y)/MS, projection <= 0
        flags = []
        if abs(right-left) >= 100*MS:
            flags += ['primary', 'longer' if pause > raw else 'shorter']
            if left == raw and right == pause:
                flags.append('unclipped')
            if len(a.marks) == len(c.marks):
                flags.append('same_count')
            if raw <= 0:
                flags.append('onset_overdue')
            if pause <= 0:
                flags.append('end_overdue')
        else:
            flags.append('small')
        yield Trial((a, b, c, d), (onset, end, midpoint, onset-end), flags,
                    (raw, pause-raw, y, clock, overdue))


def report(trials):
    # Disjoint primary windows are selected afresh, without consuming small cases.
    primary = [q for q in trials if 'primary' in q.flags]
    for q in trials:
        if 'disjoint' in q.flags:
            q.flags.remove('disjoint')
    used = set()
    for q in primary:
        ids = set(q.rows)
        if ids.isdisjoint(used):
            q.flags.append('disjoint')
            used.update(ids)
    print('small', len(trials)-len(primary),
          equal_date((q.day, q.stats[-1]) for q in trials if 'small' in q.flags))
    show(primary, ['onset', 'ending', 'midpoint', 'saving_ms'])
    print('wins ties', sum(q.stats[-1] > 0 for q in primary),
          sum(q.stats[-1] == 0 for q in primary))
    for status in ('all', False, True):
        group = [q for q in primary if q.aux[3] is not None
                 and (status == 'all' or q.aux[4] == status)]
        print('B clock overdue', status, len(group),
              equal_date((q.day, q.aux[3]) for q in group), 'vs ending',
              equal_date((q.day, q.stats[1]) for q in group))
    groups = defaultdict(list)
    for q in primary:
        a, b = q.rows[:2]
        groups[q.day, a.rec, a.role, b.role].append(q)
    real, shifted = [], []
    for group in groups.values():
        if len(group) < 2:
            continue
        for q in group:
            raw, _, y, _, _ = q.aux
            real.append((q.day, q.stats[1]))
            alt = [abs(clip(raw+z.aux[1])-y)/MS for z in group if z is not q]
            shifted.append((q.day, mean(alt)))
    print('rotatable real shifted', len(real), equal_date(real), equal_date(shifted))


def frontier(panels):
    # Integer times divided as fractions, including crossings between panels.
    weights = {Fraction(0), Fraction(1)}
    groups = []
    for trials in panels:
        by_tag = defaultdict(list)
        for q in trials:
            if 'primary' not in q.flags:
                continue
            raw, change, y = q.aux[:3]
            x = clip(raw+change)-clip(raw)
            z = y-clip(raw)
            w = Fraction(z, x)
            if 0 < w < 1:
                weights.add(w)
            by_tag[q.day].append((x, z))
        groups.append(by_tag)

    def gain(panel, w):
        return mean(mean(abs(z)-abs(z-w*x) for x, z in rows)
                    for rows in panel.values())/MS

    def difference(w):
        return gain(groups[0], w)-gain(groups[1], w)

    corners = sorted(weights)
    for lo, hi in zip(corners, corners[1:]):
        u, v = difference(lo), difference(hi)
        if u*v < 0:
            weights.add(lo+(hi-lo)*u/(u-v))
    for label, panels in [('development', groups[:1]), ('later', groups[1:]), ('both', groups)]:
        best, neg = max((min(gain(g, w) for g in panels), -w) for w in weights)
        print('post hoc', label, 'best weight, saving ms', round(float(-neg), 8),
              round(float(best), 8))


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
    frontier([first, second])
