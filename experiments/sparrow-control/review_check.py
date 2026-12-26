"""A reviewer's second program, written from plan.md and the pages of the tests, not from score.py. NumPy only.

  review_check.py BIRDS [SETS]      BIRDS holds the two csv files of figshare 29329889

Own reader, own draw of the sets, own version of five of the ten rows: T-124, T-178, T-2381 (two versions), T-2408.
"""
import csv
import sys
from collections import Counter, defaultdict

import numpy as np

DIR, SETS = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 200
BIRD, WEARER, VOICE, DWARF, HUMP = 2.428, 4.444, 4.393, .202, 1.
rng = np.random.default_rng(20261225)


# ---------- recordings

def load():
    part = {}
    for r in csv.DictReader(open(f"{DIR}/experimental_conditions.csv", encoding="utf-8-sig")):
        for col, ph in (("partname_pre", "PRE"), ("partname_exp", "F2F"), ("partname_post", "POST")):
            part[r[col].strip()] = r["session"], ph
    d, kinds = defaultdict(list), Counter()
    for r in csv.DictReader(open(f"{DIR}/labelled_vocalization_data.csv", encoding="utf-8-sig")):
        kinds[r["type"]] += 1
        if r["type"] == "call":
            d[(*part[r["part"].strip()], r["id"])].append((float(r["onset"]), float(r["offset"])))
    return {k: np.array(sorted(v)) for k, v in d.items()}, kinds


def glue(keys):
    """16 pairs, no recording twice, other bird, other session, same phase."""
    while True:
        left, got = [keys[i] for i in rng.permutation(len(keys))], []
        while left and len(got) < 16:
            a = left.pop()
            for b in left:
                if b[2] != a[2] and b[0] != a[0] and b[1] == a[1]:
                    left.remove(b)
                    got.append((a, b))
                    break
        if len(got) == 16:
            return got


# ---------- tests. pairs: [(calls of the first, calls of the second)], already on the clock of the test

def date_range(x, stat, n=500):
    """95% range of stat over dates drawn again. x: one row per date."""
    v = np.array([stat(x[rng.integers(0, len(x), len(x))].sum(0)) for _ in range(n)])
    return np.nanquantile(v, [.025, .975])


def quick(s, e, w):
    """Changes of caller: how many come 0 to 2 s after the last end, by who answers, and how many within 10 s."""
    o = np.argsort(s, kind="stable")
    s, e, w = s[o], e[o], w[o]
    gap, ch = s[1:] - e[:-1], w[1:] != w[:-1]
    return [(ch & (gap >= 0) & (gap <= 2) & (w[1:] == k)).sum() for k in (0, 1)], [(ch & (gap <= 10) & (w[1:] == k)).sum() for k in (0, 1)]


def t124(pairs, draws=100):
    day = np.zeros((7, 6))                                # turns seen (2), expected (2), changes within 10 s (2)
    for i, p in enumerate(pairs):
        s, e = (np.concatenate([x[:, k] for x in p]) for k in (0, 1))
        w = np.repeat([0, 1], [len(x) for x in p])
        o = np.argsort(s, kind="stable")
        s, e, w = s[o], e[o], w[o]
        t, c = quick(s, e, w)
        day[i % 7, :2] += t
        day[i % 7, 4:] += c
        for a in np.split(np.arange(len(s)), np.flatnonzero(np.diff(s) > 30) + 1):
            who = [a[w[a] == k] for k in (0, 1)]
            for _ in range(draws):
                S, E = [], []
                for q in who:
                    if len(q):
                        g, d = rng.permutation(np.diff(s[q])), (e - s)[q]
                        t0 = np.r_[s[q[0]], s[q[0]] + np.cumsum(g)]
                        S.append(t0)
                        E.append(t0 + np.r_[d[0], rng.permutation(d[1:])])
                day[i % 7, 2:4] += np.array(quick(np.concatenate(S), np.concatenate(E), np.repeat([0, 1], [len(q) for q in who]))[0]) / draws
    day = day[(day[:, 4:] >= 10).all(1)]
    if len(day) < 3:
        return False, np.nan
    lo, hi = date_range(day, lambda x: x[0] / x[2] if x[2] else np.nan)
    return lo > 1 or hi < 1, day[:, 0].sum() / day[:, 2].sum()


def t178(pairs, turns=200):
    day = np.zeros((7, 4))                                 # late cues: sum of ln(T/P) and number, seen and turned round
    for i, p in enumerate(pairs):
        t0 = min(x[0, 0] for x in p) - 1
        span = max(x[:, 1].max() for x in p) + 1 - t0
        off = 5 + np.arange(turns) * (span - 10) / turns
        for x, y in (p, p[::-1]):
            b, e, P, T = x[1:-1, 0], x[1:-1, 1], x[1:-1, 0] - x[:-2, 0], x[2:, 0] - x[1:-1, 0]
            ok = (P >= 1) & (P <= 15) & (T > 0) & (T <= 30)
            b, e, P, T = b[ok], e[ok], P[ok], T[ok]
            r = np.log(T / P)
            for j, o in enumerate(np.r_[0, off]):
                z = y[:, 0] if j == 0 else np.sort(t0 + (y[:, 0] - t0 + o) % span)
                a = np.r_[z, np.inf][np.searchsorted(z, e, "right")]
                late = (a < b + np.minimum(P, T)) & (a - b >= P / 2)
                day[i % 7, 0 if j == 0 else 2] += r[late].sum() / (1 if j == 0 else turns)
                day[i % 7, 1 if j == 0 else 3] += late.sum() / (1 if j == 0 else turns)
    f = lambda x: x[0] / x[1] - x[2] / x[3] if x[1] and x[3] else np.nan
    lo, hi = date_range(day, f, 1000)
    return lo > 0 or hi < 0, f(day.sum(0))


