"""Is a loud whale near? The first six seconds of a recording tell. Reads the first 300 kB of each recording in recordings.csv and measures how far its fifth loudest click stands above the background.
Usage: python3 first_seconds.py OUT.csv [every n-th]     (needs ffmpeg; 1.3 GB for all, a quarter of an hour)"""
import csv
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from fetch import SITE, URL
from four import HERE
from reader import rows


def level(r):
    """All four hydrophones together, 2.5 to 7.8 kHz, loudest millisecond, at least 50 ms between two clicks, against the median of the six seconds, in dB."""
    ask = urllib.request.Request(URL.format(SITE[r["station"]], r["recording"].split(".")[0].lower(), r["recording"]), headers={"Range": "bytes=0-299999"})
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", "-", "-f", "f32le", "-acodec", "pcm_f32le", "-"], input=urllib.request.urlopen(ask, timeout=60).read(), capture_output=True).stdout
    x = np.frombuffer(raw, "<f4")
    x = x[:len(x) // 4 * 4].reshape(-1, 4).T
    n = x.shape[1] // 2 * 2
    f = np.fft.rfftfreq(n, 1 / 16000)
    gain = 1 / np.sqrt(1 + (2500 / np.maximum(f, 1e-6)) ** 8) / np.sqrt(1 + (f / 7800) ** 8)
    e = np.convolve((np.fft.irfft(np.fft.rfft(x[:, :n]) * gain, n) ** 2).sum(0), np.ones(16) / 16, "same")
    middle = np.median(e)
    for _ in range(5):
        i = int(np.argmax(e))
        top = e[i]
        e[max(0, i - 800):i + 800] = 0
    return round(float(10 * np.log10(top / middle)), 1)


if __name__ == "__main__":
    R = rows(HERE / "recordings.csv")[::int(sys.argv[2]) if len(sys.argv) > 2 else 1]
    with ThreadPoolExecutor(8) as p:
        got = list(p.map(level, R))
    with open(sys.argv[1], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["recording", "fifth_click_db"])
        w.writerows((r["recording"], v) for r, v in zip(R, got))
    d = np.abs(np.array([float(r["fifth_click_db"]) for r in R]) - got)
    print(f"{len(R)} recordings, largest difference to recordings.csv {d.max():.1f} dB")
