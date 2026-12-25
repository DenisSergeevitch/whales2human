"""Reviewer's attacks on T-2843, chosen after reading its results. Uses review_check.py, nothing of the author's.

    python3 -I experiments/marmoset-call-again/review_attack.py DATA TABLE     # TABLE is the S19A table of T-2637
"""
import csv
import os
import re
import sys
from collections import Counter, defaultdict

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.stats import t as student

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import review_check as R  # noqa: E402

DRAWS = 300
root, table = sys.argv[1:3]
rng = np.random.default_rng(28431)


def whales():
    """The pairs of T-2637. A wearer coda credited to two tags of one date gets no type, so its pairs drop out."""
    tags, own = defaultdict(list), defaultdict(list)
    for r in csv.DictReader(open(table, encoding="utf-8-sig")):
        r["Date"] = r["Date"].replace("מרץ", "03").replace("מאי", "05")      # one day is written in two ways
        a, ici = float(r["TsTo"]), np.array([float(r[f"ICI{k}"] or 0) for k in range(1, 41)])
        me = float(r["Focal"] or 0) == 1
        c = [a, a + max(float(r["Duration"]), ici.sum()), me, r["guy_coda_type"], False]
        tags[r["Tag"]].append((c, r["Date"]))
        if me:
            own[r["Date"], int(float(r["nClicks"]))].append((r["Tag"], ici, c))
    for v in own.values():
        for i, (t, x, c) in enumerate(v):
            for u, y, d in v[i + 1:]:
                if t != u and abs(x - y).max() <= .002:
                    c[3] = d[3] = ""
    for tag, w in sorted(tags.items()):
        v, day = [c for c, _ in w], w[0][1]
        if any(c[2] for c in v):
            yield day, day, tag, v


def lags(T, zero, edges):
    """In how many pairs does another start in a bin of time after her first call (zero 0: its start, 1: its end), before her second?"""
    def count(shift):
        n = np.zeros(len(edges) - 1)
        S = []
        for (o, lo, hi) in T.sess:
            s = np.array([x[0] for x in o])
            S.append(np.sort(lo + (s - lo + rng.uniform(.05, .95) * (hi - lo)) % (hi - lo)) if shift and len(s) else np.sort(s))
        for r in T.rows:
            s, z, end = S[r["k"]], r["a"][zero], r["b"][0] - .15
            x = [min(z + e, end) for e in edges]
            j = np.searchsorted(s, x)
            n += j[1:] > j[:-1]
        return n
    return count(False), np.array([count(True) for _ in range(DRAWS)])


def show_lags(name, T):
    for zero, edges in ((0, (.15, 1, 2, 3, 5, 10, 30)), (1, (0, 1, 2, 3, 5, 10, 30))):
        real, null = lags(T, zero, edges)
        lo, hi = np.percentile(null, [2.5, 97.5], axis=0)
        print(f"  {name}, seconds after the {'end' if zero else 'start'} of her first call: " + "; ".join(
            f"{a} to {b}: {r:.0f} against {m:.0f} ({x:.0f} to {y:.0f})" for a, b, r, m, x, y in zip(edges, edges[1:], real, null.mean(0), lo, hi)))


def weights(T, X, keep=None):
    keep = np.ones(len(T.rows), bool) if keep is None else keep
    A = np.hstack([X, T.Z])[keep]
    A = A[:, np.abs(A).sum(0) > 0]
    w = np.zeros((3, len(T.rows)))
    w[:, keep] = np.linalg.pinv(A, rcond=1e-10)[:3]
    return w


def judge(W, J, m, y):
    """T-2637's verdict and the plan's added conditions for the cage."""
    c = W @ y
    e, q = c[:, 0], c[:, 0] - c[:, 1:].mean(1)
    p = lambda z: (1 + np.sum(abs(z[1:] - np.median(z[1:])) >= abs(z[0] - np.median(z[1:])))) / len(z)
    j = J @ y
    k = len(j)
    half = student.ppf(.975, k - 1) * np.sqrt((k - 1) / k * ((j - j.mean()) ** 2).sum())
    if p(e) <= .05:
        old = "yes" if p(q) <= .05 and e[0] * q[0] > 0 and e[0] * j[BIG] > 0 else "not told"
    else:
        old = "no" if abs(e[0]) + 1.96 * e[1:].std() < .1 else "undecided"
    planned = old == "yes" and abs(e[0]) - half > .05 and (m @ y) * e[0] > 0
    return e[0], old, planned


