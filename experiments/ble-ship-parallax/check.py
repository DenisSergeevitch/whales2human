"""Estimate B minus A from the horizontal legs of two simultaneous sound rays."""
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np

ENGINE = "61414b4bd8a6975030de3621a67e9fef5d1505a8a78b4bda99b9703b144adf77"
A = "62696d84e70301a42d1d9cdb6d7a6c852d07de6ebecbbff670096373f4de9e12"
B = "e1a776516e74677c9f566ebd0746944a4c6ed553e3d6282969e6875beb196724"
D = np.array([221.891, 130.781])
C = np.array([64.710, 61.157])


def norm(x):
    return np.linalg.norm(x, axis=-1)


def rays(az, el, height):
    b, e = np.radians(az), np.radians(el)
    return (height / np.tan(e))[:, None] * np.column_stack((np.sin(b), np.cos(b)))


def leg(m, data, tilt, north, height, bias):
    u = data[:, 1:4]
    beta, el = m["angles"](u, *tilt)
    out = rays(beta-north, el+bias, height)
    # Alternative Cartesian route. Convert local level axes straight to ENU.
    x, y, z = (u @ m["axes"](*tilt)).T
    c, s = np.cos(np.radians(north)), np.sin(np.radians(north))
    flat = np.column_stack((y*c-x*s, x*c+y*s))
    horizontal = norm(flat)
    a = np.radians(bias)
    scale = height*(np.cos(a) - z*np.sin(a)/horizontal)/(z*np.cos(a)+horizontal*np.sin(a))
    np.testing.assert_allclose(out, flat*scale[:, None], atol=1e-7, rtol=1e-10)
    return out


def match(a, b, shift):
    # A file starts 382 s after B on their filenames.
    delta = abs((382-51+a[:, 0, None])-(shift+b[None, :, 0]))
    j = np.argmin(delta, axis=1)
    i = np.flatnonzero(np.min(delta, axis=1) <= 2.5)
    assert len(set(j[i])) == len(i)
    return i, j[i]


def scenario(label, m, a, b, shift=0, north=-132.8, ha=868, hb=868, ea=0, eb=0, reverse=False):
    i, j = match(a, b, shift)
    ta, tb = (18.2, 170), (1.7, 125)
    half = (a[i[0], 0]+a[i[-1], 0])/2
    score = (a[i, 4] > .65) & (b[j, 4] > .65)
    za = m["angles"](a[i, 1:4], *ta)[1]
    zb = m["angles"](b[j, 1:4], *tb)[1]
    keep = score & (za >= 10) & (za <= 80) & (zb >= 10) & (zb <= 80)
    i, j = i[keep], j[keep]
    early = a[i, 0] < half
    print(label, "paired low outside kept early late", len(keep), sum(~score),
          sum(score & ~keep), len(i), sum(early), sum(~early))
    if min(sum(early), sum(~early)) < 8:
        print("  insufficient")
        return
    if reverse:
        j = j[::-1]
    v = leg(m, a[i], ta, north, ha, ea) - leg(m, b[j], tb, 111.6, hb, eb)
    centre = np.median(v, axis=0)
    err = np.array([norm(v-w) for w in (D, C, np.zeros(2), -D)])
    med = np.median(err, axis=1)
    split = np.array([np.median(err[:2, take], axis=1) for take in (early, ~early)])
    unit = D / norm(D)
    along = (centre-D) @ unit
    right = (centre-D) @ [unit[1], -unit[0]]
    ok = med[0] <= 75 and min(med[1:])-med[0] >= 50 and np.all(split[:, 0] < split[:, 1])
    print("  EN len bearing %.2f %.2f %.2f %.2f block length quartiles %.2f %.2f %.2f" %
          (*centre, norm(centre), np.degrees(np.arctan2(*centre)) % 360,
           *np.quantile(norm(v), [.25, .5, .75])))
    print("  residual D C zero reversedD %.2f %.2f %.2f %.2f halves D C %.2f %.2f %.2f %.2f" %
          (*med, *split.ravel()))
    print("  median vector minus D along right %+.2f %+.2f closer %d/%d pass %s" %
          (along, right, sum(err[0] < err[1]), len(i), bool(ok)))


def controls(m):
    m["controls"]()
    # Both instruments see a point at the same height above them.
    source = np.array([[700., 1200.], [-900., -200.], [1100., -800.]])
    def reconstruct(x):
        return rays(np.degrees(np.arctan2(*x.T)), np.degrees(np.arctan2(868., norm(x))), 868.)
    np.testing.assert_allclose(reconstruct(source)-reconstruct(source-D), [D]*3, atol=1e-8)
    assert match(np.array([[2.5]]), np.array([[331.], [336.]]), 0)[1][0] == 0


def main(audio, module):
    if sha256(module.read_bytes()).hexdigest() != ENGINE:
        raise ValueError("unreviewed direction code")
    m = runpy.run_path(str(module))
    controls(m)
    a = m["measure"](audio / "AMAR384.20191028T154618Z.flac", A, (.488, .490, .499))
    b = m["measure"](audio / "AMAR705.20191028T153956Z.flac", B)
    print("full A B", len(a), len(b))
    scenario("primary", m, a, b)
    for s in (-7, -20, 20):
        scenario(f"B{s:+}s", m, a, b, shift=s)
    scenario("A fitted north", m, a, b, north=-131.927)
    for bias in (-1, 1):
        scenario(f"A{bias:+}deg", m, a, b, ea=bias)
        scenario(f"B{bias:+}deg", m, a, b, eb=bias)
    for ha, hb in [(854, 868), (868, 854), (900, 900)]:
        scenario(f"height{ha}/{hb}", m, a, b, ha=ha, hb=hb)
    scenario("reversed time", m, a, b, reverse=True)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
