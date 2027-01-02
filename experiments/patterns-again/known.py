#!/usr/bin/env python3
"""python3 known.py DominicaCodas.csv     counts known patterns of the project in every table. The first lines of each part say the rule.
The rules are ours, close to those of the pages they come from, and the same for every table. They are not the programs of those pages. Ranges: 95%, days drawn again."""
import sys, collections, warnings
import numpy as np
from scipy.stats import spearmanr, rankdata
from tables import groups, days, boot
warnings.filterwarnings("ignore"); G = groups(sys.argv[1], ("likely", "pieces")); R = np.random.default_rng(3); s = lambda t: "%+.2f (%+.2f to %+.2f)" % t
def part(title, f):
    print("\n" + title)
    for k, X in G.items(): print(f"  {k}: {f(X)}")
def rhythms(X, near=.2):
    """codas of like rhythm, speed taken out: the one with the most others near it (each gap within .2 in the logarithm) makes a group with them, then the next, down to groups of 8"""
    T = {}
    for n in range(4, 11):
        I = [i for i, x in enumerate(X) if x[4] == n]
        if not I: continue
        L = np.array([np.log(X[i][5]) - np.log(X[i][5]).mean() for i in I]); left = np.ones(len(I), bool); N = np.array([np.abs(L - l).max(1) < near for l in L])
        for q in range(60):
            c = (N & left).sum(1) * left; j = c.argmax()
            if c[j] < 8: break
            for m in np.flatnonzero(N[j] & left): T[I[m]] = (n, q)
            left &= ~N[j]
    return T
print("codas and days"); [print(f"  {k}: {len(X)} on {len(days(X))} days of a recorder") for k, X in G.items()]; T = {k: rhythms(X) for k, X in G.items()}
def last(X):
    E = {k: np.array([[x[5].argmax() == x[4] - 2, 1 / (x[4] - 1)] for x in v if 5 <= x[4] <= 8]).reshape(-1, 2).sum(0) for k, v in days(X).items()}
    return "%.2f (%.2f to %.2f)" % boot(E, lambda L: sum(l[0] for l in L) / max(1e-9, sum(l[1] for l in L)), R) + " times chance; by clicks, of 100: " + ", ".join(f"{n}: {100 * np.mean(Y):.0f} of {len(Y)}" for n in range(5, 9) if (Y := [x[5].argmax() == n - 2 for x in X if x[4] == n]))
part("1 THE LAST GAP IS THE LONGEST (T-1762), 5 to 8 clicks, each coda counts once. Chance: every gap as likely", last)
print("\n1b THE FORECAST OF T-1762 FOR A NEW SEA, in its own count: for each number of clicks the days count equally, then the numbers are joined by their codas. It says 1.5 times chance or more in every group with 5 dates or more")
def frozen(X):
    a = b = m = 0
    for n in range(5, 9):
        D = collections.defaultdict(list); [D[x[1][-10:]].append(x[5].argmax() == n - 2) for x in X if x[4] == n]
        if D: k = sum(map(len, D.values())); a += k * np.mean([np.mean(v) for v in D.values()]); b += k / (n - 1); m += k
    return a / b if b else np.nan, m
H = dict(G)
for p, q in (("phr_a", "Pearl and Hermes Reef A"), ("phr_b", "Pearl and Hermes Reef B"), ("hawaii_k", "Kona, Hawaii")): H[q] = [x for x in G["Pacific Islands"] if x[1].startswith(p)]
for k, X in H.items():
    v, m = frozen(X); d = len({x[1][-10:] for x in X if 5 <= x[4] <= 8}); b = days(X); K = list(b); z = [frozen([x for i in R.integers(len(K), size=len(K)) for x in b[K[i]]])[0] for _ in range(300)] if len(K) > 1 else [np.nan]
    print(f"  {k}: {v:.2f} times chance ({np.nanquantile(z, .025):.2f} to {np.nanquantile(z, .975):.2f}), {m} codas on {d} dates")
def first(X):
    def r(L):
        Y = [x for l in L for x in l]; n = np.array([x[4] for x in Y]); a, b = np.log([x[5][0] for x in Y]), np.log([x[5][1:].sum() for x in Y])
        for v in (a, b):
            for m in set(n): v[n == m] -= v[n == m].mean()
        return np.corrcoef(a, b)[0, 1]
    return "r " + s(boot({k: w for k, v in days(X).items() if (w := [x for x in v if x[4] >= 4])}, r, R, 300))
part("2 THE FIRST GAP TELLS HOW LONG THE REST TAKES (T-5076), logarithms, number of clicks held, 4 clicks or more", first)
part("3 MORE CLICKS, FASTER: rank correlation of the number of clicks and the middle gap", lambda X: s(boot(days(X), lambda L: spearmanr(*np.array([(x[4], np.median(x[5])) for l in L for x in l]).T)[0], R, 200)))
def share(X, w):
    V = {k: spearmanr([x[5][w] / x[5].sum() for x in Y], [x[5].sum() for x in Y])[0] for k, v in days(X).items() if len(Y := [x for x in v if x[4] >= 4]) >= 8}; V = {k: v for k, v in V.items() if v == v}
    return s(boot(V, np.mean, R)) + f" on {len(V)} days" if len(V) > 3 else "too few days"
