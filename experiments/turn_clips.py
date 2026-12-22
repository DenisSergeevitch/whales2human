"""S07 part of turn_sources.py. Two tests use timing only before looking inside clicks."""
from collections import Counter, defaultdict
from hashlib import sha256
from statistics import median

import numpy as np
from scipy.io.wavfile import read
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, hilbert, sosfiltfilt

FS = 120000
BLOCK = "f5b5f3115fc07a30258fc2db369a1ea259a2339a428027b56fe818906e241348"
PAIR = "a4d0d8b898e7eae54c4ea1cdae9d1c32f2e5ace78e3c9791ff4fbfb9399094e6"


def arrival(power, floor, marks):
    windows = power[marks[:, None] + np.arange(-240, 241)]
    if windows.max(axis=1).min() < floor:
        return None
    offsets = windows.argmax(axis=1) - 240
    if np.ptp(offsets) <= 120:
        return marks + offsets


def retrieve(paths, raw):
    durations = defaultdict(list)
    for k, r in raw.items():
        durations[round(FS * float(r["Duration"])) + FS].append(k)
    tally = Counter()
    hits = []
    stage = defaultdict(int)
    for n, path in paths.items():
        rate, x = read(path)
        if rate != FS or x.shape[1] != 2 or x.dtype != np.int16:
            raise ValueError(f"Unexpected WAV format {n}")
        sig = sosfiltfilt(butter(3, (2000, 30000), "bandpass", fs=FS, output="sos"), x, axis=0)
        power = uniform_filter1d((sig**2).sum(axis=1), 24)
        floor = 100 * np.median(power)
        for k in (q for b in (-1, 0, 1) for q in durations[len(x) + b]):
            stage[k] = 1
            r = raw[k]
            gaps = [float(r.get(f"ICI{i}") or 0) for i in range(1, int(r["nClicks"]))]
            if len(gaps) < 3 or min(gaps) < 0.015:
                tally["short"] += 1
                continue
            stamps = 60000 + np.rint(FS * np.cumsum([0, *gaps])).astype(int)
            reverse = stamps[-1] + stamps[0] - stamps[::-1]
            rotated = stamps[0] + np.cumsum(np.r_[0, np.roll(np.diff(stamps), -1)])
            trials = [arrival(power, floor, p) for p in (stamps, reverse, rotated)]
            key = tuple(t is not None for t in trials)
            tally[key] += 1
            stage[k] = 3 if key[0] else 2
            if key == (True, False, False) and n != 1301:
                hits.append((k, n, stamps[:3], trials[0][:3]))
    rs, ns = (Counter(t[i] for t in hits) for i in (0, 1))
    found = {k: (n, s, w) for k, n, s, w in hits if rs[k] == ns[n] == 1}
    print(
        "S07 timing (real, reverse, rotate)",
        dict(tally),
        "unique",
        len(found),
        dict(Counter(raw[k]["Tag"] for k in found)),
    )
    for k in found:
        stage[k] = 4
    return found, stage


def delay(sig, t):
    # Positive means the feature appears later in the second channel.
    a = sig[t - 36 : t + 36, 0]
    b = np.lib.stride_tricks.sliding_window_view(sig[t - 46 : t + 46, 1], 72)
    r = (b @ a) / (np.linalg.norm(b, axis=1) * np.linalg.norm(a))
    i = r.argmax()
    return int(i) - 10, r[i]


def opening(path, marks, peaks, detail):
    _, x = read(path)
    sig = sosfiltfilt(butter(3, (2000, 30000), "bandpass", fs=FS, output="sos"), x, axis=0)
    lag, r = zip(*(delay(sig, t) for t in peaks))
    trusted = lag if min(r) >= 0.7 and max(map(abs, lag)) < 10 and np.ptp(lag) <= 2 else None
    y = sosfiltfilt(butter(2, 3000, "highpass", fs=FS, output="sos"), x, axis=0)
    env = abs(hilbert(y, axis=0))
    channels = []
    for i, g in enumerate(env.T):
        picks = []
        for t in marks:
            q = t - 360 + g[t - 360 : t + 361].argmax()
            picks.append([a + int(g[q + a : q + b + 1].argmax()) for a, b in [(120, 960), (240, 600)]])
            if detail:
                click, noise = y[q - 24 : q + 96, i], y[q - 600 : q - 240, i]
                snr = 10 * np.log10(np.mean(click**2) / np.mean(noise**2))
                peak = 20 * np.log10(abs(x[q - 1800 : q + 1800, i].astype(float)).max() / 32768)
                print(
                    "peak", path.stem, i + 1, t, "samples", *picks[-1], "dB", round(snr, 1), round(peak, 1)
                )
        channels.append([median(c) for c in zip(*picks)])
    return np.array(channels), trusted


def measure(root, raw, events, agreement, example=False):
    numbers = (1411, 1412) if example else range(1204, 1423)
    paths = {n: root / "S07" / f"{n}.wav" for n in numbers}
    digest = sha256(b"".join(sha256(path.read_bytes()).digest() for path in paths.values()))
    if digest.hexdigest() != (PAIR if example else BLOCK):
        raise ValueError("Check S07 files against the pinned revision")
    found, stage = retrieve(paths, raw)
    if events:
        gate = Counter((min(stage[e.current.row], stage[e.previous.row]), e.cue > 0.20) for e in events)
        print("clip gates (0 no match, 1 short, 2 weak, 3 ambiguous, 4 pass) by large", dict(gate))
    pairs = [
        (e.current.row, e.previous.row, e.cue)
        for e in events
        if e.current.row in found and e.previous.row in found
    ]
    if example:

        def pulse(k):
            return median(float(raw[k][f"IPI{j}"]) for j in (1, 2, 3))

        print("S19A change, uncapped ms", round(abs(pulse(201) - pulse(200)), 7))
        pairs = [(201, 200, min(0.5, round(abs(pulse(201) - pulse(200)), 7)))]
    used = sorted({k for i, j, _ in pairs for k in (i, j)})
    readings = {}
    for k in used:
        n, s, w = found[k]
        readings[k] = opening(paths[n], s, w, k in (200, 201))
    print("clip pairs", len(pairs), "distinct calls", len(used))
    values = [{}, {}]
    for col, name in enumerate(("1–8", "2–5")):
        data, stereo = [], []
        for i, j, c in pairs:
            (a, u), (b, v) = readings[i], readings[j]
            # Each channel gives an integer delay in samples. Convert at 120 samples/ms.
            z = abs(int(a[:, col].sum() - b[:, col].sum())) / 240
            sides = abs(a[:, col] - b[:, col]) / 120
            shifts = (abs(median(u) - median(v)), abs(u[0] - u[2]), abs(v[0] - v[2])) if u and v else None
            print(
                "clip",
                name,
                i,
                j,
                found[i][0],
                found[j][0],
                "S19A capped",
                c,
                "envelope",
                z,
                *sides,
                "lags",
                u,
                v,
                shifts,
            )
            values[col][i] = min(0.5, z)
            if not example:
                data.append((raw[i]["REC"], c, min(0.5, z)))
                stereo.append((min(sides) <= 0.2 < max(sides), abs(sides[0] - sides[1])))
        if data:
            print(
                "audio error",
                name,
                *agreement(data),
                "channel flips",
                sum(v[0] for v in stereo),
                "mean difference",
                np.mean([v[1] for v in stereo]),
            )
            for segment in sorted({s for s, _, _ in data}):
                print("omit", name, segment, *agreement([r for r in data if r[0] != segment]))
    return values
