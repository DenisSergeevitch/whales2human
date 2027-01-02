"""Optional moving point scatterers for a separate larger-group control."""

import numpy as np
import pandas as pd
import soundfile as sf
from scene import D


def school(files, run, gain=1.0):
    model = np.array(
        [
            [0.46, 0.045, -0.32, 0],
            [0.35, 0.052, 0.08, 0.08],
            [0.26, 0.05, -0.27, 0.1],
            [0.36, -0.023, 0.085, 0.06],
            [0.218, 0.008, 0.18, 0],
            [0.072, 0.022, -0.24, 0],
            [-0.09, -0.03, 0.095, 0],
            [-0.34, 0, 0.055, 0],
            [-0.485, 0, 0.08, 0],
        ]
    )
    fs = 288000
    rx = np.array([[0, 0, z] for z in [90, 30, 110, 70]])
    source = pd.read_csv(D / "selection.csv")
    quiet = pd.read_csv(D / "quiet.csv").values
    for trial in range(4):
        index = 4 * run + trial
        bf, bb = quiet[index]
        with sf.SoundFile(files[bf]) as a:
            a.seek(max(0, min(int(bb) * 10 * fs - fs // 4, len(a) - 3024000)))
            bg = a.read(3024000, dtype="float32")[:, [2, 0, 3, 4]].T.copy()
        f, b = source[source["index"] == index][["file", "block"]].values[0]
        raw = sf.read(files[f], start=b * 10 * fs, frames=fs * 10, dtype="float32")[0][
            :, 2
        ]
        k = source[source["index"] == index]["sample"].values
        k = k[(k > 160) & (k < len(raw) - 311)]
        waves = raw[k[:, None] + np.arange(-160, 310)] * np.hanning(470)
        peaks = np.max(abs(waves), axis=1)
        level = max(np.median(peaks), 45 * np.median(abs(bg[0])))
        for n in range(6, 13):
            rng = np.random.default_rng([3401, index, n])
            silent = max(1, round(n * [0.16, 0.33, 0.5, 0.25][trial]))
            active = n - silent
            depth = 270 + 15 * trial
            p = []
            vel = []
            axes = []
            while len(p) < n:
                v = rng.uniform([95, -120, 108], [260, 120, 222])
                phi = rng.uniform(0, 2 * np.pi)
                axis = np.array([np.cos(phi), np.sin(phi), rng.uniform(-0.2, 0.2)])
                axis /= np.linalg.norm(axis)
                speed = axis * rng.uniform(0.6, 2.4)
                if any(
                    np.linalg.norm(v - q + (speed - u) * dt) < 18
                    for q, u in zip(p, vel)
                    for dt in (0, 5, 10)
                ):
                    continue
                p.append(v)
                vel.append(speed)
                axes.append(axis)
            p, vel, axes = map(np.array, (p, vel, axes))
            length = rng.uniform(8, 15, n)
            nodes = (
                p[:, None]
                + axes[:, None] * length[:, None, None] * model[None, :, 0, None]
            )
            nodes[:, :, 2] -= length[:, None] * model[None, :, 1]
            direct = bg.copy()
            body = np.zeros_like(bg)
            truth = []
            times = []
            owners = []
            for side in range(active):
                pick = rng.choice(np.argsort(peaks)[-15:])
                w = waves[pick] / peaks[pick]
                r0 = np.linalg.norm(p[side] - rx[0])
                period = rng.uniform(0.39, 0.64)
                tick = rng.uniform(0.02, period)
                while tick < 10:
                    pos = p[side] + vel[side] * tick
                    amp = level * rng.lognormal(0, 0.35) * r0
                    start = 0.25 + tick - r0 / 1500

                    def emit(target, dist, weights):
                        arrival = start + dist / 1500
                        for path, scales in zip(arrival, weights):
                            for ch, (u, weight) in enumerate(zip(path, scales)):
                                a = u * fs
                                j = int(a) - 160
                                if j < 0 or j + 471 > target.shape[1]:
                                    continue
                                frac = a - int(a)
                                target[ch, j : j + 470] += w * (weight * (1 - frac))
                                target[ch, j + 1 : j + 471] += w * (weight * frac)
                        return (arrival - 0.25) * 1000

                    images = np.tile(pos, (3, 1))
                    images[1:, 2] = [-pos[2], 2 * depth - pos[2]]
                    dist = np.linalg.norm(images[:, None] - rx, axis=2)
                    arr = emit(
                        direct, dist, amp * np.array([1, -0.68, 0.32])[:, None] / dist
                    )
                    truth.extend(
                        [[side, code, *v] for code, v in zip([1, -0.68, 0.32], arr)]
                    )
                    other = np.arange(n) != side
                    pts = nodes[other] + vel[other, None] * tick
                    leg = np.linalg.norm(pts - pos, axis=2)
                    pts += vel[other, None] * (leg[:, :, None] / 1500)
                    leg = np.linalg.norm(pts - pos, axis=2)
                    back = np.linalg.norm(pts[:, :, None] - rx, axis=3)
                    weights = amp * model[None, :, 2, None] / (leg[:, :, None] * back)
                    path = leg[:, :, None] + back + model[None, :, 3, None]
                    u = emit(body, path.reshape(-1, 4), weights.reshape(-1, 4))
                    times.append(u)
                    owners.extend(np.repeat(np.arange(n)[other], len(model)))
                    tick += period * rng.lognormal(0, 0.055)
            truth = np.array(truth)
            scatter = np.vstack(times)
            owners = np.array(owners)
            yield index, n, active, direct + body * gain, truth, scatter, owners
