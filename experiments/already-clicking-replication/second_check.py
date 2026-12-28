"""Independent raw-audio beamformer verification on 20 sampled beginnings per recorder.

Uses the independent geometric and beamformer formulation of experiments/turn-to-starter/second/second.py
(float64 filtering, np.convolve moving average, cross-product tangent plane, O(n) DP with prefix max)
adapted only for RECORDER parameter.

Usage (from repository root):
    python3 experiments/already-clicking-replication/second_check.py BLE2019-705 "$WORK/BLE2019-705.json" "$WORK/audio/BLE2019-705" experiments/already-clicking-replication/results/BLE2019-705
"""
import csv
import gzip
import json
import pathlib
import sys

import numpy as np
from numba import njit
from scipy.signal import sosfiltfilt

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "experiments" / "whale-minutes"), str(ROOT / "experiments" / "adeon")]
import listen
from lander import C, SOS, VERT

FS = 16000


def unit(bearing, height):
    b, h = np.radians(bearing), np.radians(height)
    return np.stack([np.cos(h) * np.cos(b), np.cos(h) * np.sin(b), np.sin(h)], -1)


def to_arms(v, stamp, recorder):
    up = listen.array(recorder, stamp)["up"]
    a = np.cross(up, [1.0, 0.0, 0.0])
    a /= np.linalg.norm(a)
    b = np.cross(up, a)
    return v[1] * a - v[0] * b + v[2] * up


def delays(v_arms, stamp, recorder):
    return -VERT @ np.linalg.solve(listen.array(recorder, stamp)["T"], v_arms) / C


@njit(cache=True)
def _peaks(F, rest, floor, gap):
    out = []
    for i in range(1, len(F) - 1):
        if F[i] > 2.5 and F[i] >= F[i - 1] and F[i] > F[i + 1]:
            if out and i - out[-1] < gap:
                if F[i] > F[out[-1]]:
                    out[-1] = i
            else:
                out.append(i)
    return np.array([i for i in out if rest[i] < 2.5 * floor[i]], dtype=np.int64)


@njit(cache=True)
def _train(t, w, p):
    n = len(t)
    best, back, top, top_at = np.zeros(n), np.full(n, -1), np.zeros(n), np.zeros(n, np.int64)
    far = 0
    for j in range(n):
        while t[j] - t[far] > 0.3 * p:
            far += 1
        b, a = 0.0, -1
        if far > 0 and top[far - 1] - 3.0 > b:
            b, a = top[far - 1] - 3.0, top_at[far - 1]
        for i in range(far - 1, -1, -1):
            d = t[j] - t[i]
            if d > 3.6 * p:
                break
            pay = 3.0
            for m in range(1, 4):
                pay = min(pay, 0.5 * (np.log(d / (m * p)) / 0.2) ** 2 + 0.7 * (m - 1))
            if best[i] - pay > b:
                b, a = best[i] - pay, i
        best[j], back[j] = w[j] + b, a
        if j == 0 or best[j] > top[j - 1]:
            top[j], top_at[j] = best[j], j
        else:
            top[j], top_at[j] = top[j - 1], top_at[j - 1]
    j = top_at[n - 1]
    score, row = best[j], []
    while j >= 0:
        row.append(j)
        j = back[j]
    return np.array(row[::-1]), score


