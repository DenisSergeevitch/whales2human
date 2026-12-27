"""Compare fixed acoustic directions to refracted and straight rays on one passage."""
import csv
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
import tarfile
from types import ModuleType

import numpy as np
import soundfile as sf

ENGINE = "61414b4bd8a6975030de3621a67e9fef5d1505a8a78b4bda99b9703b144adf77"
MODELS = "f88addaafc1fb77cac056a59a5da183eafbd32698a7c66950eeac918147086da"
CASTS = {
    "BLE": ("5", b"Oct 27 2019  12:30:41", .94,
            "df40adedf69b302c6f5dc541d5c6a1692ad0edf5d8b399ae99bed88aebae8acd"),
    "SAV": ("4", b"Oct 26 2019  12:03:13", .74,
            "ed0bf5938d9f2fa79ca62d5a147e9eff3d4d4297ea04d1940a552324ab9c48cf"),
}


def verified(path, digest):
    code = path.read_bytes()
    if sha256(code).hexdigest() != digest:
        raise ValueError("unexpected module")
    module = ModuleType(path.stem)
    exec(compile(code, str(path), "exec"), module.__dict__)
    return module


def speed(z, t, s):
    """Mackenzie (1981), metres, degrees Celsius, practical salinity."""
    return (1448.96 + 4.591*t - .05304*t**2 + .0002374*t**3 + 1.340*(s-35)
            + .01630*z + 1.675e-7*z**2 - .01025*t*(s-35) - 7.139e-13*t*z**3)


def columns(archive, height):
    profiles = [{}, {}]
    centres = np.arange(height) + .5
    with tarfile.open(archive) as bag:
        for site, (number, time, coverage, digest) in CASTS.items():
            buf = bag.extractfile(f"AR40/609583/data/ar4000{number}_1db.cnv").read()
            if sha256(buf).hexdigest() != digest:
                raise ValueError("cast digest mismatch")
            header, raw = buf.split(b"*END*")
            assert b"** Site ID: " + site.encode() in header and time in header
            table = np.loadtxt(BytesIO(raw))
            down = table[:np.argmax(table[:, 6])+1]
            for sensor, (ti, si) in enumerate(((2, 4), (7, 9))):
                z, t, s, n, flag = down[:, [6, ti, si, 20, 21]].T
                ok = (np.isfinite(z) & (z >= 0) & (flag == 0) & (n > 0)
                      & (2 <= t) & (t <= 30) & (25 <= s) & (s <= 40))
                depth, j = np.unique(z[ok], return_index=True)
                valid = (len(j) >= 2 and depth[0] <= 10 and np.diff(depth).max() <= 20
                         and depth[-1] >= height*coverage)
                print(site, "sensor", sensor, "coverage", bool(valid))
                if not valid:
                    raise SystemExit("insufficient cast coverage")
                temp, salt = [np.interp(centres, depth, v[ok][j]) for v in (t, s)]
                profiles[sensor][site] = speed(centres, temp, salt)
    return profiles


def ray(r, c):
    """Solve the horizontal range condition for the direct, monotone-depth ray."""
    def displacement(p):
        sine = p[:, None] * c
        return (sine / np.sqrt(1-sine**2)).sum(axis=1)

    lo = np.zeros_like(r)
    hi = np.full_like(r, (1-1e-12)/c.max())
    if np.any(r > displacement(hi)):
        raise SystemExit("no common direct ray bracket")
    for _ in range(60):
        p = (lo+hi)/2
        left = displacement(p) < r
        lo[left], hi[~left] = p[left], p[~left]
    p = (lo+hi)/2
    assert np.allclose(displacement(p), r, rtol=0, atol=1e-7)
    seconds = (1/(c*np.sqrt(1-(p[:, None]*c)**2))).sum(axis=1)
    return np.degrees(np.arccos(p*c[-1])), seconds


