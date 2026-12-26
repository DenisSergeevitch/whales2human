"""python3 turn_check.py stretches.csv     Could a turning recorder give the scores of far.py? Our recount of #3294 by @sergey-nechaev, with other code

One whale of each pair is replaced by a whale of another day heard within 20 degrees of it. Both get one common turn, drawn from what passing ships leave
over (stretches.csv of #3294 at 6b429cd3216, data of @lemonleks). Stretches of 3 degrees a minute and more are left out: another sound was followed there.
After the scores, no vote

python3 turn_check.py stretches.csv small     the same with made-up turns as small as whales allow at the Northeast Channel (still.py of #3175)"""
import collections
import csv
import sys

import numpy as np

import far

A = "."
rate = collections.defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    if float(r["by_wrong_place"]) < 0.2 and abs(float(r["left_over"])) < 3:
        rate[r["recorder"]].append(float(r["left_over"]))

def raw(w):
    t = (w[:, 0] - w[:, 0].mean()) / 60
    b = (t @ w[:, 1]) / (t @ t)
    r = w[:, 1] - w[:, 1].mean() - b * t
    return b, float(np.sqrt(2 * max((r @ r) / max(len(t) - 2, 1), 0.05**2) / (t @ t)))

def run(path, site, recorders, reps=4000, seed=1):
    F = far.read(path)[0]
    F = {k: [np.array(x) for x in (v.values() if isinstance(v, dict) else v)] for k, v in F.items() if k[1].startswith(site)}
    pool = [(d, w[:, 1].mean(), raw(w)) for (_, d), v in F.items() for w in v]
    pd = np.array([p[0] for p in pool]); pb = np.array([p[1] for p in pool]); pr = np.array([p[2] for p in pool])
    P, real = [], []
    for (_, day), v in F.items():
        for i, a in enumerate(v):
            for b in v[:i]:
                lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
                if hi - lo < far.OVERLAP:
                    continue
                p, q = (x[(x[:, 0] >= lo) & (x[:, 0] <= hi)] for x in (a, b))
                g = float(far.turn(p[:, 1].mean() - q[:, 1].mean()))
                if len(p) >= 4 and len(q) >= 4 and abs(g) >= far.APART:
                    c = np.cos(np.radians(g)); x, y = raw(p), raw(q)
                    real.append((c, x, y))
                    near = [pr[(pd != day) & (abs(far.turn(pb - m)) < 20)] for m in (p[:, 1].mean(), q[:, 1].mean())]
                    P.append((c, x, y, near))
    z = lambda x, r=0: np.clip((x[0] + r) / x[1], -far.CUT, far.CUT)
    v = np.array([c * z(x) * z(y) for c, x, y in real]); s0 = v.sum() / abs(v).sum()
    rng = np.random.default_rng(seed)
    print(f"{path.split('/')[-1]} {site}: {len(real)} pairs, score {s0:+.2f}")
    for name, R in [("no turn", [0.0])] + [(n, sum((rate[k] for k in ks), [])) for n, ks in recorders]:
        R = np.array(R); o = []
        for _ in range(reps):
            n = d = 0.0
            for c, x, y, near in P:
                k = [(o1, near[j]) for j, o1 in ((0, y), (1, x)) if len(near[j])]
                if not k:
                    continue
                keep, pl = k[rng.integers(len(k))]
                r = rng.choice(R)
                e = c * z(keep, r) * z(pl[rng.integers(len(pl))], r)
                n, d = n + e, d + abs(e)
            o.append(n / d)
        o = np.array(o)
        print(f"   {name:34s} {len(R):3d} rates, rms {np.sqrt((R**2).mean()):.2f}: {o.mean():+.2f} ({np.percentile(o,2.5):+.2f} to {np.percentile(o,97.5):+.2f}), as high in {np.mean(o >= s0):.2%}", flush=True)

if len(sys.argv) > 2:
    g = np.random.default_rng(9).normal(size=4000)
    SMALL = (0.1, 0.19, 0.26)
    for k in SMALL:
        rate[str(k)] = list(g * k)
    for f, s in (("far-first-test", "hat"), ("far-test", "hat"), ("far-development", "hat"), ("far-test", "vac"), ("far-development", "vac")):
        run(f"{A}/{f}.csv.gz", s, [("made up", [str(k)]) for k in SMALL])
    sys.exit()
H = ["HAT2017-509", "HAT2018-381", "HAT2018-501", "HAT2019-378"]; V = ["VAC2018-510", "VAC2019-510"]
for f, s, rec in (("far-first-test", "hat", [("ships of all four", H), ("ships of HAT2018-381", H[1:2])]), ("far-test", "hat", [("ships of all four", H), ("ships of HAT2018-501", H[2:3])]),
                  ("far-development", "hat", [("ships of all four", H)]), ("far-development", "vac", [("ships of both", V)]), ("far-test", "vac", [("ships of both", V)])):
    run(f"{A}/{f}.csv.gz", s, rec)
