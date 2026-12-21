"""Independent T02 reconstruction. python -I approach_independent.py D > cases.tsv

One headerless line per eligible start. Fields are excerpt, source lines
(current A, previous A, B, next), outcome, history probability, D and q signs,
D and q probabilities, clean flag, stale D and q signs, swapped q sign and
rotated D and q signs. Date summaries and exclusions go to stderr.
"""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_EVEN
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from typing import NamedTuple

import xlrd

SEC = 10**9
DEV = ('sw106a', 'sw114b', 'sw119a', 'sw061b', 'sw078a', 'sw085a', 'sw090a')
# SHA-256 of the 29 sorted checksum lines from inputs.sha256 and S19A.
PIN = '0ffed659c1fe896548dd6ad4bfeab11a5e5447314655bfeb9486380be07d6750'


class Row(NamedTuple):
    line: int
    label: int
    ticks: tuple

    @property
    def t(self):
        return self.ticks[0]

    def ready(self, deadline):
        return len(self.ticks) >= 3 and self.t < self.ticks[1] < self.ticks[2] < deadline


def ns(s):
    return int((Decimal(str(s)) * SEC).to_integral_value(rounding=ROUND_HALF_EVEN))


def read(root):
    raw = defaultdict(list)
    paths = [root/'S01/sperm-whale-dialogues.csv', root/'S19A/retag.csv']
    sheets = sorted((root/'S04').glob('*.xls'))
    lines = ''.join(f'{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root).as_posix()}\n'
                    for p in sorted(paths + sheets))
    if sha256(lines.encode('ascii')).hexdigest() != PIN:
        raise ValueError('Check the S01 and S19A files and the 27 pinned S04 sheets')
    for path in paths:
        with path.open(encoding='utf-8-sig', newline='') as stream:
            table = csv.DictReader(stream)
            for r in table:
                rec = r['REC']
                if ('Tag' in r and r['Tag'] != 'sw103a') or ('Tag' not in r and not rec.startswith(DEV)):
                    continue
                gaps = (ns(r[f'ICI{k}']) for k in range(1, int(r['nClicks'])))
                ticks = tuple(accumulate(gaps, initial=ns(r['TsTo'])))
                raw[rec].append(Row(table.line_num, int(r['Whale']), ticks))
    rejected = Counter()
    for path in sheets:
        s = xlrd.open_workbook(path).sheet_by_index(0)
        if path.stem in ('sw140b_Coda_27', 'sw143a_Coda_8'):
            rejected['disputed'] += 1
        elif any(x not in (0, 1) for x in s.col_values(1, 1)):
            rejected['missing_or_invalid'] += 1
        else:
            for i in range(1, s.nrows):
                ticks = tuple(ns(x) for x in s.row_values(i, 4) if x != '')
                raw[path.stem].append(Row(i+1, int(s.cell_value(i, 1)), ticks))
    print('Excluded sheets', dict(rejected), file=sys.stderr)
    return raw


def collisions(raw):
    # Sweep all clicks, marking only rows whose own first three are exposed.
    by_clock = defaultdict(list)
    for rec, rows in raw.items():
        clock = rec if '_Coda_' in rec else rec[:6]
        for r in rows:
            by_clock[clock].extend((t, rec, r.line, j) for j, t in enumerate(r.ticks))
    dirty = set()
    for events in by_clock.values():
        events.sort()
        left = 0
        for right, (t, rec, line, j) in enumerate(events):
            while t - events[left][0] > SEC // 500:
                left += 1
            for _, other, number, k in events[left:right]:
                if (other, number) != (rec, line):
                    if j < 3:
                        dirty.add((rec, line))
                    if k < 3:
                        dirty.add((other, number))
    return dirty


def cue(previous, current, target):
    def opening(row):
        start, mid, end = row.ticks[:3]
        return end - start, Fraction(start + end - 2*mid, end - start)

    a, x = opening(previous)
    b, y = opening(current)
    c, z = opening(target)
    ratio = Fraction(max(a,c) * min(b,c), min(a,c) * max(b,c))
    span = int(10*ratio >= 11) - int(11*ratio <= 10)

    def shape(q):
        delta = 10 * (abs(x-z) - abs(q-z))
        return int(delta >= 1) - int(delta <= -1)

    return span, shape(y), shape(-y)


