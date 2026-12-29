# Verbatim copy of the program @sergey-nechaev published in the discussion of
# https://github.com/DenisSergeevitch/whales2human/pull/4476 on 2026-12-28.
# Code below is unchanged from his comment; seed 4476 is his.
"""How many pairs of whales would have two codas that begin less than 100 ms apart if nobody kept time with anybody? One whale of each pair is moved by 5 to 30 s.

    python3 -I chance.py sperm-whale-dialogues.csv"""
import bisect, collections, csv, itertools, random, sys
G = collections.defaultdict(lambda: collections.defaultdict(list))
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    t = float(r["TsTo"]); G[r["REC"]][r["Whale"]].append(list(itertools.accumulate((float(r[f"ICI{k}"] or 0) for k in range(1, int(float(r["nClicks"])))), initial=t)))
P = [(W[a], W[b]) for W in G.values() for a, b in itertools.combinations(sorted(W), 2)]
def near(x, y): return min(abs(v - y[j]) for v in x for j in (bisect.bisect(y, v) - 1, bisect.bisect(y, v)) if 0 <= j < len(y))
S = [(sorted(c[0] for c in x), sorted(c[0] for c in y)) for x, y in P]
print(len(P), "pairs,", sum(near(x, y) < .1 for x, y in S), "under 100 ms")
rng = random.Random(4476); n = []
for _ in range(400): n.append(sum(near(x, [v + s for v in y]) < .1 for x, y in S for s in [rng.choice((-1, 1)) * rng.uniform(5, 30)]))
n.sort(); print("one whale moved:", round(sum(n) / len(n), 1), "on average,", n[10], "to", n[-11], "in 95 of 100")
both = lambda c, d: any(abs(u - v) < .0002 for u in c for v in d)
O = [(c, d) for x, y in P for c in x for d in y if c[0] <= d[-1] and d[0] <= c[-1]]
print(len(O), "pairs of overlapping codas,", sum(both(c, d) for c, d in O), "of them hold one and the same click")
first = [min(((c, d) for c in x for d in y), key=lambda z: abs(z[0][0] - z[1][0])) for (x, y), s in zip(P, S) if near(*s) < .1]
print("closest codas of the pairs under 100 ms:", sum(both(c, d) for c, d in first), "hold one and the same click,", sum(abs(c[0] - d[0]) < .0002 for c, d in first), "of them the first one")