"""Reproduce the published trains before changing any detector setting."""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import HERE, SLOW, TRAIN, cases, local, selected
sys.path[:0] = [str(HERE.parent / "slow-inserts"), str(TRAIN)]
import detector as D
import beat
from detector import FS, lander

HEAD = "week season recording case sector first last interior observed filled edge close kept error_A_ms error_B_ms".split()


@lru_cache(None)
def tables(season):
    cal = json.loads((SLOW / "array.json").read_text())[season]
    return ({k: np.array(v) for k, v in cal.items()}, beat.listing(season), cases(season))


def sound(folder, r):
    raw, rate = sf.read(local(folder, r), dtype="float32", always_2d=True)
    assert rate == FS and raw.shape[1] == 4
    return raw.T


def angles(d, cal):
    a, u = lander.directions(lander.usable(d).astype("f4"), cal, 11.8)
    return a[:, 0].astype(float), lander.azel(u, cal["up"])[0], a[:, 1], a[:, 9]


def original(x, cal):
    old = lander._band, lander._energy, lander._pick
    try:
        lander._band, lander._energy, lander._pick = D.band, D.energy, D.pick
        d, _ = lander.detect(x)
    finally:
        lander._band, lander._energy, lander._pick = old
    return angles(d, cal)


def error(values, printed):
    target = np.array(printed.split(), float)
    if len(target) != len(values):
        return "length"
    return f"{1000*np.max(abs(target-values)):.6f}"


def one(job):
    folder, out, r = job
    k = r["recording"]
    cal, bouts, trains = tables(r["season"])
    x = sound(folder, r)
    t, az, snr, low = original(x, cal)
    info, positions = [], []
    for c in trains:
        if c["recording"] != k:
            continue
        key = int(c["case"])
        v, b = bouts[k][key]
        assert round(b, 1) == float(c["listener"]) and round(v["bearing"], 1) == float(c["caller"])
        a = beat.calls(t, az, snr, low, v)
        filled = beat.fill(a, v["gap"])
        h = beat.hunting(t, az, snr, b)
        h = h[(h > filled[0]-8) & (h < filled[-1]+8)]
        pts = np.rint(a*FS).astype(int)
        edge = close = kept = 0
        for prev, s, after in zip(pts, pts[1:], pts[2:]):
            if min(s, x.shape[1]-s) < 5*FS:
                edge += 1
            elif min(s-prev, after-s) < 3.5*FS:
                close += 1
            else:
                positions.append([key, b, s])
                kept += 1
        info.append([r["week"], r["season"], k, key, b, pts[0], pts[-1], len(filled)-2,
                     len(pts)-2, len(filled)-len(pts), edge, close, kept,
                     error(filled, c["slow_clicks"]), error(h, c["hunting_clicks"])])
    assert len(info) == r["cases"]
    np.savez(out / (k+".npz"), t=t, az=az, snr=snr, positions=np.array(positions).reshape(-1, 3))
    return info


if __name__ == "__main__":
    folder, out = map(Path, sys.argv[1:3])
    out.mkdir(exist_ok=True)
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(HEAD)
    with ProcessPoolExecutor(int(sys.argv[3])) as pool:
        for lines in pool.map(one, [(folder, out, r) for r in selected()]):
            w.writerows(lines)
            sys.stdout.flush()
