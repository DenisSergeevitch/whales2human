"""POST HOC, 2026-12-26: separately written recount of hear_med_rules.py (pandas/numpy).

Shares no code with hear_med.py, hear_med_check.py or hear_med_rules.py. Recomputes, from the CSV:
  1. for every rule on later visits: correct codas, gains over click count and over the same rule on
     rhythm only, their bootstrap lower bounds, dates below 0.80 and the plan's four lines;
  2. the leave-one-date-out counts inside 2003-2009;
  3. planned-rule figures the first recount skipped: tempo only, by area, by click count, largest
     confusions, and the rhythm-close pairs (P3 applicability) of both area splits;
  4. for every rule: absolute intervals on later visits, and one area to the other.
Not recounted: the spread table and the other feature scalings.
Densities use whitened residuals and leave out the FIRST rhythm feature, not the last; the result
of a full covariance does not depend on that choice.
Usage: python3 -I experiments/hear_med_rules_check.py PATH/mediterranean_codas.csv
"""
import hashlib
import sys

import numpy as np
import pandas as pd

raw = open(sys.argv[1], "rb").read()
if hashlib.sha256(raw).hexdigest() != "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71":
    sys.exit("input is not the S782M file named in the plan")
df = pd.read_csv(sys.argv[1], dtype={"codatype": str, "file": str})
G = df[["ICI%d" % k for k in range(1, 10)]].to_numpy(float)
n = df.nclicks.to_numpy(int)
used = np.arange(9)[None, :] < (n - 1)[:, None]
good = (np.where(used, G, 1.0) > 0).all(1)
G = np.where(used, G, 0.0)
key = pd.DataFrame(G).assign(a=df["loc"], d=df.date, f=df.file, n=n)
for name, k in (("with file", key[good]), ("without file", key[good].drop(columns="f"))):
    print("duplicate key %s: %d extra copies, %d rows in the repeated groups" % (
        name, k.duplicated().sum(), k.duplicated(keep=False).sum()))
keep = good & ~key.index.isin(key.index[good][key[good].duplicated()])
df, G, n = df[keep].reset_index(drop=True), G[keep], n[keep]
DUR = G.sum(1)
R = G / DUR[:, None]
LOGD = np.log(DUR)
Y = df.codatype.to_numpy()
YEAR = df.year.to_numpy(int)
AREA = df["loc"].to_numpy()
DAY = (df["loc"] + " " + df.date).to_numpy()
print("rows kept %d" % len(df))


def library(tr):
    names, c = np.unique(Y[tr], return_counts=True)
    lib = {}
    for t in names[c >= 20]:
        v, k = np.unique(n[tr][Y[tr] == t], return_counts=True)
        lib[t] = v[k.argmax()]
    return lib


def matrix(idx, m, what, skip_first):
    r = R[idx][:, (1 if skip_first else 0): m - 1]
    if what == "rhythm":
        return r
    if what == "seconds":
        return G[idx][:, : m - 1]
    if what == "tempo":
        return LOGD[idx][:, None]
    return np.column_stack([LOGD[idx], r])


def neg2logdens(res, cov):
    """Residuals whitened by the Cholesky factor of the covariance; constant dropped."""
    L = np.linalg.cholesky(cov)
    w = np.linalg.solve(L, res.T)
    return (w ** 2).sum(0) + 2 * np.log(np.diag(L)).sum()


def classify(tr, te, rule, what="full"):
    lib = library(tr)
    out = np.full(len(te), "", dtype=object)
    for m in sorted(set(lib.values())):
        types = sorted(t for t in lib if lib[t] == m)
        q = np.flatnonzero(n[te] == m)
        if len(q) == 0:
            continue
        full = rule in ("pooled cov", "own cov")
        Q = matrix(te[q], m, what, full)
        member = {t: tr[(Y[tr] == t) & (n[tr] == m)] for t in types}
        T = {t: matrix(member[t], m, what, full) for t in types}
        mu = {t: T[t].mean(0) for t in types}
        W = sum((T[t] - mu[t]).T @ (T[t] - mu[t]) for t in types) / (sum(map(len, T.values())) - len(types))
        if rule.endswith("NN"):
            k = int(rule[0])
            lab = np.concatenate([np.repeat(t, len(T[t])) for t in types])
            P = np.concatenate([T[t] for t in types])
            w = 1 / np.diag(W)
            for i, x in zip(q, Q):
                near = lab[np.lexsort((np.arange(len(P)), ((P - x) ** 2) @ w))[:k]]
                votes = [(near == t).sum() for t in near]
                out[i] = near[int(np.argmax(votes))]
            continue
        S = {}
        for t in types:
            own = (T[t] - mu[t]).T @ (T[t] - mu[t]) / (len(T[t]) - 1)
            S[t] = {"mean, pooled SD": np.diag(np.diag(W)), "mean, own SD": np.diag(np.diag(own)),
                    "pooled cov": W, "own cov": own}[rule]
        cost = np.column_stack([neg2logdens(Q - mu[t], S[t]) for t in types])
        out[q] = np.array(types, dtype=object)[cost.argmin(1)]
    return out


