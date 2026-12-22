"""Retrospective #899 timing check. See nearby-search-skip.md for the rule."""
from argparse import ArgumentParser
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nearby_search_runs import (CODA, SEARCH, Match, checked, clicks, crossings,
                                matches, stretches, usual)


def acoustics(root):
    ha, hb = crossings(root)
    assert (ha, hb) == (15050.6, 13050.0)
    series, _ = clicks(root)
    a, b = (series["sw15_091" + tag] for tag in "ab")
    cut = a.searchsorted(6432.4, side="right")
    print("gap across split (s)", round(a[cut] - a[cut-1], 6))
    # Post hoc diagnostic. #429 gives only one decimal place for the last
    # pre-gap click. Rounding includes one more click. Test both cuts.
    rounded = np.round(a, 1).searchsorted(6432.4, side="right")
    print("rounded split gap (s)", round(a[rounded] - a[rounded-1], 6))
    rows = [m for m in matches(usual(a), usual(b), False) if abs(m.lag-SEARCH) <= 2]
    print("band", len(rows), "straddling", sum(m.a <= 6432.4 < m.end_a for m in rows))
    print("all after both splits", sum(m.a >= max(a[rounded], a[cut]) for m in rows))
    for d in (0, 11.230):
        aligned = [m if m.end_a <= 6432.4 else Match(m.a-d, m.b, m.end_a-d, m.end_b)
                   for m in rows if m.end_a <= 6432.4 or m.a > 6432.4]
        print("subtract", d, "from A after split. B-first margin at center",
              round(ha-hb-.1-SEARCH+d, 6), "coda", round(ha-hb-.1-CODA, 6))
        for group in sorted(stretches(aligned, 60), key=lambda g: min(m.a for m in g)):
            if all(m.end_a < ha and m.end_b < hb for m in group):
                side = "before"
                near = [m for m in group if max(ha-m.a, hb-m.b) <= 3600]
            elif all(m.a > ha and m.b > hb for m in group):
                side = "after"
                near = [m for m in group if max(m.end_a-ha, m.end_b-hb) <= 3600]
            else:
                side, near = "straddles", []
            print(side, "whole", len(group), "local", len(near))
            if near:
                lags = np.array([m.lag for m in near])
                drift = .00005*np.array([max(abs(m.a-ha), abs(m.b-hb)) for m in near])
                spare = ha-hb-.1-lags
                print("lags", round(lags.min(), 6), round(lags.max(), 6),
                      "worst B margins", *(round(v, 6) for v in
                      (spare.min(), (spare-drift).min()-.1, (spare-drift).min()-1)))


# Two straight lines as in @lazarevtill's #429, evaluated at a known seam
# or the strongest eligible step within seven ticks. z contains no hidden data.
def estimate(z, i, radius):
    t = (np.arange(30) - 14.5) / 10
    best = None
    for j in range(i-radius, i+radius+1):
        y = np.array([z[j-37:j-7], z[j+7:j+37]])
        if not np.isfinite(y).all() or not z[j] > 20 or not np.isfinite(z[j]):
            continue
        slopes = y @ t / (t @ t)
        v = slopes.mean()
        if not (-.9 <= v <= -.3 and abs(slopes[0]-slopes[1]) < .3):
            continue
        jump = y[1].mean()-y[0].mean()-4.4*v  # fitted centers are 44 ticks apart
        if best is None or abs(jump) > abs(best[0]):
            best = jump, v, jump/v, j-i
    return best


def summarize(controls, real):
    if not controls or real is None:
        print("insufficient", len(controls))
        return
    start, speed, length = np.array(controls).T
    err = length-11.2
    ok = err <= real[2]-10.970
    flip = err >= real[2]-10.770
    group = start // 18000
    ids = np.unique(group)
    loo = [ok[group != k].mean() for k in ids] if len(ids) > 1 else [np.nan]
    worst = err.argmax()
    print("worst absolute block", int(start[np.argmax(abs(err))]/200),
          "estimate", round(length[np.argmax(abs(err))], 6))
    print("eligible", len(err), "half hours", len(ids), "B/uncertain/A",
          ok.sum(), (~(ok | flip)).sum(), flip.sum(), "B rate", round(ok.mean(), 6),
          "omit one", round(min(loo), 6), round(max(loo), 6))
    print("signed min/median/max", *np.round(np.quantile(err, [0, .5, 1]), 6),
          "median absolute error", round(np.median(abs(err)), 6), "zero correction 11.2",
          "within .26", (abs(err) <= .26).sum(), "worst overestimate block",
          int(start[worst]/200), "speed", round(speed[worst], 6))


def pressure(root):
    z = loadmat(checked(root, "S06/sw15_091aprh10.mat"), squeeze_me=True,
                variable_names=["p"])["p"].astype(float)
    seam = 64311 + int(np.argmax(abs(np.diff(z[64310:64331]))))
    print("real seam index", seam, "adjacent change (m)", round(z[seam]-z[seam-1], 6))
    starts = range(0, len(z)-199, 200)
    kept = [s for s in starts if s+199 < seam-600 or s > seam+600]
    print("blocks", len(starts), "excluded", len(starts)-len(kept), "tail", len(z)%200)
    line = 100-.06*np.arange(200)
    check = estimate(np.r_[line[:44], line[156:]], 44, 0)
    assert abs(check[2]-11.2) < 1e-9
    for radius in (0, 7):
        real = estimate(z, seam, radius)
        print("radius", radius, "real jump/speed/seconds/tick offset",
              np.round(real, 6) if real is not None else "ineligible")
        controls = []
        for s in kept:
            fit = estimate(np.r_[z[s:s+44], z[s+156:s+200]], 44, radius)
            if fit is not None:
                controls.append((s, fit[1], fit[2]))
        summarize(controls, real)
        if radius == 0:
            print("fixed seam near −.6 m/s")
            summarize([r for r in controls if abs(r[1]+.6) <= .1], real)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    root = parser.parse_args().data
    pressure(root)
    acoustics(root)
