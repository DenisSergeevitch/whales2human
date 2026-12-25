"""Post hoc after independent review (2026-12-25). Not a gate.

Label-free look at the 119a/b coda offsets near the shared descent bout: are the shared-train lags (+10.1 to +13.2 ms against
the constant clock) outside the spread of nearby coda offsets?
Usage: python3 -I experiments/hear-who-copies/review_check.py RETAG_CSV CENTRE
CENTRE is the middle of that bout in s on 119a, from the rows of score.py. It is not given here,
because it locates clicks of S429C, which has no license.
"""
import csv, sys, hashlib
import numpy as np

p = sys.argv[1]
assert hashlib.sha256(open(p, "rb").read()).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
rows = {"sw119a": [], "sw119b": []}
for r in csv.DictReader(open(p, newline="", encoding="utf-8")):
    if r["Tag"] in rows and int(float(r["nClicks"])) >= 3:
        n = int(float(r["nClicks"]))
        rows[r["Tag"]].append((float(r["TsTo"]), n, [float(r["ICI%d" % i]) for i in range(1, min(n, 41))]))
cand = []
for ta, na, ia in rows["sw119a"]:
    for tb, nb, ib in rows["sw119b"]:
        if na == nb and all(abs(x - y) <= 0.002 for x, y in zip(ia, ib)):
            cand.append((ta - tb, max(abs(x - y) for x, y in zip(ia, ib)), ta, tb))
cand = [c for c in cand if abs(c[0] - 1870.2) <= 5]
cand.sort(key=lambda c: c[1])
ua, ub, keep = set(), set(), []
for c in cand:
    if c[2] not in ua and c[3] not in ub:
        keep.append(c); ua.add(c[2]); ub.add(c[3])
o = np.array([k[0] for k in keep]); ta = np.array([k[2] for k in keep])
C0 = 1870.1607
print(f"119a/b matched codas {len(o)}; tag-A time {ta.min():.0f}-{ta.max():.0f} s")
d = (o - C0) * 1e3
print("offset minus clock (ms): quartiles %.2f %.2f %.2f; min %.2f max %.2f" % (*np.percentile(d, [25, 50, 75]), d.min(), d.max()))
print("share of coda offsets at or above +10.1 ms: %d of %d" % ((d >= 10.1).sum(), len(d)))
hist, edges = np.histogram(d, bins=np.arange(-16, 16, 2))
print("histogram (2 ms bins from -16 ms):", hist.tolist())
near = np.abs(ta - float(sys.argv[2])) <= 1800
print(f"codas within 30 min of the bout centre: {near.sum()}")
