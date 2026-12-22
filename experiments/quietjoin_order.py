"""T-789. Locate numbered WAVs by ordered lengths, independently of the signal."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from pathlib import Path
import sys
import wave

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quietjoin_edges import PIN, SHA, read, wham
from quietjoin_march import ROWS


def catalogue(path, retag):
    calls = {}
    rows = read(path, PIN)
    for row in rows:
        d = Fraction(row["Duration"])
        if d > 0 and int(row["nClicks"]) >= 2:
            k = int(row["codaNUM2018"])
            date = datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y")
            assert k not in calls
            calls[k] = date.date().isoformat(), 1+d
    march = {k for k, (day, _) in calls.items() if day == "2015-03-31"}
    labels = read(retag, SHA)
    focus = set()
    for pair in ROWS:
        for tag, n in zip(("sw090a", "sw090b"), pair):
            for row in labels[n-2:n]:
                assert row["Tag"] == tag
                focus.add(int(row["codaNUM2018"]))
    assert focus <= march
    print("catalogue, kept, dates, March 31, disputed", len(rows), len(calls),
          len({d for d, _ in calls.values()}), len(march), len(focus))
    return calls, march, focus


def candidates(calls, wav):
    wham.check(wav)
    index = sorted((length, k) for k, (_, length) in calls.items())
    times = [x for x, _ in index]
    # Direct integer scan in 100 ns ticks to check the fraction range lookup.
    scale = 10**7
    assert all(scale % t.denominator == 0 for t in times)
    ticks = np.array([int(t*scale) for t in times], dtype=np.int64)
    rates, hits = {}, set()
    for i in range(1, 1502):
        with wave.open(str(wav / f"{i}.wav")) as f:
            r, n = f.getframerate(), f.getnframes()
        rates[i] = r
        lo = bisect_left(times, Fraction(n-2, r))
        hi = bisect_right(times, Fraction(n+2, r))
        assert np.array_equal(np.arange(lo, hi), np.flatnonzero(abs(ticks*r-n*scale) <= 2*scale))
        hits.update((i, k) for t, k in index[lo:hi])
    return rates, hits


def scan(calls, rates, pairs, direction):
    def valid(i, k, shift):
        a, b = i+shift, k+direction*shift
        return (a, b) in pairs and rates[a] == rates[i] and calls[k][0] == calls[b][0]

    mapped = set()
    runs = []
    for i, k in sorted(pairs):
        if valid(i, k, -1):
            continue
        n = 1
        while valid(i, k, n):
            n += 1
        if n >= 5:
            runs.append((i, k, n))
            mapped.update((i+j, k+direction*j) for j in range(n))
            print("run", direction, i, i+n-1, k, k+direction*(n-1), calls[k][0], rates[i], n)

    # Independently group by diagonal and enumerate four-flank predictions.
    groups = defaultdict(set)
    for i, k in pairs:
        groups[k-direction*i, calls[k][0], rates[i]].add(i)
    predictions = set()
    for (offset, day, rate), numbers in groups.items():
        for i in numbers:
            k = offset+direction*(i+2)
            if ({i+1, i+3, i+4} <= numbers and k in calls and
                    calls[k][0] == day and rates[i+2] == rate):
                predictions.add((i+2, k))
    centres = predictions & pairs
    check = {(i+j, k+direction*j) for i, k in centres for j in range(-2, 3)}
    assert check == mapped and len(centres) == sum(n-4 for _, _, n in runs)
    print("direction, runs, placements, correct, predictions", direction, len(runs),
          len(mapped), len(centres), len(predictions))
    print("missed centres", sorted(predictions - pairs))
    return mapped


def describe(label, pairs, rates, march, focus):
    print(label, "pairs, files, calls")
    for name, allowed in (("all", None), ("31 March", march), ("disputed", focus)):
        picked = [(i, k) for i, k in pairs if allowed is None or k in allowed]
        print(name, len(picked), len({i for i, k in picked}), len({k for i, k in picked}))
    index = defaultdict(set)
    for i, k in pairs:
        index[i].add(k)
    for r in sorted(set(rates.values())):
        print(label, r, "0, 1, 2+",
              [sum(rate == r and min(2, len(index[i])) == j for i, rate in rates.items())
               for j in range(3)])
    return index


def main(path, retag, wav):
    calls, march, focus = catalogue(path, retag)
    rates, pairs = candidates(calls, wav)
    raw = describe("length", pairs, rates, march, focus)
    mapped = scan(calls, rates, pairs, 1) | scan(calls, rates, pairs, -1)
    kept = describe("run", mapped, rates, march, focus)
    unique = {i: next(iter(v)) for i, v in kept.items() if len(v) == 1}
    print("unique by date", sorted(Counter(calls[k][0] for k in unique.values()).items()))
    print("unplaced", [i for i in rates if not kept[i]])
    print("ambiguous", [(i, sorted(kept[i])) for i in rates if len(kept[i]) > 1])
    print("controls", unique.get(1258) == 4985, unique.get(1260) == 4987)
    print("31 March leads", sorted((i, k) for i, k in unique.items() if k in march))
    print("standalone 31 March fits by outcome",
          Counter("unplaced" if not kept[i] else "ambiguous" if i not in unique
                  else calls[unique[i]][0] for i in rates if raw[i] & march))
    labels = read(retag, SHA)
    for i in rates:
        if not kept[i]:
            for k in sorted(raw[i] & march):
                rows = [(j, row["Tag"]) for j, row in enumerate(labels, 2)
                        if row["codaNUM2018"] == str(k)]
                print("31 March fit outside runs", i, rates[i], k, rows)
    print("disputed pairs", sorted((i, k, unique.get(i)) for i, k in pairs if k in focus))
    for i in (493, 494, 632, 698, 1143, 1183, 1258, 1260):
        print("check", i, sorted(raw[i]), sorted((k, calls[k][0]) for k in kept[i]))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
