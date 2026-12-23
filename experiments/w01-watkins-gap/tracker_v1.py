"""First gate: click detector + four-channel TDOA tracker (outcome-blind by construction). Used here
only as the comparison tracker in inject.py.

Detector (frozen rule): 4th-order Butterworth band-pass 2-15 kHz, Teager-Kaiser
energy, sqrt, 0.5 ms moving average -> envelope e. Per 2 s block: floor = median(e),
spread = MAD(e). Click = local max of e above floor + K*MAD, min spacing 10 ms. The defaults below
(K=10, reference = channel with most detections, RMIN 0.3) are this module's first draft; the
frozen first-gate settings, used by inject.py, are K=20, the reference channel with the best
median peak-to-median envelope ratio, and RMIN 0.5.

TDOA: reference channel = channel with most detections. For each reference click,
envelope (|hilbert|, 0.25 ms smoothing) template [-2,+4] ms is normalized-cross-
correlated with each other channel within +-MAXLAG (70 ms); up to 3 local maxima with
r >= 0.3 are kept per channel (coda periodicity makes the top peak ambiguous).

Tracker (causal, time order): active tracks are those updated in the last 3 s. A click
joins the track whose last delay vector it matches within TOL (1.0 ms) on >= 2 of 3
coordinates using any kept candidate (closest match taken); otherwise it starts a new
track from its top peaks. A click with < 2 channels with r >= 0.3 is 'unattributed'.

Trains: within a track, split at same-source silence >= SIL (0.6 s). Only the first
nine clicks of a train are ever examined (W01 eligibility point). Nothing after click
nine is computed or printed.
"""
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, find_peaks, hilbert
from statistics import median

K = 10.0; REFRACT = 0.010; MAXLAG = 0.070; TOL = 0.0010; RMIN = 0.3; ACTIVE = 3.0

def band(x, fs):
    sos = butter(4, [2000, min(15000, 0.45 * fs)], btype='band', fs=fs, output='sos')
    return sosfiltfilt(sos, x)

def detect(xb, fs, k=K):
    psi = xb[1:-1] ** 2 - xb[:-2] * xb[2:]
    psi = np.sqrt(np.clip(np.concatenate([[0], psi, [0]]), 0, None))
    w = max(1, int(0.0005 * fs)); e = np.convolve(psi, np.ones(w) / w, mode='same')
    thr = np.empty_like(e); nb = int(2 * fs)
    for s in range(0, len(e), nb):
        seg = e[s:s+nb]; m = np.median(seg); mad = np.median(np.abs(seg - m)) + 1e-12
        thr[s:s+nb] = m + k * mad
    pk, _ = find_peaks(e, height=thr, distance=int(REFRACT * fs))
    return pk, e

def envelope(xb, fs):
    a = np.abs(hilbert(xb)); w = max(1, int(0.00025 * fs))
    return np.convolve(a, np.ones(w) / w, mode='same')

def delays(envs, ref, pk, fs):
    pre, post, L = int(0.002 * fs), int(0.004 * fs), int(MAXLAG * fs)
    n = min(len(e) for e in envs); out = []
    others = [c for c in range(len(envs)) if c != ref]
    for p in pk:
        if p - pre - L < 0 or p + post + L >= n:
            out.append(None); continue
        a = envs[ref][p-pre:p+post]; a = a - a.mean(); na = np.linalg.norm(a) + 1e-12
        cands = []
        for c in others:
            seg = envs[c][p-pre-L:p+post+L]
            cc = np.correlate(seg, a, mode='valid')
            s2 = np.convolve(seg ** 2, np.ones(len(a)), mode='valid'); s1 = np.convolve(seg, np.ones(len(a)), mode='valid')
            var = np.clip(s2 - s1 ** 2 / len(a), 1e-20, None)
            r = cc / (na * np.sqrt(var))
            loc, _ = find_peaks(r, height=RMIN)
            loc = loc[np.argsort(r[loc])[::-1][:3]]
            cands.append([((i - L) / fs, float(r[i])) for i in loc])
        out.append(cands)
    return out

def track(times, cands):
    """Causal tracker. Returns track id per click (-1 unattributed)."""
    tracks = []  # [last_time, last_vec(list of 3, None allowed)]
    tid = []
    for t, cs in zip(times, cands):
        if cs is None or sum(1 for c in cs if c) < 2:
            tid.append(-1); continue
        best = None
        for j, (lt, lv) in enumerate(tracks):
            if t - lt > ACTIVE:
                continue
            vec, hit, cost = [], 0, 0.0
            for k in range(3):
                opts = [d for d, r in cs[k]] if cs[k] else []
                if lv[k] is None or not opts:
                    vec.append(opts[0] if opts else lv[k]); continue
                d = min(opts, key=lambda d: abs(d - lv[k]))
                if abs(d - lv[k]) <= TOL:
                    hit += 1; cost += abs(d - lv[k]); vec.append(d)
                else:
                    vec.append(lv[k])
            if hit >= 2 and (best is None or (hit, -cost) > (best[1], -best[2])):
                best = (j, hit, cost, vec)
        if best is None:
            tracks.append([t, [c[0][0] if c else None for c in cs]]); tid.append(len(tracks) - 1)
        else:
            j, _, _, vec = best; tracks[j] = [t, vec]; tid.append(j)
    return tid

def trains_first9(times, labels, sil=0.6):
    """Single-source trains (split at >= sil same-source silence). Returns
    (label, first-up-to-9 click times, reached9). Clicks after the ninth are used
    only to test the silence rule; their times are never stored or returned."""
    by = {}
    for t, l in zip(times, labels):
        if l >= 0:
            by.setdefault(l, []).append(t)
    out = []
    for l, ts in by.items():
        first, last = [ts[0]], ts[0]
        for a in ts[1:]:
            if a - last >= sil:
                out.append((l, first, len(first) >= 9)); first = [a]
            elif len(first) < 9:
                first.append(a)
            last = a
        out.append((l, first, len(first) >= 9))
    return out

def opening(g):
    q = g[:8]
    if len(q) < 8 or min(q) < .015 - 1e-8 or max(q[:2]) > .23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    p = median(q[k+1:k+7] if q[k] >= .1 - 1e-10 else q[:6])
    return p if .030 <= p <= .060 else None
