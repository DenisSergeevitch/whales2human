"""Recount the first case-position per week with a separate implementation."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import HERE, SLOW, selected, local
sys.path.insert(0, str(HERE.parent / "slow-inserts"))
import detector  # registers the optional numba fallback
from detector import lander

F = 16000
SOS = butter(4, [2000, 7600], "bandpass", fs=F, output="sos")


def power(sound):
    filtered = sosfilt(SOS, sound).astype(np.float32)
    square = (filtered.astype(float)**2).sum(axis=0)
    padded = np.pad(square, (4, 3))
    energy = np.lib.stride_tricks.sliding_window_view(padded, 8).mean(axis=-1)
    energy[-3:] = 0
    return filtered, energy


def synthetic():
    # Detector energy only. Keep the peak itself unchanged.
    e = np.ones(F)
    e[2201] = 18
    louder = e.copy()
    louder[F//2:] *= 3
    assert np.array_equal(e[:F//2], louder[:F//2])
    for energy, expected in ((e, [2201]), (louder, [])):
        med = np.median(energy[::8])
        assert lander._pick(energy, np.array([med]), 15., 128).tolist() == expected
        assert bool(10*np.log10(18/med) > 11.8) == bool(expected)
    print("synthetic 18x peak lost when second half raises median from 1 to 2")


def recount(y, e, cal, sector, boundary, begin):
    left = boundary
    while left >= F:
        left -= F
    end = len(e)-(len(e)-left) % F
    old = lander._band, lander._energy
    try:
        # Keep the repository peak loop, alignment, direction fit and calibration.
        lander._band = lambda c, sos: c
        lander._energy = lambda yy, width: e[left:end]
        d, levels = lander.detect(y[:, left:end])
    finally:
        lander._band, lander._energy = old
    inds = np.round(d[:, 0]*F).astype(int)
    floor = np.median(e[left:end:8].reshape(-1, F//8), axis=1)
    np.testing.assert_array_equal(levels[:-1], floor)
    assert np.all(e[inds+left] > 15*floor[inds//F])
    calculated = 10*np.log10(e[inds+left]/floor[inds//F])
    np.testing.assert_allclose(d[:, 1], calculated, atol=1e-10)
    p, vectors = lander.directions(lander.usable(d).astype("f4"), cal)
    assert np.all(p[:, 1] > 11.8)
    diff = np.abs(lander.azel(vectors, cal["up"])[0]-sector) % 360
    good = p[np.minimum(diff, 360-diff) < 6]
    times = (np.round(good[:, 0].astype(float)*F).astype(int)+left).tolist()
    raw = sum(begin <= t < begin+4000 for t in times)
    grouped = 0
    i = 0
    while i < len(times):
        stop = np.searchsorted(times, times[i]+3200)
        levels = good[i:stop, 1]
        chosen = i + next(j for j, v in enumerate(levels) if v >= levels.max()-6)
        grouped += int(begin <= times[chosen] < begin+4000)
        i = stop
    return grouped, raw, len(d)


def main(folder, work):
    synthetic()
    arrays = json.loads((SLOW / "array.json").read_text())
    with (work / "native.csv").open() as fp:
        sec = {(v["recording"], v["case"]): float(v["sector"]) for v in csv.DictReader(fp)}
    with (work / "grid.csv").open() as fp:
        rows = list(csv.DictReader(fp))
    n = bad = peaks = 0
    for r in selected():
        k = r["recording"]
        cal = {key: np.array(x) for key, x in arrays[r["season"]].items()}
        group = [v for v in rows if v["recording"] == k][:3]
        assert [int(v["displacement"]) for v in group] == [0, -2, 2]
        with sf.SoundFile(local(folder, r)) as fp:
            for v in group:
                u = int(v["sample"]) + int(v["displacement"])*F
                fp.seek((u//F-2)*F)
                y, e = power(fp.read(5*F, dtype="float32").T)
                z = 2*F + (u%F)//8*8
                for shift, name in ((-8000, "Shared"), (2000, "Split")):
                    g, a, count = recount(y, e, cal, sec[k, v["case"]], z+shift, z+2000)
                    peaks += count
                    n += 1
                    if (g, a) != (int(v[name.lower()]), int(v["raw"+name])):
                        bad += 1
                        print(k, u, name, g, a, v[name.lower()], v["raw"+name])
    print("settings peaks disagreements", n, peaks, bad)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
