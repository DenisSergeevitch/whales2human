"""T-3921. Offline pulse injections at the two constructed stationary gaps."""
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from reflection import MID, image, position
from sample import COS8, SLOW, calibration, files, verify
from surface import frames, unit

STARTS = 4096 + 8000*np.arange(128) + (np.arange(128) % 32)/32
TEST = {"20220901T100110Z": (-122, 178, 143), "20240818T130124Z": (-153, 132, 128)}


def probe(noise, shifts, gaps, amp):
    x = noise.copy()
    for centres, delay, size in ((STARTS, shifts[0], amp), (STARTS + gaps, shifts[1], -.8*amp)):
        if size < 0 and not gaps.any():
            continue
        for i, shift in enumerate(delay):
            where = centres[:, None] + shift
            indices = np.floor(where).astype(int) + np.arange(-32, 33)
            t = indices - where
            pulse = size * np.cos(np.pi*t/2) * np.exp(-.5*(t/3.2)**2)
            x[i, indices] += np.where(abs(t) <= 32, pulse, 0.)
    x = (x/1000).astype("f4")
    assert abs(x).max() < 1
    return x


def recover(lander, x, f, T, centre):
    silent, _ = lander.quiet(x)
    if silent:
        return np.empty(0, int), np.empty((0, 3))
    d = lander.usable(lander.detect(x)[0]).astype("f4")
    matrix, a, b = calibration(int(f.day[:4]))
    # Invert the map in sample.calibration to recover the released axes.
    arms = np.linalg.solve(matrix.T, T).T
    raw = np.round(d[:, 2:5].astype(float) @ arms, 3).astype("f4")
    ok = (d[:, 1].round(1) > np.float32(11.8)) & (d[:, 7].round(2) > np.float32(.4))
    w = raw.astype(float) @ matrix
    ok &= abs(np.linalg.norm(w, axis=1)-1) < .12
    h = unit(w[ok])
    az = np.rad2deg(np.arctan2(h @ b, h @ a))
    good = abs((az-centre+180) % 360-180) < 6
    good &= (abs((az[:, None]-f.events[:, 2]+180) % 360-180) > 15).all(1)
    tick = np.rint(d[ok, 0][good].astype(float)*16000).astype(int)
    return tick, h[good]


def tally(tick, h, gaps, name, targets):
    count, found = Counter(), []
    for r, start in enumerate(STARTS):
        a = np.flatnonzero(abs(tick-start) <= 32)
        if len(a) != 1:
            count["extra" if len(a) else "missing"] += 1
            continue
        i = a[0]
        lag = tick-tick[i]
        if name == "single":
            candidates = np.flatnonzero((lag > 0) & (lag < 400) & (h @ h[i] > COS8))
            if not len(candidates):
                count["single"] += 1
                continue
            j = candidates[0]
        else:
            b = np.flatnonzero(abs(tick-start-gaps[r]) <= 32)
            if len(b) != 1:
                count["extra" if len(b) else "missing"] += 1
                continue
            j = b[0]
            if lag[j] >= 400 or h[j] @ h[i] <= COS8:
                count["link"] += 1
                continue
        assert lag[j] >= 128
        found.append(lag[j])
        for k, target in enumerate(targets):
            if lag[j] == target and (name != "vary" or gaps[r] == target):
                count[k] += 1
    rejected = [count[k] for k in ("missing", "extra", "link", "single")]
    assert len(found)+sum(rejected) == len(gaps)
    return (len(found), *rejected, min(found, default="-"), max(found, default="-"),
            found.count(128), count[0], count[1])


def main(folder):
    verify(folder)
    sys.path.insert(0, str(HERE.parent/"adeon"))
    import lander

    print("Date A condition pairs missing extra link_fail single_only min max at128 hit1 hit2")
    print("Target gaps in samples: 20220901 178 143, 20240818 132 128")
    for f in files(folder, Counter()):
        if f.stamp not in TEST:
            continue
        centre, p, q = TEST[f.stamp]
        year = int(f.day[:4])
        T = np.array(json.loads((SLOW/"array.json").read_text())[str(year)]["T"])
        depth, _ = frames(f)
        k, s = (unit(np.array(v)) for v in MID[f.day])
        gap = (p+q)/2
        source = position(k, s, gap/16000, depth)
        u, v, delay, _, _ = image(source, k, depth)
        assert abs(delay*16000-gap) < 1e-7
        shifts = [-16000/1500 * (lander.VERT @ np.linalg.solve(T, ray)) for ray in (u, v)]
        noise = np.random.default_rng(3921 + year).standard_normal((4, 64*16000))
        for amp in (12, 24):
            for name, size in (("single", 0), ("fixed", gap), ("vary", [p, q]),
                               ("d127", 127), ("d128", 128), ("d129", 129)):
                gaps = np.resize(size, len(STARTS))
                x = probe(noise, shifts, gaps, amp)
                tick, h = recover(lander, x, f, T, centre)
                print(f.day, amp, name, *tally(tick, h, gaps, name, (p, q)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
