"""Compare five fixed close-approach directions on a common AMAR705 time grid."""
from hashlib import sha256
from pathlib import Path
import sys
from types import ModuleType

import numpy as np
from pypdf import PdfReader
import soundfile as sf

ENGINE = "61414b4bd8a6975030de3621a67e9fef5d1505a8a78b4bda99b9703b144adf77"
MODELS = "f88addaafc1fb77cac056a59a5da183eafbd32698a7c66950eeac918147086da"
PRIMARY = ("R", "C", "S", "D")


def verified(path, expected):
    blob = path.read_bytes()
    if sha256(blob).hexdigest() != expected:
        raise ValueError("unexpected module bytes")
    module = ModuleType(path.stem)
    exec(compile(blob, str(path), "exec"), module.__dict__)
    return module


def check_points(folder, r, a):
    # Independently read the tokens AFTER the clock. Never join the time and latitude.
    page = PdfReader(folder/"EN626.pdf").pages[4].extract_text()
    row, = [line for line in page.splitlines() if line.startswith("BLE")]
    tokens = row.split()
    k = tokens.index("2018-11-06")
    clock, deg, minute, ns, west, arc, ew, depth = tokens[k+1:]
    assert clock == "14:08" and (ns, ew, depth) == ("N", "W", "868")
    assert 0 <= float(minute) < 60 and 0 <= float(arc) < 60
    point = int(deg)+float(minute)/60, -int(west)-float(arc)/60
    assert np.allclose(a, point, rtol=0, atol=1e-10)
    for lat, lon in (a, r):
        assert abs(lat) <= 90 and abs(lon) <= 180
    p, q = np.radians([a, r])
    hav = np.sin((p[0]-q[0])/2)**2 + np.cos(p[0])*np.cos(q[0])*np.sin((p[1]-q[1])/2)**2
    assert round(12742000*np.arcsin(np.sqrt(hav)), 3) == 24.935


def direction(az, el):
    a, h = np.radians(az), np.radians(el)
    return np.column_stack((np.sin(a)*np.cos(h), np.cos(a)*np.cos(h), np.sin(h)))


def angular(u, v):
    dot = (u*v).sum(axis=1)
    deg = np.degrees(np.arccos(np.clip(dot, -1, 1)))
    check = np.degrees(np.arctan2(np.linalg.norm(np.cross(u, v), axis=1), dot))
    assert np.allclose(deg, check, rtol=0, atol=2e-6)
    return deg


def controls():
    u = direction([0, 180, 123, 90], [0, 0, 90, 0])
    assert np.allclose(angular(u, u[0]), [0, 180, 90, 90])
    assert np.allclose(u[2], [0, 0, 1]) and np.allclose(u[3], [1, 0, 0])


def median(x):
    return np.median(x) if len(x) else np.nan


def compare(name, engine, models, nav, refs, shifts, data, half, clock=7, height=868, strong=False):
    second, x, y, z, score = data.T
    time = 15*3600+19*60+56+second-clock
    (r, c, a) = [engine.expected(nav, origin, time) for origin in refs]
    s, d = shifts
    targets = dict(R=r, C=c, S=models.project(*c, s),
                   D=models.project(*a, d), revD=models.project(*a, -d))
    valid = np.all([np.isfinite(dist) & np.isfinite(az) for dist, az in targets.values()], axis=0)
    previous = valid & (r[0] >= 500) & (r[0] <= 5000)
    if name == "primary":
        assert (len(valid), valid.sum(), previous.sum()) == (59, 59, 0)
        print("T-3420 full nav old_range", len(valid), valid.sum(), previous.sum())
    keep = valid & (score > .65) if strong else valid
    first = second[keep] < half
    beta, el = engine.angles(data[keep, 1:4], 1.7, 125)
    az = beta-111.6
    observed = direction(az, el)
    elev = {key: np.degrees(np.arctan2(height, r[keep])) for key, (r, _) in targets.items()}
    stable = abs(el) < 85
    for key in PRIMARY:
        stable &= abs(elev[key]) < 85
    print(name, "missing weak_excluded kept first last azimuth_omitted",
          sum(~valid), sum(valid & ~keep), sum(keep), sum(first), sum(~first), sum(~stable))
    if not keep.any():
        print("insufficient")
        return
    print("model 3D within15 azimuth elevation first last constant")
    results = {}
    for key, (distance, bearing) in targets.items():
        theta = bearing[keep]
        angle = np.radians(theta)
        dist = distance[keep]
        v = np.column_stack((dist*np.sin(angle), dist*np.cos(angle), np.full(len(dist), height)))
        v /= np.linalg.norm(v, axis=1)[:, None]
        assert np.allclose(v, direction(theta, elev[key]))
        error = angular(observed, v)
        fixed = angular(observed, v[len(v)//2])
        az_error = abs(models.residual(az[stable], theta[stable]))
        el_error = abs(el-elev[key])
        med = median(error)
        sub = median(error[first]), median(error[~first]), median(fixed)
        print(key, f"{med:.3f}", sum(error <= 15),
              *(f"{x:.3f}" for x in (median(az_error), median(el_error), *sub)))
        results[key] = np.array([med, *sub])
    if min(sum(first), sum(~first)) < 8:
        print("insufficient")
        return
    d = results["D"]
    gains = np.stack([results[k]-d for k in ("R", "C", "S")])
    rev, still = results["revD"][0]-d[0], d[3]-d[0]
    passed = (d[0] <= 10 and gains[:, 0].min() >= 3 and gains[:, 1:3].min() > 0
              and rev >= 3 and still >= 1)
    print("D gains R C S revD constant", *(f"{v:+.3f}" for v in (*gains[:, 0], rev, still)),
          "pass", bool(passed))


def main(audio, folder, tables, module, references):
    engine = verified(module, ENGINE)
    models = verified(references, MODELS)
    controls()
    engine.controls()
    r = engine.centres(folder)[1]
    a, c = models.references(folder, tables)
    check_points(folder, r, a)
    shifts = models.shifts(tables)[:2]
    nav = engine.navigation(folder)
    path = audio/"AMAR705.20191028T151956Z.flac"
    data = engine.measure(path, engine.FILES["151956"])
    args = engine, models, nav, (r, c, a), shifts, data, sf.info(path).duration/2
    compare("primary", *args)
    compare("strong", *args, strong=True)
    for h in (900, 862):
        compare(f"height{h}", *args, height=h)
    for clock in (0, 17):
        compare(f"clock{clock}", *args, clock=clock)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
