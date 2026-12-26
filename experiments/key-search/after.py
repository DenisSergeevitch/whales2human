"""Checks chosen after seeing result.txt. They cannot change its verdict.

1. shared: without any catalog key, do two buoys hold the same second-7 sound
   at the delays expected from the speaker? Silence would also give "no key".
2. moved: did a catalog signal play at another moment of the broadcast?
"""

import sys
from itertools import combinations
from pathlib import Path

import h5py
import numpy as np
from scipy.fft import irfft, next_fast_len, rfft
from scipy.signal import sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import search as s

N = s.c.scan.N
SPAN = 800  # two independent +/-400 tick arrival errors


def normalized(v, y):
    """Absolute normalized correlation of rows v at every complete lag of y."""
    size = next_fast_len(len(y), real=True)
    v = v / np.linalg.norm(v, axis=1)[:, None]
    spectrum = rfft(v, n=size, workers=-1).conj() * rfft(y, n=size)
    raw = irfft(spectrum, n=size, workers=-1)
    total = np.r_[0.0, np.cumsum(y * y)]
    power = np.maximum(total[N:] - total[:-N], 1e-30)
    return np.abs(raw[:, : len(y) - N + 1]) / np.sqrt(power)


def pair(xs, ys, dx, dy, sham):
    """Best source sensor, then the usual 3-of-4 sensors in both windows."""
    rows, lags = [], []
    for a in s.c.scan.START:
        v = np.stack([x[a + dx : a + dx + N] for x in xs])
        at = a + dy + sham - SPAN
        z = np.stack([normalized(v, y[at : at + N + 2 * SPAN]) for y in ys])
        rows.append(z.max(axis=2))
        lags.append(z.argmax(axis=2) - SPAN)
    best = np.sort(np.array(rows), axis=1)[:, 1].min(axis=0)
    k = int(best.argmax())
    return best[k], int(np.median(np.array(lags)[:, :, k]))


def load(root):
    held = {}
    for j, b in s.views():
        (dist,) = np.fromfile(root / "seven27" / f"{j}{b}.f64", "<f8")
        ys = [s.c.wave(root / "seven27" / f"{j}{b}-{i}.f32") for i in range(4)]
        held[j, b] = ys, round(dist * s.RATE / 1450)
    return held


def shared(held):
    print("start pair score lag_error shifted_score")
    for j in s.STARTS:
        for a, b in combinations(s.BUOYS, 2):
            (xs, dx), (ys, dy) = held[j, a], held[j, b]
            real, lag = pair(xs, ys, dx, dy, 0)
            late, _ = pair(xs, ys, dx, dy, s.SHAM)
            print(j, a + b, f"{real:.6f}", lag, f"{late:.6f}", flush=True)
    print("same sound at two starts, same buoy")
    for i, j in combinations(s.STARTS, 2):
        got = [
            pair(held[i, b][0], held[j, b][0], held[i, b][1], held[j, b][1], 0)[0]
            for b in s.BUOYS
        ]
        print(i, j, *(f"{x:.6f}" for x in got))


def moved(root, source):
    """All 180 second-7 references against -5..+26 s on each buoy."""
    waves = s.c.waves(root, 7)
    lib = [waves[:, a : a + N] for a in s.c.scan.START]
    gap = s.c.scan.START[1] - s.c.scan.START[0]
    print("start buoy best_key:score second_of_reference_start keys_at_0.15")
    with h5py.File(source, "r") as f:
        for j, b in s.views():
            start = s.STARTS[j]
            rec = f["recorders"]["Rec-" + b]
            ys = []
            for k in s.c.cuts.PHONES[:3]:
                ch = rec["channels/Tetra-" + k]
                raw = ch[(start - 5) * s.RATE : (start + 26) * s.RATE]
                ys.append(sosfiltfilt(s.c.scan.SOS, raw.astype(float)))
            best = np.zeros(180)
            where = np.zeros(180, dtype=int)
            for low in range(0, 180, 12):
                part = slice(low, low + 12)
                score = None
                for y in ys:
                    one = normalized(lib[0][part], y)
                    two = normalized(lib[1][part], y)
                    both = np.minimum(one[:, :-gap], two[:, gap:])
                    # Sensors are at most a few hundred ticks apart.
                    n = both.shape[1] // 800
                    block = both[:, : n * 800].reshape(len(both), n, 800).max(axis=2)
                    wide = np.maximum(block[:, :-1], block[:, 1:])
                    score = wide if score is None else np.minimum(score, wide)
                best[part] = score.max(axis=1)
                where[part] = score.argmax(axis=1)
            k = int(best.argmax())
            begin = where[k] * 800 / s.RATE - 5 - s.c.scan.START[0] / s.RATE
            print(
                j,
                b,
                f"{k}:{best[k]:.6f}",
                f"{begin:.2f}",
                np.flatnonzero(best >= 0.15).tolist(),
                flush=True,
            )


if __name__ == "__main__":
    base = Path(sys.argv[1])
    s.c.catalog(base)
    s.c.require(
        s.manifest(base / "seven27") == (s.HERE / "seven27.sha256").read_text(),
        "pressure digests",
    )
    shared(load(base))
    if len(sys.argv) == 3:
        moved(base, Path(sys.argv[2]))
