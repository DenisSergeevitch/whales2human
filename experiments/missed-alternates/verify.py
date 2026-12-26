"""Recount eligible intervals and check pulse decisions by direct summation."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
import runpy
import sys

import numpy as np
from scipy.signal import sosfiltfilt

ch = runpy.run_path(str(Path(__file__).with_name("check.py")))
F = 16000


def recount(groups, script):
    totals = np.zeros(4, int)
    draw = np.random.default_rng(13400)
    queries = defaultdict(list)
    for (file, _), times in sorted(groups.items()):
        t = sorted(times)
        ticks = [round(x*80000) for x in t]
        gaps = [b-a for a, b in zip(ticks, ticks[1:])]
        eligible = sorted(x for x in gaps if 200000 < x < 640000)
        if len(eligible) < 5:
            totals[0] += 1
            continue
        i, r = divmod(len(eligible)-1, 4)
        quart = ((4-r)*eligible[i]+r*eligible[i+1])/4
        beat = median(x for x in eligible if 2*x < 3*quart)
        singles = {i for i, g in enumerate(gaps) if 9*beat <= 10*g <= 11*beat}
        longs = {i for i, g in enumerate(gaps) if 9*beat <= 5*g <= 11*beat}
        pairs = sum(i+1 in longs for i in longs)
        totals[1:] += [pairs, pairs > 0, bool(longs)]
        for hidden, ix in [(False, sorted(longs)), (True, sorted(i for i in singles if i+1 in singles))]:
            for i in ix:
                x = draw.uniform(-1, 1)
                shift = (.25+.15*x) if x >= 0 else -(.4+.15*x)
                queries[file].append((t[i], t[i+1+hidden], t[i+1] if hidden else None,
                                      {i-1, i-2}.issubset(singles), .06*beat/80000, shift*beat/80000))
    for file, qs in queries.items():
        for row, q in zip(qs, script[file], strict=True):
            assert row[:4] == (q.a, q.b, q.target, q.prior)
            assert np.allclose(row[4:], [q.width, q.shift], atol=1e-12, rtol=0)
    return totals


def direct(x):
    # Same bandpass. Sum 128 consecutive samples independently at each center.
    z = sosfiltfilt(ch["SOS"], x)
    e = np.convolve(np.pad(z*z, (64, 63), mode="symmetric"), np.ones(128)/128, "valid")
    del z
    steps = np.pad(e[::160], 150, mode="symmetric")
    m = np.lib.stride_tricks.sliding_window_view(steps, 301)
    for i in range(0, len(m), 2048):
        floors = np.median(m[i:i+2048], axis=1).clip(min=1e-20)
        block = e[160*i:160*(i+2048)]
        block /= floors.repeat(160)[:len(block)]
    return e


def independent(s, q):
    centers = [q.a, q.b, (q.a+q.b)/2, (q.a+q.b)/2+q.shift]
    widths = [.025, .025, q.width, q.width]
    if q.target is not None:
        centers.append(q.target)
        widths.append(.025)
    spans = [(round(a*F)-round(w*F), round(a*F)+round(w*F)+1)
             for a, w in zip(centers, widths)]
    if any(a < 0 or b > len(s) for a, b in spans):
        return None
    values = [np.max(s[a:b]) for a, b in spans]
    weak = len(values) == 5 and values[4] < min(values[:2])
    a, b = spans[2]
    pos = a+np.flatnonzero(s[a:b] == values[2])[0]
    inside = len(values) == 5 and a <= round(q.target*F) < b
    good = [v >= 4 and v*8 >= min(values[:2]) for v in values[2:4]]
    return (all(z >= 4 for z in values[:2]), weak, inside, *good,
            good[0] and len(values) == 5 and spans[4][0] <= pos < spans[4][1])


def main():
    groups = ch["labels"]()
    qs, tally = ch["design"](groups)
    totals = recount(groups, qs)
    assert (tally == totals).all()
    count = Counter()
    for name, pin in sorted(ch["manifest"]().items()):
        x = ch["audio"](Path(sys.argv[1])/name, pin)
        for signal in x:
            s = ch["strength"](signal)
            original = [ch["probe"](s, q) for q in qs[name]]
            del s
            z = direct(signal)
            verify = [independent(z, q) for q in qs[name]]
            del z
            assert original == verify
            count["channels"] += 1
            count["decisions"] += len(original)
        del x, signal
    print("queries, same omission and shifted times", sum(map(len, qs.values())))
    print("paired long gaps", totals[1])
    print("file channels, pulse decisions identical", count["channels"], count["decisions"])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    main()
