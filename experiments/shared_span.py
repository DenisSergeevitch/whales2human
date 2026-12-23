"""Can signed lag variation certify a change in separation? See shared-span-plan.md."""
from argparse import ArgumentParser
from bisect import bisect_left, insort
from hashlib import file_digest
from pathlib import Path
from decimal import Decimal

import numpy as np

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
S = 10**13  # decimal timestamp ticks per second
# Original control transcription. The corrected run uses 6586 and adds 8 s to START.
CENTERS = {241: 4230, 248: 6594}
START = {241: 8*3600+32*60+44, 248: 4*3600+33*60+46}


def read(path):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Expected S429C clall.txt")
    series = {f'"sw19_{day}{k}"': [] for day in CENTERS for k in 'ab'}
    with path.open() as f:
        next(f)
        for line in f:
            if 'sw19_24' not in line:
                continue
            _, t, key, _ = line.split()
            if key in series:
                v = Decimal(t)
                if v.is_finite():
                    if v*S != int(v*S):
                        raise ValueError("Timestamp precision")
                    series[key].append(int(v*S))
    for key, values in series.items():
        x = np.unique(np.array(values, dtype=np.int64))
        g = np.diff(x)
        series[key] = x[np.r_[True, g > S//5] & np.r_[g > S//5, True]]
        print(key, "finite, unique, filtered", len(values), len(x), len(series[key]))
    return {d: [series[f'"sw19_{d}{k}"'] for k in 'ab'] for d in CENTERS}


def match(x, y, offset, gaps=8, radius=5*S):
    """Return disjoint runs, with inclusive endpoints and indices on both tags."""
    a, b = np.diff(x), np.diff(y)
    u = x[:-gaps]-offset
    first = y[:-gaps].searchsorted(u-radius, side="right")
    count = y[:-gaps].searchsorted(u+radius)-first
    i = np.repeat(np.arange(len(u)), count)
    j = np.arange(len(i))+np.repeat(first+count-np.cumsum(count), count)
    pairs = len(i)
    for q in range(gaps):
        r, s = a[i+q], b[j+q]
        keep = (r <= 2*S) & (s <= 2*S) & (abs(r-s) < S//500)
        i, j = i[keep], j[keep]
    unique = (np.bincount(i)[i] == 1) & (np.bincount(j)[j] == 1)
    blocks = []
    for delta, start in sorted(zip((j-i)[unique].tolist(), i[unique].tolist())):
        if blocks and blocks[-1][0] == delta and start <= blocks[-1][2]:
            blocks[-1][2] = start+gaps
        else:
            blocks.append([delta, start, start+gaps])
    banned = set()
    for side in (0, 1):
        active = {}
        for left, right, k in sorted((p+side*d, q+side*d, k)
                                     for k, (d, p, q) in enumerate(blocks)):
            active = {t: end for t, end in active.items() if end >= left}
            if active:
                banned.update(active)
                banned.add(k)
            active[k] = right
    events = []
    for k, (delta, p, q) in enumerate(blocks):
        if k in banned:
            continue
        m = (p+q)//2
        events.append((int(x[m]), int(x[m]-y[m+delta])-offset, p+1, q+1,
                       p+delta+1, q+delta+1))
    return sorted(events), (pairs, len(i), int(unique.sum()), len(blocks), len(banned))


def bound(events, ppm=10, slack=30):
    """Scan blocks. Three retained lags suffice to witness the winning bound."""
    best, witness = 0, ()
    for i, (t, *_) in enumerate(events):
        ordered = []
        for j in range(i, len(events)):
            u, lag = events[j][:2]
            insort(ordered, (lag, j))
            if j < i+2:
                continue
            lo, hi = ordered[0][0], ordered[-1][0]
            k = bisect_left(ordered, ((lo+hi+1)//2, -1))
            gap, mid = max((min(v-lo, hi-v), m) for v, m in
                           (ordered[k], ordered[max(k-1, 0)]))
            # Keep integer ticks through the comparison, including the drift penalty.
            value = (gap*10**6-ppm*(u-t))*1500-2*slack*S*10**6
            if value > best:
                best = value
                witness = (i, j, ordered[0][1], mid, ordered[-1][1])
    return best/(S*10**6), witness


def span(x):
    return max(x)-min(x)


def describe(day, events, funnel, offset, details, corrected=False):
    lag = [r[1] for r in events]
    print(day, "pairs, qualifying, reciprocal, merged, overlaps removed", *funnel)
    print("runs, clicks", len(events), sum(q-p+1 for _, _, p, q, *_ in events))
    if not events:
        return 0, 0, 0
    start = START[day]+(8 if corrected and day == 248 else 0)
    h = [(r[0]//S+start)//3600 for r in events]
    mid = (min(lag)+max(lag))/2
    log = CENTERS[day]*S-offset if day == 241 else 0
    print("signed seconds min max span", min(lag)/S, max(lag)/S, span(lag)/S)
    print("metres signed, log absolute, free constant, free clock center shift (s)",
          1500*span(lag)/S, 1500*span([abs(a-log) for a in lag])/S,
          1500*span([abs(a-mid) for a in lag])/S, mid/S)
    print("hour:count", {v: h.count(v) for v in sorted(set(h))})
    score, w = bound(events)
    print("bound (m), zero ppm, 50 ppm, 100 m slack", score, bound(events, 0)[0],
          bound(events, 50)[0], bound(events, slack=100)[0])
    print("block endpoints then low, middle, high lag runs (one-based)", [k+1 for k in w])
    for k, (_, delay, *ranks) in enumerate(events):
        if details or k in w or k in (lag.index(min(lag)), lag.index(max(lag))):
            print("run, hour, A and B ranks, lag (s)", k+1, h[k], *ranks, delay/S)
    omit = {v: bound([e for e, a in zip(events, h) if a != v])[0] for v in sorted(set(h))}
    # A run outside the witness triple cannot weaken it. If a block endpoint
    # disappears a shorter block containing the same triple works as well.
    one = [(bound(events[:k]+events[k+1:])[0], k+1) for k in w[2:]]
    print("omit hour", omit, "weakest run deletion (m, rank)", min(one, default=(0, 1)))
    return score, len(omit), min(omit.values())


def trial(series, details, corrected):
    print("corrected control" if corrected else "original control")
    scores = {}
    ok = True
    for day, (x, y) in series.items():
        center = (6586 if corrected and day == 248 else CENTERS[day])*S
        runs, stats = match(x, y, center)
        scores[day] = describe(day, runs, stats, center, details, corrected)
        counts = {d: len(match(x, y, center+d*S)[0])
                  for d in range(-600, 601, 120) if d}
        print("shifted seconds and run counts", counts)
        ok &= len(runs) >= 6 and max(counts.values()) < len(runs)
    target, hours, removed = scores[241]
    if not ok or hours < 3 or scores[248][0] >= 1000:
        print("inconclusive")
    else:
        print("passes" if min(target, removed) >= 1000 else "fails",
              "full bound reaches 2000 m", target >= 2000)
    if not corrected:
        return
    x, y = series[241]
    for n, center, radius in [(12, 4230*S, 5*S), (8, 4230*S+11*S//100, 5*S//2)]:
        print("sensitivity gaps, center, radius", n, center/S, radius/S)
        describe(241, *match(x, y, center, n, radius), center, details)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    series = read(args.input)
    for corrected in (False, True):
        trial(series, args.details, corrected)
