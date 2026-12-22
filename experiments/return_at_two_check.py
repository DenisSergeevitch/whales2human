"""Independent replay of the return-at-click-two plan.

Run python3 -I experiments/return_at_two_check.py S01.csv S19A.csv [--cases] [--development-only]
Uses the independent anchor recount alongside this file. No external packages.
"""
from collections import Counter
from contextlib import redirect_stdout
import csv
from dataclasses import dataclass
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
import io
from itertools import accumulate
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import next_role_recount as rc

TAGS = ('sw106a', 'sw114b', 'sw119a', 'sw061b', 'sw078a', 'sw085a', 'sw090a')
THREE_HALVES = F(3, 2)


def read(file, transfer=False):
    path = Path(file)
    if sha256(path.read_bytes()).hexdigest() != rc.PINS[int(transfer)]:
        raise ValueError('Input version mismatch')
    with path.open(encoding='utf-8-sig', newline='') as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            tag = row.get('Tag', row['REC'][:6])
            if transfer and tag != 'sw103a':
                continue
            if not transfer and tag[2:5] not in rc.DATES:
                continue
            gaps = tuple(D(row[f'ICI{i}']) for i in range(1, int(row['nClicks'])))
            yield rc.Train(line, tag, row['REC'], D(row['TsTo']), gaps, int(row['Whale']))


def open_conflicts(rows):
    # Each test row contributes its first two times. All neighboring rows
    # contribute every click, including those from other REC on the same tag.
    bad = set()
    for seq in rc.index_rows(rows, lambda x: x.tag).values():
        events = sorted((t, x.line, i) for x in seq
                        for i, t in enumerate(accumulate(x.g, initial=x.t)))
        lo = 0
        for j, (t, row, i) in enumerate(events):
            while events[lo][0] < t - D('.002'):
                lo += 1
            for k in range(lo, j):
                _, other, index = events[k]
                if other != row:
                    if i < 2:
                        bad.add(row)
                    if index < 2:
                        bad.add(other)
    return bad


def ratio(odds):
    return odds / (1 + odds)


@dataclass(frozen=True)
class Trial:
    current: rc.Train
    past: rc.Train
    last_other: rc.Train
    following: rc.Train
    count_odds: F
    pace: int
    sign: int
    clean: bool

    def result(self):
        if self.following.role == self.last_other.role:
            return 'B'
        return 'A' if self.following.role == self.current.role else 'third'

    def y(self):
        return int(self.result() == 'B')

    def flags(self):
        return self.current.tag, self.current.rec, self.current.line

    def loss(self, sign=None, target=None):
        # Count only, projected pace, cue, reverse cue. Hold the same
        # projected odds fixed when substituting a sign or a target.
        if target is None:
            target = self.y()
        if sign is None:
            sign = self.sign
        powers = [0, self.pace, self.pace+sign, self.pace-sign]
        return tuple((ratio(self.count_odds * THREE_HALVES**k)-target)**2 for k in powers)

    def gain(self, **kwargs):
        scores = self.loss(**kwargs)
        return scores[1]-scores[2]


def trial(a, group, bad):
    if sum(x.t == a.t for x in group) != 1:
        return 'tied anchor'
    if not a.g or not 0 < a.g[0] <= D('.5'):
        return 'gap'
    prev = [x for x in group if a.t - 30 <= x.t < a.t]
    if len(prev) != len(set(x.t for x in prev)):
        return 'tied history'
    past = [x for x in prev if x.role == a.role]
    if not past:
        return 'no earlier A'
    last = past[-1]
    if not last.g or last.g[0] <= 0 or last.t + last.g[0] >= a.t:
        return 'incomplete prior A'
    others = [x for x in prev if x.role != a.role]
    if not others:
        return 'no earlier B'
    b = others[-1]
    later = [x for x in group if x.t > a.t]
    if not later or later[0].t > a.t + 8:
        return 'no next start in window'
    nxt = later[0]
    if len(later) > 1 and later[1].t == nxt.t:
        return 'tied outcome'
    if nxt.t < a.t + a.g[0] + D('.1'):
        return 'too early'
    short = (prev + [a])[-6:]
    hits = sum(x.role == b.role for x in short)
    odds = F(1+hits, 1+len(short)-hits)
    b_past = [x.t for x in others if x.role == b.role]
    pace = 0
    if len(b_past) >= 2:
        delta = (2*a.t - last.t) - (2*b.t - b_past[-2])
        pace = (delta > 0) - (delta < 0)
    sign = int(10*a.g[0] >= 11*last.g[0]) - int(11*a.g[0] <= 10*last.g[0])
    clean = all(x.line not in bad for x in (a, last, b, nxt))
    return Trial(a, last, b, nxt, odds, pace, sign, clean)


