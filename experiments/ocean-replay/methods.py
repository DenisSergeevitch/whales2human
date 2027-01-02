"""Only timestamp extraction is specific to the upstream detector."""
from functools import lru_cache
import hashlib
from pathlib import Path
import runpy

import numpy as np
from scipy import signal

from sea import FS, RECEIVERS, STATIONS

PINS = {
    "array": ("array_codas.py", "e410175582eb2c56515230920f919802656f1e2fa5f701708216fcd93b480f1f"),
    "stereo": ("shared_audio.py", "7c5c9f5c48da0f52c17b9843d7da47edc1e87e8ab8f94ae3df477403e1b9c9a8"),
}
METHODS = (*PINS, "reference")
distance = np.linalg.norm(STATIONS[:, None] - RECEIVERS, axis=2)
arrival = np.rint(distance * FS / 1500).astype(int)
EXPECTED = arrival[:, 1:] - arrival[:, :1]


@lru_cache(maxsize=2)
def upstream(name):
    filename, digest = PINS[name]
    src = Path(__file__).resolve().parents[1] / filename
    if not src.is_file() or hashlib.sha256(src.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Missing or changed {filename}. See README for the pinned revision.")
    return runpy.run_path(str(src))


def detect(name, audio):
    """Use only the original functions, never the downloaders or file readers."""
    if name == "array":
        x = signal.resample_poly(audio, 25, 24, axis=1)
        rows, _ = upstream(name)["clicks"](x, ((0, 1), 2, -4 / 9))
        samples = [round(float(t) * FS) for t in rows[:, 0]]
    elif name == "stereo":
        x = np.pad(audio[:2], ((0, 0), (0, 120000 - audio.shape[1])))
        x = signal.resample_poly(x.T, 2, 1, axis=0)
        sos = signal.butter(4, [3500, 24000], fs=96000, btype="bandpass", output="sos")
        x = signal.sosfilt(sos, x, axis=0)
        samples = [round(int(row[0]) / 2) for row in upstream(name)["detect"](x)]
    elif name == "reference":
        samples = signal.find_peaks(abs(audio[0]), height=.075, distance=960)[0].tolist()
    else:
        raise ValueError(name)
    return sorted({p for p in samples if 0 <= p < audio.shape[1]})


def station(audio, p):
    if p < 90 or p >= audio.shape[1] - 90:
        return -1
    center = p - 30 + int(np.argmax(abs(audio[0, p-30:p+31])))
    ref = audio[0, center-30:center+31]
    delays = []
    for channel in audio[1:]:
        search = channel[center-60:center+61]
        windows = np.lib.stride_tricks.sliding_window_view(search, 61)
        scale = np.linalg.norm(ref) * np.linalg.norm(windows, axis=1)
        corr = np.divide(windows @ ref, scale, out=np.zeros_like(scale), where=scale > 0)
        k = int(np.argmax(corr))
        if corr[k] < .40:
            return -1
        delays.append(k - 30)
    possible = np.flatnonzero(np.max(abs(EXPECTED - delays), axis=1) <= 3)
    return int(possible[0]) if len(possible) == 1 else -1


def outages(audio):
    """Midpoints of exact 10 ms all-channel digital dropouts, detected from samples."""
    silent = np.all(audio == 0., axis=0)
    edges = np.diff(np.r_[False, silent, False].astype(int))
    starts = np.flatnonzero(edges == 1)
    ends = np.flatnonzero(edges == -1)
    return (starts[ends - starts == 480] + 240).tolist()


def decode(audio, peaks, policy="original"):
    """Return candidate links only. Station numbers are not individual IDs."""
    calls = []
    mask = outages(audio) if policy == "masked" else []
    labels = [station(audio, p) for p in peaks]
    for role in (0, 1):
        active = []
        bridged = False
        for p, label in zip(peaks, labels):
            if label != role or (active and p - active[-1] < 1680):
                continue
            if active and p - active[-1] > 3840:
                last = active[-1]
                if policy == "wide" and p - last <= 6336:
                    active.append(p)
                    continue
                if (not bridged and 4224 <= p - last <= 6336 and
                        any(2064 <= mid-last <= 3216 and 2064 <= p-mid <= 3216
                            for mid in mask)):
                    active.append(p)
                    bridged = True
                    continue
                bridged = False
                if len(active) >= 3:
                    calls.append(dict(source=role, clicks=active))
                active = []
            active.append(p)
        if len(active) >= 3:
            calls.append(dict(source=role, clicks=active))
    calls.sort(key=lambda c: c["clicks"][0])
    links = [[i, j] for i, a in enumerate(calls) for j, b in enumerate(calls)
             if (a["source"], b["source"]) == (0, 1)
             and 31200 <= b["clicks"][0] - a["clicks"][0] <= 64800]
    return dict(peaks=peaks, calls=calls, links=links)
