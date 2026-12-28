"""How many whales go when the clicking is slower: in the real recordings off Virginia to Florida and in our made-up seas. Part 3 of plan.md.

    python3 loss.py count WORK           real recordings -> loss-real.csv.gz, seas -> loss-seas.csv      WORK as for coast.py
    python3 loss.py rate                 the loss for each 1% of slower clicking, and what our seas lack
    python3 loss.py force WORK           the seas again, with what they lack taken out by force -> loss-forced.csv
    python3 loss.py score                the verdict"""
import csv
import gzip
import sys
import warnings
from collections import defaultdict

import numpy as np

import seas as Q

S, C = Q.S, Q.C
CHANGES = ("as it is", "10% slower", "20% slower", "10% left out", "20% left out")
WAYS = {"slower": (1, 2), "left out": (3, 4)}                   # the first of each votes
SIZE = {1: np.log(1.1), 2: np.log(1.2), 3: -np.log(0.9), 4: -np.log(0.8)}      # how much longer the mean interval gets, as a logarithm
ROUNDS, FORCED = 2, 4
REAL, SEAS, FORCE = (C.HERE / f"loss-{x}" for x in ("real.csv.gz", "seas.csv", "forced.csv"))


def changed(t, az, seconds, seed):
    """whales heard in one recording after each change of its clicks"""
    out, rng = [], np.random.default_rng([7, seed])
    x = rng.random(len(t))
    for c in CHANGES:
        f = 1 + int(c[:2]) / 100 if "slower" in c else 1.0
        k = x >= int(c[:2]) / 100 if "out" in c else t * f < seconds
        out.append(Q.heard(t[k] * f, az[k], seconds))
    return out


def in_sea(a):
    return [len(v) for v in changed(*Q.clicks(a), a[1])]


def in_real(a):
    k, (path, cal, whales) = a
    t, az, _, seconds = C.read(path, cal)
    r = changed(t, az, seconds, k)
    again = sum(any(abs(np.log(p / w[3])) < 0.01 for p, _ in r[0]) for w in Q.SEA[k][4])
    return [len(v) for v in r] + [again]


def count(work):
    where = Q.prepare(work)
    with Q.Pool(4) as pool:
        R = pool.map(in_real, [(k, where[key]) for k, key in enumerate(Q.KEYS)], chunksize=8)
        with gzip.GzipFile(REAL, "wb", mtime=0) as z:
            z.write(("recorder,recording,day,published,published_heard_again," + ",".join(c.replace(" ", "_") for c in CHANGES) + "\n").encode())
            for k, (key, r) in enumerate(zip(Q.KEYS, R)):
                z.write(f"{key[0]},{key[1]},{Q.DAY[k]},{len(Q.SEA[k][4])},{r[-1]},{','.join(map(str, r[:-1]))}\n".encode())
        with open(SEAS, "w") as f:
            f.write("angle,shared,missed,round," + ",".join(c.replace(" ", "_") for c in CHANGES) + "\n")
            for i, (angle, shared, missed) in enumerate(Q.SEAS):
                for q, n in enumerate(right(known(pool, i), i, ROUNDS)):
                    r = np.array(Q.sea(pool, 100 * i + q, n, angle, shared, missed, in_sea)).sum(0)      # the same seas as in seas.csv
                    f.write(f"{angle},{shared},{missed},{q},{','.join(map(str, r))}\n")
                    f.flush()


def known(pool, i):
    """three seas with a known number of whales in each recording, as in seas.main: numbers, whales heard, seed"""
    rng, out = np.random.default_rng(i), []
    for q in range(3):
        n = rng.choice(np.arange(1, Q.MOST + 1), size=len(Q.KEYS), p=Q.LOW / Q.LOW.sum())
        out.append((n, Q.sea(pool, 1000 + 10 * i + q, n, *Q.SEAS[i]), 1000 + 10 * i + q))
    return rng.bit_generator.state, out


def right(tried, i, rounds, stay=lambda r, seed: r):
    """for each round the numbers of whales with which as many are heard as in the real recordings, as in seas.main"""
    rng = np.random.default_rng(i)
    rng.bit_generator.state = tried[0]
    N = np.concatenate([n for n, _, _ in tried[1]])
    first = np.concatenate([[len(v) for v in stay(r, seed)] for _, r, seed in tried[1]])
    for _ in range(rounds):
        yield Q.numbers(rng, N, first)


