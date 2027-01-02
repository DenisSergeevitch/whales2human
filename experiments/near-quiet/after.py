"""Made after the score, from the tables. Are the listed directions sperm whales, and does the result stay with those that are?

    python3 after.py            ten minutes"""
import csv
import gzip
from multiprocessing import Pool

import numpy as np

import near as N

BEAT = 0.10                                     # share of clicks in a chain, beyond the share that chance makes
ENTRANCE = ["2022", "2023", "2024"]
LIST = {}
for r in csv.DictReader(gzip.open(N.HERE / "beats.csv.gz", "rt")):
    LIST.setdefault((r["recorder"], N.minute(r["recording"])), {}).setdefault(r["recording"], []).append((float(r["bearing"]), (float(r["in_chain"]) - float(r["in_chain_moved"])) / float(r["clicks"])))


def beat(r):
    """Beat of each whale of a recording, in the order of its list. Two recordings can begin in the same minute."""
    for L in LIST.get((r[0], r[1]), {}).values():
        if [x[0] for x in L] == list(r[3]):
            return np.array([x[1] for x in L])
    return np.zeros(0) if not len(r[3]) else None


def only(R, limit, turned=False):
    """The same recordings with those whales only that have a beat (or, turned, have none)"""
    return [(*r[:3], r[3][(beat(r) >= limit) != turned], r[4]) for r in R]


def world(a):
    """No effect of the others. Hunting callers are drawn from the whales of their day that have a beat, whoever is near"""
    R, seed = a
    rng, day, C = np.random.default_rng(seed), {}, [[] for _ in R]
    for i, q in enumerate(R):
        day.setdefault((q[0], q[1] // 1440, q[2] > 400), []).append(i)
    for I in day.values():
        P = [(i, b) for i in I for b in R[i][3]]
        K = [(i, b) for i in I for b in R[i][3][beat(R[i]) >= BEAT]] or P
        for _ in range(sum(len(R[i][4]) for i in I)):
            if P and rng.random() < N.SHARE:
                i, b = K[rng.integers(len(K))]
                C[i].append(b + rng.normal(0, 2))
            else:
                C[I[rng.integers(len(I))]].append(rng.uniform(-180, 180))
    block, week, _, y, X = N.whales(R, C)
    f = N.Fit(block, week, y, X)
    s, lo, hi = f.interval(300, seed)
    return s[0], hi[0], N.flip(f.weeks(), 4000)


if __name__ == "__main__":
    for name, R in (("INSIDE THE GULF", N.read()), ("ENTRANCE", N.read(known=ENTRANCE)), ("ENTRANCE WITHOUT 2023", N.read(known=["2022", "2024"]))):
        lost = [r for r in R if beat(r) is None]
        assert not lost, len(lost)
        print(name)
        q, n = np.concatenate([beat(r) for r in R]), np.concatenate([N.others(r[3]) for r in R if len(r[3])])
        print("   listed directions with a beat: " + ", ".join(f"{k}{' or more' if k == 3 else ''} near {np.mean(q[np.minimum(n, 3) == k] >= BEAT):.0%} of {(np.minimum(n, 3) == k).sum()}" for k in range(4)) + f", all {np.mean(q >= BEAT):.0%}")
        for limit in (0.05, BEAT, 0.15, 0.20):
            b, w, rec, y, X = N.whales(only(R, limit))
            N.say(f"   whales with a beat of {limit:.2f} or more, {len(y)}", b, w, y, X, draws=1000)
            if limit == BEAT:
                N.say("      whales of one recording", rec, w, y, X[:, :1], draws=1000)
                for k in range(3):
                    m = np.minimum(X[:, 0], 2) == k
                    print(f"      {k}{' or more' if k == 2 else ''} near: {m.sum()} whales, {100 * y[m].sum() / m.sum():.2f} calls for 100 of them")
        y = N.whales(only(R, BEAT, True))[3]
        print(f"   listed without a beat: {len(y)}, {100 * y.sum() / len(y):.2f} calls for 100 of them")
        if "2023" not in name:
            with Pool(8) as p:
                v = np.array(p.map(world, [(R, s) for s in range(200)], chunksize=5))
            print(f"   if others had no effect and only whales with a beat called, the planned rule would give x{np.exp(np.median(v[:, 0])):.2f} (95% of studies {np.exp(np.percentile(v[:, 0], 2.5)):.2f} to {np.exp(np.percentile(v[:, 0], 97.5)):.2f}) and say HELD in {np.mean((v[:, 1] < 0) & (v[:, 2] < 0.05)):.0%}", flush=True)
