"""Replay #223, then measure its warning on a clock. No external packages."""
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import median
import sys

DIALOGUES = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SHARED = "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2"
DAYS = {106: "2014-04-16", 114: "2014-04-24", 119: "2014-04-29",
        61: "2015-03-02", 78: "2015-03-19", 85: "2015-03-26", 90: "2015-03-31"}
TAGS = {f"sw{day:03d}{c}": DAYS[day] for day, suffix in
        [(106, "ab"), (114, "ab"), (119, "ab"), (61, "b"), (78, "abc"),
         (85, "a"), (90, "ab")] for c in suffix}
FAULTS = {52, 129, 3514, 110, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219}
TRIGGER = 1_000_000  # integer 0.1 microsecond ticks


@dataclass(frozen=True)
class Call:
    line: int
    date: str
    gaps: tuple

    @property
    def n(self):
        return len(self.gaps)+1

    @property
    def alarm(self):
        return next((k for k, g in enumerate(self.gaps[7:], 9) if g >= TRIGGER), None)

    def lead(self, k):
        if k is None or self.n-k not in (1, 2):
            return -1
        return sum(self.gaps[k-1:])


def opening(gaps):
    a = gaps[:8]
    k = int(a[1] > a[0])
    rate = median(a[k+1:k+7] if a[k] >= .1-1e-10 else a[:6])
    return min(a) >= .015-1e-8 and max(a[:2]) <= .23+1e-7 and .03 <= rate <= .06


def read(path):
    if sha256(path.read_bytes()).hexdigest() != DIALOGUES:
        raise ValueError("dialogues version")
    seen, calls, excluded = defaultdict(list), [], Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(DictReader(stream), 2):
            tag, n = row['REC'][:6], int(row['nClicks'])
            if tag not in TAGS or n < 9:
                excluded['outside' if tag not in TAGS else 'short'] += 1
                continue
            origin = float(row['TsTo'])
            values = (float(row['ICI'+str(i)]) for i in range(1, n))
            times = [origin+t for t in accumulate(values, initial=0)]
            gaps = [b-a for a, b in pairwise(times)]
            group = seen[TAGS[tag], n]
            if any(t != tag and all(abs(a-b) < .002 for a, b in zip(gaps, old)) for t, old in group):
                excluded['later view'] += 1
                continue
            group.append((tag, gaps))
            rounded = [round(g, 7) for g in gaps]
            if not (opening(gaps) and max(gaps[:2]) <= .23+1e-10 and opening(rounded)):
                excluded['opening'] += 1
                continue
            calls.append(Call(line, TAGS[tag], tuple(round(g*10**7) for g in rounded)))
    print('excluded', sorted(excluded.items()), 'eligible', len(calls))
    return calls


def rivals(day, h):
    good = sum(c.lead(c.alarm) >= h for c in day)
    best, negative = max((sum(c.lead(k) >= h for c in day), -k)
                         for k in range(9, max(c.n for c in day)+1))
    return good, best, -negative


def differences(days, h):
    values = [rivals(day, h)[:2] for day in days.values()]
    return tuple(sum(Fraction(n[j], len(day)) for n, day in zip(values, days.values())) /
                 len(days) for j in (0, 1))


def curve(days):
    # These are the only ticks where either success indicator can change.
    at = {0}
    for day in days.values():
        for c in day:
            at.update(c.lead(k)+1 for k in (c.n-2, c.n-1) if k >= 9)
    transitions = []
    for h in sorted(at):
        a, b = differences(days, h)
        sign = (a > b)-(a < b)
        if not transitions or transitions[-1][1] != sign:
            transitions.append((h, sign))
    return transitions, max(at)


