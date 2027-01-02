"""Rebuild both analyses from #5276's loaded tag arrays, not its joins or fits."""
from bisect import bisect_right
from collections import Counter
from itertools import pairwise, product
from math import exp, isfinite, log, log1p
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import one


def history(tag, i):
    if i < 5 or i >= len(tag.z):
        return
    z = tag.z[i-5:i+1]
    stroke = tag.stroke[i-5:i]
    if not all(map(isfinite, z+stroke)):
        return
    if not all(tag.base[i-5:i]) or min(tag.marks[i-5:i]) < 0:
        return
    changes = [y-x for x, y in pairwise(z)]
    return [z[-1], log1p(max(z[-1], 0)), changes[-1], abs(changes[-1]),
            z[-1]-z[0], sum(map(abs, changes)), stroke[-1], sum(stroke)/5]


def search(tag, stop):
    start = stop-180000
    cuts = {}
    seen = set()
    for a, b in tag.rc:
        if start <= a < stop:
            seen.add(a)
        lo, hi = max(start, a), min(stop, b)
        if lo < hi:
            cuts[lo] = cuts.get(lo, 0)+1
            cuts[hi] = cuts.get(hi, 0)-1
    old, active, covered = start, 0, 0
    for t in sorted(cuts):
        if active:
            covered += t-old
        old, active = t, active+cuts[t]
    assert active == 0
    return [len(seen), (stop-max(seen, default=start))/1000, covered/1000]


def rows(tags, limit):
    out, c, candidates = {}, Counter(), set()
    for pair, (a, b) in one.PAIR.items():
        for src, dst in [(a, b), (b, a)]:
            A, B = tags[src], tags[dst]
            grid = [A.t0 + j*60000 for j in range(len(A.ids))]
            clocks = [0] if pair != "259" else [s if dst == b else -s for s in limit]
            for i, key in enumerate(B.ids):
                m = history(B, i)
                if not m:
                    c["B history"] += 1
                    continue
                if B.z[i] < 20:
                    c["shallow"] += 1
                    continue
                if any(B.marks[i-3:i]):
                    c["B gap"] += 1
                    continue
                t = B.t0+i*60000
                j = min(bisect_right(grid, t+s-30000)-1 for s in clocks)
                if j == len(grid)-1 and grid[j]+60000 <= t+min(clocks)-30000:
                    c["A history"] += 1
                    continue
                n = history(A, j)
                if not n:
                    c["A history"] += 1
                    continue
                usable = B.base[i] and B.marks[i] >= 0
                if usable:
                    candidates.add(key)
                if max(A.marks[j-3:j-1]) == 0:
                    c["no recent A"] += 1
                    continue
                if not usable:
                    c["unscored "+str(A.marks[j-1])] += 1
                    continue
                c["scored"] += 1
                ages = [t+s-grid[j] for s in clocks]
                assert 30000 <= min(ages) < 90000
                stop = t-max(ages)-60000
                assert all(stop+s <= grid[j]-60000 for s in clocks)
                z = m+B.marks[i-5:i-3]+n+[abs(m[0]-n[0]), min(ages)/1000]
                out[key] = (pair, j, A.marks[j-1], B.marks[i],
                            z+A.marks[j-5:j-1]+search(B, stop))
    return out, c, candidates


def predict(A, labels, T):
    """IRLS via augmented least squares with no intercept penalty."""
    mu, sd = A.mean(axis=0), A.std(axis=0)
    sd[sd < 1e-10] = 1
    X = np.c_[np.ones(len(A)), (A-mu)/sd]
    anchor = np.sqrt(10)*np.eye(X.shape[1])[1:]
    beta = np.zeros(X.shape[1])
    for _ in range(60):
        eta = X@beta
        p = 1/(1+np.exp(-eta))
        scale = np.sqrt(p*(1-p))
        z = scale*eta+(labels-p)/scale
        candidate = np.linalg.lstsq(np.vstack([scale[:, None]*X, anchor]),
                                    np.r_[z, np.zeros(len(anchor))], rcond=None)[0]
        if max(abs(beta-candidate)) < 1e-11:
            return candidate[0]+((T-mu)/sd)@candidate[1:]
        beta = candidate
    raise ArithmeticError("no convergence")


def check(tags, bounds):
    r, counts, candidates = rows(tags, bounds)
    p = one.fixed(tags, bounds, rotate=False)
    assert candidates == p.candidates and counts == Counter(p.stats)
    assert sum(counts.values()) == sum(len(tags[n].ids) for ab in one.PAIR.values() for n in ab)
    assert r.keys() == p.y.keys()
    for item in p.rows:
        pair, j, x, y, z = r[item.key]
        assert (pair, j, x, y) == (item.pair, item.e, item.x, p.y[item.key])
        assert max(abs(u-v) for u, v in zip(z, item.design(), strict=True)) < 1e-10
    scores = one.f.evaluate(p, rotation=False)
    total = np.zeros(2)
    by_pair = []
    for pair in one.PAIR:
        train = [v for v in r.values() if v[0] != pair]
        test = [k for k in r if r[k][0] == pair]
        a = np.array([v[4] for v in train])
        b = np.array([r[k][4] for k in test])
        x, y = [predict(a, np.array([v[j] for v in train]), b) for j in (2, 3)]
        loss = np.zeros(2)
        for k, s, t in zip(test, x, y, strict=True):
            f = t+log(1.5)*(r[k][2]-1/(1+exp(-s)))
            c, u = [log1p(exp((1-2*r[k][3])*v)) for v in (t, f)]
            assert abs(c-scores[k]["C"]) < 1e-10 and abs(u-scores[k]["F"]) < 1e-10
            loss += (c, u)
        by_pair.append(loss/len(test))
        total += loss/len(test)/4
    # Compute the percent saving directly from the two independently refitted losses.
    pct = []
    for draw in product(by_pair, repeat=4):
        base, full = sum(draw)
        pct.append(100*(base-full)/base)
    pct.sort()
    reported = one.f.summarize(scores, True)["interval"]["pct"]
    for prob, value in zip((.025, .975), reported, strict=True):
        rank = prob*(len(pct)-1)
        j = int(rank)
        assert abs(pct[j]+(rank-j)*(pct[j+1]-pct[j])-value) < 1e-8
    print(bounds, len(r), "C F gain_pct", *(f"{v:.9f}" for v in [*total, 100*(1-total[1]/total[0])]))


if __name__ == "__main__":
    tags = one.load(Path(sys.argv[1]), one.ROOT)
    for limits in (one.NARROW, one.WIDE):
        check(tags, limits)
