"""Second count, written from the text of plan.md. Shares no code with lemur_next.py; needs numpy and scipy.
   python3 -I check.py TABLES     (TABLES = the folder "analyses"; "all data" beside it is read too)"""
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp

root = Path(sys.argv[1])
SEX = {}
def grid(path):
    rows = [l.replace('"', "").split("\t") for l in path.read_text("latin1").splitlines() if l.strip()]
    return rows[0], [r[len(r) - len(rows[0]):] for r in rows[1:]]
h, main = grid(root.parent / "all data" / "all_data.txt")
follow = {}
for r in main:
    r = dict(zip(h, r)); SEX[r["group"], r["folID"]] = r["agesex"]; follow[r["group"], int(r["eventID"]), r["folID"], r["numbprec"]] = r["precID"]
h, full = grid(root / "numbprec.txt")
ev = defaultdict(list)
for r in full:
    r = dict(zip(h, r)); ev[r["group"], int(r["eventID"])].append(r)
members = {g: sorted({w for a, w in SEX if a == g}) for g in "ABFJ"}

D = []                                           # (group, number, [names that left at each moment], {name: seconds})
bad = 0
for (g, e), rows in sorted(ev.items()):
    if any(r["numbprec"] == "NA" for r in rows):
        continue
    rows.sort(key=lambda r: (int(r["numbprec"]), float(r["lat_ini_f"]) if r["lat_ini_f"] != "NA" else 0))
    seen, moments, sec = set(), [], {}
    for r in rows:
        if r["ID"] in seen: break
        seen.add(r["ID"])
        if moments and moments[-1][0] == int(r["numbprec"]): moments[-1][1].append(r["ID"])
        else: moments.append((int(r["numbprec"]), [r["ID"]]))
        if r["role"] == "ini": sec[r["ID"]] = 0.0
        elif r["lat_ini_f"] != "NA": sec[r["ID"]] = float(r["lat_ini_f"])
    m = [x for _, x in moments]
    for a, b in zip(m, m[1:]):                    # does the main table name the same one before?
        for w in b:
            p = [v for (gg, ee, f, n), v in follow.items() if (gg, ee, f) == (g, e, w)]
            bad += bool(p) and len(a) == 1 and a[0] not in p
    D.append((g, e, m, sec))
