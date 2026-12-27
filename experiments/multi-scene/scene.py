"""Four-channel offline control. S06 v2, Jacobs et al. (2024)."""

import hashlib
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import soundfile as sf

D = Path(__file__).resolve().parent
fs = 288000


def inputs(folder):
    files = {}
    for i, line in enumerate((D / "pcm.sha256").read_text().splitlines(), 1):
        digest, name = line.split()
        paths = [
            v
            for v in Path(folder).glob(name + ".*")
            if v.suffix.lower() in (".wav", ".flac")
        ]
        if len(paths) != 1:
            raise ValueError(name)
        h = hashlib.sha256()
        with sf.SoundFile(paths[0]) as a:
            if (a.samplerate, a.channels) != (fs, 5):
                raise ValueError(name)
            for v in a.blocks(fs, dtype="int32"):
                h.update(v.astype("<i4").tobytes())
        if h.hexdigest() != digest:
            raise ValueError(name)
        files[i] = paths[0]
    return files


def scenes(files, run):
    lo = fs // 4
    hi = lo + fs * 10
    quiet = pd.read_csv(D / "quiet.csv").values
    data = pd.read_csv(D / "selection.csv")

    def read(f, b, background=False):
        with sf.SoundFile(files[f]) as a:
            start = int(b) * 10 * fs - lo
            if background:
                start = max(0, min(start, len(a) - hi - lo))
            a.seek(max(0, start))
            raw = a.read(hi + lo + min(0, start), dtype="float32")[:, [2, 0, 3, 4]].T
            if background:
                assert raw.shape == (4, hi + lo)
                return raw
            return np.pad(
                raw, ((0, 0), (max(0, -start), hi + lo - raw.shape[1] - max(0, -start)))
            )

    for index, g in data.groupby("index"):
        f, b = g[["file", "block"]].values[0]
        bf, bb = quiet[(index + run * 7) % len(quiet)]
        raw = read(f, b)
        bg = read(bf, bb, True)
        direct = bg.copy()
        reflected = np.zeros_like(bg)
        rep = run % 2
        # Vertical array and two plane boundaries, depths in metres. Assumed geometry.
        zr = np.array([90.0, 30.0, 110.0, 70.0])
        speed = 1500.0
        bottom = 260.0 if rep % 2 == 0 else 310.0

        oracle = []
        strength32 = (0.12, 0.7, 1.0, 0.35)[run % 4]
        for side in range(5):
            rng = np.random.default_rng([3201, run, index, side])
            v = g[g.direction == side % 2]
            k = v["sample"].values + lo
            clips = raw[0, k[:, None] + np.arange(-160, 310)] * np.hanning(470)
            amp = np.max(abs(clips), axis=1)
            level = max(np.median(amp), np.median(abs(bg[0])) * 45)
            tick = rng.uniform(0.02, 0.45)

            heading = rng.uniform(0, 2 * np.pi)
            velocity = rng.uniform(0.7, 2.4) * np.array(
                [np.cos(heading), np.sin(heading), rng.uniform(-0.24, 0.24)]
            )
            # Consume the two legacy position draws to preserve the published generator stream.
            rng.random(2)
            choose = rng.choice(np.argsort(amp)[-5:])
            pulse = clips[choose] / amp[choose]
            start = np.array([rng.uniform(90, 300), 0.0, rng.uniform(110, 235)])
            period = rng.uniform(0.39, 0.64)
            turns = rng.uniform(-0.03, 0.03)
            while tick < 10:
                pos = (
                    start
                    + velocity * tick
                    + np.array([-velocity[1], velocity[0], 0]) * turns * tick**2 / 2
                )
                r2 = pos[0] ** 2 + pos[1] ** 2
                dist = np.sqrt(r2 + (pos[2] - zr) ** 2)
                center = (
                    lo
                    + (tick - np.sqrt(start[0] ** 2 + (start[2] - zr[0]) ** 2) / speed)
                    * fs
                )
                level0 = (
                    level
                    * rng.lognormal(0, 0.35)
                    * np.linalg.norm(start - [0, 0, zr[0]])
                )
                if np.any(dist <= 0):
                    raise ValueError("range")
                paths = [
                    (pos[2], 1.0, direct),
                    (-pos[2], -0.68, reflected),
                    (2 * bottom - pos[2], 0.32, reflected),
                ]
                for z, coef, target in paths:
                    ranges = np.sqrt(r2 + (z - zr) ** 2)
                    if np.any(ranges < dist):
                        raise ValueError("path order")
                    oracle.append(
                        [side, coef, *((center + ranges * fs / speed - lo) / 288)]
                    )
                    for ch, distance in enumerate(ranges):
                        loc = center + distance * fs / speed
                        m = int(loc) - 160
                        if m < 0 or m + 471 > target.shape[1]:
                            continue
                        frac = loc - int(loc)
                        scale = coef * level0 / distance
                        target[ch, m : m + 470] += pulse * (1 - frac) * scale
                        target[ch, m + 1 : m + 471] += pulse * frac * scale
                tick += period * rng.lognormal(0, 0.055)
            yield index, side + 1, direct + strength32 * reflected, np.array(oracle)


if __name__ == "__main__":
    files = inputs(sys.argv[1])
    for run in range(4):
        total = 0
        for index, n, y, truth in scenes(files, run):
            assert y.shape == (4, 3024000) and np.isfinite(y).all()
            total += int((truth[:, 1] == 1).sum())
        print(run, total)
