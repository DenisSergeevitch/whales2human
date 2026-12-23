"""Rebuild both primary tables from source, independently of score.py."""
import csv
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

S = 10**9
PAIRS = [("sw14_119a", "sw14_119b", 187017), ("sw15_061b", "sw15_061c", 383384),
         ("sw15_078a", "sw15_078c", 246684), ("sw15_090a", "sw15_090b", 144972),
         ("sw15_091a", "sw15_091b", 201147)]
# Last sample exclusive, after subtracting the 30 s buffers.
LIMIT = {"119a": 334400, "119b": 315900, "061b": 268000, "078a": 355700, "090b": 324550}


def source(root):
    for line in Path(__file__).with_name("files.sha256").read_text().splitlines():
        digest, name = line.split()
        with (root/name).open("rb") as f:
            h = sha256()
            for chunk in iter(lambda: f.read(1024**2), b""):
                h.update(chunk)
            if h.hexdigest() != digest:
                raise ValueError(name)
    data = {tag: {} for pair in PAIRS for tag in pair[:2]}
    with (root/"clall.txt").open() as f:
        next(f)
        for i, line in enumerate(f, 2):
            _, sec, tag, _ = line.split()
            tag = tag.strip('"')
            if tag in data:
                data[tag].setdefault(round(Decimal(sec)*S), i)
    return data


def regular(d):
    return 200_000_000 <= d <= 1_500_000_000


def rhythm(marks, u):
    right = bisect_right(marks, u)
    if right == 0 or marks[right-1] <= u-2*S:
        return
    gaps, recent, earlier = [], [], 0
    for i in range(max(1, bisect_right(marks, u-40*S)), right):
        d = marks[i]-marks[i-1]
        if not regular(d):
            continue
        if marks[i] > u-10*S:
            gaps.append(d)
        if (i >= 3 and regular(marks[i-1]-marks[i-2])
                and 2*S <= marks[i-2]-marks[i-3] <= 20*S):
            if marks[i] > u-10*S:
                recent.append(i)
            else:
                earlier += 1
    if len(gaps) >= 3:
        return [math.log(median(gaps)/S), earlier], recent, right-1


def fake(marks, u):
    """Minimum removals to make a return out of consecutive regular gaps."""
    for n in (1, 2, 3):
        for j in range(max(n+3, bisect_right(marks, u-10*S)), bisect_right(marks, u)):
            i = j-3-n
            if (2*S <= marks[j-2]-marks[i] <= 20*S
                    and all(regular(marks[k+1]-marks[k]) for k in range(i, j))):
                cut = marks[:i+1] + marks[j-2:]
                if rhythm(cut, u):
                    return n
    return 0


def aligns(x, y):
    # Earliest compatible matches maximize the count for each fixed lag.
    # An optimal lag can be at an endpoint where a match becomes possible.
    for lag in {max(-3*S, a-b-3_000_000) for a in x for b in y if abs(a-b) <= 3_003_000_000}:
        i = hits = 0
        for b in y:
            i = bisect_left(x, b+lag-3_000_000, lo=i)
            if i < len(x) and x[i] <= b+lag+3_000_000:
                hits += 1
                i += 1
        if 2*hits >= min(len(x), len(y)):
            return True
    return False


def veto_times(x, y):
    veto = set()
    for i in range(len(x)-4):
        for j in range(bisect_left(y, x[i]-3*S), min(len(y)-4, bisect_right(y, x[i]+3*S))):
            if all(abs((x[i+k]-x[i+k-1]) - (y[j+k]-y[j+k-1])) <= 3_000_000
                   for k in range(1, 5)):
                veto.add(max(x[i+4], y[j+4]))
    return sorted(veto)


