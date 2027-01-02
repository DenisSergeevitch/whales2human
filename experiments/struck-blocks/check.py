"""Second route for votes, panel membership, matched controls and shared ridges.
Reuses only the decoded case features, clocks and unmarked control table.
"""
import contextlib
import csv
import gzip
import io
from pathlib import Path
import runpy
import sqlite3
import sys
import numpy as np

base = Path(sys.argv[1])
with contextlib.redirect_stdout(io.StringIO()):
    result = runpy.run_path(str(Path(__file__).with_name("estimate.py")))
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE a (card INTEGER PRIMARY KEY, vote TEXT);
CREATE TABLE b (card INTEGER PRIMARY KEY, vote TEXT);
CREATE TABLE x (card INTEGER PRIMARY KEY, kind TEXT, block INTEGER, t REAL, file TEXT, pos TEXT);
""")
for tab, file in (("a","words_A"), ("b","words_B"), ("x","cards-key")):
    with (base/(file+".csv")).open() as fh:
        rows = csv.reader(fh)
        q = ",".join("?" for _ in next(rows))
        db.executemany(f"INSERT INTO {tab} VALUES ({q})", rows)
db.executescript("""
CREATE VIEW classified AS
SELECT block, t, CASE WHEN a.vote <> b.vote THEN 'D'
                      WHEN a.vote='call' THEN 'A' ELSE 'R' END AS label
FROM x JOIN a USING(card) JOIN b USING(card) WHERE kind='fresh';
""")
first = {(k,a):t for k,a,t in db.execute("""
SELECT block, label, MIN(t) FROM classified
GROUP BY block,label HAVING label <> 'D'""")}
if len(sys.argv) == 3:
    with (Path(sys.argv[2]) / "screen.csv").open() as f:
        eligible = {int(row["block"]) for row in csv.DictReader(f) if row["out"] == "0"}
    first = {k: t for k, t in first.items() if k[0] in eligible}
assert first == result["first"]

# Fit via augmented rows. Compute squared distances by whitening and choose
# a minimum per block before the final sort.
P = result["pool"]
X, Z, y = (result[q] for q in ("X","M","Y"))
penalty = np.sqrt(.001)*np.eye(Z.shape[1])
coef = np.linalg.lstsq(np.vstack([Z,penalty]), np.r_[y,np.zeros(len(penalty))], rcond=None)[0]
L = np.linalg.cholesky(np.cov(X.T)+np.eye(8)*1e-6)
whiten = np.linalg.inv(L).T
G = X@whiten
by = {}
for i, p in enumerate(P):
    by.setdefault((p["place"], int(p["ascent"])), []).append((i, float(p["clock"]), p["block"]))
def circular(u, period):
    return abs((u+period/2)%period-period/2)
matched = {}
for key in first:
    place, t, ascent, x, val, _ = result["S"][key]
    d = ((G-x@whiten)**2).sum(axis=1)
    best = {}
    for i, stamp, block in by[place, ascent]:
        if stamp//86400 == t//86400 or circular((stamp-t)/3600, 24)>4:
            continue
        if circular((stamp-t)/86400, 365.25)>60:
            continue
        best[block] = min((d[i], i), best.get(block, (np.inf, -1)))
    if len(best) < 5:
        continue
    refs = [i for _,i in sorted(best.values())[:8]]
    v = np.r_[x, result["names"] == place]
    matched[key] = val-y[refs].mean() - (v-Z[refs].mean(0))@coef
    assert abs(matched[key]-result["matched"][key][1]) < 1e-9
assert matched.keys() == result["matched"].keys()
pure = set(db.execute("""SELECT block,MIN(label) FROM classified GROUP BY block
    HAVING COUNT(DISTINCT label)=1 AND MIN(label) <> 'D'""")) & matched.keys()
assert pure == result["pure"]
print("First marks, scored and pure", len(first), len(matched), len(pure))
for keys in [matched, pure]:
    print("A and R", *(round(float(np.mean([matched[i] for i in keys if i[1]==a])), 6) for a in "AR"))

# Count shared forward rows directly in the intersection of two clock intervals.
with gzip.open(base/"tables/units.csv.gz","rt") as f:
    origin = {r["unit"]:float(r["start"]) for r in csv.DictReader(f)}
shared = {k:sorted([first[k,"A"], first[k,"R"]]) for k,a in first if (k,"R") in first and (k,"A") in first}
counts = {k:0 for k in shared}
for part in range(4):
    with gzip.open(base/f"tables/ridges-{part}.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            if r["unit"]:
                name = r["unit"]
                k = int(name.split("_")[-1]) if name.startswith("pool_") and r["back"]=="0" else -1
                t = origin[name]+31.25
            t += 15*int(r["step"])
            if k in counts:
                earlier, later = shared[k]
                counts[k] += int(later+360 < t <= earlier+1080)
for keys in (first, matched):
    ks = [k for k in counts if (k,"A") in keys and (k,"R") in keys]
    for k in ks:
        assert counts[k] == len(result["S"][k,"A"][-1] & result["S"][k,"R"][-1])
    print("Common blocks, nonempty overlaps, shared lines",len(ks),sum(counts[k]>0 for k in ks),sum(counts[k] for k in ks))
