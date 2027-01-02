"""Try to break the score of plan.md. Everything here was chosen after the score. attack.py S06"""
import sys
from pathlib import Path

import numpy as np

import fit
import score as s

FOLDER = Path(sys.argv[1])
W = 600


def line(name, short, long, w=W):
    r, null, p, n = s.compare(short, long, w)
    print(f"  {name}: {r:+.2f}, best other alignment {null.max():+.2f}, p {p:.3f}, {n} moments")


def with_repair(offset, gain, slope):
    """the course of 133b with other numbers in the repair"""
    kept = s.s06.OFFSET, s.s06.GAIN, s.s06.PER_M
    s.s06.OFFSET, s.s06.GAIN, s.s06.PER_M = offset, gain, slope
    out = s.course(FOLDER, s.SHORT, s.CLOCK, s.ON)
    s.s06.OFFSET, s.s06.GAIN, s.s06.PER_M = kept
    return out


long, short = s.course(FOLDER, s.LONG, last=s.LONG_END), s.course(FOLDER, s.SHORT, s.CLOCK, s.ON)
for name, measure in (("news", s.news), ("turn", s.turns)):
    print(f"\n{name}, 10 min")
    a, b = measure(short, W), measure(long, W)
    line("as planned", a, b)

    t, x, _, p = fit.means(FOLDER / f"{s.SHORT}prh13.mat", s.SHORT)
    m = fit.means(FOLDER / f"{s.SHORT}prh13.mat", s.SHORT)[2]
    for half, k in (("first", t < fit.CUT), ("second", t >= fit.CUT)):
        offset, gain, slope = fit.fit(m[k], p[k])[1]
        line(f"repair fitted on the {half} half only", measure(with_repair(offset, gain, slope), W), b)
    offset, gain, slope = fit.fit(m, p, slopes=False)[1]
    line("repair without the slope with depth", measure(with_repair(offset, gain, np.zeros(3)), W), b)

    for seconds in (-120, -60, 60, 120):
        line(f"clock off by {seconds:+d} s", measure((short[0] + seconds, short[1]), W), b)

    shared = sorted(set(a) & set(b))
    for i in range(4):
        gone = set(shared[i * len(shared) // 4:(i + 1) * len(shared) // 4])
        line(f"without {min(gone) // 60} to {max(gone) // 60} min", {t: v for t, v in a.items() if t not in gone}, b)
    for start in (0, 300):
        line(f"every ten minutes, from {start // 60}", {t: v for t, v in a.items() if t % 600 == start}, b)

    sizes = np.array([(a[t] * b[t]).sum() for t in shared])
    order = np.argsort(-sizes)
    print(f"  {(sizes > 0).sum()} of {len(sizes)} moments agree; the three largest, at {', '.join(str(shared[i] // 60) for i in order[:3])} min, make {sizes[order[:3]].sum() / sizes.sum():.0%} of the sum")
    line("without these three", {t: v for t, v in a.items() if t not in {shared[i] for i in order[:3]}}, b)

    found, tries = [], 0
    for tag in s.SOUND:
        other = measure(s.course(FOLDER, tag, repair=s.REPAIR[:-1]), W)
        times = sorted(other)
        for move in range(times[0] - min(a), times[-1] - max(a) + 1, 300):
            r = s.compare(a, {t - move: v for t, v in other.items()}, W)[0]
            found.append(r)
    found, real = np.array(found), s.compare(a, b, W)[0]
    print(f"  133b beside {len(s.SOUND)} sound whales of other dates, {len(found)} alignments: 95% up to {np.percentile(found, 95):+.2f}, {(found >= real).mean():.2%} reach {real:+.2f}")
