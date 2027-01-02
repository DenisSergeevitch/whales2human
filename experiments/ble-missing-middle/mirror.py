"""T-3326. Can a lower-ranked alignment fit a real mirror? Check the pressure there too."""

import csv
import math
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rays import FS, HEIGHT, TIMES, WIDTH, candidates, mobile, source

C = 1541
SENSORS = np.array([[0, 0, 0], [WIDTH, 0, 0], [WIDTH / 2, HEIGHT, 0]])
ALT = np.array([[47, 0, -47], [-8, -43, -35]])
PRIMARY = np.array([0, 1, 4])


def geometry(gap):
    """The actual plane is perpendicular to the segment joining the two inferred points."""
    lengths = np.array([10, 10 + C * (gap - 0.002)])
    lags = ALT * C / FS + np.array([-0.009, 0.009, 0.018])
    dots = (np.sum(SENSORS[1:] ** 2, axis=1) - lags[:, :2] ** 2) / 2 - lengths[:, None] * lags[:, :2]
    xy = np.linalg.solve(SENSORS[1:, :2], dots.T).T
    roots = np.sqrt(lengths**2 - np.sum(xy**2, axis=1))
    points = np.column_stack([xy, roots * [1, -1]])
    up = points[1] - points[0]
    up /= np.linalg.norm(up)
    mid = points.mean(axis=0)
    depths = (mid - SENSORS) @ up
    assert min(depths) > 0 and max(depths) <= 5
    np.testing.assert_allclose(points[0] + 2 * ((mid - points[0]) @ up) * up, points[1])
    ranges = np.linalg.norm(points[:, None, :] - SENSORS[None, :, :], axis=2)
    check = ranges[:, [1, 2, 2]] - ranges[:, [0, 0, 1]]
    np.testing.assert_allclose(check, lags, rtol=0, atol=1e-10)
    np.testing.assert_allclose(ranges[:, 0], lengths)
    print("Spherical witness, position of source then image in array basis (m)")
    for p in points:
        print(" ".join(f"{z:.6f}" for z in p))
    print("Receiver depths m", *(f"{v:.6f}" for v in depths), "source depth m", f"{(mid - points[0]) @ up:.6f}")
    # Nominal up has components 0, -0.3029 / height and +/-0.215 / height.
    tilts = [math.degrees(math.acos((-up[1] * 0.3029 + s * up[2] * 0.215) / HEIGHT)) for s in (-1, 1)]
    print("Tilt away from nominal up, degrees", *(f"{v:.3f}" for v in tilts))
    print("Path differences from forward calculation in samples (01 04 14)")
    for row in check:
        print(*(f"{v:.5f}" for v in row * FS / C))
    return ranges, points / lengths[:, None]


def read(root):
    with source(root, "localization_optical_dataset.csv").open() as f:
        rows = [z for z in csv.DictReader(f) if int(z["session_id"]) == 81356 and Fraction(z["T_H0_loc"]) >= 32]
    focal = [i for i, z in enumerate(rows) if z["T_H0_clust"] and Fraction(z["T_H0_clust"]) in TIMES]
    assert tuple(Fraction(rows[i]["T_H0_clust"]) for i in focal) == TIMES
    audio = source(root, "20230504_081356UTC_V12.wav")
    with sf.SoundFile(audio) as f:
        assert f.samplerate == FS and f.channels == 5 and len(f) == 24714720
        peaks = np.array([round(mobile.point(f, t) * FS) for t in TIMES])
    return rows, focal, audio, peaks


def ratio_db(x):
    return 10 * np.log10(x)


def energy(audio, peaks, ticks):
    start = peaks[0] - 4000
    x = sf.read(audio, start=start, frames=int(peaks[1] - start + 4000), always_2d=True)[0]
    en = np.array([np.convolve(np.diff(x[:, i]) ** 2, np.ones(128), mode="same") for i in PRIMARY])
    samples = ticks - start - 1
    print("H0 peaks, then predicted sample nearest each fitted front for channels 0 1 4")
    print(*peaks)
    noise, maximum = [], []
    for t, index in zip(TIMES, samples):
        m = round(t * FS) - start - 1
        bg = np.median(np.column_stack((en[:, m - 1792 : m - 768], en[:, m + 768 : m + 1792])), axis=1)
        full = np.max(en[:, m - 384 : m + 385], axis=1)
        actual = en[np.arange(3), index]
        noise.append(bg[0])
        maximum.append(full[0])
        print(
            *(index + start + 1),
            "dB over background",
            *(f"{v:.2f}" for v in ratio_db(actual / bg)),
            "dB vs peak",
            *(f"{v:.2f}" for v in ratio_db(actual / full)),
            "at least 16x",
            *(int(v) for v in actual >= 16 * bg),
        )
    for half in (128, 256, 384):
        offsets = np.arange(-half, half + 1)
        picks = peaks[:, None] + offsets
        heights = en[0, picks - start - 1]
        a, b = heights >= 16 * np.array(noise)[:, None]
        diff = picks[1, None, :] - picks[0, :, None]
        ok = (diff > 0) & (diff * 1526 <= 10 * FS) & a[:, None] & b[None, :]
        strength = np.minimum(heights[0, :, None] / maximum[0], heights[1, None, :] / maximum[1])
        print("H0 halfwidth", half, "time pairs", np.sum(ok), end=" ")
        if ok.any():
            i, j = np.unravel_index(np.argmax(np.where(ok, strength, -1)), ok.shape)
            print(
                f"maximin {strength[i, j]:.6f} = {ratio_db(strength[i, j]):.2f} dB at offsets", offsets[i], offsets[j]
            )
        else:
            print("none")


