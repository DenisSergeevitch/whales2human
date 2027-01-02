#!/usr/bin/env python3
"""python3 turn.py DominicaCodas.csv     "quickens, then slows": the gaps of a coda fall down to the smallest and rise from there to the end, and the smallest is neither the first nor the last. The longest is at least 1.25 times the smallest (else the coda counts as even).
Three things to hold against it: the gaps of each coda in another order (5 times); each gap taken from another coda of the same place and number of clicks, as a share of its coda (6 times as many), so the mean shape stays; and pieces of long click rows.
"another reader": all rows of 6 to 8 clicks that the program of experiments/own-clicks wrote down, with no grade (other-reader.csv). Its days are encounters. Ranges: 95%, days drawn again."""
import sys, csv, collections
import numpy as np
from tables import groups, days, boot, C, HERE
def turn(g):
    i = g.argmin(); return g.max() / g.min() >= 1.25 and 0 < i < len(g) - 1 and bool((np.diff(g[:i + 1]) < 0).all() and (np.diff(g[i:]) > 0).all())
if __name__ == "__main__":
    G = groups(sys.argv[1], ("pieces",)); R = np.random.default_rng(5)
    for r in csv.DictReader(open(HERE / "other-reader.csv")): G.setdefault({"gulf": "Gulf of Mexico", "pacific": "Pacific Islands"}[r["sea"]] + ", another reader", []).append(("", r["encounter"], r["recording"], 0, int(r["clicks"]), np.array([float(x) / 1e3 for x in r["gaps_ms"].split()]), ""))
    for k in sorted(G, key=lambda k: list(G).index(k.split(",")[0]) if "Dominica" not in k else 9):
        for n in (6, 7, 8):
            X = [x for x in G[k] if x[4] == n]
            if len(X) < 20: continue
            D = {d: (sum(turn(x[5]) for x in v), len(v)) for d, v in days(X).items()}; v, a, b = boot(D, lambda L: 100 * sum(l[0] for l in L) / sum(l[1] for l in L), R)
            L = np.array([np.log(x[5]) - np.log(x[5]).mean() for x in X]); swap = np.mean([turn(np.exp(L[R.integers(len(L), size=n - 1), np.arange(n - 1)])) for _ in range(6 * len(X))]); order = np.mean([turn(R.permutation(x[5])) for x in X for _ in range(5)])
            print(f"{k}, {n} clicks: {v:.0f} of 100 ({a:.0f} to {b:.0f}), {len(X)} codas on {len(D)} days; gaps in another order {100 * order:.0f}, gaps of other codas {100 * swap:.0f}")
    print("\nby recorder in the Gulf, 6 to 8 clicks, recorders with 30 or more")
    B = collections.defaultdict(list); [B[x[1][:-10]].append(turn(x[5])) for x in G["Gulf of Mexico"] if 6 <= x[4] <= 8]; print("  " + ", ".join(f"{k} {100 * np.mean(v):.0f} of {len(v)}" for k, v in sorted(B.items()) if len(v) >= 30))
    print("by program that found it, 6 and 7 clicks")
    for f in ("gulf", "pacific"):
        B = collections.defaultdict(list)
        for r in csv.DictReader(open(C / f"codas-{f}.csv")):
            n = int(r["nClicks"])
            if r["grade"] == "clear" and n in (6, 7): B[r["found_by"]].append(turn(np.array([float(r[f"ICI{i}"]) for i in range(1, n)])))
        print(f"  {f}: " + ", ".join(f"{k} {100 * np.mean(v):.0f} of {len(v)}" for k, v in B.items()))
    print("without the three days of a place that have most of its codas of 6 clicks")
    for k in ("Gulf of Mexico", "Pacific Islands", "Dominica, clan EC1"):
        D = sorted(days([x for x in G[k] if x[4] == 6]).values(), key=len, reverse=True); X = [turn(x[5]) for v in D[3:] for x in v]; print(f"  {k}: {100 * np.mean(X):.0f} of {len(X)}; these three days have {sum(map(len, D[:3]))}")
    print("\nhow much more than that, points of 100: mean of the differences at 6, 7 and 8 clicks, days of both drawn again")
    def part(Y, how=None):
        o = []
        for n in (6, 7, 8):
            X = [x[5] for x in Y if x[4] == n]
            if not X: return np.full(2, np.nan)
            L = np.array([np.log(g) - np.log(g).mean() for g in X]); o.append((np.mean([turn(g) for g in X]), np.mean([turn(np.exp(L[R.integers(len(L), size=n - 1), np.arange(n - 1)])) for _ in range(how or 600)])))
        return 100 * np.mean(o, 0)
    def again(X): D = days(X); K = list(D); return [x for i in R.integers(len(K), size=len(K)) for x in D[K[i]]]
    text = lambda v, z: f"{v:+.1f} ({np.nanquantile(z, .025):+.1f} to {np.nanquantile(z, .975):+.1f})"
    for k in [k for k in G if "pieces" not in k]:
        X = [x for x in G[k] if 6 <= x[4] <= 8]; a = part(X, 20000); Z = np.array([part(again(X)) for _ in range(300)]); line = f"  {k}: over gaps of other codas {text(a[0] - a[1], Z[:, 0] - Z[:, 1])}"
        if (q := k.split(",")[0] + ", pieces of rows") in G: Y = [x for x in G[q] if 6 <= x[4] <= 8]; line += "; over pieces of rows " + text(a[0] - part(Y)[0], Z[:, 0] - np.array([part(again(Y), 1)[0] for _ in range(300)]))
        print(line)
    print("\nthe mirror shape, slows and then quickens (longest gap inside, gaps rise to it and fall from there), over gaps of other codas. Asked by @cheack in review: if neighbouring gaps were only alike, both shapes would be common")
    shape, turn = turn, lambda g: shape(1 / g)
    for k in [k for k in G if "," not in k or "clan" in k]:
        X = [x for x in G[k] if 6 <= x[4] <= 8]; a = part(X, 20000); Z = np.array([part(again(X)) for _ in range(300)]); print(f"  {k}: {text(a[0] - a[1], Z[:, 0] - Z[:, 1])}")
