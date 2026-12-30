"""Hear a hunt: python3 hunt.py BLE2018-384_20190208T062618Z_227.34_-52.1 [more names from buzzes.csv]

Fetches the recording from NOAA's public archive (15 to 100 MB), adds up its four hydrophones as the sound of this buzz reaches them, and writes a sound file and a picture into the folder heard/, from 20 s before
the buzz to 15 s after it. One hydrophone alone shows fewer of these buzzes. Loud clicks are cut off, or the buzz could not be heard beside them. Needs numpy, soundfile and matplotlib"""

import csv
import io
import pathlib
import sys
import urllib.request

import matplotlib
import numpy as np
import soundfile

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import mlab  # noqa: E402

FS = 16000


def beam(row, data, before=20, after=15):
    """The sum of the four hydrophones, 2.5 to 7.6 kHz, in units of its noise, and when it begins against the buzz"""
    start, lasts = float(row["second_in_recording"]), float(row["lasts_s"] or 2)
    first = max(int((start - before) * FS), 0)
    x, rate = soundfile.read(io.BytesIO(data), start=first, frames=int((before + lasts + after) * FS), always_2d=True)
    assert rate == FS and x.shape[1] == 4, (rate, x.shape)
    f = np.fft.rfftfreq(len(x), 1 / FS)
    band = 1 / np.sqrt((1 + (2500 / np.maximum(f, 1)) ** 8) * (1 + (f / 7600) ** 8))
    late = np.array([float(row[f"late{k}_us"]) for k in range(1, 5)]) * 1e-6
    y = np.fft.irfft((np.fft.rfft(x.T) * band * np.exp(2j * np.pi * f * late[:, None])).sum(0), len(x))
    return y / (np.median(np.abs(y)) / 0.6745), first / FS - start


def draw(a, y, begins):
    """A spectrogram: how much louder each point is than the middle of its frequency. Each is the mean of 24 ms: a buzz is many faint clicks, and a picture that shows only one of them would lose it"""
    p = mlab.specgram(y, NFFT=128, Fs=FS, noverlap=96)[0]
    p = 10 * np.log10(p[:, : p.shape[1] // 12 * 12].reshape(len(p), -1, 12).mean(2) + 1e-12)
    a.imshow(p - np.median(p, axis=1, keepdims=True), origin="lower", aspect="auto", cmap="magma", vmin=0, vmax=14, extent=(begins, begins + len(y) / FS, 0, FS / 2), interpolation="antialiased")
    a.set(ylim=(2500, 7600), xlabel="seconds from the start of the buzz", ylabel="Hz")


def main(names):
    with open(pathlib.Path(__file__).with_name("buzzes.csv")) as f:
        rows = {r["buzz"]: r for r in csv.DictReader(f)}
    wrong = [n for n in names if n not in rows]
    if wrong:
        sys.exit(f"not in buzzes.csv: {', '.join(wrong)}")
    out = pathlib.Path("heard")
    out.mkdir(exist_ok=True)
    for n in names:
        sound, picture, r = out / f"{n}.wav", out / f"{n}.png", rows[n]
        if sound.exists() or picture.exists():
            print(f"{sound} is there already")
            continue
        with urllib.request.urlopen(r["recording"], timeout=300) as f:
            y, begins = beam(r, f.read())
        soundfile.write(sound, np.clip(y * 0.05, -0.9, 0.9), FS)
        fig, a = plt.subplots(figsize=(14, 4), layout="constrained")
        draw(a, y, begins)
        a.set_title(f"{r['start_utc']}, {r['place']}, {float(r['lasts_s'] or 2):.0f} s. The two readers: {r['reader_one']} and {r['reader_two']}")
        plt.savefig(picture, dpi=100)
        plt.close(fig)
        print(sound, picture)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1].startswith("-") and sys.argv[1][1:2].isalpha():
        sys.exit(__doc__)
    main(sys.argv[1:])
