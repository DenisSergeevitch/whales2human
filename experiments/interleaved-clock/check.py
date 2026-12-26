"""Independent all-offset check of interleaved-clock plan, Python 3.11+ and NumPy."""
import os
import sys
from collections import defaultdict
from hashlib import file_digest
from itertools import combinations, product
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

days = "pm13_061 sw02_238 sw02_239 sw02_240 sw03_165 sw03_197 sw03_206 sw03_249".split()
streams = defaultdict(list)
selected = set(days + ["sw14_119", "sw03_253"])
with Path(sys.argv[1]).open("rb") as f:
    if file_digest(f, "sha256").hexdigest() != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
        raise ValueError("Wrong release")
    f.seek(0)
    next(f)
    for line in f:
        _, seconds, name, _ = line.split()
        tag = name.decode().strip('"')
        if tag[:-1] in selected:
            streams[tag].append(float(seconds))
times = {key: np.unique(values) for key, values in streams.items()}
del streams


def eligible(gaps):
    return ((gaps.min(axis=1) >= .1) & (gaps.max(axis=1) <= 2)
            & (gaps.std(axis=1) > .025))


def index(t, width):
    ok = eligible(sliding_window_view(np.diff(t), width-1))
    starts = np.flatnonzero(ok)
    relative = sliding_window_view(t, width)[starts, 1:] - t[starts, None]
    # Pack the first two coordinates into coarse cells of width .004.
    codes = (relative[:, :2] // .004).astype(int) @ np.array([2048, 1])
    order = codes.argsort()
    return starts[order], relative[order], codes[order]


def matches(x, y, parent):
    # Index the shorter train for the omission test, the consecutive one otherwise.
    width, step = (7, 2) if parent else (8, 3)
    starts, wanted, bins = index(x, width)
    regular = eligible(sliding_window_view(np.diff(y), 7)) if parent else None
    pairs = set()
    for first in range(1, step+1):
        for second in range(1, step+1):
            shift = first + second
            if parent and shift > 3:
                continue
            origins = np.arange(len(y)-shift)
            coords = y[origins[:, None]+[first,shift]] - y[origins,None]
            centers = (coords // .004).astype(int) @ np.array([2048, 1])
            # Include the adjacent bins on each side even at a rounding boundary.
            for dx, dy in product((-1, 0, 1), repeat=2):
                code = centers + 2048*dx + dy
                left = bins.searchsorted(code)
                right = bins.searchsorted(code, side="right")
                j = np.repeat(origins, right-left)
                i = np.arange(len(j)) + (left - (right-left).cumsum() + right-left)[j]
                mask = (np.abs(wanted[i,:2]-coords[j]) <= .002).all(axis=1)
                i, j = i[mask], j[mask]
                current = j+shift
                selected = [j, j+first, current]
                for k in range(2, width-1):
                    end = current[:,None] + np.arange(1, step+1)
                    valid = (end < len(y)) & (end <= j[:,None] + (k+2 if parent else 21))
                    u,v = valid.nonzero()
                    keep = abs((y[end[u,v]]-y[j[u]]) - wanted[i[u],k]) <= .002
                    u,v = u[keep], v[keep]
                    i, j, current = i[u], j[u], end[u,v]
                    selected = [part[u] for part in selected] + [current]
                if parent:
                    good = (current-j == 7) & (j < len(regular))
                    good[good] &= regular[j[good]]
                else:
                    good = eligible(np.diff(y[np.column_stack(selected)], axis=1))
                pairs.update(zip(starts[i[good]].tolist(), j[good].tolist()))
    return pairs


def separated(minutes):
    result = []
    for m in sorted(set(minutes)):
        if not result or m-result[-1] >= 2:
            result.append(m)
    return result


def best(x, y, pairs):
    hits = sorted((x[i]-y[j], int(x[i]//60)) for i,j in pairs)
    winner, edge = 0, None
    for lower,_ in hits:
        count = len(separated(m for d,m in hits if lower <= d <= lower+2))
        if count > winner:
            winner, edge = count, lower
    return winner, edge


def compare(x,y):
    old, new = set(), set()
    for parent, dest in ((True, old), (False, new)):
        dest.update(matches(x,y,parent))
        dest.update((i,j) for j,i in matches(y,x,parent))
    exact = {(i,j) for i,j in new if i+7 < len(x) and j+7 < len(y)
             and eligible(np.diff(x[i:i+8])[None,:])[0]
             and eligible(np.diff(y[j:j+8])[None,:])[0]
             and max(abs((x[i:i+8]-x[i])-(y[j:j+8]-y[j]))) <= .002}
    return [best(x,y,s) for s in (exact, old | exact, old | new)]


def plant(x,y,i,minimum):
    rng = np.random.default_rng(352600+i)
    windows = sliding_window_view(x,8)
    minutes = np.floor(x[:len(windows)]/60).astype(int)
    valid = eligible(np.diff(windows,axis=1))
    radius = min(np.ptp(x),np.ptp(y)) / 4
    for _ in range(40):
        shift = ((x[0]+x[-1])/2 - (y[0]+y[-1])/2) + rng.uniform(-radius,radius)
        start, end = windows[:,0]-shift, windows[:,-1]-shift
        inside = y.searchsorted(end) - y.searchsorted(start,side="right")
        ok = valid & (start>=y[0]) & (end<=y[-1]) & (inside>=minimum)
        choices = separated(minutes[ok])
        if len(choices)>=4:
            break
    else:
        return None
    selected = [rng.choice(np.flatnonzero(ok & (minutes == choices[k*(len(choices)-1)//3])))
                for k in range(4)]
    copies = windows[selected]-shift
    jittered = copies + rng.normal(0,.0005,copies.shape)
    keep = np.ones(len(y),dtype=bool)
    for w in copies:
        keep &= (y<w[0]-.05)|(y>w[-1]+.05)
    return shift, np.union1d(y[keep],jittered), np.union1d(y,jittered)


def counts(result):
    return tuple(n for n,_ in result)


tags = [sorted(t for t in times if t.startswith(day)) for day in days]
controls = list(combinations([g[0] for g in tags],2))
for a,b in [("sw14_119a","sw14_119b"), *combinations(sorted(t for t in times if t.startswith("sw03_253")),2),
            *(pair for g in tags for pair in combinations(g,2))]:
    outcome = compare(times[a],times[b])
    print(a,b,counts(outcome), "near reference", [s is not None and abs(s-1870)<=5 for _,s in outcome],flush=True)

totals = np.zeros((2,3),int)
minimum = 0 if "--unselected" in sys.argv else 3
for i,(a,b) in enumerate(controls):
    x,y = times[a],times[b]
    original = compare(x,y)
    trial = plant(x,y,i,minimum)
    if trial is None:
        print(i,counts(original),"unsupported",flush=True)
        continue
    shift, replacement, addition = trial
    outcomes = [compare(x,changed) for changed in (replacement,addition)]
    wins = np.array([[n>=3 and abs(s-shift)<=2 for n,s in result] for result in outcomes])
    totals += wins
    print(i,counts(original),*(counts(o) for o in outcomes),wins.astype(int).tolist(),flush=True)
print("Replacement, addition",totals.tolist())