def rows_of_turns(s, w):
    """Calls in alternating rows of two callers, three or more, each within 3 s of the one before."""
    o = np.argsort(s, kind="stable")
    s, w = s[o], w[o]
    new = np.r_[True, np.diff(s) > 3]                       # a new row
    step = new | np.r_[True, w[1:] != w[:-1]]               # an entry: a new row or a change of caller
    n = np.bincount(np.cumsum(new)[step])
    return n[n >= 3].sum()


def t2381(p, near, draws=100):
    s, w, L = np.concatenate([x[:, 0] for x in p]), np.repeat([0, 1], [len(x) for x in p]), 900 * DWARF / BIRD
    seen, k = rows_of_turns(s, w), 0
    for _ in range(draws):
        off = rng.uniform(1, 5, 2) * rng.choice([-1, 1], 2) if near else rng.uniform(0, L, 2)
        t = s + off[w]
        k += rows_of_turns(t if near else t % L, w) >= seen
    return k / draws <= .05


def t2408(pairs, draws=1000):
    move, L, seen, null = np.arange(8, 16.1, .5), 900 * HUMP / BIRD, 0, []
    for p in pairs:
        for x, y in (p, p[::-1]):
            s = y[np.r_[True, y[1:, 0] - y[:-1, 1] >= 10], 0]
            s = s[(s >= 60) & (s <= L - 60)]
            hear = lambda t: ((i := np.searchsorted(x[:, 0], t) - 1) >= 0) & (t - x[np.maximum(i, 0), 1] <= 5)
            seen += hear(s).sum()
            null.append([hear(s + m).sum() for m in np.r_[-move, move]])
    null = np.array(null)
    tot = null[np.arange(len(null))[:, None], rng.integers(0, null.shape[1], (len(null), draws))].sum(0)
    return 2 * min(1 + (tot >= seen).sum(), 1 + (tot <= seen).sum()) / (draws + 1) <= .05, seen / null.mean(1).sum()


# ---------- run

d, kinds = load()
print("sounds", sum(kinds.values()), dict(kinds))
full = {k: v for k, v in d.items() if len(v) >= 10}
alone = [k for k in full if k[1] != "F2F"]
met = [(a, b) for a in full for b in full if a[1] == b[1] == "F2F" and a[0] == b[0] and a[2] < b[2]]
company = [k for p in met for k in p]
print("lonely recordings", len(alone), "calls", sum(len(full[k]) for k in alone), dict(sorted(Counter(k[2] for k in alone).items())))
print("real pairs", len(met), "pairs of birds", len({(a[2], b[2]) for a, b in met}), "calls", sum(len(full[k]) for k in company))

got = defaultdict(list)
for _ in range(SETS):
    real = [met[i] if rng.random() < .5 else met[i][::-1] for i in rng.permutation(len(met))[:16]]
    sets = {"lonely": [(full[a], full[b]) for a, b in glue(alone)], "strangers": [(full[a], full[b]) for a, b in glue(company)],
            "real": [(full[a], full[b]) for a, b in real]}
    cut = lambda x, n: x[np.sort(rng.permutation(len(x))[:n])]
    sets["real thinned"] = [(cut(u, len(full[a])), cut(v, len(full[b]))) for (u, v), (a, b) in zip(sets["real"], glue(alone))]
    for kind, ps in sets.items():
        at = lambda f: [tuple(x * f / BIRD for x in p) for p in ps]
        got["T-124", kind].append(t124(at(WEARER)))
        got["T-178", kind].append(t178(at(VOICE)))
        got["T-2408", kind].append(t2408(at(HUMP)))
        for name, near in (("T-2381 strict", True), ("T-2381 simple", False)):
            got[name, kind].append(sum(t2381(p, near) for p in at(DWARF)))
print(f"\nshare of {SETS} sets in which a link is noticed (middle size)")
KINDS = ("lonely", "strangers", "real", "real thinned")
print(" " * 16 + "".join(f"{k:>18s}" for k in KINDS))
for t in ("T-124", "T-178", "T-2408"):
    print(f"{t:16s}" + "".join(f"{np.mean([x[0] for x in got[t, k]]):10.1%} ({np.nanmedian([x[1] for x in got[t, k]]):5.2f})" for k in KINDS))
for t in ("T-2381 strict", "T-2381 simple"):
    v = {k: np.array(got[t, k]) for k in KINDS}
    print(f"{t:16s}" + "".join(f"{(v[k] >= 4).mean():18.1%}" for k in KINDS) + "   rule of the plan: 4 or more of 16 pairs (0.7% by luck)")
    print(" " * 16 + "".join(f"{(v[k] >= 3).mean():18.1%}" for k in KINDS) + "   3 or more of 16 pairs (4.3% by luck, like the other tests)")
    print(" " * 16 + "".join(f"{v[k].mean() / 16:18.1%}" for k in KINDS) + "   single pairs (5% by luck)")