def by_count(tr, te):
    lib = library(tr)
    best = {}
    for m in set(lib.values()):
        best[m] = max((t for t in lib if lib[t] == m), key=lambda t: (Y[tr] == t).sum())
    return np.array([best.get(m, "") for m in n[te]], dtype=object)


def lower(h, day):
    names, inv = np.unique(day, return_inverse=True)
    s, c = np.bincount(inv, h), np.bincount(inv)
    draw = np.random.default_rng(20261226).integers(0, len(names), (9999, len(names)))
    return np.percentile(s[draw].sum(1) / c[draw].sum(1), 2.5)


def close_pairs(tr):
    lib = library(tr)
    mu = {t: R[tr[(Y[tr] == t) & (n[tr] == lib[t])]].mean(0) for t in lib}
    ts = sorted(lib)
    return ["%s/%s" % (a, b) for i, a in enumerate(ts) for b in ts[i + 1:]
            if lib[a] == lib[b] and np.abs(mu[a] - mu[b]).max() < 0.02]


tr, te = np.flatnonzero(YEAR <= 2009), np.flatnonzero(YEAR >= 2013)
inlib = np.isin(Y[te], list(library(tr)))
count = by_count(tr, te) == Y[te]
RULES = ["mean, pooled SD", "mean, own SD", "pooled cov", "own cov", "1-NN", "5-NN"]
print("\n1. Later visits: %d codas, %d with a library label" % (len(te), inlib.sum()))
for rule in RULES:
    h = classify(tr, te, rule) == Y[te]
    r = classify(tr, te, rule, "rhythm") == Y[te]
    lo, l2, l3 = (lower(v.astype(float), DAY[te]) for v in (h, h * 1.0 - count, h * 1.0 - r))
    big = [h[DAY[te] == d].mean() for d in np.unique(DAY[te]) if (DAY[te] == d).sum() >= 30]
    low = sum(v < 0.80 for v in big)
    ok = [h.mean() >= 0.90 and lo >= 0.85, h.mean() - count.mean() >= 0.10 and l2 > 0,
          h.mean() - r.mean() >= 0.02 and l3 > 0, low == 0]
    print("%-16s %d (%.4f, lower %.4f) rhythm %d count %d lower gains %.4f %.4f dates low %d/%d "
          "four-click %d library %d P1-P4 %s" % (
              rule, h.sum(), h.mean(), lo, r.sum(), count.sum(), l2, l3, low, len(big),
              h[n[te] == 4].sum(), h[inlib].sum(), " ".join("pass" if a else "fail" for a in ok)))

print("\n2. Leave one area-date out, 2003-2009")
for rule in RULES:
    c = 0
    for d in np.unique(DAY[tr]):
        a, b = tr[DAY[tr] != d], tr[DAY[tr] == d]
        c += (classify(a, b, rule) == Y[b]).sum()
    print("%-16s %d/%d" % (rule, c, len(tr)))

print("\n3. Planned rule, figures the first recount skipped")
p = classify(tr, te, "mean, pooled SD")
h = p == Y[te]
print("tempo only %d" % (classify(tr, te, "mean, pooled SD", "tempo") == Y[te]).sum())
print("by area: " + ", ".join("%s %d/%d" % (a, h[AREA[te] == a].sum(), (AREA[te] == a).sum()) for a in ("BAL", "HEL")))
print("by clicks (rule / count only / n): " + ", ".join("%d: %d/%d/%d" % (
    m, h[n[te] == m].sum(), count[n[te] == m].sum(), (n[te] == m).sum()) for m in np.unique(n[te])))
print("largest confusions: " + ", ".join("%s %d" % kv for kv in pd.Series(
    [a + "->" + (b or "none") for a, b in zip(Y[te][~h], p[~h])]).value_counts().head(5).items()))
for name, a in (("time split", tr), ("BAL -> HEL", np.flatnonzero(AREA == "BAL")),
                ("HEL -> BAL", np.flatnonzero(AREA == "HEL"))):
    print("rhythm-close pairs, %s: %s" % (name, " ".join(close_pairs(a)) or "none"))

print("\n4. Absolute intervals on later visits; one area to the other on library labels")
bal, hel = np.flatnonzero(AREA == "BAL"), np.flatnonzero(AREA == "HEL")
for rule in RULES:
    cells = ["seconds %d/%d" % ((classify(tr, te, rule, "seconds") == Y[te]).sum(), len(te))]
    for name, a, b in (("BAL -> HEL", bal, hel), ("HEL -> BAL", hel, bal)):
        cells.append("%s %d/%d" % (name, (classify(a, b, rule) == Y[b]).sum(), np.isin(Y[b], list(library(a))).sum()))
    print("%-16s %s" % (rule, "; ".join(cells)))
