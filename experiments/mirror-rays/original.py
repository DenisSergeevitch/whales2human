"""Forecasting functions from @eugeneasib's T-3305, kept verbatim for replay.

Copyright (c) 2026 Denis Shiryaev and whales2human contributors
MIT license, see ../../LICENSE. Source experiments/ble-track-forecast/run.py
at 4b1ade4faa9927bf6dd0b71038183e2ff0509ec5. No field or I/O code.
"""
import numpy as np
from scipy.optimize import least_squares

chord = 2 * np.sin(np.radians(2.5))


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1.0e-12)


def vectors(phi):
    return np.array([np.cos(phi), np.sin(phi), 0.0])


def rotate(v, angle):
    c, s = np.cos(angle), np.sin(angle)
    return v @ np.array([[c, s, 0.0], [-s, c, 0.0], [0.0, 0.0, 1.0]])


def paths(x, image):
    p = x[:6].reshape(2, 3)
    v = x[6:-3].reshape(-1, 3)
    if image:
        n = unit(p[1] - p[0])
        v = np.vstack([v, v[0] - 2 * n * np.dot(n, v[0])])
    return p, v


def forecast(x, t, L, image):
    p, v = paths(x, image)
    xyz = p[None, :, :] + (t[:, None, None] - 15) * v
    B = L * vectors(x[-3])
    rays = np.stack([xyz, xyz - B], axis=2)
    length = np.linalg.norm(rays, axis=-1)
    d = unit(rays)
    d[:, :, 1] = rotate(d[:, :, 1], -x[-2])
    lag = (length[:, :, 0] - length[:, :, 1]) / 1.5 + x[-1]
    return d, lag, length


def physical(x, L, image):
    p, v = paths(x, image)
    paths0 = p - 15 * v
    ends = p + 45 * v
    ok = np.linalg.norm(v, axis=-1) <= 10
    for z in [paths0, ends]:
        ok &= (z[:, 2] <= 868) & (np.linalg.norm(z[:, :2], axis=1) <= 4000)
    if not image:
        return bool(ok.all())
    n = unit(p[1] - p[0])
    m = p.mean(0)
    side = np.array([-m @ n, (L * vectors(x[-3]) - m) @ n])
    return any(
        ok[j] and np.all(np.r_[side, (paths0[j] - m) @ n, (ends[j] - m) @ n] * sign > 0)
        for j, sign in enumerate([-1, 1])
    )


def fit(t, d, lag, L, image):
    def errors(x):
        pred, delay, _ = forecast(x, t, L, image)
        p, v = paths(x, image)
        return np.concatenate(
            [
                ((pred - d) / chord).ravel(),
                ((delay - lag) / 5).ravel(),
                (v / 5).ravel(),
                (p / 4000).ravel(),
            ]
        )

    def start(phi):
        p = unit(d[:, :, 0].mean(axis=0)) * 1000
        x = np.r_[p.ravel(), np.zeros(3 if image else 6), phi, 0.0, 0.0]
        a, b, _ = forecast(x, t, L, image)
        az = lambda v: np.arctan2(v[:, :, 1, 1], v[:, :, 1, 0])
        x[-2] = np.angle(np.exp(1j * (az(a) - az(d))).mean())
        x[-1] = np.median(lag - b)
        return least_squares(errors, x, method="trf", x_scale="jac", max_nfev=100)

    fits = [start(angle) for angle in np.arange(4) * np.pi / 2]
    best = min(fits, key=lambda a: a.cost)
    return best.x, int(best.status == 0), sum(f.status == 0 for f in fits)


def loss(d, lag, a, b):
    return np.sqrt(
        np.mean((((d - a) / chord) ** 2).sum(axis=(2, 3)) + ((lag - b) / 5) ** 2)
    )


def models(t, d, lag, L):
    early = t < 30
    late = ~early
    a = unit(d[early].mean(axis=0))
    b = np.median(lag[early], axis=0)
    result = dict(constant=loss(d[late], lag[late], a, b))
    levels = {}
    for image, key in [(True, "image"), (False, "two")]:
        x, capped, total = fit(t[early], d[early], lag[early], L, image)
        u, v, r = forecast(x, t, L, image)
        result[key] = loss(d[late], lag[late], u[late], v[late])
        result[key + "_physical"] = int(physical(x, L, image))
        result[key + "_cap"] = capped
        result[key + "_caps"] = total
        levels[key] = 20 * np.log10(r[:, :, 1] / r[:, :, 0])
    return result, levels
