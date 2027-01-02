"""Local RMS compatibility with two simple pressure models on one selected minute."""

import math
import sys
from itertools import product
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.optimize import brentq, minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ocean
import sixproof
from common import table

FS = ocean.NATIVE
SLIDE = 100
PRIMARY = (0.25, 1.25)
WIDE = (0.05, 2.0)


def windows(data, indices, r):
    samples = data[np.asarray(indices)[:, None] + np.arange(-r, r + 1)]
    return samples - samples.mean(axis=1, keepdims=True)


def grams(x, y, z):
    # Squared distance from -y in basis x-y,z-y. Inputs are
    # a stack of first choices, one middle vector and a stack of thirds.
    u, v = x - y, z - y
    size = len(y)
    return (
        np.mean(u * u, axis=1)[:, None],
        np.mean(v * v, axis=1)[None, :],
        (u @ v.T) / size,
        (u @ y)[:, None] / size,
        (v @ y)[None, :] / size,
        float(y @ y / size),
    )


def solve(g, gain=PRIMARY):
    U, V, W, h, k, y = g

    def loss(a, d):
        return y + 2 * (a * h + d * k) + a * a * U + d * d * V + 2 * a * d * W

    low, high = gain

    def vertex(a, d):
        return np.array([a, d]) / (1 + a + d)

    # Minimum on the a-only segment. Keep vector of losses, one per shift.
    fractions = low / (1 + low), high / (1 + high)
    a = np.clip(-h / np.maximum(U, 1e-300), *fractions)
    one = (y + (2 * h + U * a) * a)[:, 0]
    # The four boundary segments of the allowable weight quadrilateral.
    corners = [
        vertex(a, d)
        for a, d in [(low, 1 / high), (high, 1 / high), (high, 1 / low), (low, 1 / low)]
    ]
    best = np.full(W.shape, np.inf)
    for start, stop in zip(corners, corners[1:] + corners[:1]):
        a, d = start
        r, s = stop - start
        H = r * (h + a * U + d * W) + s * (k + a * W + d * V)
        J = r * r * U + s * s * V + 2 * r * s * W
        x = np.where(J > 0, np.clip(-H / np.maximum(J, 1e-300), 0, 1), np.where(H < 0, 1, 0))
        best = np.minimum(best, loss(a + r * x, d + s * x))
    # If rank deficient the boundary already contains a minimum.
    det = U * V - W * W
    nz = det > 0
    a = np.divide(k * W - h * V, det, out=np.zeros_like(W), where=nz)
    d = np.divide(h * W - k * U, det, out=np.zeros_like(W), where=nz)
    b = 1 - a - d
    interior = nz & (b > 0) & (a >= b * low) & (a <= b * high) & (d >= b / high) & (d <= b / low)
    best[interior] = np.minimum(best[interior], loss(a, d)[interior])
    return np.sqrt(np.maximum(one, 0)), np.sqrt(np.maximum(best, 0))


def synthetic():
    # Exact noiseless generation and a non-cancelling orthogonal example.
    rng = np.random.default_rng(90724)
    x, q = rng.normal(size=(2, 101))
    y = -0.7 * x + q
    a, b = solve(grams(x[None, :], y, (-0.6 * q)[None, :]))
    assert a[0] > 0.1 and b[0, 0] < 1e-7
    a, b = solve(grams(x[None, :], -0.7 * x, np.zeros((1, len(x)))))
    assert max(a[0], b[0, 0]) < 1e-7
    a, b = solve(grams(np.eye(3)[:1], np.eye(3)[1], np.eye(3)[2:]))
    assert abs(b[0, 0] - 1 / 3) < 1e-12
    a, b = solve(grams(x[None, :], x, x[None, :]))
    assert np.allclose(b[0, 0], np.sqrt(np.mean(x * x)))
    worst = 0.0
    for gain in [PRIMARY, WIDE]:
        low, high = gain
        for _ in range(25):
            X = rng.normal(size=(3, 17))
            _, b = solve(grams(X[:1], X[1], X[2:]), gain)

            def objective(w, X=X):
                a, d = w
                t = np.array([a, 1, d])
                return np.mean((t @ X / t.sum()) ** 2)

            ans = minimize(
                objective,
                [0.7, 1.0],
                bounds=[(low, high), (1 / high, 1 / low)],
                method="SLSQP",
                options={"ftol": 1e-13, "maxiter": 200},
            )
            assert ans.success
            worst = max(worst, abs(math.sqrt(ans.fun) - b[0, 0]))
    assert worst < 1e-6
    print("Four fixed and 50 numerical comparisons passed at 1e-6 RMS.")


