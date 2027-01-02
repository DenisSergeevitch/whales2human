"""After the score, no vote: could two unlike recorders hide a common pace? One whale heard at both must then look unlike too.

    python3 instruments.py

S6 gives a pace from half a minute to two minutes, the array from the whole track. Where one whale is heard at both, we see what they agree on.
Only trains that the test itself uses, the longest of their file, and of which the clicks were met at the canyon."""
import csv
import gzip

import numpy as np

from after import at_once
from tenkm import HERE, PACE, PAIRS, SHRU, Two, same, stamp

BOTH_SIDES = 120                                                  # s around the start of the train, as in after.py


def cosine(x, y):
    return (x * y).sum() / np.sqrt((x ** 2).sum() * (y ** 2).sum())


def whole(sites):
    """paces of all tracks of the canyon, for the mean that the test takes off"""
    return [float(r["interval"]) for s in sites for r in csv.DictReader(open(SHRU / f"whales-{s}.csv")) if PACE[0] < float(r["interval"]) < PACE[1]]


def main():
    dep, sites = list(PAIRS.values())[0]
    z = Two(dep, sites)
    at = {f: q for q, f in enumerate(z.file)}
    name = {n: q for q, n in enumerate(z.name)}
    I, J, other = [], [], 0
    for r in csv.DictReader(open(HERE / "couples.csv")):
        k = r["table"], int(r["whale"])
        if r["one"] != "1" or r["file"] not in at or k not in name:
            continue
        if abs(z.t[at[r["file"]]] - stamp(r["file"][:15]) - float(r["start"])) > 1:
            other += 1                                              # the longest train of this file is another one
            continue
        I.append(at[r["file"]])
        J.append(name[k])
    I, J = np.array(I), np.array(J)
    minutes = {}
    for s in sites:
        for r in csv.DictReader(gzip.open(SHRU / f"minutes-{s}.csv.gz", "rt")):
            minutes.setdefault((s, int(r["whale"])), []).append((float(r["time"]), float(r["interval"])))
    centre = np.mean([np.log(v) for v in whole(sites)])
    then = np.array([np.log(np.median([p for u, p in minutes[z.name[j]] if abs(u - z.t[i]) < BOTH_SIDES] or [np.nan])) for i, j in zip(I, J)]) - centre
    D = (z.t[I] // 86400).astype(int)
    print(f"one whale at both recorders: {len(I)} couples, {len(np.unique(D))} days, {other} left out because the longest train of the file is another one")
    for label, y in (("canyon, pace of the whole track, as in the test", z.y[J]), ("canyon, pace of the same minutes", then)):
        m = np.isfinite(y)
        x, y, d = z.x[I][m], y[m], D[m]
        days, rng = np.unique(d), np.random.default_rng(1)
        B = [cosine(np.concatenate([x[d == k] for k in q]), np.concatenate([y[d == k] for k in q])) for q in rng.choice(days, (4000, len(days)))]
        gap = abs(x - y)
        print(f"{label}: likeness {cosine(x, y):+.2f}, days drawn again {np.percentile(B, 2.5):+.2f} to {np.percentile(B, 97.5):+.2f}, {len(x)} couples, "
              f"paces differ by {100 * np.median(gap):.0f}% in the middle, by over 20% in {(gap > 0.2).sum()}")
    worst(z, I, J, D)


def worst(z, I, J, D):
    """same moment. If S6 alone were the poor instrument, the canyon with itself would lose nothing and 10 km apart would lose all that one whale loses"""
    a, c = z.couples(30.0, 0, same()), at_once(z)
    days = np.unique(a[2])
    run = np.cumsum(np.r_[0, np.diff(days) > 2])
    R = [days[run == k] for k in range(run.max() + 1)]

    def part(i, j, d, x, y, n):
        w = 1 / np.sqrt(np.bincount(i, minlength=len(x))[i] * np.bincount(j, minlength=len(y))[j]) * np.array([n.get(k, 0) for k in d])
        return (w * x[i] * y[j]).sum() / np.sqrt((w * x[i] ** 2).sum() * (w * y[j] ** 2).sum())

    def once(ds, q):
        n = dict(zip(*np.unique(ds, return_counts=True)))
        return part(*a, z.x, z.y, n), part(*c, z.y, z.y, n), cosine(z.x[I[q]], z.y[J[q]])

    rng = np.random.default_rng(1)
    own = np.unique(D)
    full = once(days, np.arange(len(I)))
    B = []
    for _ in range(4000):
        q = np.concatenate([np.nonzero(D == k)[0] for k in rng.choice(own, len(own))])
        u, v, s = once(np.concatenate([R[k] for k in rng.integers(len(R), size=len(R))]), q)
        B.append((u - v, u - s * v))
    B = np.array(B)
    lo, hi = np.nanpercentile(B, 2.5, 0), np.nanpercentile(B, 97.5, 0)
    print(f"same moment, 10 km {full[0]:+.2f}, two whales at the canyon {full[1]:+.2f}: difference {full[0] - full[1]:+.2f} ({lo[0]:+.2f} to {hi[0]:+.2f})")
    print(f"    with all the loss laid on the 10 km: {full[2] * full[1]:+.2f} to be expected of a full sharing, difference {full[0] - full[2] * full[1]:+.2f} ({lo[1]:+.2f} to {hi[1]:+.2f})")


if __name__ == "__main__":
    main()