def score_independent(npy_path, bearing, height, pace, stamp, recorder):
    y = sosfiltfilt(SOS, np.load(npy_path).astype(float), axis=1)[:, FS:]
    v_arms = to_arms(unit(bearing, height), stamp, recorder)
    spec = np.fft.rfft(y, axis=1)
    f_all = np.fft.rfftfreq(y.shape[1], 1 / FS)
    tau = delays(v_arms, stamp, recorder)
    moved = np.fft.irfft(spec * np.exp(2j * np.pi * f_all * tau[:, None]), y.shape[1], axis=1)
    box = np.ones(20) / 20.0
    total = np.convolve((moved**2).sum(0), box, "same")
    beam = np.convolve(moved.sum(0) ** 2 / 4.0, box, "same")
    rest = np.maximum(total - beam, 0.0) / 3.0
    full = len(rest) // FS
    floors = np.median(rest[: full * FS].reshape(full, FS)[:, ::8], 1)
    floor = floors[np.minimum(np.arange(len(rest)) // FS, full - 1)]
    F = beam / np.maximum(np.maximum(rest, floor), 1e-30)
    k = _peaks(F[: 51 * FS], rest[: 51 * FS], floor[: 51 * FS], 320)
    k = k[(k >= FS) & (floor[k] > 1e-16)]
    if len(k) < 3:
        return 0.0, 0.0
    w = np.minimum(2.2 * np.log(F[k]) - 4.0, 4.0)
    row, score = _train(k / FS, w, pace)
    ks = k[row]
    ks = ks[(ks >= 24) & (ks + 40 <= y.shape[1])]
    s = np.fft.rfft(y[:, ks[:, None] + np.arange(-24, 40)] * np.hanning(64), 128, axis=2)
    f = np.fft.rfftfreq(128, 1 / FS)
    keep = (f >= 1900) & (f <= 7700)
    s, f = s[:, :, keep], f[keep]
    s = s / np.sqrt((np.abs(s) ** 2).sum((0, 2)))[None, :, None]
    cross = np.einsum("ikf,jkf->ijf", s, s.conj())
    side = np.cross([0.0, 0.0, 1.0] if abs(v_arms[2]) < 0.9 else [1.0, 0.0, 0.0], v_arms)
    side /= np.linalg.norm(side)
    above = np.cross(v_arms, side)
    grid = np.arange(-16, 17, 1.0)
    a, b = np.meshgrid(np.tan(np.radians(grid)), np.tan(np.radians(grid)))
    a, b = a.ravel(), b.ravel()
    r = np.hypot(np.degrees(np.arctan(a)), np.degrees(np.arctan(b)))
    m = r <= 16.0
    U = v_arms + a[m, None] * side + b[m, None] * above
    U /= np.linalg.norm(U, axis=1)[:, None]
    D = -(np.linalg.solve(listen.array(recorder, stamp)["T"], U.T).T @ VERT.T) / C
    P = np.exp(2j * np.pi * f[None, None] * D[:, :, None])
    off = float(r[m][int(np.einsum("uaf,ubf,abf->u", P, P.conj(), cross, optimize=True).real.argmax())])
    return round(float(score), 2), round(off, 1)


def main():
    recorder, list_json, audio_dir, res_dir = sys.argv[1:5]
    L = json.load(open(list_json))
    b_map = {(b["recording"], round(float(b["begin"]), 2)): b for b in L["beginnings"]}
    with gzip.open(pathlib.Path(res_dir) / "beginnings.csv.gz", "rt") as f:
        R = [r for r in csv.DictReader(f) if r["turned"] == "0"]
    found = [r for r in R if float(r["score"]) >= 3.6 and float(r["off"]) <= 5.0]
    clean = [r for r in R if not (float(r["score"]) >= 3.6 and float(r["off"]) <= 5.0)]
    rng = np.random.default_rng(20261228)
    sample = [found[i] for i in rng.choice(len(found), min(10, len(found)), replace=False)] + [
        clean[i] for i in rng.choice(len(clean), min(10, len(clean)), replace=False)
    ]
    agree = 0
    max_ds, max_do = 0.0, 0.0
    lines = []
    for r in sample:
        k = (r["recording"], round(float(r["begin"]), 2))
        b = b_map[k]
        npy = pathlib.Path(audio_dir) / f"b-{r['recording']}-{b['begin']:.2f}.npy"
        s2, o2 = score_independent(npy, b["bearing"], b["height"], b["pace"], r["recording"], recorder)
        s1, o1 = float(r["score"]), float(r["off"])
        h1 = s1 >= 3.6 and o1 <= 5.0
        h2 = s2 >= 3.6 and o2 <= 5.0
        agree += int(h1 == h2)
        max_ds = max(max_ds, abs(s1 - s2))
        max_do = max(max_do, abs(o1 - o2))
        lines.append(f"{r['recording']} {b['begin']:6.2f}  primary=({s1:5.2f}, {o1:4.1f}, {int(h1)})  second=({s2:5.2f}, {o2:4.1f}, {int(h2)})  match={h1==h2}")
    header = f"Independent raw-audio check ({recorder}, n={len(sample)}): decision agreement {agree}/{len(sample)}, max |dscore|={max_ds:.2f}, max |doff|={max_do:.1f} deg"
    out = "\n".join([header, *lines])
    (pathlib.Path(res_dir) / "second_check.txt").write_text(out + "\n")
    print(out)


if __name__ == "__main__":
    main()
