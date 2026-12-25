"""T-795 independent interval sweep and audit of all original candidates."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader, reader
from fractions import Fraction
from hashlib import sha256
from io import TextIOWrapper
from pathlib import Path
from statistics import mean
import sys
from zipfile import ZipFile

import rdata

S = 1_000_000_000
W = 60*S


def data(archive, minutes):
    assert sha256(archive.read_bytes()).hexdigest() == (
        '2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5')
    assert sha256(minutes.read_bytes()).hexdigest() == (
        '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb')
    events = defaultdict(list)
    with ZipFile(archive) as z, z.open('IsojunnoMiller_2018_btab.csv') as f:
        source = reader(TextIOWrapper(f))
        assert next(source)[1:4] == ['ind', 'sfromtot', 'duration']
        for row in source:
            if row[1].startswith('sw'):
                start, duration = (round(Fraction(x)*1000)*10**6 for x in row[2:4])
                events[row[1]].append((start, start+duration))
    raw = rdata.read_rda(minutes)['mtab']
    raw['number'] = range(1, len(raw)+1)
    grid = defaultdict(dict)
    fields = ['Tag_ID', 'sfromtot', 'nBUZZ', 'BUZZ_prop', 'RC_prop', 'number']
    for tag, time, n, b, c, row in raw[fields].dropna().itertuples(index=False, name=None):
        t, d, r = (round(Fraction(str(v))*S) for v in (time, b, c))
        grid[tag][t] = (int(n), d, r, row)
    return events, grid


def intersect(records, t):
    # Build the union by sweeping signed changes at clipped endpoints.
    inside = [(max(0, a-t), min(W, b-t)) for a, b in records if a < t+W and t < b]
    changes = Counter()
    for u, v in inside:
        changes[u] += 1
        changes[v] -= 1
    occupied = active = previous = 0
    for x, step in sorted(changes.items()):
        if active:
            occupied += x-previous
        previous = x
        active += step
    assert active == 0
    return occupied


def audit(records, table):
    starts, ends = zip(*sorted(records))
    times = sorted(table)
    # Binary searches for all events touching each minute. Strictly ordered
    # end times are checked before using this search.
    assert tuple(sorted(ends)) == ends
    overlap, good = {}, {}
    for t in times:
        lo, hi = bisect_right(ends, t), bisect_left(starts, t+W)
        overlap[t] = [(starts[i], ends[i]) for i in range(lo, hi)]
        n, b, c, _ = table[t]
        good[t] = min(n, b, c) >= 0 and b+c <= W
    actual = {t: (sum(t <= a < t+W for a, _ in subset), intersect(subset, t))
              for t, subset in overlap.items()}

    def qualifies(t, shift):
        for q in range(t-5*W, t+6*W, W):
            if not good.get(q) or q-shift not in actual:
                return False
            count, total = actual[q-shift]
            n, b, _, _ = table[q]
            if count != n or abs(total-b) > S//4:
                return False
        if len(overlap[t-shift]) != 1:
            return False
        a, b = overlap[t-shift][0]
        return (a+shift >= t and b+shift <= t+W and table[t][2]+b-a <= W)

    for t in times:
        n, duration, search, row = table[t]
        if n != 1 or min(duration, search) <= 0 or len(overlap[t]) != 1:
            continue
        a, b = overlap[t][0]
        if not t <= a < b <= t+W:
            continue
        if abs(duration-(b-a)) > S or search+duration > W+S:
            continue
        necessary_left = search-(t+W-b)
        necessary_right = search-(a-t)
        yield row, min(necessary_left, necessary_right), *(qualifies(t, shift) for shift in (0, -W, W))


def main(archive, minutes, details):
    with details.open(newline='') as f:
        saved = {(r['tag'], int(r['row'])): (int(r['margin_ns']), r['reason'] == 'kept',
                                             r['minus'] == 'True', r['plus'] == 'True')
                 for r in DictReader(f, delimiter='\t')}
    events, grid = data(archive, minutes)
    result = {}
    for tag in events:
        for row, margin, ok, earlier, later in audit(events[tag], grid[tag]):
            result[tag, row] = (margin, ok, earlier, later)
    assert set(saved) == set(result)
    for key in result:
        assert result[key] == saved[key], key
    print('verified margins and eligibility', len(result), 'shifts',
          sum(x[2] for x in result.values()), sum(x[3] for x in result.values()))
    for strict in (False, True):
        scopes = ['all']+sorted({tag[2:4] for tag in events}) if strict else ['all']
        for omit in scopes:
            groups = defaultdict(list)
            for (tag, _), (margin, eligible, _, _) in result.items():
                if tag[2:4] != omit and (eligible or not strict):
                    groups[tag].append(margin)
            values = [v for g in groups.values() for v in g]
            print('strict', strict, 'omit', omit if omit != 'all' else 'none', len(values),
                  [(sum(v > cutoff for v in values),
                    round(mean(mean(v > cutoff for v in g) for g in groups.values()), 8))
                   for cutoff in (S, 2*S)])


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
