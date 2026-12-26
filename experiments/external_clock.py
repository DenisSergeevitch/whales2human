"""First-stage clock audit for external-clock-plan.md. No field outcome joins."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


def module(name, digest):
    path = Path(__file__).with_name(name)
    if (not __debug__ or path.is_symlink() or path.stat().st_size > 100_000
            or sha256(path.read_bytes()).hexdigest() != digest):
        raise ValueError(f"Check assertions and {name}")
    return SimpleNamespace(**runpy.run_path(str(path)))


reader = module("external_clock_input.py",
                "5495d9045e38c6adf088e6f3cf9e8e4d63146a25decfdb0b283ce584ba714dd4")
sweep = module("external_clock_sweep.py",
               "f1165f3f24a79cb54851bf3da705851a8b55a6532f8934f1cd90f65a1ffdc47d")
model = module("external_clock_model.py",
               "aa10ce377a1ffdc0439f9891f9d2a0c8aacd0eb00deb19d35ae51e822869389c")
assert reader.MS == sweep.MS
MS = reader.MS
EARLIER = "106a 114b 119a 061b 078a 085a 090b".split()
LATER = "091a 097a 100a 103a 115b 133a 134a".split()
MAY = ["140", "143"]


def synthetic():
    model.synthetic()
    sweep.synthetic()
    for copied in ((0, 2), (1,)):
        # No direct response, yet every active copied exposure gains.
        fit = model.Fit()
        stream = sweep.latent(copied)
        for cell in sweep.cells(stream, outcomes=True):
            fit.add(cell.keys, cell.weight, cell.m, cell.x, cell.n, cell.k)
        for c in sweep.cells(stream, outcomes=True):
            law = fit.issue(c.keys, c.m, c.x)
            score = law(c.n, c.k)
            if c.m and c.n:
                assert score.gain > 0
            else:
                assert score.gain == 0
    print("Synthetic clocks, masks, predictive laws and counterexamples passed")


def dates(streams):
    group = {k: [k] for k in streams if len(k) == 4}
    for date in ("140", "143", "140a", "140b"):
        group[date] = sorted(k for k in streams if k.startswith("sw"+date))
        assert group[date]
    return group


def prefixes(streams, roster):
    for name in roster:
        for cell in sweep.cells(streams[name]):
            assert not cell.target and not cell.n
            yield name, cell


def histogram(counts):
    return {str(k): round(float(v), 6) for k, v in sorted(counts.items())}


def census(streams):
    available = [set(), set(), set()]
    for _, c in prefixes(streams, EARLIER):
        for seen, key in zip(available, c.keys):
            seen.add(key)
    passing = set()
    for date, names in sorted(dates(streams).items()):
        by_count, by_open, by_half, by_recent = (Counter() for _ in range(4))
        rows, recs, sides = set(), set(), [set(), set()]
        empty = 0
        overlap = [0, 0, 0]
        for name, c in prefixes(streams, names):
            assert c.m == len(c.cue)
            if c.keys[0] == (0, 0, 0):
                empty += c.weight
            by_count[c.m] += c.weight
            by_open[c.keys[0][1:]] += c.weight
            if c.m:
                by_half[c.x] += c.weight
                by_recent[int(c.recent)] += c.weight
                rows.update((name, i) for i in c.cue)
                recs.update(streams[name][1][i][0] for i in c.cue)
                if c.m == 1 and c.recent:
                    sides[int(c.x)].add((name, c.cue[0]))
                for j, key in enumerate(c.keys):
                    if key in available[j]:
                        overlap[j] += c.weight
        expected = sum(Fraction(max(0, streams[k][0]-4600*MS), 200*MS) for k in names)
        assert expected == by_count.total() == by_open.total()
        assert by_half.total() == by_recent.total() == expected - by_count[0]
        sizes = [len(side) for side in sides]
        if min(sizes) >= 2:
            passing.add(date)
        print(date, "weight, exposed, rows, recordings, late and early gate rows, key overlap",
              round(float(expected), 6), round(float(by_half.total()), 6),
              len(rows), len(recs), *sizes, *(round(float(w), 6) for w in overlap))
        print("  empty", round(float(empty), 6))
        print("  m", histogram(by_count), "openings", histogram(by_open))
        print("  X", histogram(by_half), "recent", histogram(by_recent))
    later = len(passing.intersection(LATER))
    may = len(passing.intersection(MAY))
    print("Dates clearing support, later, May", later, may, "gate", later >= 4 and may == 2)
    return later >= 4 and may == 2


if __name__ == "__main__":
    synthetic()
    if len(sys.argv) > 1:
        census(reader.load(sys.argv[1]))
