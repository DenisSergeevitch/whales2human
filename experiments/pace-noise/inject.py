"""Measure recovery of known, independent trains with the #1171 detector."""

import hashlib
import json
import runpy
import sys
import urllib.request
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[1]
DATES = ("2017-07-16", "2017-09-18", "2017-10-28")


def checked(name, sha):
    path = ROOT / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"{name} changed")
    return path


detector = runpy.run_path(
    str(checked("array_codas.py", "e410175582eb2c56515230920f919802656f1e2fa5f701708216fcd93b480f1f"))
)
manifest = checked("beat-clicks.md5", "dc3f61c22729caebf280d5829c0ba186f3821a83dcff2c9241c792a294ce489c")
wires = runpy.run_path(str(ROOT / "beat_clicks.py"))["WIRING"]
fs = detector["FS"]


def background(folder, date, fetch):
    digest, name, _ = [s.split() for s in manifest.read_text().splitlines() if s.endswith(date)][20]
    path = folder / Path(name).name
    if fetch and not path.exists():
        with urllib.request.urlopen(detector["BUCKET"] + name, timeout=180) as response:
            path.write_bytes(response.read())
    if hashlib.md5(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Bad NOAA file: {name}")
    samples = detector["samples"](path)
    rms = np.array([np.sqrt(np.mean(np.square(c, dtype=float))) for c in samples])
    rails = [np.count_nonzero((c == 32767) | (c == -32768)) for c in samples]
    print(date, "RMS", rms.round(1), "rails", list(map(int, rails)), flush=True)
    (a, b), c, _ = wires[date]
    if min(rms) == 0 or np.max(abs(20 * np.log10(rms[[a, b, c]] / np.median(rms)))) > 20:
        raise ValueError("Check phones")
    return np.stack(
        [resample_poly(ch.astype(np.float32), 1, 10).round().clip(-32768, 32767) for ch in samples[[a, b, c]]]
    )


def plant(x, reference, seed, ratio):
    n = np.arange(-40, 41)
    pulse = np.cos(2 * np.pi * 7000 * n / fs) * np.exp(-0.5 * (n / 5) ** 2)
    pulse /= np.sqrt(np.convolve(pulse**2, np.ones(25) / 25, "valid").max())
    trains = []
    for i, k in enumerate([-15, -9, -3, 3, 9, 15]):
        rng = np.random.default_rng(seed + i)
        t, ticks, far = rng.uniform(0.1, 0.7), [], round(k * ratio)
        while t < 59.9:
            p = round(t * fs)
            ticks.append(p)
            wave = pulse * 10 ** ((reference + 11 + rng.normal(0, 2)) / 20)
            for ch, shift in enumerate([0, k, far]):
                x[ch, p + shift + n] += wave
            t += np.clip(rng.normal(0.56, 0.035), 0.4, 0.8)
        trains.append((far / 50, np.array(ticks) / fs))
    return trains


def detect(x, ratio):
    marks, noise = detector["clicks"](x, ((0, 1), 2, ratio))
    return marks[marks[:, 3] < 0.3], noise


def match(marks, delay, times):
    near = marks[abs(marks[:, 2] - delay) <= 0.2]
    hits = abs(times[:, None] - near[:, 0]) <= 0.0006
    return np.where(hits.sum(1) == 1, hits @ near[:, 1], 0.0).round(2)


def generate(folder, fetch=False):
    for d, date in enumerate(DATES):
        x = background(folder, date, fetch)
        ratio = wires[date][-1]
        clean, noise = detect(x, ratio)
        print(date, "noise dB min median max", np.percentile(noise, [0, 50, 100]).round(2))
        for stress in (False, True):
            hits = np.zeros((4, 6), int)
            trials = []
            for r in range(12):
                y = x.copy()
                if stress:
                    for j in (1, 3, 5):
                        y[:, j * 10 * fs : (j + 1) * 10 * fs] *= np.sqrt(2)
                trains = plant(y, np.median(noise), 1171000 + 1000 * d + 10 * r, ratio)
                marks, _ = detect(y, ratio)
                trial = []
                for delay, times in trains:
                    level = match(marks, delay, times)
                    accidental = match(clean, delay, times)
                    for counts, mask in zip(
                        hits, [times > 0, level > 0, level >= 10, accidental > 0], strict=True
                    ):
                        counts += np.bincount((times[mask] // 10).astype(int), minlength=6)
                    trial.append([delay, times.tolist(), level.tolist()])
                trials.append(trial)
            print(date, "stress", stress, "planted/full/strong/accidental", hits.tolist(), flush=True)
            yield date, stress, trials


if __name__ == "__main__":
    data = Path(sys.argv[1])
    data.mkdir(exist_ok=True)
    (data / "recovery.json").write_text(json.dumps(list(generate(data, "--fetch" in sys.argv))))