def sensors(root, tag, offset):
    m = loadmat(root/"S06"/(tag+"prh10.mat"), squeeze_me=True,
                variable_names=["fs", "p", "head", "pitch"])
    assert m["fs"] == 10
    stop = LIMIT.get(tag[-4:], len(m["p"]))
    h, p, z = (m[key][:stop] for key in ("head", "pitch", "p"))
    # Compute endpoints on a local 5 s lattice using complex horizontal vectors.
    first = (-offset // (S//10)) % 50
    if first < 9:
        first += 50
    idx = np.arange(first, len(p), 50)[:, None] - np.arange(10)
    horizontal = (np.cos(p[idx])*np.exp(1j*h[idx])).sum(axis=1)
    v = np.stack([horizontal.real, horizontal.imag, np.sin(p[idx]).sum(axis=1)], axis=1)
    v /= np.linalg.norm(v, axis=1)[:, None]
    clock = (idx[:, 0]*(S//10)+offset+S-1)//S
    return dict(zip(clock, zip(np.median(z[idx], axis=1), v))), (stop-1)*(S//10)+offset


def motion(states, t, duration=10):
    z = states[t][0]
    speed = (z-states[t-duration][0])/duration
    degrees = 0.
    for k in range(t-duration, t, 5):
        c = float(states[k][1] @ states[k+5][1])
        degrees += math.degrees(math.acos(max(-1., min(1., c))))
    return [speed, abs(speed), math.log1p(degrees)]


def build(root, data, pair, suspect=None):
    a, b, cs = pair
    offset = cs*10_000_000
    x, y = sorted(data[a]), [k+offset for k in sorted(data[b])]
    s1, end1 = sensors(root, a, 0)
    s2, end2 = sensors(root, b, offset)
    veto = veto_times(x, y)
    cases, removals = {}, Counter()
    aligned = 0
    for t in range(math.ceil(cs/1000)*10, min(end1, end2)//S+1, 10):
        u = (t-5)*S
        if bisect_right(veto, u) > bisect_left(veto, u-60*S):
            continue
        rx, ry = rhythm(x, u), rhythm(y, u)
        if not rx or not ry:
            continue
        if any(k not in s for s in [s1, s2] for k in range(t-35, t+1, 5)):
            continue
        diff = abs(s1[t-5][0] - s2[t-5][0])
        if min(s1[t-5][0], s2[t-5][0]) < 100:
            continue
        if suspect is not None:
            windows = [m[bisect_right(m, u-10*S):bisect_right(m, u)] for m in (x, y)]
            if aligns(*windows):
                suspect.update(((a, t), (b, t)))
                aligned += 1
        both = []
        for tag, marks, shift, states, (tempo, ret, last) in (
                (a, x, 0, s1, rx), (b, y, offset, s2, ry)):
            h = []
            for k in (t-25, t-15, t-5):
                z, vec = states[k]
                h.extend([z, abs(math.atan2(vec[2], math.hypot(*vec[:2]))), *motion(states, k)])
            if suspect is not None and not ret:
                removals[fake(marks, u)] += 1
            loc = data[tag][marks[ret[-1]]-shift] if ret else 0
            both.append((tag, states, h+tempo, data[tag][marks[last]-shift], loc, len(ret)))
        for i in (0, 1):
            A, _, past, la, ra, n = both[i]
            B, states, own, lb, rb, _ = both[1-i]
            if t+10 not in states:
                continue
            feat = (past + own + [diff] + motion(states, t, 5) + motion(states, t)
                    + [int(rb > 0), int(ra > 0)])
            cases[A, t] = (B, [la, lb, ra, rb, n], [diff, motion(states, t-15)[2],
                           motion(states, t)[2], motion(states, t+10)[2]], feat)
    if suspect is not None:
        print(a, "directed cases, aligned intervals, min deletions (0 impossible)",
              len(cases), aligned, dict(removals))
    return cases

def matrices(cases):
    x = np.array([r[3] for r in cases.values()])
    y = np.array([r[2][-1] for r in cases.values()])
    return x, y


def forecasts(train, test):
    # Weighted augmented least squares instead of normal equations.
    tx, ty = matrices(train)
    x, y = matrices(test)
    counts = Counter(a[:-1] for a, _ in train)
    w = np.array([1/(len(counts)*counts[a[:-1]]) for a, _ in train])
    m = np.average(tx, axis=0, weights=w)
    sd = np.sqrt(np.average((tx-m)**2, axis=0, weights=w))
    sd[sd < 1e-12] = 1.
    predictions = []
    for size in range(x.shape[1]-2, x.shape[1]+1):
        z = np.column_stack([np.ones(len(tx)), ((tx-m)/sd)[:, :size]])
        penalty = .1*np.eye(size+1)[1:]
        fit = np.linalg.lstsq(np.vstack([np.sqrt(w[:, None])*z, penalty]),
                              np.r_[np.sqrt(w)*ty, np.zeros(size)], rcond=None)[0]
        predictions.append(fit[0] + ((x-m)/sd)[:, :size] @ fit[1:])
    return np.array(predictions).T


def sensitivity(packs, suspect):
    # S196T and T-210. Omit 061 (no second ID). Fork overlaps 078/090,
    # TBB overlaps 119/091. Other dates have disjoint known wearers.
    disjoint = {0: [2, 3], 2: [0], 3: [0], 4: [2, 3]}
    screened = [{k: v for k, v in p.items() if k not in suspect} for p in packs]
    for label, batches in (("no possible copies", screened), ("disjoint wearers", packs)):
        scores = []
        for i, cases in enumerate(batches):
            if batches is packs and i not in disjoint:
                continue
            fit = disjoint[i] if batches is packs else [j for j in range(4) if j != i]
            train = {k: v for j in fit for k, v in batches[j].items()}
            x, y = matrices(cases)
            pred = forecasts(train, cases)
            mse = np.mean((pred[:, 1:] - y[:, None])**2, axis=0)
            scores.append(mse)
            print(label, PAIRS[i][0], len(cases), int(x[:, -1].sum()), mse)
        base, plus = np.mean(scores[:-1], axis=0)
        print(label, "development, April gain%", 100*(1-plus/base),
              100*(1-scores[-1][1]/scores[-1][0]))


def main(root, dev, later):
    observed = {}
    for path in (dev, later):
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                key = row["A"], int(row["sec"])
                assert key not in observed
                observed[key] = row
    data = source(root)
    suspect = set()
    packs = [build(root, data, pair, suspect) for pair in PAIRS]
    assert set(observed) == set().union(*packs)
    for i, cases in enumerate(packs):
        train = {k: r for j, batch in enumerate(packs[:4]) if i != j for k, r in batch.items()}
        pred = forecasts(train, cases)
        for key, forecast in zip(cases, pred):
            r = observed[key]
            b, loc, metrics, _ = cases[key]
            assert b == r["B"] and r["day"] == PAIRS[i][0][2:]+PAIRS[i][1][-1]
            assert loc == [int(r[k]) for k in "lastA lastB returnA returnB countA".split()]
            fields = "separation pre_log recent_log target_log neither history plusA".split()
            assert np.allclose(metrics + list(forecast), [float(r[k]) for k in fields],
                               rtol=0, atol=1e-8), key
    print("Verified all", len(observed), "rows and three forecasts each.")
    sensitivity(packs, suspect)
    train = {k: r for batch in packs[:4] for k, r in batch.items()}
    for cs in (200020, 202274):
        cases = build(root, data, (*PAIRS[4][:2], cs))
        x, y = matrices(cases)
        loss = ((forecasts(train, cases)-y[:, None])**2).mean(axis=0)
        print("April offset, n, flags, losses, gain%", cs/100, len(x),
              int(x[:, -1].sum()), loss, 100*(1-loss[2]/loss[1]))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
