"""Bound the combined score with any fixed charge per encounter in [0, 10]."""
import csv
import gzip
import hashlib
import math
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import t

D = Path(__file__).resolve().parents[1] / "coda-answer/scored"


def read():
    a, b = D / "encounters.csv.gz", D / "score-listeners.csv"
    assert hashlib.sha256(a.read_bytes()).hexdigest() == "c27150c13db35ee8e17ea0756c1d3fc6e951b5781acfe2704a0e8caba6d2f863"
    assert hashlib.sha256(b.read_bytes()).hexdigest() == "b890b90e45cf36e7bdf3ad743a3f09eba97e7eee18fea428c908198e4adcd54a"
    with gzip.open(a, "rt") as f:
        cells = list(csv.DictReader(f))
    ids = sorted({r["encounter"] for r in cells})
    assert len(ids) == 21
    s, m, n = np.zeros((3, 1000, len(ids)))
    for r in cells:
        i, j = int(r["shift"]), ids.index(r["encounter"])
        if r["outcome"] == "silent":
            assert not n[i,j]
            n[i,j] = int(r["cases"])
        if r["outcome"] == "head":
            assert not m[i,j]
            s[i,j], m[i,j] = float(r["sum"]), int(r["cases"])
    assert np.all((0 <= m) & (m <= n))
    with b.open() as f:
        cases = [r for r in csv.DictReader(f) if r["window"] == "coda"]
    levels = [abs(float(r["loudness"])) for r in cases if r["loudness"]]
    assert len(cases) == n[0].sum() == 402 and len(levels) == m[0].sum() == 364
    assert abs(sum(levels) - s[0].sum()) < .0051 * len(levels)
    print("level sum / printed absolute sum", round(s[0].sum(), 6), round(sum(levels), 2))
    counts = Counter()
    for r in cases:
        gap = float(r["silence"])
        counts["open" if math.isinf(gap) else "finite" if gap else "none", bool(r["loudness"])] += 1
    print("gap measured missing")
    for g in ("none", "finite", "open"):
        print(g, counts[g, True], counts[g, False])
    print("measured/all pooled over 999 shifts", int(m[1:].sum()), int(n[1:].sum()))
    return ids, s, m, n


def vectors(s, n):
    ref = np.divide(s[1:].sum(0), n[1:].sum(0),
                    out=np.full(n.shape[1], s[1:].sum()/n[1:].sum()), where=n[1:].sum(0)>0)
    parts = s - ref * n
    x = parts.sum(1) / np.maximum(1, n.sum(1))
    use = n[0] > 0
    e = use.sum()
    left = (parts[0].sum() - parts[0, use]) / (n[0].sum() - n[0, use])
    return (x[0], (x[1:] - x[1:].mean()) / np.sqrt(len(x)-1),
            (left - left.mean()) * np.sqrt((e-1)/e))


def report(name, s, n):
    x, shift, jack = vectors(s, n)
    spread, error = np.linalg.norm(shift), np.linalg.norm(jack)
    w = t.ppf(.975, len(jack)-1) * max(error, spread)
    r = [x, x-w, x+w, spread, error, abs(x)+w]
    print(name, len(jack), *(f"{v:.7f}" for v in r))
    return np.array(r)


def corners(s, miss, n, active):
    # Each score is an affine vector. Store the constant, linear and
    # quadratic terms of its squared norm as a function of box height.
    const = vectors(s, n)
    cols = [vectors(miss * v, n) for v in np.eye(len(active))[active]]
    k = len(cols)
    a, b, c = map(np.array, zip(*cols))
    coeff = np.empty((5, 2**k))
    for lo in range(0, 2**k, 32768):
        z = slice(lo, min(lo+32768, 2**k))
        mask = ((np.arange(z.start, z.stop)[:, None] >> np.arange(k)) & 1).astype(float)
        coeff[0,z] = mask @ a
        for j, part, base in [(1, b, const[1]), (3, c, const[2])]:
            coeff[j,z] = mask @ (2 * (part @ base))
            coeff[j+1,z] = np.sum((mask @ (part @ part.T)) * mask, axis=1)
    q = t.ppf(.975, len(const[2])-1)

    def values(h, which=slice(None)):
        x, l1, v1, l2, v2 = coeff[:,which]
        center = np.abs(const[0] + h*x)
        spread = (const[1] @ const[1]) + h*(l1 + h*v1)
        jack = (const[2] @ const[2]) + h*(l2 + h*v2)
        return center, np.sqrt(spread), np.sqrt(jack), center + q*np.sqrt(np.maximum(spread, jack))

    best = values(10)
    print("vertices", 2**k, "maxima abs_center shift_sd jackknife reach", *(f"{v.max():.7f}" for v in best))
    which = np.argmax(best[-1])
    charges = np.zeros(len(active))
    charges[active] = 10*((which >> np.arange(k)) & 1)
    check = report("worst", s+miss*charges, n)
    assert abs(check[-1] - best[-1][which]) < 1e-10
    print("common threshold", next((h/100 for h in range(1001) if values(h/100, -1)[-1] >= .7), None))
    low, high = -1, 1001
    while high-low > 1:
        mid = (high+low)//2
        if values(mid/100)[-1].max() >= .7:
            high = mid
        else:
            low = mid
    print("box threshold", high/100 if high <= 1000 else None)
    for h in sorted({max(0, high-1), min(high,1000)}):
        print("box", h/100, f"{values(h/100)[-1].max():.7f}")
    return charges


def main():
    ids, s, m, n = read()
    print("score E center lower upper shift_sd jackknife reach")
    original = report("measured", s, m)
    assert np.max(abs(original[:3] - [-.1527,-.4242,.1187])) < .0001
    miss = n-m
    for v in (0, 2.44, 5, 10):
        report(v, s+v*miss, n)
    active = miss.sum(0) > 0
    best = corners(s, miss, n, active)
    print("charge 10 for", *(name for name, x in zip(ids,best) if x))
    single = []
    for i in np.flatnonzero(active):
        for v in (0,10):
            costs = np.full(len(ids), 2.44)
            costs[i] = v
            x, shift, jack = vectors(s+costs*miss, n)
            width = t.ppf(.975, len(jack)-1) * max(np.linalg.norm(shift), np.linalg.norm(jack))
            single.append((abs(x)+width, ids[i], v))
    reach, who, charge = max(single)
    print("one departure", who, charge, f"{reach:.7f}")


if __name__ == "__main__":
    main()
