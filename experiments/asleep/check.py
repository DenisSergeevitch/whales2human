"""Second calculation, no shared code. Usage: check.py S06_DIR

Rest from the accelerometer alone: the long axis of the whale near vertical for 3 minutes, in shallow
water. Then: when does each rest dive leave the surface, how still is the whale, and what forecasts
the next one better, the whale's own rhythm or its partner?
"""
import glob
import itertools
import os
import random
import statistics as st
import sys

import numpy as np
import scipy.io

random.seed(3)
PAIRS = [("090a", "090b", 1449.7), ("100a", "100b", 2751.0), ("078a", "078b", 1224.22), ("078a", "078c", 2466.8), ("114a", "114b", 4286.0), ("106a", "106b", 12898.0)]


def rests(name):
    m = scipy.io.loadmat(glob.glob(os.path.join(sys.argv[1], f"sw??_{name}prh*.mat"))[0], variable_names=["p", "Aw", "fs"])
    fs = int(round(float(m["fs"][0][0])))
    if abs(float(m["fs"][0][0]) - fs) > 1e-6:
        fs = float(m["fs"][0][0])
    n = int(len(m["p"]) / fs)
    cut = (np.arange(n + 1) * fs).astype(int)
    p = np.array([m["p"][cut[i], 0] for i in range(n)])
    a = np.nan_to_num(m["Aw"])
    mean = np.add.reduceat(a, cut[:-1], 0)[:n] / np.diff(cut)[:, None]
    jerk = np.r_[0, np.linalg.norm(np.diff(a, axis=0), axis=1)]
    move = np.add.reduceat(jerk, cut[:-1])[:n] / np.diff(cut)
    k = np.ones(30) / 30
    smooth = np.stack([np.convolve(mean[:, i], k, "same") for i in range(3)], 1)
    steep = np.abs(smooth[:, 0]) / np.linalg.norm(smooth, axis=1).clip(.1) > .77
    state, found, i = steep & (p > 2) & (p < 40), [], 0
    while i < n:
        if state[i]:
            j = i
            while j < n and state[j:j + 20].any():
                j += 1
            if j - i >= 180:
                top = np.flatnonzero(p[:i] < 1.5)
                dive = int(top[-1]) + 1 if len(top) else 0
                if found and dive == found[-1][0]:
                    found[-1][1] = j
                else:
                    found.append([dive, j])
            i = j
        i += 1
    shallow = (p > 2) & (p < 40)
    inside = np.zeros(n, bool)
    for a0, b0 in found:
        inside[a0:b0] = True
    still = np.median(move[inside]) / np.median(move[shallow & ~inside]) if inside.any() else float("nan")
    return n, found, still


for one, two, offset in PAIRS:
    (n1, r1, s1), (n2, r2, s2) = rests(one), rests(two)
    lo, hi = max(0, offset), min(n1, n2 + offset)
    x = [a for a, _ in r1 if lo + 1200 < a < hi - 1200]
    y = [a + offset for a, _ in r2 if lo + 1200 < a + offset < hi - 1200]
    print(f"sw{one} and sw{two}: both ran {(hi - lo) / 3600:.1f} h, rest dives {len(x)} and {len(y)}, shaking against other shallow time {s1:.2f} and {s2:.2f}")
    if not x or not y:
        continue
    lag = [min((b - a for b in y), key=abs) for a in x]
    joint = [(a, a + l) for a, l in zip(x, lag) if abs(l) <= 60]
    print("   leaves the surface, partner minus whale:", [round(l) for l in lag], "s")
    if len(joint) < 3:
        continue
    # forecast every joint start but the first: from the partner, or from the whale's own other cycles
    for name, own, other in ((one, [a for a, _ in joint], [b for _, b in joint]), (two, [b for _, b in joint], [a for a, _ in joint])):
        gaps = [b - a for a, b in zip(own, own[1:])]
        rhythm = [abs(g - st.fmean(gaps[:i] + gaps[i + 1:])) for i, g in enumerate(gaps)]
        partner = [abs(a - b) for a, b in zip(own[1:], other[1:])]
        print(f"   sw{name}: error of its next rest dive, from its own cycle {st.fmean(rhythm):.0f} s, from the partner's start {st.fmean(partner):.0f} s")
    # the same whales with their cycles in another order
    gaps = [b - a for a, b in zip([b for _, b in joint], [b for _, b in joint][1:])]
    good = sum(abs(l) <= 30 for l in lag)
    worse = []
    for order in itertools.permutations(gaps):
        z = [joint[0][1]]
        for g in order:
            z.append(z[-1] + g)
        worse.append(sum(min(abs(a - b) for b in z) <= 30 for a, _ in joint))
    print(f"   in step within 30 s: {good}, with the partner's cycles reordered {st.fmean(worse):.1f}, as good in {sum(w >= good for w in worse)} of {len(worse)} orders")
