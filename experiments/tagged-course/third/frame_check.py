"""Made after the score: the four pairs with the headings repaired by T-2647 (experiments/nose-axis/frame.py), and without the minutes that change.

    python3 frame_check.py DATA"""
import sys
from types import SimpleNamespace

import numpy as np

import third as T
from third import C, NEW, s06

sys.path.insert(0, str(T.HERE.parents[1] / "nose-axis"))
import frame  # noqa: E402

FIELDS = ["p", "fs", "pitch", "roll", "head", "A", "M", "Aw", "Mw"]
W = T.whales(sys.argv[1])


def right(path, variable_names=None, **o):
    d = s06.loadmat(str(path), repair=("faults", "end"), variable_names=FIELDS, **o)
    return frame.put_right(d, s06.tag_of(path))


C.scipy = SimpleNamespace(io=SimpleNamespace(loadmat=right))
R = C.motion(sys.argv[1])
for name, w in (("as published", W), ("repaired", R)):
    r = {n: [float(T.with_all(w, n, {c: s}, 0)) for c, s in cs.items()] for n, cs in NEW.items()}
    print(f"{name}: {[np.round(v, 2).tolist() for v in r.values()]}, average {np.mean([np.mean(v) for v in r.values()]):+.3f}")
pools = T.chance(R)
rng = np.random.default_rng(1)
null, need = T.limits(pools, rng)
real = np.mean([T.with_all(R, n, c, 0) for n, c in NEW.items()])
print(f"repaired: chance {null.mean():+.3f}, 95% below {np.quantile(null, .95):+.3f}, p {np.mean(null >= real):.4f}")
C.NEED = 10
out = []
for n, cs in NEW.items():
    for c, s in cs.items():
        a, b = C.aligned(dict(W[n], start=0), dict(W[c], start=s))
        x, y = C.aligned(dict(R[n], start=0), dict(R[c], start=s))
        ang = lambda u, v: np.abs(np.degrees(np.angle((u[:, 0] + 1j * u[:, 1]) * (v[:, 0] - 1j * v[:, 1]))))
        ok = np.isfinite(a[:, 0] * b[:, 0] * x[:, 0] * y[:, 0])
        same = ok & (ang(a, x) < 15) & (ang(b, y) < 15)
        v = C.score(a[same], b[same])
        out.append(v[0])
        print(f"{n} with {c}: {ok.sum()} minutes, {same.sum()} of them changed by less than 15 degrees in both whales, score there {v[0]:+.2f}")
print(f"average of the two dates in unchanged minutes: {np.nanmean([np.nanmean(out[:2]), np.nanmean(out[2:])]):+.3f}")