def mean_correlation(w):
    w = w - w.mean(axis=1, keepdims=True)
    w = w / np.linalg.norm(w, axis=1, keepdims=True)
    return (w[0] @ w[1] + w[0] @ w[2] + w[1] @ w[2]) / 3


def pressure(x, peaks, ticks, cut):
    print("Hz width event, best at H0 peak, alternative at peak, exact fitted times")
    for width in (256, 512):
        dt = np.arange(-width // 2, width // 2)
        for i, t in enumerate(peaks):
            best = candidates(x, t, width)[0][0]
            vals = []
            for centres in (t + np.r_[0, ALT[i, :2]], ticks[i]):
                vals.append(mean_correlation(x[np.arange(3)[:, None], centres[:, None] + dt]))
            print(cut, width, i + 1, *(f"{v:.5f}" for v in [best, *vals]))
            if cut == 3000 and width == 512:
                assert best - vals[0] <= 0.05


def filtered(audio, channels, cut):
    result = np.empty((len(channels), 24714720))
    sos = butter(4, cut, "highpass", fs=FS, output="sos")
    with sf.SoundFile(audio) as f:
        pos = 0
        for block in f.blocks(blocksize=65536):
            result[:, pos : pos + len(block)] = block[:, channels].T
            pos += len(block)
    for i, channel in enumerate(channels):
        result[i] = sosfiltfilt(sos, result[i]) * (-3 if channel == 4 else 1)
    return result


def triggers(x):
    y = np.sqrt(np.maximum(0, x[1:-1] ** 2 - x[2:] * x[:-2]))
    idx = np.flatnonzero(y > 80 * np.median(y))
    return (idx[np.r_[idx[0] > 0, np.diff(idx) > 565]] - 1)[1:]


def lag(x, k, sign=-1):
    w = x[:, k[:, None] + np.arange(-500, 1548)]
    b, d = np.fft.rfft(w)
    cross = sign * d * b.conj()
    corr = np.fft.irfft(cross / np.sqrt(abs(cross)))
    i = (corr[:, np.arange(-100, 100)].argmax(axis=1) - 100).clip(-99, 98)
    a, b, d = [corr[np.arange(len(i)), i + j] for j in (-1, 0, 1)]
    return i + (a - d) / (2 * (a + d - 2 * b))


def model(raw):
    base = np.array([[WIDTH, 0], [WIDTH / 2, -HEIGHT], [-WIDTH / 2, -HEIGHT]])
    p, q = (raw * C / FS @ np.linalg.pinv(base).T).T
    s = 1 - p * p - q * q
    return 15.6314 + 0.3877 * p - 11.8291 * q - 55.2763 * np.sqrt(np.maximum(0, s)), s < 0


def spare(rows, focal, audio, dirs):
    keys = np.array([round(Fraction(z["T_H0_loc"]) * FS) for z in rows])
    shifts = np.array(
        [np.rint(a + (b - a) * (keys / FS - 16) / 2359).astype(int) for a, b in [(2463, -2001), (2494, -2028)]]
    )
    middle = keys + np.rint(shifts.mean(axis=0)).astype(int)
    assert np.min(middle) >= 500 and np.max(middle) + 1548 <= 24714720
    active = np.array([[float(z[f"B{k}_samples"]) for k in ("01", "02", "12")] for z in rows])
    estimate, outside = model(active)
    x = filtered(audio, [2, 3], 3000)
    joint = np.ones(len(keys), bool)
    for channel, t in zip(x, shifts):
        event = triggers(channel)
        joint &= np.min(abs(event[:, None] - keys - t), axis=0) <= 128
    aligned = lag(x, middle)
    print(
        "Spare columns: rows hits outside among hits. Then within three / mean absolute error for own, preceding, next"
    )
    for group in (
        np.ones(len(rows), bool),
        np.array([z["scene_id"] == "scene3" and z["final_ID"] in ("Ali", "Daren") for z in rows]),
    ):
        valid = joint & group
        print(sum(group), sum(valid), sum(outside & valid), end="")
        for shift in (0, 1, -1):
            err = abs(np.roll(aligned[valid], shift) - estimate[valid])
            print(f"  {sum(err <= 3)}/{np.mean(err):.4f}", end="")
        print()
    keep = middle[focal]
    print("Focal joint hits", *map(int, joint[focal]))
    for name, lags in [
        ("3k inverted", aligned[focal]),
        ("3k unchanged", lag(x, keep, 1)),
        ("3k early", lag(x, keep - 8192)),
        ("3k late", lag(x, keep + 8192)),
        ("table prediction", estimate[focal]),
        ("other prediction", model(ALT)[0]),
    ]:
        print(name, *(f"{v:.4f}" for v in lags))
    del x
    x = filtered(audio, [2, 3], 5000)
    print("5k inverted", *(f"{v:.4f}" for v in lag(x, keep)))
    for s in (1, -1):
        p, q, n = dirs.T
        pred = 15.6314 - 0.3877 * p - 11.8291 * q - s * 55.2763 * n
        print("static opposite signs", *(f"{v:.4f}" for v in pred))


def main(root):
    rows, focal, audio, peaks = read(root)
    ranges, dirs = geometry((peaks[1] - peaks[0]) / FS)
    arrivals = peaks[0] + 256 + (ranges - 10) * FS / C
    ticks = np.rint(arrivals).astype(int)
    np.testing.assert_allclose(arrivals[:, 0], peaks + [256, -256])
    energy(audio, peaks, ticks)
    spare(rows, focal, audio, dirs)
    for cut in (3000, 5000):
        x = filtered(audio, PRIMARY, cut)
        pressure(x, peaks, ticks, cut)
        del x


if __name__ == "__main__":
    main(Path(sys.argv[1]))
