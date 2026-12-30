"""Alternative calculations of local peaks and geometry. See raised.md for sources."""

from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy import signal, interpolate
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import raised
from raised_audio import FILES

# Even-length periodic cardinal kernel as in T-4935 wave_check.py.
GRID = np.arange(-144, 145) / 16
D = GRID[:, None] - np.arange(-95, 96)
WEIGHTS = np.sinc(D) * np.cos(np.pi * D / 192) / np.sinc(D / 192)


def check_cuts(audio, base, estimates):
    n = total = 0
    for i, name in enumerate(FILES):
        path = audio / name
        assert sha256(path.read_bytes()).hexdigest() == FILES[name]
        for letter in ("1A", "1B", "3A", "3B"):
            source = base[letter[0]][i]["AB".index(letter[1])]
            key = letter + ("384", "705")[i]
            mark, repick = source["mark"]
            x, fs = sf.read(path, start=mark-3200, stop=mark+3200)
            assert fs == 16000 and x.shape == (6400, 4)
            energy = [sum((x[j, 2] - x[j-1, 2])**2 for j in range(k-4, k+4))
                      for k in range(3168, 3233)]
            offset = energy.index(max(energy)) - 32
            assert repick == mark + offset
            for w, (start, size) in enumerate(((3176, 96), (3152, 96), (3168 + offset, 64))):
                b, a = signal.butter(4, (.3125 if size == 96 else .4, .9), "band")
                window = .5 - .5*np.cos(2*np.pi*np.arange(size)/(size-1))
                p = signal.filtfilt(b, a, x.T)[:, start:start+size] * window
                assert np.max(np.abs(x[start:start+size])) < 1 - 2**-23
                p /= np.sqrt((p*p).sum(axis=1))[:, None]
                for j, (r, s) in enumerate(combinations(range(4), 2)):
                    profile = np.convolve(p[r], p[s, ::-1])
                    scores = (WEIGHTS @ profile if size == 96 else
                              interpolate.make_interp_spline(np.arange(-63, 64), profile)(GRID))
                    if r != 0:
                        assert scores.argmax() - 144 == source["peaks"][w][j-3]
                        continue
                    lag, height, peaks = estimates[key][w][1+j]
                    found = [k-144 for k, h in enumerate(scores)
                             if h >= .4 and h == max(scores[max(k-1, 0):k+2])]
                    assert found == peaks and scores.argmax() - 144 == lag
                    assert abs(max(scores) - height) < 1e-8
                    n += 1
                    total += len(found)
    print("Raised correlation curves and local maxima checked:", n, total)


def check_geometry(base, estimates):
    worst = 0.
    # Inverse rotation of the source, instead of rotating the hydrophones.
    for group in raised.load("worlds").values():
        for w in group["worlds"]:
            rows = raised.curves(estimates, base["instruments"], group["yaw"], w)
            p = np.asarray(w["points"])
            for i, (a, b, h) in enumerate(((.488, .490, .499), (.487, .488, .504))):
                site = base["instruments"][i]
                yaw = np.deg2rad(group["yaw"][i])
                rot = np.array([[np.cos(yaw), -np.sin(yaw), 0],
                                [np.sin(yaw), np.cos(yaw), 0], [0, 0, 1]])
                model = (p - [281*i, 0, 0]) @ rot @ np.asarray(site["matrix"])
                rx = np.array([(0, 0, h), (a, 0, 0), (0, 0, 0), (0, b, 0)])
                r = np.linalg.norm(model[:, None] - rx, axis=2)
                proj = -model @ rx.T / np.linalg.norm(model, axis=1)[:, None]
                for j, label in enumerate(("1A", "1B", "3A", "3B")):
                    wanted = label + str(site["device"])
                    for v in (row for row in rows if row.pulse == wanted):
                        k = int(v.pair[1]) - 1
                        worst = max(worst, abs(v.sphere - (r[j, 0] - r[j, k]) * 16/1.5),
                                    abs(v.plane - (proj[j, 0] - proj[j, k]) * 16/1.5))
    assert worst < 1e-8
    print("Inverse geometry agrees to <1e-8 sample")


if __name__ == "__main__":
    data = raised.load("raised")
    readings = raised.load("readings")
    check_cuts(Path(sys.argv[1]), readings, data)
    check_geometry(readings, data)
