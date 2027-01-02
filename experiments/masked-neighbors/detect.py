"""Verify one local recording against every exported detection in that file."""

from collections import Counter
import csv, hashlib, subprocess, sys
from pathlib import Path
import numpy as np
from scipy import signal, ndimage
from scipy.io.wavfile import read

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT.parent)]
from bottom import detect_bottom

fs = 256000


def lag(ref, y, k, bound):
    z = y[k - 100 - bound : k + 180 + bound]
    power = np.r_[0, np.cumsum(z * z)]
    e = power[280:] - power[:-280]
    c = np.correlate(z, ref) / np.sqrt(np.maximum(1e-20, e * (ref @ ref)))
    j = c.argmax()
    return j - bound, c[j]


def mauritius(f):
    rows = []
    rate, x = read(f, mmap=True)
    assert rate == fs and x.shape == (24714720, 5)
    y = [
        signal.sosfilt(
            signal.butter(4, [5000, 45000], fs=fs, btype="bandpass", output="sos"),
            x[:, ch],
        )
        * gain
        for ch, gain in [(0, 1), (1, 1), (4, -3)]
    ]
    amp = np.sqrt(np.maximum(ndimage.uniform_filter1d(y[0] ** 2, 48), 0))
    floor = np.median(amp[: 96 * fs].reshape(-1, fs // 2), axis=1)
    peaks = signal.find_peaks(
        amp,
        distance=round(0.025 * fs),
        height=np.repeat(np.r_[floor, floor[-1], floor[-1]], fs // 2)[: len(amp)] * 6,
    )[0]
    for k in peaks:
        if k < 600 or k > len(amp) - 600:
            continue
        ref = y[0][k - 100 : k + 180]
        a, u = lag(ref, y[1], k, 90)
        b, v = lag(ref, y[2], k, 80)
        c, w = lag(y[1][k + a - 100 : k + a + 180], y[2], k + a, 80)
        if min(u, v, w) < 0.50 or abs(b - a - c) > 3:
            continue
        side = a * 1500 / fs / 0.513
        tilt = (0.5 * a - b) * 1500 / fs / np.hypot(0.215, 0.3029)
        if side**2 + tilt**2 > 1.02:
            continue
        rows.append(k / fs)
    return np.asarray(rows)


def mono(path, src):
    if src in ("TW", "ADEON", "tags"):
        opts = {
            "tags": [],
            "TW": ["-af", "pan=mono|c0=c0", "-ar", "60000"],
            "ADEON": ["-ar", "60000"],
        }
        raw = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-xerror",
                "-i",
                str(path),
                *opts[src],
                "-f",
                "f32le",
                "-",
            ]
        )
        rate, x = 60000, np.frombuffer(raw, "<f4")
    else:
        rate, x = read(path)
        if x.ndim == 2:
            x = x[:, 0]
        if src == "CETI":
            x = x.astype(float)
        else:
            x = x / (2.0 ** (8 * x.dtype.itemsize - 1) if x.dtype.kind == "i" else 1.0)
    remote = src == "CETI"
    band = [3000, 24000] if remote else [2000, min(0.45 * rate, 25000)]
    y = signal.sosfiltfilt(
        signal.butter(3, band, fs=rate, btype="band", output="sos"), x
    )
    env = np.sqrt(
        np.maximum(0, ndimage.uniform_filter1d(y * y, max(2, round(rate * 0.00005))))
    )
    k = round(rate / 1000)
    ref = ndimage.median_filter(
        env[: len(env) // k * k].reshape(-1, k).max(1), 501 if remote else 1001
    )
    p = signal.find_peaks(env, distance=round(rate * 0.04))[0]
    left, right = (
        (2200, 2200)
        if remote
        else (1700, 800)
        if src == "tags"
        else (0.03 * rate, 0.03 * rate)
    )
    p = p[(p > left) & (p < len(y) - right)]
    return p[env[p] >= 8 * np.maximum(1 if remote else 1 / 32768, ref[p // k])] / rate


def audit(src, path):
    with (ROOT / "inputs.csv").open() as f:
        entry = next(
            r
            for r in csv.DictReader(f)
            if r["source"] == src and r["file"] == path.name
        )
    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == entry["sha256"]
    with (ROOT / ("bottom.csv" if src == "WS" else "detections.csv")).open() as f:
        expected = {
            (r["array"], int(r["minute_s"])): np.fromstring(r["peaks_s"], sep=" ")
            if r["peaks_s"]
            else np.array([])
            for r in csv.DictReader(f)
            if r["source"] == src and r["file"] == path.name
        }
    if src == "WS":
        actual = detect_bottom(path, path.with_name("bottom_hydrophones.yaml"))
    elif src == "DM":
        import vertical

        counts = Counter()
        _, hits, _ = vertical.detect(path, entry["sha256"], counts)
        actual = {
            ("", 0): np.array(
                [p.t / vertical.RATE for p in vertical.disjoint(hits, counts)]
            )
        }
    else:
        actual = {("", 0): mauritius(path) if src == "MU" else mono(path, src)}
    assert actual.keys() == expected.keys()
    for key, v in actual.items():
        np.testing.assert_allclose(np.unique(v), expected[key], atol=1e-8, rtol=0)
    print(path.name, sum(map(len, expected.values())), "peaks verified")


if __name__ == "__main__":
    for name in sys.argv[2:]:
        audit(sys.argv[1], Path(name))
