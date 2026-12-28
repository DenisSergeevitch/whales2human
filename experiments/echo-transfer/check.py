"""Reciprocal surface delays with known synthetic associations."""
from hashlib import sha256
from io import BytesIO
import sys
import tarfile

import numpy as np

LENGTHS = np.array([89.037, 212.097, 257.564, 278.021])
NAMES = "CSDF"
K = [1, 2, 4, 8, 16]
H = 800
C = 1500.
CASTS = {
    "BLE": (5, .94, "df40adedf69b302c6f5dc541d5c6a1692ad0edf5d8b399ae99bed88aebae8acd"),
    "SAV": (4, .74, "ed0bf5938d9f2fa79ca62d5a147e9eff3d4d4297ea04d1940a552324ab9c48cf"),
}


def profiles(path):
    """Use the primary downcast rule from T-3459."""
    layers = np.arange(H)+.5
    yield "flat", np.full(H, C)
    with tarfile.open(path) as tar:
        for name, (n, fraction, pin) in CASTS.items():
            b = tar.extractfile(f"AR40/609583/data/ar4000{n}_1db.cnv").read()
            if sha256(b).hexdigest() != pin:
                raise ValueError("unexpected cast "+name)
            table = np.loadtxt(BytesIO(b.split(b"*END*")[1]))
            d, t, s, count, flag = table[:np.argmax(table[:, 6])+1, [6, 2, 4, 20, 21]].T
            ok = ((count > 0) & (flag == 0) & np.isfinite(d) & (d >= 0)
                  & (t >= 2) & (t <= 30) & (s >= 25) & (s <= 40))
            depths, ids = np.unique(d[ok], return_index=True)
            assert depths[0] <= 10 and depths[-1] >= fraction*H and np.diff(depths).max() <= 20
            t, s = [np.interp(layers, depths, v[ok][ids]) for v in (t, s)]
            z = layers
            c = (1448.96 + 4.591*t - .05304*t**2 + .0002374*t**3 + 1.340*(s-35)
                 + .01630*z + 1.675e-7*z**2 - .01025*t*(s-35) - 7.139e-13*t*z**3)
            yield name, c


def ray(rho, speeds):
    def offset(p):
        sn = p[:, None]*speeds
        return np.sum(sn/np.sqrt(1-sn**2), axis=1)

    lo = np.zeros_like(rho)
    hi = np.full_like(rho, (1-1e-12)/speeds.max())
    bracket = offset(hi) >= rho
    for _ in range(60):
        p = (lo+hi)/2
        under = offset(p) < rho
        lo[under], hi[~under] = p[under], p[~under]
    p = (lo+hi)/2
    valid = bracket & (abs(offset(p)-rho) <= 1e-6)
    p[~valid] = np.nan
    t = np.sum(1/(speeds*np.sqrt(1-(p[:, None]*speeds)**2)), axis=1)
    return t, np.arccos(p*speeds[-1])


def signals(radius, depths, column):
    # Paths depend on the radius and depth only.
    delay, elevation = np.empty_like(radius), np.empty_like(radius)
    for depth in np.unique(depths):
        here = depths == depth
        r, back = np.unique(radius[here], return_inverse=True)
        direct, angle = ray(r, column[depth:])
        echo, _ = ray(r, np.r_[column[:depth][::-1], column])
        if np.all(column == C):
            assert np.allclose(direct, np.hypot(r, H-depth)/C, atol=1e-10, rtol=0)
            assert np.allclose(echo, np.hypot(r, H+depth)/C, atol=1e-10, rtol=0)
            assert np.allclose(angle, np.arctan2(H-depth, r), atol=1e-10, rtol=0)
        delay[here], elevation[here] = (echo-direct)[back], angle[back]
    return delay, elevation


