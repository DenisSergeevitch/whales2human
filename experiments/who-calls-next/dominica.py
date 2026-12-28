#!/usr/bin/env python3
"""The step off Dominica with the limits of this plan, by the labels of the authors, and as a finder would see it that misses calls.

    python3 dominica.py dswp-2014-2016-retagged-maor-2025.csv        source S19A of SOURCES.md, not in this repository
"""
import csv, hashlib, sys
import numpy as np

SUM = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
FLAGS = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485, "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620}      # s, end of the time on the whale (T-1268), less 30 s
SHORT, LONG, KEPT = (.6, 2.5), (2.5, 10.), (1, .7, .5, .35)


def load(path):
    data = open(path, "rb").read(); assert hashlib.sha256(data).hexdigest() == SUM, "another file"; S = {}
    for r in csv.DictReader(data.decode("utf-8-sig").splitlines()):
        if not r["Whale"].strip() or r["Focal"] not in ("1.0", "0.0") or not r["Duration"] or not r["nClicks"]: continue
        t, long, n = float(r["TsTo"]), float(r["Duration"]), int(float(r["nClicks"]))
        if long > 0 and n >= 4 and not t >= FLAGS.get(r["Tag"], 1e9) - 30: S.setdefault((r["Tag"], r["REC"]), []).append((t, t + long, r["Whale"]))
    return {k: sorted(v) for k, v in S.items()}


def pairs(S, kept, g):
    """Tag, pause and whether the role stays, for each call and the next one."""
    o = []
    for (tag, _), v in S.items(): v = [x for x in v if g.random() < kept]; o += [(tag, b[0] - a[1], a[2] == b[2]) for a, b in zip(v, v[1:])]
    return np.array([x[0] for x in o]), np.array([x[1] for x in o]), np.array([x[2] for x in o], float)


def listed(path):
    """Every call of the table with a time and a length, with or without a role: {(tag, file): [(begin, end, whale, clicks)]}."""
    S = {}
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        if r["TsTo"] and r["Duration"] and float(r["Duration"]) > 0: S.setdefault((r["Tag"], r["REC"]), []).append((float(r["TsTo"]), float(r["TsTo"]) + float(r["Duration"]), r["Whale"].strip(), int(float(r["nClicks"] or 0))))
    return S


def silence(path, g):
    """The rule of our finder, no click like its own within .6 s of a call, asked of the labels. Counted first by @solucas1 in #3086, here once more by our own program."""
    A = listed(path); n = {(*k, a, w): c for k, v in A.items() for a, b, w, c in v}; S = {k: [x for x in v if 5 <= n[(*k, x[0], x[2])] <= 9] for k, v in load(path).items()}
    free = lambda k, c, own: not any((w == c[2] or not own) and a < c[1] + SHORT[0] and b > c[0] - SHORT[0] and (a, b, w) != c for a, b, w, _ in A[k])
    least = min(b[0] - a[1] for v in A.values() for w in {x[2] for x in v if x[2]} for u in [sorted(x for x in v if x[2] == w)] for a, b in zip(u, u[1:])); print(f"Silence around a call, calls of 5 to 9 clicks. The shortest pause between two calls of one whale is {least:.2f} s")
    for name, own in (("all calls", None), ("no call of the same whale within .6 s", True), ("no call of any whale within .6 s", False)):
        T = {k: [c for c in v if own is None or free(k, c, own)] for k, v in S.items()}; tag, q, s = pairs(T, 1, g); a, b, m, l = shares(q, s); u = sorted(set(tag))
        X = np.array([[((q >= x) & (q < y) & (tag == t)).sum() if j else s[(q >= x) & (q < y) & (tag == t)].sum() for x, y in (SHORT, LONG) for j in (0, 1)] for t in u], float); D = g.multinomial(len(u), [1 / len(u)] * len(u), 10000) @ X; z = 100 * np.nanpercentile(D[:, 2] / D[:, 3] - D[:, 0] / D[:, 1], [2.5, 97.5])
        print(f"   {name}: {sum(map(len, T.values()))} calls, the same role next in {a:.0%} of {m:.0f} short and {b:.0%} of {l:.0f} long pairs, step {100 * (b - a):+.0f} ({z[0]:+.0f} to {z[1]:+.0f}, whole tags drawn)")


def shares(q, s): a, b = ((q >= x) & (q < y) for x, y in (SHORT, LONG)); return s[a].mean() if a.any() else np.nan, s[b].mean() if b.any() else np.nan, a.sum(), b.sum()


if __name__ == "__main__":
    S = load(sys.argv[1]); g = np.random.default_rng(0); print(sum(map(len, S.values())), "codas of four clicks or more with a role, on", len({t for t, _ in S}), "tags")
    for kept in KEPT: a, b, n, m = np.nanmean([shares(*pairs(S, kept, g)[1:]) for _ in range(1 if kept == 1 else 40)], 0); print(f"{kept:.0%} of the calls: the same role next after {SHORT[0]} to {SHORT[1]} s {a:.2f} ({n:.0f} pairs), after {LONG[0]} to {LONG[1]:.0f} s {b:.2f} ({m:.0f}), step {100 * (b - a):+.0f} points")
    tag, q, s = pairs(S, 1, g)
    for t in sorted(set(tag)): a, b, n, m = shares(q[tag == t], s[tag == t]); print(f"   {t}: {100 * (b - a):+.0f} points ({n} and {m} pairs)" + ("" if min(n, m) >= 5 else ", too few"))
    silence(sys.argv[1], np.random.default_rng(1))
