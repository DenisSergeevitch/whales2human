"""The seas again with the loss measured on the real clicks (PR 2903) in place of a chosen one. See the end of plan.md.   python3 measured.py"""
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

import sea as S

REAL = 0.88, 1.00            # loss of the real recordings for each 1% of slower clicking, and the upper end of its range
FOUND = S.found


def made(a):
    """whales found in one made-up sea as it is and with all click times 1.1 times as long"""
    k, o = a
    count = np.zeros(2, int)

    def both(t, az, f):
        for i, s in enumerate((1.0, 1.1)):
            m = t * s < f["seconds"]
            count[i] += len(FOUND(t[m] * s, az[m], f))
        return []

    S.found = both
    S.sea((900 + k, dict(o, sign=1)))
    S.found = FOUND
    return count


def forced(a):
    o, X, n, g = a
    F, W = S.real()
    by = defaultdict(list)
    for w in W:
        by[w["file"]["unit"]].append(w["y"])
    edge = {u: np.quantile(v, 0.05 if X > 0 else 0.95) for u, v in by.items()}
    stay = lambda w: min(1.0, np.exp(-X * (w["y"] - edge[w["file"]["unit"]])))
    o = dict(o, sign=g, extra=(1 + o["extra"]) / np.mean([stay(w) for w in W]) - 1)
    V = S.sea((n, o))[1]
    V = [w for w, r in zip(V, np.random.default_rng([10, n]).random(len(V))) if r < stay(w)]
    return S.slope(V), len(V)


def main():
    V = S.voters()
    with Pool(S.JOBS) as P:
        C = np.array(P.map(made, [(k, o) for o in V for k in range(2)], chunksize=1)).reshape(len(V), 2, 2).sum(1)
        L = -np.log(C[:, 1] / C[:, 0]) / np.log(1.1)
        print(f"made-up whales lose {np.median(L):.2f} ({L.min():.2f} to {L.max():.2f}) for each 1% of slower clicking, over {len(V)} seas", flush=True)
        W = S.real()[1]
        v, D = S.slope(W, reps=S.REPS)
        t = [50 - S.LEVEL / 2, 50 + S.LEVEL / 2]
        tops = []
        for real in REAL:
            X = real - L
            J = [(o, X[i], n, g) for i, o in enumerate(V) for n in range(S.PAIRS) for g in (1, -1)]
            A = np.array(P.map(forced, J, chunksize=1)).reshape(len(V), S.PAIRS, 2, 2)
            q = A[..., 0].mean(2)
            e = np.sqrt(q.var(1, ddof=1).mean() / S.PAIRS)
            print(f"\nreal loss {real:.2f}: added {np.median(X):+.2f} ({X.min():+.2f} to {X.max():+.2f})")
            top = []
            for k, o in enumerate(V):
                a, b = np.percentile(D - np.random.default_rng(1).normal(q[k].mean(), e, S.REPS), t)
                top.append(b)
                print(f"   {' '.join(f'{x} {y:g}' for x, y in o.items())}: lost by itself {L[k]:.2f}, added {X[k]:+.2f}, {A[k, ..., 1].mean():.0f} whales, without a link {q[k].mean():+.2f}%; left {v - q[k].mean():+.1f}% ({a:+.1f} to {b:+.1f})")
            top = np.array(top)
            tops.append(top)
            print(f"   real slope {v:+.2f}%, standard error of a sea {e:.2f}; below 0 in {(top < 0).sum()} of {len(top)} seas", flush=True)
    point, upper = tops
    print("\n->", "STANDS" if (upper < 0).all() else "NOT SHOWN ANY MORE" if (point >= 0).mean() > 0.5 else "UNDECIDED")


if __name__ == "__main__":
    main()