def rate(show=print):
    """per sea and way: the loss that the sea lacks, as counted and at the upper end of its range"""
    R = list(csv.DictReader(gzip.open(REAL, "rt")))
    names = [c.replace(" ", "_") for c in CHANGES]
    A = np.array([[int(r[c]) for c in names] for r in R], float)
    pub, again = (sum(int(r[c]) for r in R) for c in ("published", "published_heard_again"))
    show(f"real: {pub} published whales, {A[:, 0].sum():.0f} heard again, {again / pub:.1%} of the published ones with the same pace; then " + ", ".join(f"{c} {v:.0f}" for c, v in zip(CHANGES[1:], A[:, 1:].sum(0))))
    d = np.unique([r["day"] for r in R], return_inverse=True)[1]
    D = np.array([np.bincount(d, v) for v in A.T])
    B = D @ np.random.default_rng(0).multinomial(D.shape[1], np.ones(D.shape[1]) / D.shape[1], size=S.REPS).T
    L = {j: (np.log(A[:, 0].sum() / A[:, j].sum()) / s, np.log(B[0] / B[j]) / s) for j, s in SIZE.items()}
    for j, (v, b) in L.items():
        show(f"   {CHANGES[j]}: {v:.2f}% of the whales go for each 1% of longer intervals ({np.percentile(b, 2.5):.2f} to {np.percentile(b, 97.5):.2f})")
    M = defaultdict(list)
    for r in csv.DictReader(open(SEAS)):
        M[r["angle"], r["shared"], float(r["missed"])].append([int(r[c]) for c in names])
    out = {}
    for k, v in M.items():
        v = np.array(v, float)
        out[k], line = {}, []
        for j, s in SIZE.items():
            m = np.log(v[:, 0] / v[:, j]) / s
            x = L[j][1] - np.random.default_rng(1).normal(m.mean(), m.std(ddof=1) / np.sqrt(len(m)), S.REPS)
            line.append(f"{CHANGES[j]} {m.mean():.2f}, lacks {L[j][0] - m.mean():+.2f} ({np.percentile(x, 2.5):+.2f} to {np.percentile(x, 97.5):+.2f})")
            for w, (vote, _) in WAYS.items():
                if j == vote:
                    out[k][w] = L[j][0] - m.mean(), np.percentile(x, 97.5)
        show(f"   {k[0]:10s} {k[1]:8s} {k[2]:4.0%}: " + "; ".join(line))
    return out


def force(work):
    lacks = rate(lambda *_: None)
    Q.prepare(work)
    low = {u: np.quantile(v, 0.05) for u, v in Q.PACES.items()}
    with Q.Pool(4) as pool, open(FORCE, "w") as f:
        f.write("angle,shared,missed,way,end,loss,round,whales_put_in,heard,alike,slope\n")
        for i, k in enumerate(Q.SEAS):
            tried = known(pool, i)
            for way in WAYS:
                for end, x in zip(("as counted", "upper end"), lacks[k][way]):
                    x = max(x, 0.0)

                    def stay(found, seed):
                        rng = np.random.default_rng([8, seed])
                        return [[(p, u) for p, u in r if rng.random() < np.exp(-x * max(np.log(p) - low[Q.UNIT[m]], 0))] for m, r in enumerate(found)]

                    for q, n in enumerate(right(tried, i, FORCED, stay)):
                        r = stay(Q.sea(pool, 100 * i + q, n, *k), 100 * i + q)
                        y, others, unit, day = Q.rows(r)
                        rec = np.repeat(np.arange(len(r)), [sum(u < C.EVEN for _, u in v) for v in r])
                        f.write(f"{k[0]},{k[1]},{k[2]},{way},{end},{x:.3f},{q},{n.sum()},{sum(map(len, r))},{Q.alike(y, unit, rec):.3f},{S.fit(S.sums(y, others, unit, day, np.unique(day)).sum(1)):.3f}\n")
                        f.flush()


def score():
    y, n, unit, day, _, _ = S.even.atlantic()[C.REGION]
    names = np.unique(day)
    rng = np.random.default_rng(0)
    D = np.array([np.bincount(rng.integers(len(names), size=len(names)), minlength=len(names)) for _ in range(S.REPS)], float)
    A = S.sums(y, n, unit, day, names)
    a, ab = S.fit(A.sum(1)), S.fit(A @ D.T)
    R, ok = defaultdict(list), defaultdict(list)
    for r in csv.DictReader(open(FORCE)):
        R[r["way"], r["end"], r["angle"], r["shared"], float(r["missed"])].append(r)
    print(f"published, only even tracks {S.text(a, ab)}")
    for k in sorted(R, key=lambda k: k[:2]):
        b = np.array([float(r["slope"]) for r in R[k]])
        left = ab - b.mean() + rng.normal(0, b.std(ddof=1) / np.sqrt(len(b)), len(ab))
        ok[k[:2]].append(np.percentile(left, 97.5) < 0)
        print(f"   {k[0]}, {k[1]}: {k[2]:10s} {k[3]:8s} {k[4]:4.0%}: {float(R[k][0]['loss']):.2f}% taken out by force; without a link {b.mean():+.2f}%; left {S.text(a - b.mean(), left)}; alike {np.mean([float(r['alike']) for r in R[k]]):+.2f}")
    for k, v in ok.items():
        print(f"{k[0]}, {k[1]}: below 0 in {sum(v)} of {len(v)} seas")
    top = [all(ok[w, "upper end"]) for w in WAYS]
    print("->", "STANDS" if all(top) else "NOT SHOWN ANY MORE" if any(np.mean(ok[w, "as counted"]) < 0.5 for w in WAYS) else "UNDECIDED")


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    {"count": count, "rate": rate, "force": force, "score": score}[sys.argv[1]](*sys.argv[2:])
