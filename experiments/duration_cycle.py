"""Score orientation in local S01 duration triples. See duration-cycle-plan.md."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean

DIGEST = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
# Development tags from T-284 and suspected release flags from dive.py.
FLAGS = {'sw106a': 30655, 'sw114b': 23390, 'sw119a': 33470,
         'sw061b': 26830, 'sw078a': 35600, 'sw085a': 34260, 'sw090a': None}
EPS = Decimal('0.002')


def gaps(row):
    return tuple(Decimal(row[f'ICI{i}']) for i in range(1, 5))


def score(tag, rows, details):
    groups = defaultdict(list)
    other = []
    counts = Counter()
    for line, row in rows:
        rec = row['REC']
        if rec.startswith(tag) and row['Whale'] == '1':
            groups[rec].append((Decimal(row['TsTo']), line, row))
        elif rec.startswith(tag[:5]) and not rec.startswith(tag) and row['nClicks'] == '5':
            other.append(gaps(row))

    for marks in groups.values():
        starts = Counter(x[0] for x in marks)
        run = []
        for start, line, row in sorted(marks):
            counts['marks'] += 1
            delta = gaps(row)
            duration = sum(delta)
            flag = FLAGS[tag]
            if starts[start] > 1:
                reason = 'tied'
            elif row['nClicks'] != '5':
                reason = 'other_count'
            elif flag and start + duration >= flag - 30:
                reason = 'late'
            elif any(max(abs(a-b) for a, b in zip(delta, candidate)) < EPS
                     for candidate in other):
                reason = 'disputed'
            else:
                reason = None
            if reason:
                counts[reason] += 1
                run.clear()
                continue
            counts['kept'] += 1
            if run and (start <= last_end or start > last_start + 10):
                counts['broken_links'] += 1
                run.clear()
            if not run:
                counts['runs'] += 1
            last_start, last_end = start, start + duration
            run.append((line, duration))
            if len(run) < 3:
                continue

            counts['triples'] += 1
            if len(run) == 3:
                counts['long_runs'] += 1
                counts['used_marks'] += 2
            counts['used_marks'] += 1
            lines, (a, b, c) = zip(*run[-3:])
            # In a closed circuit two upward edges imply one larger drop.
            changes = (b-a, c-b, a-c)
            if min(map(abs, changes)) <= EPS:
                event = 'skip'
            elif sum(d > 0 for d in changes) == 2:
                event = 'hit'
            else:
                event = 'miss'
            counts[event] += 1
            if len(run) % 3 == 0:
                counts['disjoint_' + event] += 1
            if details:
                print(tag, lines, event)
    print(tag, len(groups), 'REC', dict(counts))
    return counts


def summarize(days, prefix):
    wins = [d[prefix+'hit'] for d in days]
    trials = [w+d[prefix+'miss'] for w, d in zip(wins, days)]
    rates = [w/n for w, n in zip(wins, trials) if n]
    if len(rates) < 2:
        print('Insufficient dates')
        return
    # All observed rates are exact rationals to avoid rounding ties in the tail.
    from fractions import Fraction
    values = [Fraction(w, n) for w, n in zip(wins, trials) if n]
    tail = sum(sum(v) >= sum(values) for v in product(*[(r, 1-r) for r in values]))
    leave = [mean(rates[:i]+rates[i+1:]) for i in range(len(rates))]
    print(prefix or 'sliding', sum(wins), '/', sum(trials), 'dates', len(rates),
          'mean', round(mean(rates), 6), 'tail', tail, '/', 2**len(rates),
          'leave-one-out', round(min(leave), 6), round(max(leave), 6))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('csv_path', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    if sha256(args.csv_path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('Expected the pinned S01 dialogue CSV')
    with args.csv_path.open(encoding='utf-8-sig', newline='') as source:
        rows = list(enumerate(csv.DictReader(source), 2))
    days = [score(tag, rows, args.details) for tag in FLAGS]
    summarize(days, '')
    summarize(days, 'disjoint_')
