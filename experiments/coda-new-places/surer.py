#!/usr/bin/env python3
"""Which unsure codas of the Gulf have a rhythm that clear codas have on other dates?
   python3 surer.py          writes surer-gulf.csv again and says whether it changed
   python3 surer.py chance   the same question with the gaps of each coda in another order, 20 times
   python3 surer.py pace     the same question for pieces of long rows, weighted to the number of clicks and the pace of the unsure codas (asked by @cheack)
Two codas have the same rhythm if they have as many clicks and the logarithms of their gaps differ by less than .06 (root mean square). "Known" means: clear codas of three other dates or more have it."""
import csv, sys, io, pathlib, collections
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; C = HERE.parent / "coda-catalogue"; NEAR, DATES = .06, 3
def load(sea):
    R = []
    for f in (f"codas-{sea}.csv", f"left-out-{sea}.csv"):
        for r in csv.DictReader(open(C / f)):
            n = int(r["nClicks"])
            if n >= 5 and r["grade"] in ("clear", "likely", "doubtful", "piece of a row"): R.append((r, np.log([float(r[f"ICI{i}"]) for i in range(1, n)]), r["utc"][:10] or r["recording"][:8]))
    return R
def book(R):
    B = {}
    for n in range(5, 11):
        L = [(g, d) for r, g, d in R if r["grade"] == "clear" and len(g) == n - 1]; B[n - 1] = np.array([g for g, _ in L]), np.array([d for _, d in L])
    return B
def dates(B, g, own):
    G, D = B[len(g)]; return len(set(D[np.sqrt(((G - g) ** 2).mean(1)) < NEAR]) - {own})
if __name__ == "__main__":
    if sys.argv[1:] == ["chance"]:
        rng = np.random.default_rng(4)
        for sea in ("gulf", "pacific"):
            R = load(sea); B = book(R)
            for name, grades in (("clear", ["clear"]), ("likely and doubtful", ["likely", "doubtful"]), ("pieces of rows", ["piece of a row"])):
                X = [q for q in R if q[0]["grade"] in grades]; a = sum(dates(B, g, d) >= DATES for _, g, d in X); b = np.mean([dates(B, g[rng.permutation(len(g))], d) >= DATES for _, g, d in X for _ in range(20)])
                print(f"{sea}, {name}: {a} of {len(X)} = {100 * a / len(X):.1f} of 100, gaps in another order {100 * b:.1f}")
    elif sys.argv[1:] == ["pace"]:
        R = load("gulf"); B = book(R); G = {"clear": [], "unsure": [], "pieces of rows": []}
        for r, g, d in R: G[{"clear": "clear", "piece of a row": "pieces of rows"}.get(r["grade"], "unsure")].append((len(g), 1e3 * np.median(np.exp(g)), dates(B, g, d) >= DATES, r["recording"]))
        for name, L in G.items(): print(f"{name}: middle gap {np.median([q[1] for q in L]):.0f} ms;", ", ".join(f"{a} to {b} ms {sum(q[2] for q in L if a <= q[1] < b)} of {sum(a <= q[1] < b for q in L)} = {100 * np.mean([q[2] for q in L if a <= q[1] < b]):.1f}" for a, b in ((0, 100), (100, 200), (200, 1000)) if any(a <= q[1] < b for q in L)))
        for name, edges in (("two steps of pace", [100]), ("four steps of pace", [70, 100, 140])):
            cell = lambda q: (q[0], int(np.searchsorted(edges, q[1], "right"))); U, P = G["unsure"], G["pieces of rows"]
            def weighted(P, U):
                c = collections.Counter(map(cell, U)); n = collections.Counter(map(cell, P)); k = collections.Counter(cell(q) for q in P if q[2]); W = [x for x in c if n[x]]; a = sum(c[x] for x in W); return 100 * sum(c[x] * k[x] / n[x] for x in W) / a, a, 100 * sum(q[2] for q in U if cell(q) in W) / a
            rng = np.random.default_rng(4); v, a, u = weighted(P, U); rec = sorted({q[3] for q in P}); by = collections.defaultdict(list); [by[q[3]].append(q) for q in P]
            d = [weighted([q for i in rng.integers(0, len(rec), len(rec)) for q in by[rec[i]]], U)[0] for _ in range(2000)]
            print(f"{name}: {a} of {len(U)} unsure codas have pieces of their kind; of these unsure codas {u:.1f} of 100 have a known rhythm, of the pieces weighted like them {v:.1f} ({np.percentile(d, 2.5):.1f} to {np.percentile(d, 97.5):.1f} with their {len(rec)} recordings drawn again)")
    else:
        R = load("gulf"); B = book(R); o = io.StringIO(); w = csv.writer(o, lineterminator="\n"); w.writerow("coda recorder recording start_s nClicks grade_before other_dates".split())
        for r, g, d in R:
            if r["grade"] in ("likely", "doubtful") and (k := dates(B, g, d)) >= DATES: w.writerow([r["coda"], r["recorder"], r["recording"], r["start_s"], r["nClicks"], r["grade"], k])
        f = HERE / "surer-gulf.csv"; same = f.exists() and f.read_text() == o.getvalue(); f.write_text(o.getvalue()); print("surer-gulf.csv", o.getvalue().count("\n") - 1, "rows", "is the same" if same else "WRITTEN ANEW")
