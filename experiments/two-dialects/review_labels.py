"""Fresh review of T-2790, chosen after seeing its result. Can hours wrongly written with BOTH labels
make the excess? If they do, taking label B away from every mixed hour removes all such errors, and the
excess must go. The made-up dolphins are the author's (apart.py); the cleaning is the reviewer's.

python3 -I experiments/two-dialects/review_labels.py FOLDER 300
"""
import importlib.util, sys
from pathlib import Path
import numpy as np

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("apart", Path(__file__).with_name("apart.py"))
ap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ap)


def clean(w):
    return {s: (r, a, np.where(a > 0, 0, b)) for s, (r, a, b) in w.items()}


def r(rows):
    return rows[:, 2].sum() / max(rows[:, 3].sum(), 1e-9)


real, n = ap.load(sys.argv[1]), int(sys.argv[2])
hours_a = sum((real[s][1] > 0).sum() for s in ap.SITES)
mixed = sum(((real[s][1] > 0) & (real[s][2] > 0)).sum() for s in ap.SITES)
print(f"hours with A {hours_a}, of them with both labels {mixed} ({mixed / hours_a:.1%})")
rng = np.random.default_rng(3)
obs = []
for name, w in (("as published", real), ("label B taken from every mixed hour", clean(real))):
    t = ap.table(w)[0]
    q = ap.ratio(t, rng)
    obs.append(q[0])
    print(f"{name}: visits {len(t)}, heard {t[:, 2].sum():.0f}, expected {t[:, 3].sum():.1f}, "
          f"ratio {q[0]:.2f} ({q[1]:.2f} to {q[2]:.2f})")
base = ap.calibrate(real, 1.0, "real")
days = {s: len(set(np.flatnonzero(real[s][2]) // 24)) for s in ap.SITES}
print(f"\n{n} made-up worlds each: errors, A cancelled | mixed hours | as published, median and share at or over "
      f"{obs[0]:.2f} | cleaned, median and share at or over {obs[1]:.2f}")
for kind, err, apart in (("none", 0, 0), ("also B", .01, 0), ("also B", .018, 0), ("also B", .01, .5),
                         ("also B", .018, .5), ("B instead", .002, 0), ("B instead", .01, 0), ("B instead", .02, 0),
                         ("B instead", .002, .5), ("B instead", .01, .5), ("B instead", .02, .5)):
    rng = np.random.default_rng([int(err * 1000), int(apart * 100), len(kind)])
    got = []
    for _ in range(n):
        b2 = {}
        for s in ap.SITES:
            la, lb, ca, cb = base[s]
            b2[s] = (la, lb, ca, cb * max(.05, 1 - err * (real[s][1] > 0).sum() / days[s]))
        w = ap.world(real, b2, rng, "apart", apart, "real", 1.0)
        for s in ap.SITES:
            _, a, b = w[s]
            h = np.flatnonzero(a > 0)
            h = h[rng.random(len(h)) < err]
            b[h] = np.maximum(b[h], a[h])
            if kind == "B instead":
                a[h] = 0
        both = sum(((w[s][1] > 0) & (w[s][2] > 0)).sum() for s in ap.SITES)
        got.append((both, r(ap.table(w)[0]), r(ap.table(clean(w))[0])))
    g = np.array(got)
    m = np.median(g, 0)
    print(f"{kind:9s} {err:.1%}, {apart:.0%} | {m[0]:.0f} | {m[1]:.2f}, {np.mean(g[:, 1] >= obs[0]):.1%} | "
          f"{m[2]:.2f}, {np.mean(g[:, 2] >= obs[1]):.1%}", flush=True)