print("departures", len(D), "| places where the two tables name another animal before:", bad)
B = {}
for g in "ABFJ":
    mine = [d for d in D if d[0] == g]; n = len(mine) // 5 + (len(mine) % 5 >= 3)
    for i, d in enumerate(mine): B[g, d[1]] = (i, g, min(i // 5, n - 1))

# part 1
def orders(lo, ok):
    out = []
    for g, e, m, sec in D:
        at = {w: k for k, x in enumerate(m) for w in x}
        for a in sorted(sec):
            for b in sorted(sec):
                if a < b and ok(g, a) and ok(g, b) and at[a] != at[b] and lo <= abs(sec[a] - sec[b]) <= 300:
                    out.append((g, B[g, e][2], a, b, sec[a] < sec[b]))
    return out
def by_record(o):
    good = 0
    for g, k, a, b, first in o:
        s = []
        for w in (a, b):
            r = [(x[4] == (x[2] == w)) for x in o if x[0] == g and x[1] != k and w in x[2:4]]
            s.append((2 * sum(r) - len(r)) / (len(r) + 2))
        good += 0.5 if abs(s[0] - s[1]) < 1e-12 else ((s[0] > s[1]) == first)
    return good / len(o), len(o)
fem = lambda g, w: SEX[g, w] == "f"
o = orders(1, fem)
print("T-2531's rule, two adult females: %.4f of %d" % by_record(o))
o3, good, n = orders(3, fem), 0, 0
for g, k, a, b, first in o3:
    r = [2 * x[4] - 1 for x in o3 if x[0] == g and x[1] != k and x[2:4] == (a, b)]
    if r: n += 1; good += 0.5 if sum(r) == 0 else ((sum(r) > 0) == first)
print("T-2023's rule: %.4f of %d" % (good / n, n))

# part 2
def table(g):
    N, out = members[g], []
    for gg, e, m, _ in D:
        if gg != g: continue
        gone = []
        for a, b in zip(m, m[1:]):
            gone += a
            still = [w for w in N if w not in gone]
            if len(a) == len(b) == 1 and len(still) > 1:
                out.append((B[g, e][0], B[g, e][2], N.index(a[0]), N.index(b[0]), [N.index(w) for w in still], (len(gone) - 1) / (len(N) - 2) - 0.5))
    return out
def forecast(st, G, train, pair):
    P = 2 * G + (G * G if pair else 0)
    lam = np.r_[np.full(G, 1 / 1.5 ** 2), np.ones(G), np.full(P - 2 * G, 4.0)]
    def col(s):
        c = np.zeros((len(s[4]), P))
        for j, w in enumerate(s[4]):
            c[j, w] = 1; c[j, G + w] = s[5]
            if pair: c[j, 2 * G + s[2] * G + w] = 1
        return c
    X = [col(s) for s in st]; y = [s[4].index(s[3]) for s in st]
    def f(b):
        v, gr = lam @ (b * b) / 2, lam * b
        for i in train:
            e = X[i] @ b; z = logsumexp(e); v += z - e[y[i]]; gr = gr + X[i].T @ np.exp(e - z) - X[i][y[i]]
        return v, gr
    b = minimize(f, np.zeros(P), jac=True, method="L-BFGS-B", options=dict(maxiter=3000, ftol=1e-13, gtol=1e-7)).x
    def err(i):
        e = X[i] @ b; p = np.exp(e - logsumexp(e)); p[y[i]] -= 1; return p @ p
    return err
E0 = E1 = 0.0; steps = 0
for g in "ABFJ":
    st = table(g); steps += len(st)
    for k in sorted({s[1] for s in st}):
        test = [i for i, s in enumerate(st) if s[1] == k]; lo, hi = min(st[i][0] for i in test) - 2, max(st[i][0] for i in test) + 2
        train = [i for i, s in enumerate(st) if s[0] < lo or s[0] > hi]
        a, b = forecast(st, len(members[g]), train, False), forecast(st, len(members[g]), train, True)
        E0 += sum(map(a, test)); E1 += sum(map(b, test))
print("steps %d, squared error own %.3f, told %.3f, taken off %+.3f%%" % (steps, E0, E1, 100 * (1 - E1 / E0)))

# after the score: is the next one the closest friend still there? friendships dealt anew among the names of each group
F = {}
for g in "ABFJ":
    h, v = grid(root / ("dsi_%s.txt" % g)); h = ["col" if (g, x) == ("J", "cor") else x for x in h if x]
    ix = [h.index(w) for w in members[g]]; m = np.array([[float((x or "0").replace("NA", "0")) for x in r[:len(h)]] for r in v[:len(h)]])
    m = np.maximum(m, m.T); np.fill_diagonal(m, 0); F[g] = m[np.ix_(ix, ix)]
T = {g: table(g) for g in "ABFJ"}
def closest(F):
    hit = blind = 0.0
    for g in T:
        for _, _, last, nxt, still, _ in T[g]:
            f = F[g][last, still]; top = f == f.max()
            hit += top[still.index(nxt)] / top.sum(); blind += 1 / len(still)
    return hit, blind
hit, blind = closest(F); rng = np.random.default_rng(1); null = []
for _ in range(2000):
    q = {g: rng.permutation(len(F[g])) for g in F}; null.append(closest({g: F[g][np.ix_(q[g], q[g])] for g in F})[0])
print("closest friend still there goes next: %.1f of %d = %.1f%%, blind %.1f%%, friendships dealt anew %.1f%% (95%% %.1f to %.1f%%), p %.4f" % (
    hit, steps, 100 * hit / steps, 100 * blind / steps, 100 * np.mean(null) / steps, *(100 * np.quantile(null, (.025, .975)) / steps), (1 + sum(x >= hit for x in null)) / 2001))
