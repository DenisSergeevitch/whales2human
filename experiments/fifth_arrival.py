"""Withhold both suffixes when matching S01 prefixes. See fifth-arrival-plan.md."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate, combinations, product, takewhile
from pathlib import Path
from statistics import median
from typing import NamedTuple

SEC = 10**12
MS = SEC // 1000


def ticks(s):
    value = Decimal(s) * SEC
    assert value == int(value)
    return int(value)


class Prefix(NamedTuple):
    row: int
    tag: str
    gaps: tuple
    clicks: tuple


def prefixes(path):
    tags = defaultdict(list)
    with path.open(newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            tag = r['REC'][2:6]
            gaps = tuple(takewhile(lambda t: t > 0, (ticks(r[f'ICI{k}']) for k in (1, 2, 3))))
            clicks = tuple(accumulate(gaps, initial=ticks(r['TsTo'])))
            tags[tag].append(Prefix(row, tag, gaps, clicks))
    return tags


def disputed(rows):
    marks = sorted((t, c.row) for c in rows for t in c.clicks)
    bad = set()
    for i, (t, r) in enumerate(marks):
        for j in range(i + 1, len(marks)):
            u, s = marks[j]
            if u - t > 2 * MS:
                break
            if r != s:
                bad.update((r, s))
    return bad


def lag(link):
    a, b = link
    return b.clicks[0] - a.clicks[0]


def unique(links):
    counts = Counter(c.row for pair in links for c in pair)
    return [(a, b) for a, b in links if counts[a.row] == counts[b.row] == 1]


def lock(tags):
    shifts = (0, -30, 30)
    pools = {s: [] for s in shifts}
    bad = set().union(*(disputed(rows) for rows in tags.values()))
    long = {k: [c for c in v if len(c.gaps) == 3] for k, v in tags.items()}
    print('tag, rows, four marks, disputed among four')
    for k in sorted(tags):
        print(k, len(tags[k]), len(long[k]), sum(c.row in bad for c in long[k]))
    for i, j in combinations(sorted(tags), 2):
        if i[:3] != j[:3]:
            continue
        pairs = [(a, b) for a, b in product(long[i], long[j])
                 if all(abs(x-y) < 2*MS for x, y in zip(a.gaps, b.gaps))]
        votes = Counter(round(Fraction(lag(p), SEC)) for p in pairs).most_common(2)
        print(i, j, len(pairs), votes)
        if not votes or votes[0][1] < 5 or len(votes) == 2 and votes[0][1] == votes[1][1]:
            print('abstain')
            continue
        for s in shifts:
            center = (votes[0][0]+s) * SEC
            window = [p for p in pairs if abs(lag(p)-center) <= 1500*MS]
            alone = unique(window)
            clean = [(a, b) for a, b in alone if a.row not in bad and b.row not in bad]
            print('shift / in window / unique / clean', s, len(window), len(alone), len(clean))
            pools[s].extend(clean)
    frozen = {}
    for s, pairs in pools.items():
        frozen[s] = unique(pairs)
        ids = sorted((a.row, b.row) for a, b in frozen[s])
        lines = ''.join(f'{a}/{b}\n' for a, b in ids)
        print('lock', s, len(pairs), len(ids), hashlib.sha256(lines.encode()).hexdigest(), flush=True)
    return frozen


def disjoint(a, b):
    return (a.tag != b.tag or a.clicks[0] > b.clicks[-1] or b.clicks[0] > a.clicks[-1])


def overlap(pairs):
    return {x.row for p, q in combinations(pairs, 2) for a, b in product(p, q)
            if not disjoint(a, b) for x in (a, b)}


def nearest(links):
    donors = {}
    for a, b in links:
        choices = [(max(abs(u-v) for u, v in zip(a.gaps, c.gaps)), c.row)
                   for c, d in links if disjoint(a, c) and disjoint(b, d)]
        if choices:
            donors[a.row] = min(choices)
    return donors


def error(a, b, gap, target):
    # Twice the signed timing error in ticks. No rounding at the decision boundary.
    lags = sorted(y-x for x, y in zip(a.clicks, b.clicks))
    return 2*(a.clicks[-1]+gap-b.clicks[-1]-target) + lags[1]+lags[2]


def counts(pairs, fifth, tolerance=MS):
    trials = [(a, b) for a, b in pairs if fifth[a.row] > 0]
    hits = sum(fifth[b.row] > 0 and abs(error(a, b, fifth[a.row], fifth[b.row])) <= 2*tolerance
               for a, b in trials)
    return hits, len(trials)


def screen(links, fifth):
    hits, n = counts(links, fifth)
    repeat = sum(min(fifth[a.row], fifth[b.row]) > 0 and abs(b.gaps[-1]-fifth[b.row]) <= MS
                 for a, b in links)
    status = 'abstain' if n < 5 else 'pass' if hits > repeat and 10*hits >= 9*n else 'fail'
    return hits, n, repeat, status


def report(pairs, fifth, sixth, donors):
    ordered = sorted(((a, b) for a, b in pairs if fifth[a.row] > 0),
                     key=lambda p: (p[0].clicks[0], p[0].row))
    both = [(a, b) for a, b in ordered if fifth[b.row] > 0]
    print('both, A only, B only, neither', len(both), len(ordered)-len(both),
          sum(fifth[a.row] <= 0 < fifth[b.row] for a, b in pairs),
          sum(max(fifth[a.row], fifth[b.row]) <= 0 for a, b in pairs))
    print('primary, reversed, half ms', counts(pairs, fifth), counts([(b,a) for a,b in pairs], fifth), counts(pairs, fifth, MS//2))
    for a, b in pairs:
        if fifth[a.row] <= 0:
            print('no A5', a.row, b.row)
    for a, b in ordered:
        e = error(a, b, fifth[a.row], fifth[b.row])
        if fifth[b.row] <= 0 or abs(e) > 2*MS:
            print('miss', a.row, b.row, e/(2*MS) if fifth[b.row] > 0 else 'absent')
            if min(fifth[a.row], fifth[b.row], sixth[a.row], sixth[b.row]) > 0:
                print('sixth ms', (e + 2*(sixth[a.row]-sixth[b.row]))/(2*MS))
            else:
                print('sixth present A/B', sixth[a.row] > 0, sixth[b.row] > 0)
        if (a.row, b.row) in {(3464, 3558), (3451, 3545)}:
            print('119 leverage', a.row, b.row, e/(2*MS) if fifth[b.row] > 0 else 'absent')
    for name, errors in [
        ('median lag', [abs(error(a, b, fifth[a.row], fifth[b.row])) for a, b in both]),
        ('copy A', [2*abs(fifth[a.row]-fifth[b.row]) for a, b in both]),
        ('repeat B', [2*abs(b.gaps[-1]-fifth[b.row]) for a, b in both])]:
        print(name, sum(e <= 2*MS for e in errors), len(ordered),
              'median ms', median(errors)/(2*MS) if errors else None)
    # All nonzero cyclic shifts visit every other donor once.
    hits = sum(fifth[b.row] > 0 and abs(error(a, b, fifth[c.row], fifth[b.row])) <= 2*MS
               for a, b in ordered for c, _ in ordered if a != c)
    print('rotations', hits, len(ordered)*(len(ordered)-1))
    for limit in (None, 2*MS):
        supported = [(a, b) for a, b in ordered if a.row in donors
                     and (limit is None or donors[a.row][0] < limit)]
        hits = 0
        for a, b in supported:
            gap = fifth[donors[a.row][1]]
            hits += min(gap, fifth[b.row]) > 0 and abs(error(a, b, gap, fifth[b.row])) <= 2*MS
        missing = sum(fifth[donors[a.row][1]] <= 0 for a, _ in supported)
        print('all donors' if limit is None else 'close donors', hits, 'vs', counts(supported, fifth),
              'missing', missing)


def run(root):
    name = 'S01/sperm-whale-dialogues.csv'
    path = root / name
    manifest = Path(__file__).with_name('pair-range.sha256')
    sha, = [s.split()[0] for s in manifest.read_text().splitlines() if s.endswith(name)]
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError('wrong S01 checksum')
    frozen = lock(prefixes(path))
    groups = defaultdict(list)
    days = defaultdict(list)
    for a, b in frozen[0]:
        groups[a.tag, b.tag].append((a, b))
        days[a.tag[:3]].append((a, b))
    donors = {k: nearest(v) for k, v in groups.items()}
    rec, fifth, sixth = {}, {}, {}
    with path.open(newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            fifth[row] = ticks(r['ICI4'])
            sixth[row] = ticks(r['ICI5'])
            rec[row] = r['REC']
    for s, links in frozen.items():
        print('shift', s, counts(links, fifth))
    for key, links in groups.items():
        print(key, len(links))
        report(links, fifth, sixth, donors[key])
    pairs = frozen[0]
    bad = overlap(pairs)
    print('date screen tuples give hits, trials, B repeat hits, status')
    for key, links in days.items():
        kept = [(a, b) for a, b in links if {a.row, b.row}.isdisjoint(bad)]
        print('date', key, screen(links, fifth), 'without date',
              counts([p for p in pairs if p not in links], fifth), 'without overlaps', screen(kept, fifth))
        for excerpt in sorted({rec[c.row] for p in links for c in p}):
            kept = [(a, b) for a, b in links if excerpt not in (rec[a.row], rec[b.row])]
            print('omit', excerpt, 'on date', screen(kept, fifth))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    run(parser.parse_args().data)