part("4 SHARE OF THE FIRST GAP (T-4465) AND OF THE LAST (T-4466) AGAINST THE LENGTH OF THE CODA: rank correlation inside days of 8 codas or more, days equal", lambda X: "first " + share(X, 0) + "; last " + share(X, -1))
def lag(cells, val, rank=False):
    V = collections.defaultdict(list); m = 0
    for k, v in cells.items():
        z = np.array([val(x) for x in sorted(v, key=lambda x: x[3])], float)
        if len(z) < 8 or z.std() < 1e-9: continue
        z = rankdata(z) if rank else z; z = z - z.mean(); V[k[0]].append((z[1:] * z[:-1]).sum() / (z * z).sum() + 1 / len(z)); m += len(z)
    V = {k: np.mean(v) for k, v in V.items()}; return (s(boot(V, np.mean, R)) if len(V) > 3 else "too few days") + f", {m} codas on {len(V)} days"
def cells(k, kind):
    D = collections.defaultdict(list)
    for i, x in enumerate(G[k]):
        if not kind: D[x[1], x[2]].append(x)
        elif i in T[k]: D[x[1], x[2], T[k][i]].append(x)
    return D
name = lambda X: next(k for k, v in G.items() if v is X)
part("5 NEIGHBOURS OF ONE RHYTHM HAVE THE SAME SPEED (T-2984): lag-1 correlation of the length, 1/n added (0 if the order is by chance)", lambda X: lag(cells(name(X), True), lambda x: np.log(x[5].sum())))
part("6 NEIGHBOURS HAVE AS MANY CLICKS (T-4159): the same with the rank of the number of clicks", lambda X: lag(cells(name(X), False), lambda x: x[4], True))
def inside(X):
    k = name(X); D = collections.defaultdict(list); K, S = collections.defaultdict(list), collections.defaultdict(list)
    for i, x in enumerate(X):
        if i in T[k]: D[x[1], T[k][i]].append(x[5])
    for (d, t), v in D.items():
        if len(v) < 6: continue
        L = np.log(np.array(v)); S[d].append(np.log(L[:, -1].std() / L[:, 0].std()))
        if t[0] >= 5: Q = L - L.mean(1, keepdims=True); Q -= Q.mean(0); K[d].append(np.mean((Q[:, 1:] * Q[:, :-1]).sum(1) / (Q * Q).sum(1)) + 1 / Q.shape[1])
    return "; ".join(f"{n} " + (s(boot({a: np.mean(b) for a, b in V.items()}, np.mean, R)) + f" on {len(V)} days" if len(V) > 3 else "too few days") for n, V in (("neighbouring gaps", K), ("spread of the last over the first", S)))
part("7 NEIGHBOURING GAPS OF A CODA ARE LONG OR SHORT TOGETHER (T-2955), against the middle of the rhythm that day; and is the last gap less variable than the first (T-2953, below 0)", inside)
def guess(X):
    Y = [x for x in X if x[4] >= 5]; d = np.array([x[1] for x in Y]); g = np.array([x[5][:4] for x in Y]) * 1e3; y = g[:, 2:].mean(1); F = list(dict.fromkeys(d)); f = np.array([F.index(q) % 10 for q in d]); c = np.zeros(len(y))
    for i in range(10):
        if (f == i).any() and (f != i).any(): c[f == i] = np.median(y[f != i])
    e = lambda p: np.mean([np.abs(p - y)[d == q].mean() for q in F]); return f"{e(c):.0f} always the same, {e(g[:, 1]):.0f} the second gap again, {e(g[:, :2].mean(1)):.0f} mean of the first two, {e(np.maximum(0, 2 * g[:, 1] - g[:, 0])):.0f} the change goes on"
part("8 GUESS GAPS 3 AND 4 FROM 1 AND 2 (discoveries/watkins-pace.md): mean error in ms, days equal. \"Always the same\": the middle value of other days", guess)
def w04(X):
    W = [x for x in X if x[4] >= 4 and min(x[5][:2]) >= .22 and .015 <= x[5][2] < .16]; a = [x[4] >= 7 for x in W if x[5][2] / x[5][:2].mean() < 1 / 3]; b = [x[4] >= 7 for x in W if x[5][2] / x[5][:2].mean() >= 1 / 3]; return f"sharp {sum(a)} of {len(a)}, mild {sum(b)} of {len(b)} reach seven clicks"
part("9 THE FOURTH CLICK (W04): first two gaps 220 ms or more, the third 15 to 160 ms", w04)
I = [x for x in G["Dominica, clan EC1"] if x[6] == "1+1+3"]; M = np.mean([np.log(x[5]) - np.log(x[5]).mean() for x in I], 0)
part("10 THE RHYTHM 1+1+3: five clicks, each gap within .2 (logarithm, speed taken out) of the mean of the EC1 codas of that name", lambda X: f"{sum(np.abs(np.log(x[5]) - np.log(x[5]).mean() - M).max() < .2 for x in X if x[4] == 5)} of {sum(x[4] == 5 for x in X)}")
