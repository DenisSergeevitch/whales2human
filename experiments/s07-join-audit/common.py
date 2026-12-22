"""Shared helpers for the S07 crop audit: inputs, blocks, click detector, matching.

Inputs live outside the checkout in one directory D:
  D/S07/1.wav ... D/S07/1501.wav   DSWP release a2e5d6dd (S07), unchanged bytes
  D/S01/DominicaCodas.csv          Project-CETI sw-combinatoriality 7228c8e (S01)
Both are checked against the SHA-256 values in SOURCES.md before use.
The map under test (clip -> DominicaCodas file line, header = line 1) is the
committed locator file clip-rows.csv next to this script.
"""
import csv
import hashlib
import math
import os
import wave

import numpy as np
from scipy.signal import butter, find_peaks, hilbert, sosfiltfilt

HERE = os.path.dirname(os.path.abspath(__file__))
PAD = 0.5  # crop rule under test: clip = coda (first to last click) + 0.5 s each side
DC_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
S07_DIGEST = "69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea"
ZER0DOT_SHA = "abf903380d936b85da7b545c46bcfa2246c1930f82b6f052824e67248e2de011"
PARAMS = dict(smooth_ms=0.5, k_mad=15, sep_ms=5, rel=0.05)  # chosen by tune.py
ORDER = ["44.1k mono", "120k", "96k", "44.1k stereo", "48k"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def inputs(d):
    """Verify D and return (S07 dir, DominicaCodas path)."""
    s07, dcf = os.path.join(d, "S07"), os.path.join(d, "S01", "DominicaCodas.csv")
    if sha256(dcf) != DC_SHA:
        raise SystemExit("DominicaCodas.csv: SHA-256 differs from SOURCES.md")
    cat = hashlib.sha256()
    for i in range(1, 1502):
        cat.update(bytes.fromhex(sha256(os.path.join(s07, f"{i}.wav"))))
    if cat.hexdigest() != S07_DIGEST:
        raise SystemExit("S07: concatenated WAV digest differs from SOURCES.md")
    return s07, dcf


def check_zer0dot(path):
    if sha256(path) != ZER0DOT_SHA:
        raise SystemExit("join.csv: SHA-256 differs from SOURCES.md (S207R)")


def fl(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


# ---------------------------------------------------------------- audio
def read_pcm(path):
    """16-bit PCM WAV -> (int16 array frames x channels, rate)."""
    with wave.open(path, "rb") as w:
        if w.getsampwidth() != 2:
            raise SystemExit(f"{path}: expected 16-bit PCM")
        fs, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype="<i2").reshape(-1, ch)
    return x, fs


def read_wav(path):
    """Float samples in [-1, 1) (int16 / 32768), shape frames x channels."""
    x, fs = read_pcm(path)
    return x.astype(np.float64) / 32768.0, fs


def inventory(s07):
    """clip -> (rate, channels, frames) from the WAV headers."""
    inv = {}
    for c in range(1, 1502):
        with wave.open(os.path.join(s07, f"{c}.wav"), "rb") as w:
            inv[c] = (w.getframerate(), w.getnchannels(), w.getnframes())
    return inv


def block(clip, inv):
    fs, ch, _ = inv[clip]
    if fs == 120000:
        return "120k"
    if fs == 96000:
        return "96k"
    if fs == 44100:
        return "44.1k mono" if ch == 1 else "44.1k stereo"
    return "48k"


# ---------------------------------------------------------------- tables
def load_dc(path):
    """DominicaCodas rows keyed by file line (header = line 1)."""
    rows = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            n = int(fl(r["nClicks"]))
            ici = [fl(r[f"ICI{k}"]) for k in range(1, 10)][: max(n - 1, 0)]
            ok = n >= 2 and len(ici) == n - 1 and all(g > 0 for g in ici)
            d, m, y = r["Date"].replace("-", "/").split("/")
            rows[i] = dict(line=i, num=r["codaNUM2018"], date=f"{y}-{m}-{d}", n=n,
                           dur=fl(r["Duration"]), ici=ici, ok=ok, unit=r["Unit"])
    return rows


def load_map(path=os.path.join(HERE, "clip-rows.csv")):
    """The map under test: clip -> DominicaCodas file line."""
    with open(path, newline="") as f:
        return {int(r["clip"]): int(r["line"]) for r in csv.DictReader(f)}


def decoy_pool(dc):
    """Valid rows by click count, in file order."""
    byn = {}
    for ln, r in dc.items():
        if r["ok"]:
            byn.setdefault(r["n"], []).append(ln)
    return byn


# ---------------------------------------------------------------- detector
_SOS = {}


def envelopes(x, fs, smooth_ms):
    """Per-channel band-passed Hilbert envelope, boxcar-smoothed, in units of
    the channel's median envelope."""
    if fs not in _SOS:
        _SOS[fs] = butter(4, (2000, min(20000, 0.45 * fs)), btype="bandpass", fs=fs, output="sos")
    y = sosfiltfilt(_SOS[fs], x, axis=0)
    e = np.abs(hilbert(y, axis=0))
    k = max(1, int(round(smooth_ms * 1e-3 * fs)))
    if k > 1:
        ker = np.ones(k) / k
        e = np.stack([np.convolve(e[:, c], ker, "same") for c in range(e.shape[1])], axis=1)
    med = np.median(e, axis=0) + 1e-12
    return e / med


def detect(env_c, fs, k_mad, sep_ms, rel):
    """Click times (s) and heights (x median) on one channel envelope.
    Threshold: max(1 + k_mad * MAD, rel * channel max)."""
    mad = np.median(np.abs(env_c - 1.0)) + 1e-12
    thr = max(1.0 + k_mad * mad, rel * env_c.max())
    pk, pr = find_peaks(env_c, height=thr, distance=max(1, int(sep_ms * 1e-3 * fs)))
    return pk / fs, pr["peak_heights"]


def clip_detections(path, params=PARAMS):
    """(fs, duration_s, [times per channel], [heights per channel], live);
    live[c] is False for a channel at least 30 dB below the loudest."""
    x, fs = read_wav(path)
    e = envelopes(x, fs, params["smooth_ms"])
    ts, hs, live = [], [], []
    rms = np.sqrt(np.mean(x ** 2, axis=0)) + 1e-15
    for c in range(e.shape[1]):
        t, h = detect(e[:, c], fs, params["k_mad"], params["sep_ms"], params["rel"])
        ts.append(t)
        hs.append(h)
        live.append(bool(20 * np.log10(rms[c] / rms.max()) > -30))
    return fs, x.shape[0] / fs, ts, hs, live


# ---------------------------------------------------------------- matching
def pattern(ici):
    return np.concatenate([[0.0], np.cumsum(ici)])


def match_counts(det, pred, offsets, tol):
    """For each candidate offset, the number of predicted times (pred + offset)
    with a detection within tol. det sorted."""
    if len(det) == 0:
        return np.zeros(len(offsets), int)
    q = offsets[:, None] + pred[None, :]
    j = np.clip(np.searchsorted(det, q), 1, max(len(det) - 1, 1))
    if len(det) == 1:
        d = np.abs(det[0] - q)
    else:
        d = np.minimum(np.abs(det[j] - q), np.abs(det[j - 1] - q))
    return (d <= tol).sum(axis=1)


def best_anchored(det, pred, anchor, win, step, tol, scales=(1.0,)):
    """Best number of matched clicks with the first predicted click within
    anchor +- win, over scales. Returns (count, offset, scale)."""
    offs = np.arange(anchor - win, anchor + win + step / 2, step)
    best = (-1, None, None)
    for s in scales:
        cnt = match_counts(det, pred * s, offs, tol)
        i = int(cnt.argmax())
        if cnt[i] > best[0]:
            best = (int(cnt[i]), float(offs[i]), s)
    return best


def wilson(k, n, z=1.96):
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)
