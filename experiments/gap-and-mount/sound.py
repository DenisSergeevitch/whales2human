"""Replay both known H0 selection rules before testing stricter detection."""
import math
import sys
from pathlib import Path
from decimal import Decimal as D

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inputs

FS = 256000
SESSIONS = (81356, 85315, 85452)


def sample(t):
    return round(D(t) * FS)


def triggers(pcm, cutoff, thresholds):
    sos = butter(4, cutoff, "highpass", fs=FS, output="sos")
    y = sosfiltfilt(sos, pcm / 32768.)
    energy = np.square(y[1:-1])
    energy -= y[2:] * y[:-2]
    del y
    np.maximum(energy, 0, out=energy)
    np.sqrt(energy, out=energy)
    energy /= np.median(energy)
    for value in thresholds:
        high = np.flatnonzero(energy > value) + 1
        rising = high[np.r_[high[0] > 1, np.diff(high) > 565]]
        yield set((rising[1:] - 2).tolist())


def replay(root):
    paths = inputs.cian(root)
    state, n = 256., 0
    while state > .01:
        state *= math.exp(math.log(.01) / 256)
        n += 1
    assert n == 565
    optical = inputs.rows(paths["localization_optical_dataset.csv"])
    events, hits, lengths = {}, {}, {}
    print("verified 7 sources, quiet", n)
    print("file samples listed optical H0-5k40 H0-3k80 H0-5k80 H1-3k80")
    for session in SESSIONS:
        stem = f"20230504_{session:06d}"
        events[session] = table = inputs.rows(paths[stem + "_validated_clicks.csv"])
        assert all(int(r["session_id"]) == session for r in table)
        loc = [r for r in optical if int(r["session_id"]) == session]
        fs, x = wavfile.read(paths[stem + "UTC_V12.wav"], mmap=True)
        assert (fs, x.shape[1], x.dtype) == (FS, 5, np.int16)
        lengths[session] = len(x)
        loose, high = triggers(x[:, 0], 5000, [40, 80])
        strict, = triggers(x[:, 0], 3000, [80])
        second, = triggers(x[:, 1], 3000, [80])
        unmatched = [(int(r["index"]), r["scene_id"], float(r["track"] or -1))
                     for r in table if sample(r["T_H0"]) not in loose]
        assert unmatched == ([(378, "scene7", 7)] if session == 85452 else [])
        assert all(sample(r["T_H0_loc"]) in strict for r in loc)
        hits[session] = {"main": sorted(strict), "5k": sorted(high), "H1": sorted(second)}
        print(session, len(x), len(table), len(loc), len(loose), len(strict),
              len(high), len(second), flush=True)
    assert sum(map(len, events.values())) == 2554 and len(optical) == 1672
    return events, optical, hits, lengths


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
