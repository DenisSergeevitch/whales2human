"""Is the call on the whole Watkins tapes? Needs NumPy. python3 old.py ../watkins-masters/clicks [searches]
A five: five clicks of one source with 1.5 times the last gap free after it and 1.5 times the longest gap free before it.
Close: every gap within the limit (log ratio) of 93.3, 90.1, 73.2, 67.9 ms, the middle of the calls on Dominica tags. The limits keep 50, 75 and 90% of those calls.
Chance: gaps shuffled inside every five and all tables searched again; the measure is the most close calls within 70 s on any one table.
Written after 90019 had been seen, so the test is exploratory."""
import sys, os, csv, gzip, glob, collections, numpy as np
from multiprocessing import Pool
M = np.array([.0933, .0901, .0732, .0679]); LIMITS = {.5: .112, .75: .149, .9: .192}; D = lambda G: np.abs(np.log(G/M)).max(1)
def load(f):
    S = collections.defaultdict(list); A = []; T = []
    for r in csv.DictReader(gzip.open(f, "rt")):
        if int(r["source"] or -1) >= 0: S[r["source"]].append(float(r["t_s"]))
    for t in S.values():
        t = np.sort(t); d = np.diff(t); p = np.r_[9, d]; n = np.r_[d, 9]
        for i in range(len(t)-4):
            g = d[i:i+4]
            if .03 <= g.min() and g.max() <= .6 and p[i] > 1.5*g.max() and n[i+4] > max(1.5*g[3], 1.2*g.max()): A.append(g); T.append(t[i])
    return os.path.basename(f)[:-7], np.array(A).reshape(-1, 4), np.array(T)
def best(X, L):
    m = 0
    for _, A, T in X:
        t = np.sort(T[D(A) <= L])
        if len(t): t = t[np.r_[True, np.diff(t) > .1]]; m = max(m, max(((t >= a) & (t <= a+70)).sum() for a in t))
    return m
def sim(a):
    X, seed, n = a; r = np.random.default_rng(seed); return [[best([(k, r.permuted(A, axis=1), T) for k, A, T in X], L) for L in LIMITS.values()] for _ in range(n)]
if __name__ == "__main__":
    F = [f for f in sorted(glob.glob(sys.argv[1]+"/*.gz")) if "corrected" not in f]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 4000
    with Pool() as p:
        X = p.map(load, F); print(len(F), "tables, fives", sum(len(x[1]) for x in X))
        for keep, L in LIMITS.items():
            print(f"limit that keeps {keep:.0%} of the tagged calls: close {sum((D(A) <= L).sum() for _, A, _ in X)}, mirror order {sum((D(A[:, ::-1]) <= L).sum() for _, A, _ in X)}")
            for k, A, T in X:
                h = D(A) <= L
                if h.any(): print("  ", k, "  ".join(f"{t:.1f}s "+"-".join(f"{1000*v:.0f}" for v in g) for t, g in sorted(zip(T[h], A[h]), key=lambda z: z[0])))
        X = [(k, A[(A.min(1) >= .05) & (A.max(1) <= .13)], T[(A.min(1) >= .05) & (A.max(1) <= .13)]) for k, A, T in X]; o = np.array(sum(p.map(sim, [(X, i, n//8) for i in range(8)]), []))
    for j, (keep, L) in enumerate(LIMITS.items()): b = best(X, L); print(f"most in 70 s, limit {keep:.0%}: {b}, shuffled mean {o[:, j].mean():.2f}, p {(1+(o[:, j] >= b).sum())/(1+len(o)):.4f}")