def predict(q_s, theta, cos_a):
    q = q_s*C
    with np.errstate(invalid="ignore", divide="ignore"):
        r = (4*H**2-q**2)/(2*q+4*H*np.sin(theta))
        z = H-r*np.sin(theta)
    ok = (np.isfinite(r) & (r > 0) & (q > 0) & (z > 0) & (z < H)
          & (abs(theta) < np.pi/2))
    h = (r*np.cos(theta))[..., None]
    dst = np.sqrt(h**2+LENGTHS**2-2*h*LENGTHS*cos_a[..., None])
    gap = (np.hypot(dst, H+z[..., None])-np.hypot(dst, H-z[..., None]))/C
    gap[~ok] = np.nan
    return gap


def correct_length(grid):
    return np.stack([grid[i, ..., i] for i in range(len(LENGTHS))])


def error(pred, truth):
    return abs(pred-truth)*1000


def forecast(name, visible, actual, cos_a, tilt):
    lag, ang = visible
    theta = ang+np.deg2rad(tilt)
    fit = predict(lag, theta, cos_a)
    true = correct_length(fit)
    away = correct_length(predict(lag, theta, -cos_a))
    different = np.roll(true, -1, axis=-1)
    e = error(true, actual)
    valid = np.isfinite(e)
    hits = [int((error(x, actual) <= 10).sum()) for x in (true, lag, away, different)]
    print(name, f"{np.median(e[valid]):.3f}", (~valid).sum(), *hits)
    return error(fit, actual[..., None]) <= 10, hits[0] > max(hits[1:])


def counts(mask):
    n = mask.sum(axis=-1)
    good = correct_length(mask)
    # Last two rows are the two similarly long true cases.
    df = mask[2:, ..., 2] & mask[2:, ..., 3]
    return [int(x.sum()) for x in (good & (n == 1), good & (n > 1),
                                   n == 0, ~good & (n > 0), df)]


def test(name, a, b, ca, cb, tilt):
    print(name, "A tilt", tilt)
    print("to median_ms invalid true copy opposite next_depth")
    x, win_x = forecast("B", a, b[0], ca, tilt)
    y, win_y = forecast("A", b, a[0], cb, 0)
    mask = x & y
    tot = counts(mask)
    by_k = [counts(mask[:, i]) for i in range(len(K))]
    assert sum(tot[:4]) == 720
    assert np.array_equal(np.sum(by_k, axis=0), tot)
    print("unique_correct ambiguous none wrong_only both_DF_if_true_DF")
    print("all", *tot)
    for k, row in zip(K, by_k):
        print("k", k, *row)
    print("by_true unique_correct ambiguous none wrong_only")
    truth = correct_length(mask)
    n = mask.sum(axis=-1)
    for i, label in enumerate(NAMES):
        ok, m = truth[i], n[i]
        print(label, *(int(v.sum()) for v in (ok & (m == 1), ok & (m > 1),
                                              m == 0, ~ok & (m > 0))))
    passed = tot[0] >= 576 and min(r[0] for r in by_k) >= 72 and win_x and win_y
    print("pass", passed)
    return passed


def main(path):
    length, multiple, az, z = np.meshgrid(LENGTHS, K, np.arange(15, 360, 30),
                                         [200, 400, 600], indexing="ij")
    ra = length*multiple
    ca = np.cos(np.deg2rad(az))
    east, north = ra*ca, ra*np.sin(np.deg2rad(az))
    rb = np.hypot(length-east, north)
    cb = (length-east)/rb
    assert np.allclose(rb, np.sqrt(ra**2+length**2-2*ra*length*ca), atol=1e-9, rtol=0)
    passes = []
    for name, column in profiles(path):
        a, b = signals(ra, z, column), signals(rb, z, column)
        print(name, "missing inputs A B", np.isnan(a[0]).sum(), np.isnan(b[0]).sum())
        for lag in (a[0], b[0]):
            assert np.allclose(lag, lag[:, :, ::-1], atol=1e-9, rtol=0, equal_nan=True)
        print("mirror pairs", ra.size//2)
        for tilt in [0, -8, 8]:
            passes.append(test(name, a, b, ca, cb, tilt))
    print("conditions passed", sum(passes), "of", len(passes))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("input verification requires assertions")
    main(sys.argv[1])
