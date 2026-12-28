#!/usr/bin/env python3
"""Part B again, only with pairs in which S19A says who wore the tag. Asked for in review, after the score was known.
  python wearer.py --s19a table.csv
score.py stays as it was scored. Needs numpy, and xlrd because score.py imports it."""
import argparse, collections, pathlib, re, sys
from math import erf
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score as s

T = {9: 2.306, 10: 2.262}  # 97.5% point of Student's t for one date fewer
p = argparse.ArgumentParser(); p.add_argument("--s19a", type=pathlib.Path, required=True); a = p.parse_args()
dom = s.s19a(a.s19a); s.centres(dom); s.slips(dom)
every = s.motion_pairs(dom)
named = [w for w in every if w[0]["side"] == "1" and w[1]["side"] not in ("", "1")]
print("left out:", collections.Counter((w[0]["tag"], w[0]["side"] or "blank", w[1]["side"] or "blank") for w in every if w not in named).most_common())


def wide(f, names, rng, draws=4000):
    """Hesterberg's expanded band and a jackknife t band, as in after.py."""
    u = np.unique(names); n = len(u); at = [np.flatnonzero(names == m) for m in u]
    lo = .5 * (1 + erf(-(n / (n - 1)) ** .5 * T[n] / 2 ** .5))
    q = np.quantile([f(np.concatenate([at[i] for i in rng.integers(n, size=n)])) for _ in range(draws)], [lo, 1 - lo])
    e = f(np.arange(len(names))); jk = np.array([f(np.flatnonzero(names != m)) for m in u])
    h = T[n] * ((n - 1) / n * ((jk - jk.mean()) ** 2).sum()) ** .5
    return f"{e:+.3f}, expanded ({q[0]:+.3f} to {q[1]:+.3f}), jackknife ({e - h:+.3f} to {e + h:+.3f})"


for title, W in (("wearer named (main since review)", named), ("all pairs (as first scored)", every)):
    rng = np.random.default_rng(20261227)
    days = np.array([re.sub(r"[a-z]$", "", w[0]["tag"]) for w in W]); M = np.array([w[2:] for w in W])
    print(f"\n{title}: {len(W)} pairs, {len(set(days))} dates, the largest date holds {collections.Counter(days).most_common(1)[0][1]}")
    for name, key in (("whole tempo", "z"), ("first gap", "z1")):
        y, x = (np.array([w[i][key] for w in W]) for i in (0, 1))
        k0, k1, r0, half = s.fall(y, x, M, days, rng, 4000)
        print(f"  {name}: k {k0:+.3f} ({r0[0]:+.3f} to {r0[1]:+.3f}), with motion {k1:+.3f}; k1 - k0/2 ({half[0]:+.3f} to {half[1]:+.3f}), frozen rule: {s.verdict_b(k0, k1, r0, half)}")
        o = np.ones((len(y), 1)); mm = np.c_[o, M]
        g = lambda i, b: s.slope(y[i], x[i][:, None], b[i], np.ones(len(i)))
        print("    k,           ", wide(lambda i: g(i, o), days, rng))
        print("    k1 - k0/2,   ", wide(lambda i: g(i, mm) - .5 * g(i, o), days, rng))
        out = [(g(np.flatnonzero(days != d), o), g(np.flatnonzero(days != d), mm)) for d in np.unique(days)]
        print("    each date left out: k %+.3f to %+.3f, with motion %+.3f to %+.3f" % (min(v[0] for v in out), max(v[0] for v in out), min(v[1] for v in out), max(v[1] for v in out)))
