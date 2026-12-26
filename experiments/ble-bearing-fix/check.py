"""Intersect ship sound lines in a common frame. Never print a receiver fix."""
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
import soundfile as sf

ENGINE = "61414b4bd8a6975030de3621a67e9fef5d1505a8a78b4bda99b9703b144adf77"
SOURCES = {
    "A152618": "f021f8b39aeadb297ef960f18bea521eb64d1ec06688661d9c75c412a1cd378c",
    "A154618": "62696d84e70301a42d1d9cdb6d7a6c852d07de6ebecbbff670096373f4de9e12",
    "B151956": "eecfd36f355730c34c118135b0f8c4e6916ca791cebfc255b37c1ab88f7565ad",
    "B153956": "e1a776516e74677c9f566ebd0746944a4c6ed553e3d6282969e6875beb196724",
}
D = np.array([221.891, 130.781])
C = np.array([64.710, 61.157])
norm = np.linalg.norm


def observations(audio, m):
    for key, digest in SOURCES.items():
        a = key[0] == "A"
        path = audio / ("AMAR" + ("384" if a else "705") + ".20191028T" + key[1:] + "Z.flac")
        arms = (.488, .490, .499) if a else (.487, .488, .504)
        tilt = (18.2, 170) if a else (1.7, 125)
        block = m["measure"](path, digest, arms)
        beta, el = m["angles"](block[:, 1:4], *tilt)
        second = block[:, 0]
        start = 54000 + 60*int(key[3:5]) + int(key[5:])
        yield key, (start+second, beta, el, block[:, 4], second < sf.info(path).duration/2)


def local_track(nav):
    t, lat, lon = nav
    i = np.searchsorted(t, 54000)
    east = 6371000 * np.radians(lon-lon[i])*np.cos(np.radians(lat[i]))
    north = 6371000 * np.radians(lat-lat[i])
    def interpolate(s):
        k = np.searchsorted(t, s).clip(1, len(t)-1)
        good = (s >= t[0]) & (s <= t[-1]) & ((t[k]-t[k-1] <= 2) | (t[k] == s) | (t[k-1] == s))
        p = np.column_stack((np.interp(s, t, east), np.interp(s, t, north), s*0.))
        return good, p
    return interpolate


def build(raw, track, cutoff=.65, a_clock=51, b_clock=7, north=-132.8,
          a_el=0., b_el=0., reverse=False, verbose=False):
    out = {}
    for key, (t, beta, el, score, half) in raw.items():
        a = key[0] == "A"
        valid, p = track(t-(a_clock if a else b_clock))
        take = valid if cutoff is None else valid & (score > cutoff)
        az = np.radians(beta-(north if a else 111.6))
        h = np.radians(el + (a_el if a else b_el))
        u = np.column_stack((np.cos(h)*np.sin(az), np.cos(h)*np.cos(az), np.sin(h)))
        p = p[take]
        out[key] = p[::-1] if reverse else p, u[take], half[take]
        if verbose:
            print(key, "total missing weak accepted", len(t), sum(~valid), sum(valid & ~take), sum(take))
    return out


def intersect(rows, per_block=False):
    # Projection perpendicular to u eliminates the unknown distance on each line.
    normal = np.zeros((3, 3))
    rhs = np.zeros(3)
    design, response = [], []
    for p, u, _ in rows:
        if len(u) < 8:
            return None
        w = 1. if per_block else 1./len(u)
        q = np.eye(3)-u[:, :, None]*u[:, None, :]
        normal += w*q.sum(axis=0)
        rhs += w*np.einsum("nij,nj->i", q, p)
        design.append(np.sqrt(w)*q.reshape(-1, 3))
        response.append(np.sqrt(w)*np.einsum("nij,nj->ni", q, p).ravel())
    eig = np.linalg.eigvalsh(normal)
    if eig[0] <= 0 or eig[-1]/eig[0] > 100:
        return None
    x = np.linalg.solve(normal, rhs)
    other = np.linalg.lstsq(np.vstack(design), np.concatenate(response), rcond=None)[0]
    np.testing.assert_allclose(other, x, atol=1e-7, rtol=1e-10)
    return x, eig[-1]/eig[0]


