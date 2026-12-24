"""Rest dives of a tag: long vertical hanging near the surface. Shared by the programs here. See plan.md."""
import pathlib

import numpy as np
import pandas as pd
import scipy.io


def load(path):
    """Depth in m and pitch in degrees once a second."""
    m = scipy.io.loadmat(path, variable_names=["p", "pitch", "fs"])
    fs, p = float(m["fs"].squeeze()), m["p"].ravel()
    k = np.minimum(np.round(np.arange(int(len(p) / fs)) * fs).astype(int), len(p) - 1)
    return p[k], np.degrees(m["pitch"].ravel()[k])


def rests(depth, pitch, steep=50, least=180, join=120, deepest=40):
    """Start, end and first posture of every rest dive, in seconds of the tag.

    Pieces shorter than `least` are dropped first, the others are joined after that.
    """
    v = pd.Series(pitch).rolling(60, center=True).median().values
    ok = (np.abs(v) > steep) & (depth > 2) & (depth < deepest)
    e = np.diff(np.r_[0, ok.astype(int), 0])
    out = []
    for a, b in zip(np.flatnonzero(e == 1), np.flatnonzero(e == -1)):
        if b - a >= least:
            down = np.nanmedian(v[a:b]) < 0
            if out and a - out[-1][1] <= join:
                out[-1][1] = b
            else:
                out.append([a, b, down])
    return pd.DataFrame(out, columns=["start", "end", "head_down"])


def find(folder, tag):
    return next(pathlib.Path(folder).glob(f"sw??_{tag[2:]}prh*.mat"))