print("1. Is a file code matched to the animal with the most calls under it?")
import zipfile  # noqa: E402
z = zipfile.ZipFile(root + "/marmoset-hallmarks-2026/Data_Hallmarks.xlsx")
shared = [re.sub("<[^>]+>", "", s) for s in re.findall(r"<si>.*?</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
by, head = defaultdict(Counter), None
for line in re.findall(r"<row [^>]*>.*?</row>", z.read("xl/worksheets/sheet1.xml").decode(), re.S):
    c = {m[1]: shared[int(m[3])] if 't="s"' in m[2] else m[3] for m in re.finditer(r'<c r="([A-Z]+)\d+"([^>]*)>.*?<v>(.*?)</v>', line)}
    if head is None:
        head = {v: k for k, v in c.items()}
        continue
    for code in {x for x in re.findall(r"(?<![A-Za-z])[A-Z]{3}(?![A-Za-z])", c[head["File"]]) if x in R.CODE}:
        by[code][c[head["ID"]].strip()] += 1
for code, n in sorted(by.items()):
    named = [(k, v) for k, v in n.most_common() if k != "Unk"][:2]
    print(f"   {code} -> {R.CODE[code]}: most calls {named}" + ("" if named[0][0] == R.CODE[code] else "   DIFFERS"))

names = sorted({k for n in by.values() for k in n} - {"Unk"})
codes = sorted(by)
G = np.array([[by[c][k] for k in names] for c in codes])
i, j = linear_sum_assignment(-G)
best = {codes[a]: names[b] for a, b in zip(i, j)}
print("   best one-to-one match over all calls:", "the same" if best == R.CODE else {c: (R.CODE[c], best[c]) for c in codes if best[c] != R.CODE[c]},
      "; calls of the named animal in the unclear files:", {c: by[c][R.CODE[c]] for c in ("HAN", "LEI", "OLI")})
print("2. When do the others call? Pairs with a call of another in each bin, against the others moved in time")
W, C, S = R.Table(R.wild(root)), R.Table(R.cage(root)), R.Table(whales())
for name, T in (("wild", W), ("cage", C), (f"whales ({len(S.rows)} pairs, {int((S.others()[:, 0] == 0).sum())} answered)", S)):
    show_lags(name, T)

print("3. Cage, planned model, only pairs in which she was silent long enough to be answered")
X = C.others()
gap = np.array([r["gap"] for r in C.rows])
q = X[:, 0] == 1
us = sorted(set(C.unit))
for least in (0, 1, 1.5, 3):
    i = gap > least
    e = C.fit(X, i)[0]
    j = np.array([C.fit(X, i & (C.unit != u))[0] for u in us])
    half = 2.262 * np.sqrt(.9 * ((j - j.mean()) ** 2).sum())
    print(f"   silence over {least} s: unanswered {int(C.y[i & q].sum())}/{(i & q).sum()} ({100 * C.y[i & q].mean():.0f}%), answered {int(C.y[i & ~q].sum())}/{(i & ~q).sum()} ({100 * C.y[i & ~q].mean():.0f}%), "
          f"effect {100 * e:+.1f} ({100 * (e - half):+.1f} to {100 * (e + half):+.1f})")
trill = np.array([r["a"][3] == "tr" for r in C.rows])
print(f"   first call is a trill in {trill.sum()} of {len(trill)} pairs, in {(trill & ~q).sum()} of {(~q).sum()} answered ones")

print("4. Cage: what if she reacts to real answers only, by D points more or fewer repeats? Planned rule, 200 trials a row")
quick = np.zeros(len(C.rows), bool)
starts = [np.sort([x[0] for x in o]) for o, _, _ in C.sess]
for i, r in enumerate(C.rows):
    s = starts[r["k"]]
    quick[i] = np.searchsorted(s, min(r["a"][1] + 1, r["b"][0] - .15)) > np.searchsorted(s, r["a"][1])
quick &= ~q
_, null = lags(C, 1, (0, 1))
real_share = 1 - null.mean() / quick.sum()
B = np.array([weights(C, X)] + [weights(C, C.others(rng)) for _ in range(DRAWS)])
J = np.array([weights(C, X, C.unit != u)[0] for u in us])
BIG = us.index(Counter(C.unit).most_common(1)[0][0])
boxes = defaultdict(lambda: ([], []))
for i, r in enumerate(C.rows):
    boxes[r["k"], r["name"], r["a"][3]][int(not q[i])].append(i)
m, total = np.zeros(len(C.rows)), 0.
for a, b in boxes.values():
    if a and b:
        w = len(a) * len(b) / (len(a) + len(b))
        m[a] += w / len(a)
        m[b] -= w / len(b)
        total += w
m /= total
print(f"   answered within 1 s {quick.sum()}, by chance {null.mean():.0f}: {100 * real_share:.0f}% real, {quick.sum() * real_share:.0f} pairs, {100 * quick.sum() * real_share / (~q).sum():.0f}% of all answered pairs")
print("   no reaction added:", "%+.1f points, %s, planned yes %s" % ((lambda r: (100 * r[0], r[1], r[2]))(judge(B, J, m, C.y))))
print(f"   repeats after a call of the mate within 1 s: {100 * C.y[quick].mean():.0f}%, so no reaction can be larger than that downwards, or {100 - 100 * C.y[quick].mean():.0f} points upwards")
for sign, name in ((0, "fewer"), (1, "more")):
    for d in (.1, .2, .3, .35, .5, .6):
        out = []
        room = (C.y[quick] != sign).mean()
        if d > room:
            continue
        for _ in range(200):
            y = C.y.copy()
            hit = quick & (rng.random(len(y)) < real_share)
            y[hit & (y != sign) & (rng.random(len(y)) < d / room)] = sign
            out.append(judge(B, J, m, y))
        n = Counter(o[1] for o in out)
        print(f"   {100 * d:.0f} points {name} after real answers: mean effect {100 * np.mean([o[0] for o in out]):+.1f} points; planned yes {100 * np.mean([o[2] for o in out]):.0f}%; T-2637's rule " + ", ".join(f"{k} {v / 2:.0f}%" for k, v in n.most_common()))
