"""Shared readers for caller-click-ascent. Every rule here is written out in plan.md."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "experiments" / "nose-axis")]
import s06  # noqa: E402
from frame import put_right  # noqa: E402

# S06 tag -> S429C clall name. sw16_134a of S06 (Dominica) is listed as sw16_134ad in S429C
# (sw16_134a there is a Norwegian male). sw16_115b is left out: no posture repair (drifting-posture.md).
TAGS = {
    "sw14_106a": "sw14_106a", "sw14_106b": "sw14_106b", "sw14_114a": "sw14_114a", "sw14_114b": "sw14_114b",
    "sw14_119a": "sw14_119a", "sw14_119b": "sw14_119b", "sw15_061a": "sw15_061a", "sw15_061b": "sw15_061b",
    "sw15_061c": "sw15_061c", "sw15_078a": "sw15_078a", "sw15_078b": "sw15_078b", "sw15_078c": "sw15_078c",
    "sw15_085a": "sw15_085a", "sw15_090a": "sw15_090a", "sw15_090b": "sw15_090b", "sw15_090c": "sw15_090c",
    "sw15_091a": "sw15_091a", "sw15_091b": "sw15_091b", "sw15_097a": "sw15_097a", "sw15_100a": "sw15_100a",
    "sw15_100b": "sw15_100b", "sw16_103a": "sw16_103a", "sw16_133a": "sw16_133a", "sw16_134a": "sw16_134ad",
}
DEV_DATES = ("sw14_106", "sw14_114", "sw14_119", "sw15_061", "sw15_078", "sw15_085", "sw15_090")
SHALLOW = 10.0      # m, a dive is an excursion below this
DMAX_MIN = 300.0    # m, deep dives only
ASCENT_FRAC = 0.8   # final ascent starts at the last second the whale is at >= 0.8 * dive max depth
RISK_DEPTH = 200.0  # m, grid times must be at least this deep
STEP = 10           # s, grid step
HORIZON = 60        # s
WIN = 30            # s, trailing window for every feature
CLOCK_MAX = 2.0     # m, a tag whose clall depth differs from S06 depth by more (median, offset 0) is left out


def date_of(tag):
    return tag[:8]


def is_dev(tag):
    return date_of(tag) in DEV_DATES


def read_clall(data):
    df = pd.read_csv(Path(data) / "S429C" / "clall.txt", sep=" ", skiprows=1, header=None,
                     names=["row", "sss", "tag", "z"], usecols=[1, 2, 3])
    want = set(TAGS.values())
    df = df[df["tag"].isin(want)]
    out = {}
    for name, g in df.groupby("tag"):
        g = g.sort_values("sss")
        out[name] = (g["sss"].to_numpy(float), g["z"].to_numpy(float))
    return out


def load_record(data, tag):
    """1 Hz depth (mean of each second) and repaired pitch (radians) from S06, with the faults/end/compass repairs
    of tools/s06.py and the pitch repair of experiments/nose-axis/frame.py (put_right)."""
    f = sorted((Path(data) / "S06").glob(f"{tag}prh*.mat"))[0]
    m = s06.loadmat(str(f))
    fs = float(np.asarray(m["fs"]).item())
    m = put_right(m, tag)
    p = np.asarray(m["p"], float).ravel()
    pitch = np.asarray(m["pitch"], float).ravel()
    p[p > 2500] = np.nan
    n = int(len(p) // fs)
    idx = (np.arange(n)[:, None] * fs + np.arange(int(round(fs)))[None, :]).astype(int)
    idx = np.clip(idx, 0, len(p) - 1)
    z = np.nanmean(p[idx], axis=1) if n else np.array([])
    th = np.nanmean(pitch[idx], axis=1) if n else np.array([])
    end = s06.END.get(tag)
    if end is not None:
        z[int(end):] = np.nan
        th[int(end):] = np.nan
    return {"tag": tag, "z": z, "pitch": th}


def depth_at(rec, t):
    """depth of the whole second containing each time t (NaN outside the record)"""
    t = np.asarray(t, float)
    i = np.floor(t).astype(int)
    out = np.full(len(t), np.nan)
    ok = (i >= 0) & (i < len(rec["z"]))
    out[ok] = rec["z"][i[ok]]
    return out


def dives(rec):
    """excursions below SHALLOW m: start = first second deeper, end = first later second at or above SHALLOW.
    Excursions that run into missing depth or the end of the record are dropped."""
    z = rec["z"]
    deep = z > SHALLOW
    out, i, n = [], 0, len(z)
    while i < n:
        if deep[i] and (i == 0 or (np.isfinite(z[i - 1]) and z[i - 1] <= SHALLOW)) and i > 0:
            j = i
            while j < n and deep[j]:
                j += 1
            if j < n and np.isfinite(z[j]) and np.isfinite(z[i:j]).all():
                seg = z[i:j]
                out.append({"start": i, "end": j, "dmax": float(seg.max())})
            i = j
        else:
            i += 1
    return out
