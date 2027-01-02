"""Post hoc constant-axis sign certificates. See cone-plan.md.
python3 -I experiments/prior-orientation/cone.py [D]
Without D, run the synthetic checks only.
"""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import inputs, panel  # noqa: E402
from prior import Prior, forward  # noqa: E402
from scipy.io import loadmat  # noqa: E402


RADII = (0, 5, 10, 15, 20)
TOL = 1e-9  # degrees
COLUMNS = ("positive", "negative", "ambiguous", "unresolved", "degenerate", "undefined")


def signed(deg):
    return "positive" if deg > TOL else "negative" if deg < -TOL else "unresolved"


def brackets(A, e):
    """Two rows per endpoint. Ignore zero-weight rows before normalization."""
    ix = np.column_stack([e.lo[-2:], e.hi[-2:]])
    w = np.column_stack([1 - e.frac[-2:], e.frac[-2:]])
    return [(A[i[q > 0]], q[q > 0]) for i, q in zip(ix, w)]


def signs(center, pair):
    """Return common-sign certificates or two-axis witnesses, plus the point check."""
    n = np.asarray(center, float)
    (g, p), (h, q) = pair
    if not all(np.isfinite(v).all() and (np.linalg.norm(v, axis=-1) > 0).all() for v in (n, g, h)):
        return ["undefined"] * len(RADII), "undefined"
    n = n / np.linalg.norm(n)
    g = g / np.linalg.norm(g, axis=1)[:, None]
    h = h / np.linalg.norm(h, axis=1)[:, None]
    # Y is interpolated in pitch, not in acceleration.
    def value(x):
        a = p @ np.arcsin(np.clip(g @ x, -1, 1))
        b = q @ np.arcsin(np.clip(h @ x, -1, 1))
        return np.rad2deg(b - a)

    at_center = value(n)
    point = signed(at_center)
    d = q @ h - p @ g
    cross = np.cross(n, d)
    if np.linalg.norm(cross) <= np.sin(np.deg2rad(TOL)) * np.linalg.norm(d):
        return ["degenerate"] * len(RADII), point
    tangent = np.cross(cross / np.linalg.norm(cross), n)
    # Signed angular distance to the great circle perpendicular to
    # each h_j - g_i. A zero difference prevents a strict certificate.
    delta = (h[:, None, :] - g[None, :, :]).reshape(-1, 3)
    size = np.linalg.norm(delta, axis=1)
    margin = np.degrees(np.arcsin(np.clip((delta @ n) / np.where(size == 0, 1, size), -1, 1)))
    out = []
    for radius in RADII:
        pos = np.min(margin) > radius + TOL
        neg = np.max(margin) < -radius - TOL
        a = np.deg2rad(radius)
        plus, minus = (np.cos(a)*n + side*np.sin(a)*tangent for side in (1, -1))
        values = [at_center, value(plus), value(minus)]
        both = min(values) < -TOL and max(values) > TOL
        assert not ((pos or neg) and both)
        assert not (pos and min(values) < -TOL or neg and max(values) > TOL)
        out.append("positive" if pos else "negative" if neg else
                   "ambiguous" if both else "unresolved")
    return out, point


def synthetic():
    x, y, z = np.eye(3)
    def one(g):
        return np.array([g]), np.ones(1)

    # A 15 degree tilt admits a zero, but no negative. At 20 both signs occur.
    a = np.deg2rad(15)
    d = x*np.sin(a) + y*np.cos(a)
    s, p = signs(x, (one(-d), one(d)))
    assert s == ["positive"]*3 + ["unresolved", "ambiguous"] and p == "positive"
    assert signs(x, (one(d), one(-d))) == (["negative"]*3 + s[3:], "negative")
    # Positive weighted change at the centre, one negative bracket pair.
    s, p = signs(x, (one(z), (np.array([x, -x]), np.array([.75, .25]))))
    assert s[0] == "unresolved" and p == "positive"
    # A zero bracket difference also blocks certification at zero radius.
    s, p = signs(x, (one(z), (np.array([z, x]), np.array([.5, .5]))))
    assert s[0] == "unresolved" and p == "positive"
    assert signs(x, (one(x), one(x)))[0] == ["degenerate"]*5
    assert signs(x, (one(-x), one(x)))[0] == ["degenerate"]*5
    assert signs(x, (one(y), one(0*z)))[0] == ["undefined"]*5
    assert signs(x, (one(-y), one(y)))[0] == ["unresolved"] + ["ambiguous"]*4
    print("synthetic checks passed")


def show(name, rows, j):
    totals = Counter(classes[j] for tag, classes, point in rows)
    print(name, RADII[j], len(rows), *(totals[k] for k in COLUMNS))
    if not j:
        points = Counter(point for tag, classes, point in rows)
        print(name, "direct", len(rows), *(points[k] for k in COLUMNS))


def main(root):
    results = {5.6: [], 0: []}
    tags = []
    for path, tag, bounds, calls in inputs(root):
        if calls is None:
            continue
        tags.append(tag)
        m = loadmat(path, variable_names=["A", "p", "fs"])
        A = m["A"].astype(float)
        prior = Prior(A, m["p"], float(m["fs"].item()))
        for e in panel(path, tag, bounds, calls):
            state, up = prior.at(e.cut)
            if state is None or up is None:
                continue
            for theta, rows in results.items():
                n = forward(state.mean, up, theta)
                classes, point = signs(n, brackets(A, e))
                rows.append((tag, classes, point))
    print("tag radius n", *COLUMNS)
    for theta, rows in results.items():
        assert len(rows) == 1304
        print("inclination", theta)
        for tag in ["all"] + tags:
            selected = [r for r in rows if tag in ("all", r[0])]
            for j in range(len(RADII)):
                show(tag, selected, j)
        for tag in tags:
            show("omit_" + tag[:8], [r for r in rows if r[0][:8] != tag[:8]], RADII.index(15))


if __name__ == "__main__":
    synthetic()
    if len(sys.argv) > 1:
        main(Path(sys.argv[1]))
