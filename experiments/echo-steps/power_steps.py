#!/usr/bin/env python3
"""How often would each step pass? Made before the new sound was read: python3 power_steps.py known 120 > power.txt

known: the tables of the rehearsal and weather.csv. 120: so many clean recordings are expected among the new ones. 4,000 times so many are drawn from the clean known ones, and the rule of plan.md is asked. Then the same with half of the effect.
Steps 3 and 4: the scatter of the rank correlation from draw to draw stands for its range (2.33 times it for 99 of 100).
Step 5: the hydrophones scatter between each other, and their recordings around them, as in the table of T-3987. True values are made with this scatter, a known middle of as many recordings as each hydrophone has there, and a new one of a third of those that will be read, 3 or more.
"""
import csv, sys
from collections import Counter, defaultdict
import numpy as np
from scipy.stats import rankdata, spearmanr
import places

FOLDER, N = sys.argv[1], int(sys.argv[2]); sys.argv = [sys.argv[0], FOLDER, ""]
import count_steps as c

rng = np.random.default_rng(12); DRAWS = 4000; pct = lambda x: f"{100 * np.mean(x):.0f} of 100"


def shares(units, ask):
    a = np.array(units, float); n = len(a); s = np.array([(lambda q: q[:, 0].sum() / max(q[:, 1].sum(), 1))(a[rng.integers(0, n, N)]) for _ in range(DRAWS)]); return pct([ask(x, x - 1.96 * s.std(), x + 1.96 * s.std()) for x in s]), a[:, 0].sum() / a[:, 1].sum(), s.std()


R = [r for r in c.table("recordings") if not r["error"]]; L = c.group(c.table("lines"), "recording"); place = {r["recording"]: r["place"] for r in R}; U = []
for r in R: h = c.halves(L[r["recording"]]); h and U.append((sum(q[1] for q in h), sum(q[0] for q in h)))
clean = {k for k, v in L.items() if (n := sum(q["sense"] == "1" for q in v)) >= c.LINES and sum(q["sense"] == "-1" for q in v) <= c.TURNED * n}
p = shares(U, lambda x, lo, hi: x <= c.FALSE and hi <= 1.5 * c.FALSE); print(f"{len(clean)} clean known recordings, {N} drawn each time\n1 find: {p[0]} (known {100 * p[1]:.1f} false of 100, scatter {100 * p[2]:.1f})")
C = c.group([r for r in c.table("cleaned") if r["recording"] in clean], "recording"); p = shares([(sum(int(q["new"]) for q in v), len(v)) for v in C.values()], lambda x, lo, hi: x >= c.GONE and lo >= c.GONE_LOW); print(f"2 take out, lines gone: {p[0]} (known {100 * p[1]:.1f}, scatter {100 * p[2]:.1f})")

W = defaultdict(list)
for r in c.table("minutes"):
    if r["recording"] in clean: W[r["recording"], r["whale"]].append(r)
D = defaultdict(list)
for (k, _), M in W.items(): D[k].append((float(np.mean(c.away(np.array([float(m["ms"]) for m in M]), c.region.depth(k + ".npz"), c.region.mic(place[k])))), float(np.mean([float(m["band4"]) - float(m["band2"]) for m in M])), place[k]))
K = sorted(D); f = lambda i: (lambda X: c.tie(np.array([x[0] for x in X]), np.array([x[1] for x in X]), np.unique([x[2] for x in X], return_inverse=True)[1]))([x for j in i for x in D[K[j]]]); s = np.array([f(rng.integers(0, len(K), N)) for _ in range(DRAWS // 4)]); e = s.std(); print(f"3 distance: {pct(s + 2.33 * e < 0)}, half the effect {pct(s - s.mean() / 2 + 2.33 * e < 0)} (known {f(range(len(K))):+.2f}, scatter {e:.2f})")

T = defaultdict(list); [T[r["recording"]].append(r) for r in c.table("tails") if r["recording"] in clean and float(r["out"]) >= c.smear.FIT and c.smear.SHORT < float(r["tail_ms"]) < c.smear.LONG and float(r["ms"]) >= c.smear.EARLY]; wind = {r["call"]: float(r["wind"]) for r in csv.DictReader(open(c.FOLDER / "weather.csv"))}
X = [(k[2:-16], c.smear.middle(np.log([float(q["tail_ms"]) for q in v]) - c.POWER * np.log([float(q["ms"]) / 200 for q in v])), wind[k]) for k, v in sorted(T.items()) if len(v) >= c.PIECES and k in wind]; n = Counter(x[0] for x in X); X = [x for x in X if n[x[0]] > 1]; g = np.unique([x[0] for x in X], return_inverse=True)[1]; a, w = (np.array([x[i] for x in X]) for i in (1, 2)); M = max(20, round(N * len(X) / len(clean))); own = c.tie(a, w, g); e = np.std([c.tie(a[i], w[i], g[i]) for i in (rng.integers(0, len(a), M) for _ in range(1000))]); need = 2.33 / np.sqrt(M - g.max() - 1); v = rng.normal(own, e, DRAWS); print(f"4 waves: {pct(v >= need)}, half the effect {pct(rng.normal(own / 2, e, DRAWS) >= need)} (known {own:+.2f} from {len(X)} recordings, {M} expected, needs {need:.2f})")

read = Counter((r["place"], r["hydrophone"]) for r in csv.DictReader(open(places.HERE / "hours.csv"))); O = c.recordings(c.whales(c.KNOWN))
u = [k for k in sorted(O) if len(O[k]) >= c.UNIT and read[k] >= 3 * c.UNIT]; print(f"5 ground: {len(u)} hydrophones with {c.UNIT} known recordings and {3 * c.UNIT} or more to be read")
for i, name in enumerate(("what comes back", "stretch")):
    v = {k: q[:, i] for k, q in O.items() if len(q) >= c.UNIT}; inner = np.sqrt(np.sum([((x - x.mean()) ** 2).sum() for x in v.values()]) / np.sum([len(x) - 1 for x in v.values()])); m = np.array([x.mean() for x in v.values()]); between = np.sqrt(max(m.var(ddof=1) - np.mean([inner ** 2 / len(x) for x in v.values()]), 0)); hit = 0
    for _ in range(DRAWS): t = rng.normal(0, between, len(u)); x, y = (np.array([np.median(rng.normal(q, inner, n)) for q, n in zip(t, z)]) for z in ([len(O[k]) for k in u], [max(c.UNIT, read[k] // 3) for k in u])); hit += spearmanr(x, y, alternative="greater").pvalue <= .025
    print(f"   {name}: {pct(hit / DRAWS)} (scatter between hydrophones {between:.2g}, between recordings of one {inner:.2g})")