def predict(rows):
    bad = open_conflicts(rows)
    by_line = {}
    for group in rc.index_rows(rows, lambda x: x.rec).values():
        group.sort(key=lambda x: x.t)
        for a in group:
            by_line[a.line] = trial(a, group, bad)
    return by_line


def fmt(x):
    return f'{float(x):.10f}'


def daily(qs, func):
    days = rc.index_rows(qs, lambda q: q.current.tag)
    return mean(mean(func(q) for q in day) for day in days.values())


def show(title, qs):
    if not qs:
        print(title, 'empty')
        return
    print(title, 'n', len(qs), 'changed', sum(q.sign != 0 for q in qs),
          'sign', dict(Counter(q.sign for q in qs)),
          'targets', dict(Counter(q.result() for q in qs)),
          'scores count/history/cue/reverse', *(fmt(daily(qs, lambda q: q.loss()[j])) for j in range(4)),
          'gain', fmt(daily(qs, Trial.gain)),
          'improved/worsened', sum(q.gain()>0 for q in qs), sum(q.gain()<0 for q in qs))


def summary(rows, predictions, show_cases):
    indexed = [predictions[a.line] for a in rows]
    print('source rows', len(rows), 'excluded', dict(Counter(t for t in indexed if isinstance(t, str))))
    qs = [t for t in indexed if isinstance(t, Trial)]
    show('primary', qs)
    for tag, group in rc.index_rows(qs, lambda t: t.current.tag).items():
        show(tag, group)
        if len(group) < len(qs):
            print('omit', tag, fmt(daily([q for q in qs if q.current.tag != tag], Trial.gain)))
    for name, subset in [('common', [q for q in qs if q.following.t-q.current.t >= D('.600')]),
                         ('clean', [q for q in qs if q.clean])]:
        show(name, subset)
    shifted = {}
    for group in rc.index_rows(qs, lambda q: q.current.rec).values():
        if len(group) >= 2:
            group.sort(key=lambda q: q.current.t)
            for j, q in enumerate(group):
                shifted[q] = group[j-1].sign
    show('rotatable', list(shifted))
    if shifted:
        print('rotation loss', fmt(daily(shifted, lambda q: q.loss(sign=shifted[q])[2])),
              'gain', fmt(daily(shifted, lambda q: q.gain(sign=shifted[q]))))
    if show_cases:
        for q in sorted(qs, key=Trial.flags):
            print('case', q.current.tag, q.current.line, q.past.line, q.last_other.line, q.following.line,
                  q.result(), q.sign, q.pace, int(q.clean), fmt(ratio(q.count_odds*THREE_HALVES**q.pace)),
                  fmt(ratio(q.count_odds*THREE_HALVES**(q.pace+q.sign))), fmt(q.gain()))


def compare(title, pairs):
    print(title, len(pairs), 'targets (left,right)', dict(Counter((l.y(), r.y()) for l, r in pairs)))
    if pairs:
        print('pooled gain left/right', *(fmt(mean(q[i].gain() for q in pairs)) for i in (0, 1)),
              'swapped gain left/right', *(fmt(mean(q[i].gain(target=q[1-i].y()) for q in pairs)) for i in (0, 1)))


def two_views(rows, predictions, show_cases):
    tag_rows = rc.index_rows(rows, lambda a: a.tag)
    with redirect_stdout(io.StringIO()):
        links = rc.anchors(tag_rows, rc.competing(tag_rows))
    assert len(links) == 225
    pairs = [(predictions[a.line], predictions[b.line]) for a, b in links]
    print('225 anchors: scorable (left,right)',
          dict(Counter((isinstance(l, Trial), isinstance(r, Trial)) for l, r in pairs)))
    eligible = [(l, r) for l, r in pairs if isinstance(l, Trial) and isinstance(r, Trial)]
    aligned = [(l, r) for l, r in eligible
               if abs(l.current.t - l.last_other.t - r.current.t + r.last_other.t) <= D('.100')]
    compare('paired', eligible)
    compare('paired prior B aligned', aligned)
    if show_cases:
        for l, r in eligible:
            print('pair', l.current.line, r.current.line, 'aligned', int((l, r) in aligned),
                  'B', l.last_other.line, r.last_other.line, 'target', l.y(), r.y(),
                  'gain', fmt(l.gain()), fmt(r.gain()), 'swapped',
                  fmt(l.gain(target=r.y())), fmt(r.gain(target=l.y())))


def main(s01, s19a, *options):
    show_cases = '--cases' in options
    print('Development')
    source = list(read(s01))
    results = predict(source)
    summary([x for x in source if x.tag in TAGS], results, show_cases)
    two_views(source, results, show_cases)
    if '--development-only' not in options:
        print('Separate deployment, 2016')
        newer = list(read(s19a, transfer=True))
        assert len(newer) == 134
        summary(newer, predict(newer), show_cases)


if __name__ == '__main__':
    main(*sys.argv[1:])