def recount(days, h):
    # Reverse search. Each surviving suffix votes for its unique alarm position.
    # Use a separate forward running clock for W01 and group by date afterwards.
    a, b = {}, {}
    for date, day in days.items():
        count, possible = 0, Counter()
        for c in day:
            elapsed = [0]
            first = None
            for i, gap in enumerate(c.gaps):
                elapsed.append(elapsed[-1]+gap)
                if first is None and i >= 7 and gap >= 10**6:
                    first = i+1
            for pos in range(max(8, len(elapsed)-3), len(elapsed)-1):
                if elapsed[-1]-elapsed[pos] >= h:
                    possible[pos+1] += 1
                    count += pos == first
        a[date] = Fraction(count, len(day))
        b[date] = Fraction(max(possible.values(), default=0), len(day))
    assert (sum(a.values())/len(days), sum(b.values())/len(days)) == differences(days, h)


def report(label, calls, detail=True):
    days = defaultdict(list)
    for c in calls:
        days[c.date].append(c)
    a, b = differences(days, 0)
    u, v = differences(days, TRIGGER)
    if label == 'parent':
        cats = Counter(None if c.alarm is None else min(c.n-c.alarm, 3) for c in calls)
        assert (len(calls), cats[1]+cats[2], cats[0], cats[3], cats[None]) == (115, 63, 8, 3, 41)
        assert abs(100*a-49.45) < .01 and abs(100*b-33.21) < .01
        print('zero-lead categories', cats[0], cats[1], cats[2], cats[3], cats[None])
        for left in (1, 2):
            times = sorted((c.lead(c.alarm), c.line) for c in calls
                           if c.alarm and c.n-c.alarm == left)
            print('left, (ticks, line) min, max, median ticks', left,
                  times[0], times[-1], median(v for v, _ in times))
        for t in [2*TRIGGER]:
            print('descriptive 200ms', *(f'{100*float(x):.5f}' for x in differences(days, t)))
    print(label, 'dates', len(days), 'n', len(calls), 'W01, oracle (%), h=0 then h=100ms',
          *(f'{100*float(x):.5f}' for x in (a, b, u, v)))
    steps, last = curve(days)
    print('sign from tick', *steps, 'both zero by', last)
    for t in {0, TRIGGER} | {i for i, sign in steps}:
        recount(days, t)
    if detail:
        print('date n h=0:w,c,k h=100ms:w,c,k')
        for d, day in sorted(days.items()):
            print(d, len(day), *rivals(day, 0), *rivals(day, TRIGGER))
            if label == 'parent':
                print(' W01 misses at 100ms', *[c.line for c in day if c.lead(c.alarm) < TRIGGER])
                print(' zero-deadline advances lost (line:ticks)',
                      *(f'{c.line}:{c.lead(c.alarm)}' for c in day if 0 <= c.lead(c.alarm) < TRIGGER))
        for date in sorted(days):
            report(label+' minus '+date, [c for c in calls if c.date != date], False)


def synthetic():
    def toy(tail):
        return Call(0, 'test', (400000,)*7+tuple(tail))
    for tail, expected in [([TRIGGER, TRIGGER], TRIGGER), ([TRIGGER], -1),
                           ([TRIGGER, TRIGGER-1], TRIGGER-1), ([5]*3, -1),
                           ([TRIGGER, 1, 2, 3], -1)]:
        c = toy(tail)
        assert c.lead(c.alarm) == expected


def main(path):
    synthetic()
    shared = Path(__file__).resolve().parents[2]/'tools/shared-clicks.csv'
    raw = shared.read_bytes().replace(b'\r\n', b'\n')
    if sha256(raw).hexdigest() != SHARED:
        raise ValueError('shared marks version')
    blocked = {int(r[k]) for r in DictReader(raw.decode().splitlines())
               if r['table'] == 'dialogues' for k in ('line', 'other_line')}
    calls = read(path)
    report('parent', calls)
    for name, drop in [('first views', {2494, 2496}), ('other views', {2206, 2208})]:
        report(name, [c for c in calls if c.line not in drop])
    first = [c for c in calls if c.line not in (2494, 2496)]
    keep = [c for c in first if c.line not in blocked | FAULTS and min(c.gaps) >= 10000]
    print('further removals', *[c.line for c in first if c not in keep])
    report('screened', keep)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