def odds_update(p, sign):
    odds = p / (1-p) * Fraction(3, 2)**sign
    return odds / (1+odds)


def predict(rows, i, counts):
    a = rows[i]
    if counts[a.t] > 1:
        return 'tied_A'
    if not a.ready(a.t + 900_000_001):
        return 'bad_A'
    past = [r for r in rows[:i] if a.t - r.t <= 30*SEC]
    if any(counts[r.t] > 1 for r in past):
        return 'tied_past'
    same = [r for r in past if r.label == a.label]
    other = [r for r in past if r.label != a.label]
    if not same:
        return 'no_A'
    if not other:
        return 'no_B'
    old, b = same[-1], other[-1]
    if not old.ready(a.t):
        return 'bad_previous_A'
    if not b.ready(a.t):
        return 'bad_B'

    votes = past[-5:] + [a]
    base = Fraction(1 + sum(r.label == b.label for r in votes), 2 + len(votes))
    history = base
    d, q, swap = cue(old, a, b)
    stale = (None, None)
    b_rows = [r for r in other if r.label == b.label]
    if len(b_rows) >= 2:
        earlier = b_rows[-2]
        diff = (2*a.t - old.t) - (2*b.t - earlier.t)
        history = odds_update(base, int(diff > 0) - int(diff < 0))
        if earlier.ready(a.t):
            stale = cue(old, a, earlier)[:2]

    if i+1 == len(rows):
        return 'end'
    nxt = rows[i+1]
    if nxt.t - a.t > 8*SEC:
        return 'late'
    if counts[nxt.t] > 1:
        return 'tied_next'
    if nxt.t - a.t < SEC:
        return 'early'
    return (a, old, b, nxt), base, history, (d, q), stale, swap


def analyze(raw, dirty):
    losses = defaultdict(list)
    excluded = defaultdict(Counter)
    for rec, rows in sorted(raw.items()):
        date = rec[:5] if '_Coda_' in rec else rec[:6]
        rows = sorted(rows, key=lambda r: r.t)
        counts = Counter(r.t for r in rows)
        accepted = []
        for i in range(len(rows)):
            result = predict(rows, i, counts)
            if isinstance(result, str):
                excluded[date][result] += 1
            else:
                accepted.append(result)
        for i, (four, base, h, signs, stale, swap) in enumerate(accepted):
            rotated = accepted[i-1][3] if len(accepted) >= 2 else (None, None)
            clean = all((rec, r.line) not in dirty for r in four)
            y = int(four[2].label == four[3].label)
            pd, pq = [odds_update(h, sign) for sign in signs]
            print(rec, *(r.line for r in four), y, f'{float(h):.15f}', *signs,
                  f'{float(pd):.15f}', f'{float(pq):.15f}', int(clean),
                  *('NA' if s is None else s for s in (*stale, swap, *rotated)), sep='\t')
            losses[date].append((y, *map(abs, signs), *((v-y)**2 for v in (base, h, pd, pq))))
    return losses, excluded


def report(losses, excluded):
    print('date n B_next changed_D changed_q count history D q gain_D gain_q', file=sys.stderr)
    summary = {}
    for date in (*DEV, 'sw103a', 'sw140', 'sw143'):
        data = losses[date]
        n = len(data)
        yes, d, q, count, h, pd, pq = map(sum, zip(*data))
        summary[date] = [(v/n) for v in (count, h, pd, pq, h-pd, h-pq)]
        print(date, n, yes, d, q, *(f'{float(x):.10f}' for x in summary[date]), file=sys.stderr)
    overall = [sum(column)/len(DEV) for column in zip(*(summary[k] for k in DEV))]
    print('Development date means', *(f'{float(x):.10f}' for x in overall), file=sys.stderr)
    for date, counts in sorted(excluded.items()):
        print(date, 'excluded', counts.total(), dict(counts), file=sys.stderr)


if __name__ == '__main__':
    _, folder = sys.argv
    inputs = read(Path(folder))
    report(*analyze(inputs, collisions(inputs)))
