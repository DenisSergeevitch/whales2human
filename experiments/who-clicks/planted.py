"""planted.py META.yaml: made-up males with a known voice and place go through voices.py. Are voice and direction found again, also if the clocks are wrong?"""
import sys
import tempfile
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).parent))
from voices import NAMES, SOUND, rows, stamp, when                       # noqa: E402

NAME, FS, rng = "2023-12-20--20-00-00.flac", 100000, np.random.default_rng(1)
Y = yaml.safe_load(open(sys.argv[1]))["hydrophones"]
P = np.array([[Y[h]["position"][k] for k in ("x_m", "y_m", "z_m")] for h in NAMES])
MALES = [((2500, 3000, -150), 6.60, 1.0), ((9000, 3500, -200), 7.20, 1.2), ((5000, -6000, -100), 7.75, .9)]   # place in m, voice in ms, s between clicks


def pulse(t):
    return np.where(t >= 0, np.exp(-t / 1.5e-4) * np.sin(2 * np.pi * 5000 * t), 0)


def cut(voice, echo):
    """One click: five pulses that fade by a random amount, an echo from the surface that comes echo ms later, noise"""
    t, x = np.arange(1600) / FS - .002, np.zeros(1600)
    for late, loud in ((0, 1), (echo, -rng.uniform(.2, .7))):
        for k, a in enumerate(np.cumprod(np.r_[1, rng.uniform(.3, .9, 4)])):
            x += loud * a * pulse(t - (late + k * voice + (rng.normal(0, .02) if k else 0)) * 1e-3)
    x += rng.normal(0, .04, 1600)
    return np.round((x - x.mean()) / abs(x - x.mean()).max() * 32000).astype(np.int16)


for title, wrong in (("Exact clocks", np.zeros(7)), ("Clocks wrong by up to 10 ms, as on development nights", np.array([0, 4, 10, -6, 0, -5, 6]) * 1e-3)):
    print(title)
    T, W = [[] for _ in NAMES], [[] for _ in NAMES]
    for (x, voice, gap) in MALES:
        for s in np.cumsum(rng.normal(gap, .08 * gap, int(600 / gap))) + rng.uniform(0, gap):
            for c in range(7):
                if rng.random() < .85:
                    T[c].append(s + np.linalg.norm(np.subtract(x, P[c])) / SOUND + wrong[c])
                    W[c].append(cut(voice, (np.linalg.norm(np.subtract(x, P[c] * [1, 1, -1])) - np.linalg.norm(np.subtract(x, P[c]))) / SOUND * 1e3))
    for c in range(7):                                                       # clicks of nobody
        for s in rng.uniform(0, 600, 1500):
            T[c].append(s)
            W[c].append(None)

    d = {"seconds": 600.0, "sha256": ""}
    for c, h in enumerate(NAMES):
        m, u0 = Y[h]["time_mapping"], when(NAME) + 300
        u, s = (np.array([stamp(x) for x in m[k]]) for k in ("measurement_utc_times", "measurement_sampling_times"))
        zero = stamp(m["reference_time"])
        late = np.interp(u0, u, u - zero - np.polyval(m["polynomial_coefficients"], s - zero))
        o = np.argsort(T[c])
        strong = [k for k, i in enumerate(o) if W[c][i] is not None]
        d |= {f"t{c}": np.array(T[c])[o] - late, f"a{c}": np.zeros((len(o), 3), np.float32), f"k{c}": np.array(strong, np.int32), f"w{c}": np.array([W[c][o[k]] for k in strong], np.int16)}
    with tempfile.TemporaryDirectory() as t:
        np.savez(Path(t) / f"{NAME[:20]}.npz", **d)
        R = rows(NAME, t, sys.argv[1])

    for tri, site in (([0, 1, 2], "A"), ([4, 5, 6], "B")):
        mid = P[tri].mean(0)
        for x, voice, _ in MALES:
            way = np.degrees(np.arctan2(x[0] - mid[0], x[1] - mid[1])) % 360
            r = [q for q in R if q[1] == site and abs((q[6] - way + 180) % 360 - 180) < (12 if any(wrong) else 3)]
            got = np.array([(q[4], q[6]) for q in r if q[5] >= 2])
            print(f"  group {site}, male at {way:.0f} degrees with {voice:.2f} ms: found in {len(r)} of 10 minutes, clear voice in {len(got)}, {np.median(got[:, 0]):.2f} ms, {np.median(got[:, 1]):.0f} degrees")
            assert len(r) >= 7 and abs(np.median(got[:, 0]) - voice) < .05
        print(f"  group {site}: {sum(q[1] == site for q in R)} trains in all, 30 planted")