def errors(x, row):
    p, u, _ = row
    delta = p-x
    along = (u*delta).sum(axis=1)
    miss = norm(np.cross(u, delta), axis=1)
    return along, miss, np.degrees(np.arctan2(miss, along))


def fit(label, data, ref=None, per_block=False, held=None):
    print(label, "counts", *(len(p) for p, _, _ in data.values()))
    fit_x, errors_m, positive, test = {}, {}, [], []
    if held and any(len(p) < 8 for p, _, _ in held.values()):
        print("insufficient held coverage")
        return None
    for unit in "AB":
        keys = [k for k in data if k[0] == unit]
        ans = intersect([data[k] for k in keys], per_block)
        if ans is None:
            print(unit, "insufficient coverage or ill-conditioned")
            return None
        x, cond = ans
        fit_x[unit] = x
        dots = []
        for k in keys:
            along, miss, deg = errors(x, data[k])
            dots.extend(along)
            errors_m[k] = miss
            print(" ", k, "median deg m %.3f %.2f" % (np.median(deg), np.median(miss)))
            if held:
                test.append(np.median(errors(x, held[k])[2]))
        pos = sum(v > 0 for v in dots)
        positive.append(pos/len(dots))
        print(" ", unit, "height condition positive %.2f %.3f %d/%d" % (-x[2], cond, pos, len(dots)))
    v = (fit_x["B"]-fit_x["A"])[:2]
    gap = norm(v-D)
    shift = norm(v-ref) if ref is not None else 0.
    passed = (gap <= 75 and norm(v-C)-gap >= 50 and min(positive) >= .9 and
              all(800 <= -x[2] <= 940 for x in fit_x.values()))
    print("  EN length bearing errD errC change %.2f %.2f %.2f %.2f %.2f %.2f %.2f pass" %
          (*v, norm(v), np.degrees(np.arctan2(*v)) % 360, gap, norm(v-C), shift), bool(passed))
    if test:
        print("  held counts", *(len(p) for p, _, _ in held.values()),
              "medians deg", *("%.3f" % f for f in test))
    return v, errors_m, shift <= 50 and all(x <= 10 for x in test)


def subset(data, mask):
    return {k: tuple(x[mask[k]] for x in row) for k, row in data.items()}


def synthetic():
    p = np.array([[1000*np.cos(t), 700*np.sin(t), 0.] for t in np.arange(16)])
    found = []
    for x in (np.array([0., 0., -840.]), np.array([100., -50., -875.])):
        u = (p-x)/norm(p-x, axis=1)[:, None]
        found.append(intersect([(p, u, None)])[0])
    np.testing.assert_allclose(found[1]-found[0], [100., -50., -35.], atol=1e-8)
    assert intersect([(p, np.tile([0., 0., 1.], (16, 1)), None)]) is None


def main(audio, folder, engine):
    if sha256(engine.read_bytes()).hexdigest() != ENGINE:
        raise ValueError("unexpected T-3420 code")
    m = runpy.run_path(str(engine))
    synthetic()
    m["controls"]()
    track = local_track(m["navigation"](folder))
    raw = dict(observations(audio, m))
    data = build(raw, track, verbose=True)
    full = fit("primary", data)
    if full is None:
        return
    v, misses, _ = full
    halves = [subset(data, {k: row[2] == flag for k, row in data.items()}) for flag in (True, False)]
    results = [fit("train half "+str(i+1), halves[i], v, held=halves[1-i]) for i in (0, 1)]
    print("stability", "abstain" if None in results else all(r[2] for r in results))
    fit("per block", data, v, per_block=True)
    for change in (dict(cutoff=None), dict(b_clock=0), dict(b_clock=17), dict(a_clock=2),
                   dict(north=-131.927), dict(a_el=-1), dict(a_el=1), dict(b_el=-1), dict(b_el=1)):
        fit(str(change), build(raw, track, **change), v)
    keep = {}
    for k, err in misses.items():
        keep[k] = np.ones(len(err), bool)
        keep[k][np.argsort(-err, kind="stable")[:len(err)//10]] = False
    fit("trim", subset(data, keep), v)
    fit("reverse", build(raw, track, reverse=True), v)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
