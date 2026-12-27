"""Retest fixed receiver position models on one previously examined departure."""
import csv
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import runpy
import sys

import numpy as np
from pypdf import PdfReader
import soundfile as sf


def read(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("unexpected bytes in " + path.name)
    return raw


def references(navdir, tables):
    en = read(navdir / "EN626.pdf", "7898a324544bee73178b794c35a83b132a44dd5f962074d171ff07e51e151e29")
    lines = PdfReader(BytesIO(en)).pages[4].extract_text().splitlines()
    row, = [s for s in lines if "".join(s.split()).startswith("BLE")]
    # Keep the separator between the time and the first bottom coordinate.
    bottom = re.split(r"2018-11-06\s+\d\d:\d\d\s+", row)[1]
    matches = re.findall(r"(\d{2,3})[°\s]+(\d{2}\.\d{4})[’\s]*([NW])", bottom)
    assert "".join(k for _, _, k in matches) == "NW"
    bottom_a = tuple((int(g)+float(m)/60)*(1 if k == "N" else -1) for g, m, k in matches)
    assert abs(bottom_a[0]) <= 90 and abs(bottom_a[1]) <= 180
    raw = read(tables / "recorders.csv", "5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e")
    rec, = [r for r in csv.DictReader(raw.decode().splitlines()) if r["recorder"] == "BLE2019-705"]
    return bottom_a, (float(rec["latitude"]), float(rec["longitude"]))


def shifts(tables):
    ship = read(tables / "ships.txt", "6b39472aa7add7792adba13fc416f3122ffb335b03582733cffea215c2de18f4")
    delay = read(tables / "delay.txt", "414f57f9088b24a83779d6718238244dcf23bb69f95bdbcba3cf1daf4aa2c9c0")
    before, after = ship.decode().split("One ship removed", 1)
    s, = [line.split()[1:3] for line in before.splitlines() if line.strip().startswith("300 ")]
    d, = [line.split()[4:6] for line in delay.decode().splitlines() if line.startswith("-20191028 ")]
    omitted = [row.split()[:2] for row in after.splitlines()[1:8]]
    s, d, omitted = [np.array(v, float) for v in (s, d, omitted)]
    assert np.array_equal(s, [89.14, 84.84]) and np.array_equal(d, [221.891, 130.781])
    assert omitted.shape == (7, 2)
    return s, d, omitted


def project(r, az, shift):
    # Subtract the receiver displacement from the reference-to-ship vector.
    angle = np.radians(az)
    e = r*np.sin(angle) - shift[0]
    n = r*np.cos(angle) - shift[1]
    return np.hypot(e, n), np.degrees(np.arctan2(e, n))


def residual(observed, target):
    diff = (observed-target+180) % 360 - 180
    a, b = np.radians(observed), np.radians(target)
    cross = np.sin(a)*np.cos(b)-np.cos(a)*np.sin(b)
    dot = np.cos(a)*np.cos(b)+np.sin(a)*np.sin(b)
    direct = np.degrees(np.arctan2(cross, dot))
    assert np.allclose((diff-direct+180) % 360 - 180, 0, atol=1e-9)
    return diff


def analyze(label, data, half, nav, refs, offsets, engine, clock, original=None, common=False):
    bottom, old, catalogue = refs
    s, d, omitted = offsets
    time = 15*3600+39*60+56+data[:, 0]-clock
    def at(centre):
        return engine["expected"](nav, centre, time)
    models = {"R": at(bottom), "C": at(catalogue)}
    old_ship = at(old)
    models.update(S=project(*models["C"], s), D=project(*old_ship, d),
                  revS=project(*models["C"], -s), revD=project(*old_ship, -d))
    for k, v in enumerate(omitted, 1):
        models["omit"+str(k)] = project(*models["C"], v)
    valid = np.all([np.isfinite(m[1]) for m in models.values()], axis=0)
    def in_range(key):
        return (models[key][0] >= 500) & (models[key][0] <= 5000)
    keep = valid & ((in_range("R") & (data[:, 4] > .65)) if original is None else original)
    if common:
        keep &= in_range("R") & in_range("C") & in_range("S") & in_range("D")
    heard = engine["angles"](data[keep, 1:4], 1.7, 125)[0] - 111.6
    early = data[keep, 0] < half
    minute = data[keep, 0] // 60
    print(label, "all valid kept first last", len(keep), valid.sum(), keep.sum(), early.sum(), sum(~early))
    if min(early.sum(), sum(~early)) < 8:
        print("insufficient data")
        return keep
    print("model abs signed within15 half1 half2 constant wins minutes")
    stats = {}
    for name, (_, theta) in models.items():
        target = theta[keep]
        diff = residual(heard, target)
        absolute = abs(diff)
        med = np.median(absolute)
        const = np.median(abs(residual(heard, target[len(target)//2])))
        first, last = np.median(absolute[early]), np.median(absolute[~early])
        minute_mae = np.array([np.median(absolute[minute == k]) for k in np.unique(minute)])
        if name == "R":
            baseline = minute_mae
            if original is None:
                assert (len(data), len(absolute), round(med, 3)) == (107, 100, 20.407)
        wins = sum(minute_mae < baseline)
        print("%s %.3f %+.3f %d %.3f %.3f %.3f %d %d" %
              (name, med, np.median(diff), sum(absolute <= 15), first, last, const, wins, len(baseline)))
        stats[name] = np.array([med, first, last, const])
    m = stats["D"]
    gains = np.minimum(stats["R"], stats["S"]) - m
    passed = (gains[0] >= 5 and min(gains[1:3]) > 0 and m[0] <= 15 and
              min(stats["revD"][0], m[3])-m[0] >= 5)
    lows = [v[0] for name, v in stats.items() if name.startswith("omit")]
    print("S deletions min max %.3f %.3f minus D %+.3f %+.3f" %
          (min(lows), max(lows), min(lows)-m[0], max(lows)-m[0]))
    print("D gains over R S revD constant %+.3f %+.3f %+.3f %+.3f pass" %
          (stats["R"][0]-m[0], stats["S"][0]-m[0], stats["revD"][0]-m[0], m[3]-m[0]), bool(passed))
    return keep


def main(audio, navdir, tables, module):
    read(module, "61414b4bd8a6975030de3621a67e9fef5d1505a8a78b4bda99b9703b144adf77")
    engine = runpy.run_path(str(module))
    engine["controls"]()
    assert np.allclose(project(100., 0., [50, 50]), (np.sqrt(5000), -45))
    assert np.allclose(residual(np.array([359, 0]), np.array([1, 359])), [-2, 1])
    refs = (engine["centres"](navdir)[1], *references(navdir, tables))
    # T-3314 cross-check of the two report points, independent of acoustics.
    b, a, _ = refs
    dx = np.radians(b[1]-a[1])*np.cos(np.radians((b[0]+a[0])/2))
    assert round(6371000*np.hypot(dx, np.radians(b[0]-a[0])), 3) == 24.935
    offsets = shifts(tables)
    nav = engine["navigation"](navdir)
    path = audio / "AMAR705.20191028T153956Z.flac"
    data = engine["measure"](path, engine["FILES"]["153956"])
    args = data, sf.info(path).duration/2, nav, refs, offsets, engine
    original = analyze("primary", *args, 7)
    for clock in (0, 17):
        analyze("clock"+str(clock), *args, clock, original)
    analyze("common range", *args, 7, original, True)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
