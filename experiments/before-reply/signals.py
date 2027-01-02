"""Recover arrival directions from four-channel samples, independently of the beam."""

import itertools
import math
import numpy as np
from scipy import fft, signal, ndimage, interpolate
import soundfile as sf
from sectors import circular, degdot, norm

FS = 16000
FRAME = 16
BAND = signal.butter(4, [2500, 7200], fs=FS, btype="bandpass", output="sos")
FAST = signal.butter(4, [3200, 7200], fs=FS, btype="bandpass", output="sos")
PAIRS = np.array(list(itertools.combinations(range(4), 2)))
OFFSETS = np.arange(-144, 145) / 16


class Recorder:
    def __init__(self, file, meta, changes, rec, stamp):
        self.file = file
        info = sf.info(file)
        assert info.samplerate == FS and info.channels == 4 and info.format == "FLAC"
        geom = dict(meta[rec])
        for z in changes:
            if z["recorder"] == rec and z["from"] <= stamp:
                geom.update(z)
        assert geom["corner"] == "3"
        self.arms = np.array([float(geom[k]) / 100 for k in ("x_cm", "y_cm", "up_cm")])
        self.positions = np.zeros((4, 3))
        self.positions[[1, 3, 0]] = np.diag(self.arms)
        self.matrix = (self.positions[PAIRS[:, 1]] - self.positions[PAIRS[:, 0]]) * FS / 1500
        l, a = np.deg2rad([float(geom["lean"]), float(geom["toward"])])
        self.up = np.array([np.sin(l) * np.cos(a), np.sin(l) * np.sin(a), np.cos(l)])
        self.horizontal = norm(np.cross(self.up, [1, 0, 0]))
        self.readouts = {}

    def direction(self, beam):
        t = np.asarray(beam, float)
        return norm(-(t[[1, 3, 0]] - t[2]) * 1.5e-3 / self.arms)

    def angles(self, v):
        a = (
            np.degrees(np.arctan2(v @ np.cross(self.up, self.horizontal), v @ self.horizontal))
            + 90
        )
        return float(a), float(np.degrees(np.arcsin(np.clip(v @ self.up, -1, 1))))

    def read(self, left, size):
        if left < 0:
            raise ValueError("missing left padding")
        x, sr = sf.read(self.file, start=int(left), frames=int(size))
        if sr != FS or x.shape != (size, 4):
            raise ValueError("incomplete waveform")
        return x

    def views(self, tick, reference, scan=False):
        # Two windows, two passbands and two delay interpolators. One recording.
        key = (tick, scan)
        if key not in self.readouts:
            raw = self.read(tick - 3200, 6400)
            fits = []
            for n, b in ((96, BAND), (64, FAST)):
                z = signal.sosfiltfilt(b, raw, axis=0)
                c = 3200
                if scan:
                    power = signal.convolve(np.sum(z * z, axis=1), np.ones(16), mode="same")
                    c += int(np.argmax(power[3120:3281])) - 80
                window = z[c - n // 2 : c + n // 2]
                if n == 96:
                    v, ok = fit(window[None, :, :], self.matrix)
                    vec, passes = v[0], ok[0]
                else:
                    vec, passes = cubic_fit(window, self.matrix)
                fits.append((vec, tick + c - 3200, bool(passes)))
            self.readouts[key] = fits
        return Measurement(self, reference, tick, self.readouts[key])

    def refit(self, ticks, reference):
        # Fifty ms padding for the auxiliary rapid-train and earlier-peak checks.
        out = []
        for i in range(0, len(ticks), 128):
            t = ticks[i : i + 128]
            y = np.array([self.read(k - 848, 1696) for k in t])
            v, ok = fit(signal.sosfiltfilt(BAND, y, axis=1)[:, 800:-800], self.matrix)
            out.extend(
                j
                for j, good, u in zip(t, ok, v, strict=True)
                if good and degdot(u, reference) <= 5
            )
        return out

    def rapid_sequence(self, t, beam, duration):
        n = round(min(12, duration) * FS)
        center = round(t * FS)
        raw = self.read(center - FS, n + 2 * FS)
        ticks = rapid_picks(signal.sosfiltfilt(FAST, raw, axis=0), beam)
        return len(ticks) >= 6 and bool(
            self.refit([center + k for k in ticks if k < FS], self.direction(beam))
        )

    def earlier(self, t, reference, central):
        start = round(t * FS)
        z = signal.sosfiltfilt(BAND, self.read(start - 2 * FS, 7 * FS), axis=0)
        transform = fft.rfft(z, axis=0), 2 * FS
        groups = (steered(transform, reference, self.arms), pooled(transform))
        hits = 0
        early = set()
        for group in groups:
            good = set(self.refit([start + k for k, db in group], reference))
            for threshold in [9, 12, 15]:
                kept = [start + k for k, db in group if db >= threshold and start + k in good]
                early.update(k for k in kept if k < central - 24)
                hits += int(any(abs(k - central) <= 24 for k in kept))
        return hits, (min(early) - start) / 16 if early else None


class Measurement:
    def __init__(self, array, ref, tick, estimates):
        self.estimates = estimates
        self.valid = all(ok and degdot(v, ref) <= 5 for v, _, ok in estimates)
        views = [(ref, tick)] + [(u, t) for u, t, _ in estimates]
        self.ticks = [z[1] for z in views]
        self.directions = [v for v, _ in views]
        self.az = [array.angles(v)[0] for v, t in views]
        self.height = math.ceil(100 * (max(abs(array.angles(v)[1]) for v, t in views) + 1e-6))

    def compare(self, other, listed):
        gaps = [(y - x) / FS for x, y in zip(self.ticks[1:], other.ticks[1:], strict=True)] + [
            float(listed)
        ]
        az = min(circular(x, y) for x, y in zip(self.az, other.az, strict=True))
        cross = min(circular(x, y) for x in self.az for y in other.az)
        low = lambda z: max(0, math.floor(100 * (z - 1e-6)))
        return dict(
            A100=self.height,
            B100=other.height,
            Z100=low(az),
            cross100=low(cross),
            ceiling=math.ceil(max(gaps) * 1000 + 1e-6),
            min_ms=math.floor(min(gaps) * 1000 - 1e-6),
            A_ok=int(self.valid),
            B_ok=int(other.valid),
        )


def fit(y, matrix):
    """Six normalized channel correlations on a 1/16-sample grid."""
    n = y.shape[1]
    w = y * np.hanning(n)[:, None]
    spectra = np.fft.rfft(w, n=2 * n, axis=1)
    product = spectra[:, :, PAIRS[:, 0]] * np.conj(spectra[:, :, PAIRS[:, 1]])
    product[:, -1, :] *= 0.5
    mag = np.linalg.norm(w, axis=1)
    numer = np.fft.irfft(product, n=2 * n * 16, axis=1)[:, np.arange(-144, 145), :] * 16
    normal = mag[:, PAIRS[:, 0]] * mag[:, PAIRS[:, 1]]
    score = numer / np.maximum(normal[:, None, :], 1e-24)
    obs = OFFSETS[np.argmax(score, axis=1)]
    vec = obs @ np.linalg.pinv(matrix).T
    length = np.linalg.norm(vec, axis=1)
    err = np.sqrt(np.mean((obs - vec @ matrix.T) ** 2, axis=1))
    ok = (score.max(axis=1).min(axis=1) >= 0.4) & (err <= 0.5) & (np.abs(length - 1) < 0.12)
    return vec / np.maximum(length, 1e-15)[:, None], ok


def cubic_fit(y, matrix):
    n = len(y)
    samples = y.T * np.hanning(n)
    delay = []
    cc = []
    for i, j in PAIRS:
        corr = np.correlate(samples[i], samples[j], "full")
        power = np.linalg.norm(samples[i]) * np.linalg.norm(samples[j])
        z = interpolate.CubicSpline(np.arange(1 - n, n), corr / max(power, 1e-24))(OFFSETS)
        delay.append(OFFSETS[np.argmax(z)])
        cc.append(max(z))
    v = np.linalg.solve(matrix.T @ matrix, matrix.T @ delay)
    error = np.mean((matrix @ v - delay) ** 2) ** 0.5
    ok = min(cc) >= 0.4 and abs(np.linalg.norm(v) - 1) < 0.12 and error <= 0.5
    return norm(v), ok


def energy(x):
    return np.maximum(1e-20, ndimage.uniform_filter1d(x * x, FRAME, axis=0, mode="nearest"))


def rapid_picks(x, beam):
    n = len(x) - 2 * FS
    fftsize = fft.next_fast_len(len(x))
    v = fft.rfft(x, n=fftsize, axis=0)
    delay = (np.array(beam) - np.mean(beam)) * 1e-6
    y = fft.irfft(
        v * np.exp(2j * np.pi * fft.rfftfreq(fftsize, 1 / FS)[:, None] * delay[None, :]),
        n=fftsize,
        axis=0,
    )[: len(x)]
    rms = energy(y.mean(axis=1))
    coh = rms / energy(y).mean(axis=1)
    quiet = np.zeros(n)
    for a in range(0, n, FS // 2):
        mid = FS + a + FS // 4
        quiet[a : a + FS // 2] = np.median(rms[mid - FS // 2 : mid + FS // 2])
    db = 10 * np.log10(rms[FS : FS + n] / quiet)
    peaks = signal.find_peaks(db, height=7)[0]
    active = peaks[(coh[FS + peaks] >= 0.55)]
    taken = []
    mask = np.zeros(n, dtype=bool)
    for i in active[np.argsort(-db[active], kind="stable")]:
        if not mask[i]:
            taken.append(i)
            mask[max(0, i - 8 * FRAME + 1) : i + 8 * FRAME] = True
    clean = np.array(sorted(i for i in taken if db[i] <= 22), int)
    runs = np.split(clean, np.nonzero(np.diff(clean) > 150 * FRAME)[0] + 1)
    return np.array([i for z in runs if len(z) >= 6 for i in z], int)


FREQ = fft.rfftfreq(FS * 7, 1 / FS)


def steered(transform, vec, geometry):
    transform, pad = transform
    delays = np.zeros(4)
    delays[[1, 3, 0]] = -geometry * vec / 1500
    phase = np.exp(2j * np.pi * FREQ[:, None] * (delays - delays.mean()))
    y = fft.irfft(transform * phase, axis=0)

    def energy(x):
        return np.maximum(1e-24, ndimage.uniform_filter1d(x * x, 16, axis=0))

    power = energy(y.mean(axis=1))
    coh = power / energy(y).mean(axis=1)
    baseline = np.repeat(np.median(power.reshape(-1, FS // 2), axis=1), FS // 2)
    db = 10 * np.log10(power / baseline)
    peaks = signal.find_peaks(db, height=9)[0]
    picks = peaks[(coh[peaks] >= 0.6) & (peaks > pad) & (peaks <= pad + 3 * FS)]
    hits = []
    best = []
    for i in picks[np.argsort(-db[picks], kind="stable")]:
        if any(abs(i - k) < 128 for k in best):
            continue
        best.append(int(i))
        f = y[i - 16 : i + 16, :]
        external = f.sum(axis=1, keepdims=True) - f
        a = (f * external).sum(axis=0)
        b = np.sqrt((f * f).sum(axis=0) * (external * external).sum(axis=0))
        corr = float((a / np.maximum(b, 1e-18)).min())
        if corr > 0.30:
            hits.append((int(i - pad), float(db[i])))
    return sorted(hits)


def pooled(frame):
    transform, padding = frame
    x = fft.irfft(transform, axis=0)
    power = np.maximum(
        1e-24, ndimage.uniform_filter1d(np.mean(x * x, axis=1), 16, mode="nearest")
    )
    baseline = np.repeat(np.median(power.reshape(-1, FS // 2), axis=1), FS // 2)
    db = 10 * np.log10(power / baseline)
    q = db[padding : padding + 3 * FS + 1]
    ticks = signal.find_peaks(q, height=9, distance=128)[0]
    return [(int(i), float(q[i])) for i in ticks]
