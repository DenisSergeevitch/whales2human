"""Conditional rotations. A passed sign test is impossible with fewer than five groups."""
from itertools import product

import numpy as np

from check import direct
from cohort import UNIT
from score import Score


RUNS = 1024


def wilson(k):
    z = 1.959963984540054
    p = k/RUNS
    width = z*np.sqrt(p*(1-p)/RUNS + z*z/(4*RUNS**2))
    return tuple((p + z*z/(2*RUNS) + s*width)/(1+z*z/RUNS) for s in (-1, 1))


def simulate(design, calls, pairs, y, worst, near):
    rng = np.random.default_rng(3372)
    n = len(y)
    ids = np.empty((RUNS, n), int)
    draws = np.empty((RUNS, 3, n))
    for i in range(RUNS):
        for tag in design.tags:
            assert len(tag) > 1
            ids[i, tag] = np.roll(tag, rng.integers(1, len(tag)))
        draws[i] = rng.random((3, n))
    base = y[ids]
    use = draws[:, 0, :, None] < .5
    widths = 1+2*draws[:, 1]
    off = .3*draws[:, 2]-.15
    nominal = direct(3+design.d, 2)
    varied = direct(3+design.d+off, widths)

    leader = design.days[np.argmax(design.den)]
    sub = [r for r in pairs if calls[r.i].date != leader]
    smaller = Score(calls, sub) if sub else None
    print("Rotations", RUNS, "distinct reassignments", len(np.unique(ids, axis=0)))
    print("Omit largest date", leader, "remaining pairs", len(sub))
    print("Worst ties within 1e-10 changed events", np.count_nonzero((near != worst).any(axis=1)))
    print("setting | positive contrast | positive post | all four | Wilson low high")

    def report(name, amount, side=0, omit=False):
        sample = base.copy()
        sample[:, :, side] = np.maximum(0, base[:, :, side]-amount)
        coeff, _, tail, passed = design.status(sample)
        assert np.isfinite(coeff).all() and np.isfinite(tail).all()
        pos = np.count_nonzero(coeff[:, 0] > coeff[:, 1])
        post = np.count_nonzero(coeff[:, 0] > 0)
        k = int(passed.sum())
        print(name, pos, post, k, *(f"{v:.5f}" for v in wilson(k)))
        if omit:
            if smaller is None:
                print("  no date left")
            else:
                z = sample[:, [design.ids.index(j) for j in smaller.ids]]
                t = int(smaller.status(z)[-1].sum())
                print("  omit", t, *(f"{v:.5f}" for v in wilson(t)))
        return k

    controls = [report("none", 0, omit=True)]
    for b, half in product((.1, .3, .7, 1.4), (False, True)):
        size = b*use if half else b
        for label, template in [("fixed", nominal), ("random", varied), ("worst", worst),
                                ("worst-ties", near)]:
            focus = b == .3 and half and label == "random"
            report(f"{label} {b} {'half' if half else 'all'}", size*template, omit=focus)
    for width, delta in ((1.37, -.073), (2.63, .081)):
        report(f"off-grid {width}", 1.4*direct(3+design.d+delta, width))
    pace = np.array([x.p/UNIT for x in design.calls])
    prefix = np.array([x.prefix for x in design.calls])
    fraction = np.minimum(1, design.d/1.5)[:, None]
    for name, template in [("onset", direct(3, widths)), ("pace", direct(3+pace, 2)),
                           ("late", direct(3.35, widths)), ("prefix", direct(3+prefix, 2))]:
        for label, scale in [("rising", fraction), ("falling", 1-fraction)]:
            controls.append(report(name+" "+label, np.log(2)*scale*template))
    report("reverse", .7*nominal, side=1)
    print("Max no-change or false ending", max(controls), "of", RUNS)
