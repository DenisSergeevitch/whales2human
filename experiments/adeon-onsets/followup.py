"""Post-score waveform sensitivity. Independently scan a fixed cone through +13 s.

No relabeling, tuning or statistical test. Compare the B marks in the
frozen tracker to independently routed peaks. This only checks detectability.
"""

import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import find_peaks

from forecast import select, separate
from inventory import put, read_rows
from recheck import FS, angle, measure, pattern


def inspect(root, r):
    name = r["file"]
    t = float(r["t"])
    wave, rate = sf.read(root / name, start=round((t - 12) * FS), stop=round((t + 13.1) * FS))
    assert rate == FS
    # No supplied peak list, lower-bound detector. Same directional convention.
    diff = np.diff(wave, axis=0)
    a = abs(diff[:, 0])
    peaks = find_peaks(a, height=6 * np.median(a) / 0.67449, distance=round(0.012 * FS))[0]
    peaks = peaks[(peaks >= 48) & (peaks + 48 <= len(a))]
    ok, u, *_ = measure(diff, peaks)
    marks = separate(select(np.load(root / (name + ".npz"))["0"]))[int(r["B"])]
    end = int(r["ib"]) + 1
    v = marks[end - 5 : end, 1:4].mean(axis=0)
    v /= np.linalg.norm(v)
    chosen = peaks[ok & (angle(u @ v) <= 8)] / FS - 12
    post = chosen[(chosen > 0) & (chosen <= 13)]
    base = marks[:, 0] - t
    base = base[(base > 0) & (base <= 13)]
    matched = sum(np.any(abs(post - p) < 0.003) for p in base)
    onsets = [
        chosen[i]
        for i in range(9, len(chosen))
        if chosen[i - 3] >= 3 and chosen[i] <= 13 and pattern(chosen[i - 9 : i + 1])
    ]
    return {
        "event": r["event"],
        "outcome": r["reason"],
        "frozen_B": len(base),
        "alternative_B": len(post),
        "matched_3ms": matched,
        "alternative_patterns": len(onsets),
        "longest_gap_s": round(max(np.diff(np.r_[0, post, 13])), 4),
    }


if __name__ == "__main__":
    root = Path(sys.argv[1])
    a = list(read_rows(root / "decisions.csv"))
    put(
        root / "followup.csv",
        [inspect(root, r) for r in a if r["split"] == "test" and r["cue"] == "1"],
    )