def times(q, j, h):
    c, v, z0, s, R, b, Z, *emissions = map(float, q)
    E = emissions[j]

    def elapsed(r, k):
        a = h - v * (r - 9.7)
        return c * (r - E) - math.sqrt(R * R + a * a - 2 * b * a + 4 * k * (z0 + a * s) * Z)

    return [brentq(elapsed, E, E + 5, args=(k,), xtol=1e-14) for k in range(3)]


def assess(data, j, ch, arrival, r, decoy, gain):
    u, v, w = np.rint(np.array(arrival) * FS).astype(int)
    offsets = np.arange(-SLIDE, SLIDE + 1)
    first = windows(data, u + offsets, r)
    middle = windows(data, [v], r)[0]
    third = windows(data, w + offsets + decoy, r)
    ref = windows(data, u + np.arange(-110, -10) * (FS // 1000), r)
    eta = np.sort(np.sqrt(np.mean(ref * ref, axis=1)))[94]
    assert eta > 0 and len(ref) == 100
    two, three = solve(grams(first, middle, third), gain)
    zero = np.sqrt(np.mean(third * third, axis=1))
    i, k = np.unravel_index(three.argmin(), three.shape)
    a, b = int(two.argmin()), int(zero.argmin())
    return {
        "pos": j + 1,
        "ch": ch,
        "radius_us": 2 * r,
        "foil_us": 2 * decoy,
        "low": gain[0],
        "high": gain[1],
        "eta": round(float(eta), 7),
        "x": round(float(np.sqrt(np.mean(first[SLIDE] ** 2)) / eta), 5),
        "y": round(float(np.sqrt(np.mean(middle**2)) / eta), 5),
        "z_center": round(float(zero[SLIDE] / eta), 5),
        "z_min": round(float(zero[b] / eta), 5),
        "two": round(float(two[a] / eta), 7),
        "one_model": round(float(max(two[a], zero[b]) / eta), 7),
        "second_model": round(float(three[i, k] / eta), 7),
        "x1": 2 * offsets[a],
        "z1": 2 * offsets[b],
        "x2": 2 * offsets[i],
        "z2": 2 * offsets[k],
        "at_edge1": int(abs(offsets[a]) == SLIDE or abs(offsets[b]) == SLIDE),
        "at_edge2": int(abs(offsets[i]) == SLIDE or abs(offsets[k]) == SLIDE),
    }


def run(folder, catalog, out):
    synthetic()
    q = list(sixproof.cases(sixproof.HERE / "six-fit.tsv"))[1]
    assert abs(q[4] - 1000) < 0.00001
    marks = list(sixproof.read(out / "double.tsv"))
    sixproof.verify(marks, q)
    m = ocean.manifest(catalog)[1]
    x = ocean.audio(folder, m)
    filt = signal.butter(4, (2000, 20000), btype="bandpass", fs=FS, output="sos")
    rows = []
    for ch in range(1, 7):
        y = signal.sosfiltfilt(filt, x[:, ch - 1].astype(float))
        for j in range(3):
            (h,) = [
                float(a) for index, k, a, z, late, t in marks if j == index and k == ch and not late
            ]
            em = times(q, j, h)
            begin, end = round((em[0] - 0.12) * FS), round((em[2] + 0.01) * FS)
            if np.max(abs(x[begin:end, ch - 1].astype(int))) >= 32767:
                raise ValueError("Check rail")
            # The 175 us sensitivity rounds to 88 samples = 176 us.
            for r, d, g in product([175, 88, 350], [0, 750], [PRIMARY, WIDE]):
                rows.append(assess(y, j, ch, em, r, d, g))
        del y
    table(out, "pressure.tsv", rows)
    summary = []
    for r, d, g in product([350, 176, 700], [0, 1500], [PRIMARY, WIDE]):
        subset = [p for p in rows if (p["radius_us"], p["foil_us"], p["low"]) == (r, d, g[0])]
        assert len(subset) == 18
        for metric in ["two", "z_min", "one_model", "second_model"]:
            values = [p[metric] for p in subset]
            assert min(abs(x - t) for x in values for t in (1, 2, 4)) > 1e-6
            record = {
                "radius_us": r,
                "foil_us": d,
                "low": g[0],
                "test": metric,
                "n": len(values),
                "min": min(values),
                "median": round(float(np.median(values)), 7),
                "max": max(values),
                "pass1": sum(x <= 1 for x in values),
                "pass2": sum(x <= 2 for x in values),
                "pass4": sum(x <= 4 for x in values),
            }
            summary.append(record)
            if r == 350:
                print(*record.values())
    table(out, "pressure-summary.tsv", summary)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