def predictions(r, columns):
    local = columns["BLE"]
    rays = {"uniform": ray(r, np.full_like(local, 1500.)),
            **{site: ray(r, c) for site, c in columns.items()},
            "reversed": ray(r, local[::-1])}
    h = len(local)
    el, dt = rays["uniform"]
    assert np.allclose(el, np.degrees(np.arctan2(h, r)), rtol=0, atol=1e-8)
    assert np.allclose(dt, np.hypot(h, r)/1500, rtol=0, atol=1e-12)
    assert np.allclose(rays["reversed"][1], rays["BLE"][1], rtol=0, atol=1e-12)
    return rays


def compare(label, data, nav, profile, engine, models, anchor, shift, row, clock=7, strong=False):
    print(label)
    start, halfway, x, y, z, quality, cal = data.T
    r, target = models.project(*engine.expected(nav, anchor, start-clock), shift)
    good = np.isfinite(r) & np.isfinite(target)
    keep = good & (quality > .65) if strong else good
    print("missing weak", sum(~good), sum(good & ~keep))
    az, el = engine.angles(data[keep, 2:5], float(row["lean"]), float(row["toward"]))
    az -= float(row["north"])
    train = cal[keep].astype(bool)
    test = ~train
    first = test & (halfway[keep] < 0)
    last = test & ~first
    rays = predictions(r[keep], profile)
    stable = test & (abs(el) < 85)
    for h, _ in rays.values():
        stable &= abs(h) < 85
    counts = [sum(mask) for mask in [train, test, first, last, stable]]
    print("early later first last stable", *counts)
    if min(counts) < 8:
        print("insufficient")
        return
    bearing = abs(engine.wrap(az[stable]-target[keep][stable]))
    print("common later median absolute bearing error deg", f"{np.median(bearing):.3f}")
    print("model early_raw offset later_raw later_cal first_cal last_cal delta_ms")
    scores = {}
    for model, (h, seconds) in rays.items():
        differences = el-h
        offset = np.median(differences[train])
        early = np.median(abs(differences[train]))
        if model == "uniform" and label == "primary":
            assert round(early, 3) == 1.217  # T-3427
        raw = np.median(abs(differences[test]))
        scores[model] = np.array([np.median(abs(differences[mask]-offset))
                                  for mask in (test, first, last)])
        ms = 1000*np.median((seconds-rays["uniform"][1])[test])
        print(model, *(f"{v:.3f}" for v in [early, offset, raw, *scores[model], ms]))
    gain = scores["uniform"]-scores["BLE"]
    specific = all(scores["BLE"][0] < scores[k][0] for k in ("SAV", "reversed"))
    # In horizontal layers all models have exactly the same bearing.
    passed = gain[0] >= .5 and min(gain[1:]) > 0 and specific
    print("gain later first last", *(f"{g:+.3f}" for g in gain),
          "specific", bool(specific), "pass", bool(passed))


def main(audio, folder, tables, archive, steering, reference):
    engine, models = verified(steering, ENGINE), verified(reference, MODELS)
    anchor = models.references(folder, tables)[0]
    shift = models.shifts(tables)[1]
    with (tables/"recorders.csv").open() as stream:
        row, = (r for r in csv.DictReader(stream) if r["recorder"] == "BLE2019-705")
    primary, other = columns(archive, int(row["depth_m"]))
    nav = engine.navigation(folder)
    engine.controls()
    blocks = []
    for stamp in ("151956", "153956"):
        path = audio/f"AMAR705.20191028T{stamp}Z.flac"
        a = engine.measure(path, engine.FILES[stamp])
        start = 15*3600 + int(stamp[2:4])*60 + int(stamp[-2:])
        duration = sf.info(path).duration
        assert start + duration < 15*3600 + 49*60
        print(stamp, "complete", len(a))
        blocks.append(np.column_stack((start+a[:, 0], a[:, 0]-duration/2,
                                       a[:, 1:], np.full(len(a), stamp == "151956"))))
    args = np.vstack(blocks), nav
    fixed = engine, models, anchor, shift, row
    compare("primary", *args, primary, *fixed)
    compare("strong", *args, primary, *fixed, strong=True)
    for clock in (0, 17):
        compare(f"clock{clock}", *args, primary, *fixed, clock=clock)
    compare("sensor1", *args, other, *fixed)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
