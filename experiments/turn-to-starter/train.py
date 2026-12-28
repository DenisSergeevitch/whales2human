"""Is there a faint train of clicks in one direction?

The four hydrophones are shifted by the delays of that direction and added up. For each moment F compares what the sum holds with what it does not explain: about 1 for noise from all sides and for
clicks from elsewhere, 1 + 4 s for a click from that direction whose power is s times the noise on one hydrophone. Peaks of F are linked to the best train with intervals near the known pace"""
import sys
import numpy as np
from numba import njit
from scipy.signal import sosfiltfilt
sys.path[:0] = ["experiments/adeon", "experiments/whale-minutes", "experiments/start-stop"]
import lander, listen

FS, WIDE = 16000, 20                                  # samples over which power is averaged (1.25 ms)
SLOPE, COST, WIDTH, SKIP, GAP, LEAST = 2.2, 4.0, 0.2, 0.7, 3.0, 2.5   # weight of a peak = SLOPE ln F - COST, at most 4; spread of the steps; price of a missed click and of a pause
OTHER = 2.5                                           # what the direction leaves unexplained, over the noise: more is a click from elsewhere
RECORDER = "BLE2018-384"


def frame(up):
    """the level axes that lander.azel uses, and the vertical"""
    e = np.array([1.0, 0, 0]); x = e - (e @ up) * up; x /= np.linalg.norm(x); return np.stack([x, np.cross(up, x), up])


def axes(g, stamp):
    """a direction of the tables (unit vector of bearing and height) along the arms of the recorder as it leaned at that time"""
    return frame(listen.array(RECORDER, stamp)["up"]).T @ g


def table(v, stamp):
    return frame(listen.array(RECORDER, stamp)["up"]) @ v


def delays(v):
    """seconds by which each hydrophone hears a sound from v, a direction along the arms, later than the middle of the array"""
    return -lander.VERT @ np.linalg.solve(listen.ARRAYS[RECORDER]["T"], v) / lander.C


def band(x):
    return sosfiltfilt(lander.SOS, x, axis=1).astype("f4")


def shifted(y, t):
    """each hydrophone moved ahead by its delay"""
    n = y.shape[1]; f = np.fft.rfftfreq(n, 1 / FS)
    return np.fft.irfft(np.fft.rfft(y, axis=1) * np.exp(2j * np.pi * f[None] * np.asarray(t)[:, None]), n, axis=1).astype("f4")


def smooth_n(p, n):
    c = np.cumsum(np.r_[0.0, p]); e = (c[n:] - c[:-n]) / n; return np.r_[np.zeros(n // 2), e, np.zeros(len(p) - len(e) - n // 2)]


def ratio(y, g):
    """F over time"""
    z = shifted(y, delays(g)); total = smooth_n((z.astype("f8") ** 2).sum(0), WIDE); beam = smooth_n(z.astype("f8").sum(0) ** 2, WIDE) / 4
    rest = np.maximum(total - beam, 0) / 3; m = len(rest) // FS
    floor = np.repeat([np.median(rest[k * FS:(k + 1) * FS][::8]) for k in range(m)], FS); floor = np.r_[floor, np.full(len(rest) - len(floor), floor[-1])]
    return beam / np.maximum(rest, floor), rest / floor


@njit(cache=True)
def peaks(F, least, apart):
    out, last = [], -10**9
    for i in range(1, len(F) - 1):
        if F[i] > least and F[i] >= F[i - 1] and F[i] > F[i + 1]:
            if i - last < apart:
                if F[i] > F[out[-1]]: out[-1] = i; last = i
            else: out.append(i); last = i
    return np.array(out, dtype=np.int64)


@njit(cache=True)
def link(t, w, pace, width, skip, gap):
    """best sum of weights along a train. An interval near one, two or three times the pace costs little, any longer pause costs `gap`"""
    n = len(t); best, back = np.zeros(n), np.full(n, -1)
    top, at = 0.0, -1                                                    # best train that ended long ago
    for i in range(n):
        b, k = 0.0, -1; j = i - 1
        while j >= 0:
            d = t[i] - t[j]
            if d > 3.6 * pace: break
            for m in (1, 2, 3):
                e = np.log(d / (m * pace)) / width if d > 0.3 * pace else 9.0
                v = best[j] - 0.5 * e * e - skip * (m - 1)
                if v > b: b, k = v, j
            if d > 0.3 * pace and best[j] - gap > b: b, k = best[j] - gap, j
            j -= 1
        while j >= 0:                                                    # after a longer pause
            if best[j] - gap > b: b, k = best[j] - gap, j
            j -= 1
        best[i], back[i] = b + w[i], k
    return best, back


def around(v, wide=16, step=1.0):
    e = np.cross(v, [0, 0, 1.0] if abs(v[2]) < .9 else [1.0, 0, 0]); e /= np.linalg.norm(e); n = np.cross(v, e); k = np.arange(-wide, wide + .1, step)
    a, b = (np.tan(np.radians(q.ravel())) for q in np.meshgrid(k, k)); u = v + a[:, None] * e + b[:, None] * n; r = np.hypot(np.degrees(np.arctan(a)), np.degrees(np.arctan(b)))
    return (u / np.linalg.norm(u, axis=1)[:, None])[r <= wide], r[r <= wide]


def points(y, times, v):
    """where the clicks of a train come from, all of them added up: degrees between v and the direction that explains most"""
    k = np.round(np.asarray(times) * FS).astype(int); c = np.stack([y[:, j - 24:j + 40] for j in k if j >= 24 and j + 40 <= y.shape[1]], 1).astype("f8")   # hydrophone, click, sample
    f = np.fft.rfftfreq(128, 1 / FS); keep = (f >= 1900) & (f <= 7700); f = f[keep]; Z = np.fft.rfft(c * np.hanning(64), 128, axis=2)[:, :, keep]; w = 1 / (np.abs(Z) ** 2).sum((0, 2)); U, r = around(v)
    C = np.einsum("aif,bif,i->abf", Z, Z.conj(), w)                       # what each pair of hydrophones has in common, by frequency
    D = -(np.linalg.solve(listen.ARRAYS[RECORDER]["T"], U.T).T @ lander.VERT.T) / lander.C; P = np.exp(2j * np.pi * f[None, None] * D[:, :, None])
    return float(r[int(np.einsum("uaf,ubf,abf->u", P, P.conj(), C, optimize=True).real.argmax())])


def find(y, v, pace, seconds=50.0):
    """score of the best train in `seconds` from second 1 on, its times, and by how many degrees it points elsewhere"""
    F, rest = ratio(y, v); n = int((1 + seconds) * FS); F = F[:n].copy(); F[:FS] = 0; k = peaks(F, LEAST, int(.02 * FS)); k = k[rest[k] < OTHER]
    if len(k) < 3: return 0.0, np.zeros(0), 0.0
    t = k / FS; best, back = link(t, np.minimum(SLOPE * np.log(F[k]) - COST, 4.0), pace, WIDTH, SKIP, GAP); i = int(best.argmax()); score = float(best[i]); on = []
    while i >= 0: on.append(i); i = back[i]
    on = t[on[::-1]]; return score, on, points(y, on, v)
