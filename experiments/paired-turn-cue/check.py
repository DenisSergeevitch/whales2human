"""Rebuild paired openings at fixed offsets and check turns from circular increments.

Run turn.py first to verify the source hashes and recover the clock offsets.
Pass the same three paths without --details. Row numbers include CSV headers.
"""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

# Second recorder minus first in seconds. End limits are 10 Hz ticks.
CLOCKS = {("119a", "119b"): -1870, ("078a", "078c"): -2467, ("090a", "090b"): -1450}
TAGS = {tag for pair in CLOCKS for tag in pair}
STOP = {"119a": 334400, "119b": 315900, "078a": 355700, "090b": 324550}
SEC = 10**9  # integer arithmetic on CSV times, not measurement precision
MS = SEC // 1000


class Series(NamedTuple):
    row: int
    tag: str
    wearer: bool
    gaps: tuple
    arrivals: tuple

    @property
    def fast(self):
        return 10*self.gaps[1] <= 9*self.gaps[0]


def read(path, retagged=False):
    with open(path, newline="") as src:
        for i, row in enumerate(csv.DictReader(src), 2):
            tag = row["REC"][2:6]
            if tag not in TAGS or (retagged and not row["Focal"]):
                continue
            n = int(row["nClicks"])
            if retagged:
                n = min(n, 3)
            wearer = bool(int(float(row["Focal"]))) if retagged else row["Whale"] == "1"
            start = round(Decimal(row["TsTo"])*SEC)
            gaps = tuple(round(Decimal(row[f"ICI{k}"])*SEC) for k in range(1, n))
            yield Series(i, tag, wearer, gaps, tuple(accumulate(gaps, initial=start)))


def same_opening(a, b, tol):
    return all(abs(a.gaps[k]-b.gaps[k]) < tol for k in (0, 1))


def paired(s01, s19):
    signals = defaultdict(list)
    marks = defaultdict(list)
    for call in read(s01):
        marks[call.tag].extend((t, call.row) for t in call.arrivals)
        if len(call.gaps) >= 2 and min(call.gaps[:2]) > 0:
            signals[call.tag].append(call)
    credits = list(read(s19, retagged=True))

    def clear(a):
        return all(i == a.row or min(abs(t-u) for u in a.arrivals[:3]) >= 2*MS
                   for t, i in marks[a.tag])

    def confirmed(a):
        flags = [b.wearer for b in credits if b.tag == a.tag and len(b.gaps) == 2
                 and abs(a.arrivals[0]-b.arrivals[0]) < MS and same_opening(a, b, MS)]
        return flags == [a.wearer]

    candidates = []
    for (first, second), offset in CLOCKS.items():
        for x in signals[first]:
            for y in signals[second]:
                delta = y.arrivals[0]-x.arrivals[0]-offset*SEC
                if abs(delta) <= SEC//2 and same_opening(x, y, 2*MS):
                    candidates.append((x, y))
    print("candidates", len(candidates))
    assert len(candidates) == 298
    assert max(Counter(c.row for pair in candidates for c in pair).values()) == 1

    accepted = []
    for x, y in candidates:
        if x.wearer == y.wearer or not (clear(x) and clear(y)):
            continue
        a, b = (x, y) if x.wearer else (y, x)
        assert confirmed(a) and confirmed(b) and a.fast == b.fast
        accepted.append((a, b))
    assert len(accepted) == 112 and sum(a.fast for a, _ in accepted) == 11
    print("accepted", len(accepted), Counter((a.tag, b.tag, a.fast) for a, b in accepted))
    return sorted(accepted, key=lambda pair: pair[1].arrivals[2])


def trace(call, data, future):
    t = call.arrivals[2] // (SEC//10)
    start = min(t-20, call.arrivals[0] // (SEC//10)) if future else t-20
    stop = t+future
    if start < 4 or stop >= min(len(data["pitch"]), STOP.get(call.tag, np.inf)):
        return "end"
    window = slice(start, stop+1)
    raw = data["head"][start-4:stop+1]
    if not np.isfinite(raw).all() or not np.isfinite(data["p"][window]).all():
        return "invalid"
    pitch = data["pitch"][window]
    if not np.isfinite(pitch).all():
        return "invalid"
    if np.max(np.abs(pitch)) > np.pi/3:
        return "pitch"
    # Integrate signed circular increments in just the needed window.
    heading = np.cumsum(np.angle(np.exp(1j*np.diff(raw, prepend=raw[0]))))
    return np.array([np.mean(heading[i:i+5])*180/np.pi for i in range(len(heading)-4)])


def recount(pairs, sensors, mode):
    strict = mode == "strict"
    last = defaultdict(lambda: -np.inf)
    counts = Counter()
    retained = {}
    for a, b in pairs:
        x = trace(a, sensors[a.tag], 0)
        y = trace(b, sensors[b.tag], 50)
        if isinstance(x, str) or isinstance(y, str):
            counts[a.fast, x if isinstance(x, str) else y] += 1
            continue
        dx1, dx2 = np.diff(x[::10])
        turn = dx1+dx2
        span = np.ptp(y[:-50])
        change = y[-1]-y[-51]
        info = np.round([dx1, dx2, span, change], 3)
        if (abs(turn) < (5 if strict else 2) or dx1*dx2 <= 0
                or (strict and min(abs(dx1), abs(dx2)) < 1)
                or span > (3 if strict else 6)):
            counts[a.fast, "motion"] += 1
            if a.fast:
                print("motion miss", a.row, b.row, info)
            continue
        if b.arrivals[2]-last[b.tag] < 5*SEC:
            counts[a.fast, "overlap"] += 1
            continue
        last[b.tag] = b.arrivals[2]
        event = int(np.sign(turn*change)) if abs(change) >= 5 else 0
        counts[a.fast, event] += 1
        retained[a.row, b.row] = (a.fast, event)
        if strict or a.fast:
            print(a.row, b.row, a.fast, event, info)

    if strict:
        assert retained == {
            (2065, 2351): (False, 1), (2153, 2438): (False, 0), (2155, 2440): (False, -1),
            (2157, 2442): (False, 0), (2166, 2451): (False, 0), (2211, 2499): (False, 0),
            (3525, 3430): (False, 0),
        }
    else:
        assert len(retained) == 20
        assert {k: v for k, (fast, v) in retained.items() if fast} == {
            (2156, 2441): 1, (2077, 2363): 0,
        }
    print(mode, len(retained), counts)


if __name__ == "__main__":
    s01, s19, root = sys.argv[1:]
    pairs = paired(s01, s19)
    sensors = {}
    for tag in TAGS:
        path, = Path(root).glob(f"sw*_{tag}prh10.mat")
        sensors[tag] = loadmat(path, squeeze_me=True, variable_names=["pitch", "p", "head", "fs"])
        assert sensors[tag]["fs"] == 10
    for mode in ("strict", "broad"):
        recount(pairs, sensors, mode)
