"""Run the frozen WhAM noise challenge. Keep raw inputs outside git."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.signal import sosfreqz
import soundfile as sf

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments"))
import audio_ipi as ipi

FS = 120000
SCREEN = "979d60258a97f0c19a748e6bac4925841bea4bb15081019ab30ed307ae0c0d52"


def roster(folder, table, source):
    # Use the exact #5857 implementation even before that branch lands.
    if hashlib.sha256(source.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != SCREEN:
        raise ValueError("Expected the pinned #5857 check.py")
    spec = importlib.util.spec_from_file_location("mark_shift", source)
    screen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(screen)
    screen.ROOT = ROOT
    views, exclusions = screen.screen(screen.verify(folder, table))
    if len(views) != 183 or len({v["rec"] for v in views}) != 9:
        raise ValueError("Unexpected roster")
    return views, exclusions


def calibration():
    _, h = sosfreqz(ipi.bandpass(FS), worN=65536)
    gain = np.sqrt(np.mean(abs(h)**4))
    return 10**(15/20) * np.sqrt(2*np.log(2)) * gain


def reading(result):
    value = result["ipi"]
    if result["conf"] == "abstain":
        if value is not None:
            raise ValueError("Unexpected abstention")
    elif result["conf"] not in ("confident", "low") or not math.isfinite(value):
        raise ValueError("Invalid reading")
    return {k: result[k] for k in ("ipi", "conf", "snr_db", "n_clipped")}


def challenge(view, factor):
    x, fs = sf.read(view["file"], always_2d=True)
    x = x[:, 0].copy()
    x.setflags(write=False)
    before = x.tobytes()
    marks, size = view["clicks"], view["size"]
    cues, base = ipi.measure(x, fs, marks, size)
    if base != ipi.measure(x + 0., fs, marks, size)[1]:
        raise ValueError("Zero replay failed")
    scale = np.median([c["peak"] for c in cues]) / factor
    if not (0 < scale < np.inf):
        raise ValueError("Invalid noise scale")
    clip = int(view["file"].stem)
    copies = []
    for k in range(24):
        rng = np.random.Generator(np.random.PCG64([20270103, clip, k]))
        y = x + scale * rng.standard_normal(len(x))
        copies.append(reading(ipi.measure(y, fs, marks, size)[1]))
    if before != x.tobytes():
        raise ValueError("Original modified")
    return dict(rec=view["rec"], original=reading(base), copies=copies)


def run(folder, table, source):
    views, exclusions = roster(folder, table, source)
    factor = calibration()
    return [challenge(v, factor) for v in views], exclusions
