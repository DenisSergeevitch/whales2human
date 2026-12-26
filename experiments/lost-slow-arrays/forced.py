"""Are the made-up whales as easily lost as real ones? And what if slow whales are lost by force? Chosen after the score.   python3 forced.py

The first part repeats crowd-pace/thin.py on made-up whales. The second leaves a found whale out with a chance that grows with its interval, so that `loss` percent of the whales go for each 1% of slower clicking, on top of what the program loses."""
from multiprocessing import Pool

import numpy as np

import sea as S

BASE = dict(shared=0.9, lost=1.0, stray=0.5, slower=0.0, extra=0.1, fade=4.0)
SOFT = [("as scored", {}), ("angles twice as rough", dict(blur=0.006)), ("angles three times as rough", dict(blur=0.009)), ("whales unheard for 30 s every 2.5 minutes", dict(silent=30.0, heard=120.0))]
CHANGE = [{}, dict(thin=0.1), dict(thin=0.2), dict(stretch=0.1), dict(stretch=0.2)]
LOSS, KINDS, PAIRS = (0.6, 1.9, 3.0, 4.0), [dict(shared=a, fade=h) for a in (0.9, 1.0) for h in (4.0, 48.0)], 8


def soft(a):
    k, c, n = a
    return sum(w["site"] == 0 for w in S.sea((400 + n, dict(BASE, **SOFT[k][1], **CHANGE[c])))[1])


def kept(y, u, loss, usual):
    """chance to stay in: 1 for the fastest twentieth of the array, less by `loss` percent for each percent of interval"""
    return np.minimum(1, np.exp(-loss * (y - np.array([np.quantile(q, 0.05) for q in usual])[u])))


def force(a):
    e, k, n, g = a
    usual = [np.array([w["y"] for w in S.real()[1] if w["site"] == c]) for c in range(3)]
    extra = 1.1 / np.mean(kept(usual[0], np.zeros(len(usual[0]), int), LOSS[e], usual)) - 1       # so that about as many are found
    F, V = S.sea((500 + n, dict(BASE, **KINDS[k], extra=extra, sign=g)))
    p = kept(np.array([w["y"] for w in V]), np.array([w["site"] for w in V]), LOSS[e], usual)
    V = [w for w, q, r in zip(V, p, np.random.default_rng([10, n]).random(len(V))) if r < q]
    return S.slope(V), len(V), S.likeness(V)


if __name__ == "__main__":
    F, W = S.real()
    v, d = S.slope(W, reps=S.REPS)
    with Pool(S.JOBS) as P:
        A = np.array(P.map(soft, [(k, c, n) for k in range(len(SOFT)) for c in range(5) for n in range(3)], chunksize=1)).reshape(len(SOFT), 5, 3).sum(2)
        print("Whales lost for each 1% of slower clicking. Real files (crowd-pace/thin.txt): 1.9 and 1.4 with 10 and 20% of the clicks left out, 0.5 and 0.7 with time stretched by 10 and 20%")
        for (name, _), n in zip(SOFT, A):
            print(f"   {name}: " + ", ".join(f"{np.log(n[0] / n[c]) / np.log(q):+.1f}" for c, q in ((1, 1 / 0.9), (2, 1 / 0.8), (3, 1.1), (4, 1.2))), flush=True)
        B = np.array(P.map(force, [(e, k, n, g) for e in range(len(LOSS)) for k in range(len(KINDS)) for n in range(PAIRS) for g in (1, -1)], chunksize=1)).reshape(len(LOSS), len(KINDS), PAIRS, 2, 3)
    print(f"Slow whales lost by force. Real slope {v:+.2f}% ({np.percentile(d, 2.5):+.1f} to {np.percentile(d, 97.5):+.1f})")
    for e, x in enumerate(LOSS):
        for k, o in enumerate(KINDS):
            q = B[e, k, :, :, 0].mean(1)
            m, r = q.mean(), q.std(ddof=1) / PAIRS ** 0.5
            a, b = np.percentile(d - np.random.default_rng(1).normal(m, r, S.REPS), [2.5, 97.5])
            print(f"   {x}% for each 1%, shared {o['shared']:g}, fades in {o['fade']:g} h: without a link {m:+.2f}% ({r:.2f}); left {v - m:+.1f}% ({a:+.1f} to {b:+.1f}); {B[e, k, :, :, 1].mean():.0f} whales, likeness {B[e, k, :, :, 2].mean():+.2f}", flush=True)
