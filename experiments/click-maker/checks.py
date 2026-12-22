"""Chosen after the score: can the 241 result be broken?

checks.py clall.txt
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import click_maker as m  # noqa: E402

SAME_WHALE = ("sw19_248a", "sw19_248b", 6586.0)     # two tags on one animal, clock from #507


def main():
    m.CLOSE.append(SAME_WHALE)                       # so that read() keeps it
    clicks = m.read(sys.argv[1])
    names, _ = m.stretches(clicks, *SAME_WHALE)
    print(f"two tags on one whale: {len(names)} shared stretches, {sum(x is not None for x in names)} named (should be none)")

    label, told, when, delay = m.usable(clicks)
    order = m.signs(when[told], delay[told])
    agree = order @ label[told]
    clocks = np.array([(o, p) for o in np.arange(-1, 1.001, .02) for p in np.arange(-50, 51, 5)])
    fit = clocks[agree == agree.max()]
    print(f"clocks that make every named maker first: {len(fit)} of {len(clocks)}, "
          f"add {4230 - fit[:, 0].max():.2f} to {4230 - fit[:, 0].min():.2f} s to tag b in mid-record, "
          f"growing by {-fit[:, 1].max():.0f} to {-fit[:, 1].min():.0f} ppm")

    (ta, za), (tb, zb) = clicks[m.TEST[0]], clicks[m.TEST[1]]
    tb = tb + m.TEST[2]
    found = m.bouts(ta, tb)
    deep = np.array([np.nanmedian(np.abs(np.interp(x[:, 0], ta, za) - np.interp(x.sum(1), tb, zb))) for x in found])[told]
    middle = (when[told].min() + when[told].max()) / 2
    away = np.array([1500 * np.abs(delay[told] - o - p * 1e-6 * (when[told] - middle)) for o, p in clocks])
    short = (away < deep - 50).sum(1)
    good = agree == agree.max()
    print(f"stretches where the implied range is over 50 m shorter than the depth difference: "
          f"{short[good].min()} to {short[good].max()} of {told.sum()} with those clocks, {np.median(short):.0f} with the median clock")
    print(f"implied range with those clocks: median {np.median(away[good]):.0f} m, longest {away[good].max():.0f} m")

    for k, name in enumerate(("first edge", "last edge")):
        vote = []
        for x in found:
            a, b = m.breaks(ta, x[0, 0], x[-1, 0])[k], m.breaks(tb, x[0].sum(), x[-1].sum())[k]
            vote.append(1 if a < m.KEEPS and b > m.BREAKS else -1 if b < m.KEEPS and a > m.BREAKS else 0)
        vote = np.array(vote)
        u = vote != 0
        share = ((m.signs(when[u], delay[u]) @ vote[u]).max() / u.sum() + 1) / 2
        print(f"{name} alone: {u.sum()} named, {share:.0%} heard first by the named maker")

    for keeps, breaks in ((.05, .1), (.05, .3), (.15, .15), (.1, .5)):
        m.KEEPS, m.BREAKS = keeps, breaks
        label, told, when, delay = m.usable(clicks)
        share = ((m.signs(when[told], delay[told]) @ label[told]).max() / told.sum() + 1) / 2
        print(f"keeps under {keeps}, breaks over {breaks}: {told.sum()} named, {share:.0%}")


if __name__ == "__main__":
    main()
