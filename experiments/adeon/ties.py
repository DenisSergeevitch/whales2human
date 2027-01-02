"""The order of equal values decides some tracks of lander.whales, and it depends on the processor. How much?

    python3 ties.py NAME CLICKS [AUDIT.csv [TABLE.csv]]

NAME is an entry of calibration-depth.json, CLICKS a folder with the .npz files of `scan.py detect`. AUDIT.csv has a column `recording` (which to track) and, if it has one, `status` (pass where another machine got the same rows).
TABLE.csv gets the tracks with equal values in the order in which they come. On every machine they should be the same.

lander.whales gives an echo to a click by going through the candidates from the best supported to the least. The support is a small whole number, so many are equal, and np.argsort leaves the order of equals open.
On processors with AVX-512 it comes out differently from others. `lander.py` stays as it was when the tables were made. The last line comes from a second Python in which numpy is told to do without AVX-512
(names of numpy 2.5, a machine without it shows no change there)."""
import csv
import json
import os
import pickle
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

import lander

WITHOUT = "X86_V4 AVX512_ICL AVX512_SPR"


class Ordered:
    """numpy with equal values in the order in which they come, or the other way round"""
    def __init__(self, back):
        self.back = back

    def __getattr__(self, name):
        return getattr(np, name)

    def argsort(self, x):
        return len(x) - 1 - np.argsort(x[::-1], kind="stable") if self.back else np.argsort(x, kind="stable")


def track(paths, cal, depth, how):
    lander.np = how
    out = {}
    for p in paths:
        with np.load(p) as z:
            d = z["d"].copy()
        if isinstance(how, str):
            lander.np = np
            d[:, 2:5] = np.nextafter(d[:, 2:5], np.where(np.random.default_rng(1).random((len(d), 3)) < 0.5, -np.inf, np.inf).astype("f4"))
        out[p.stem] = lander.whales(d, cal, depth)[0]
    lander.np = np
    return out


def same(a, b):
    return len(a) == len(b) and all(len(x["t"]) == len(y["t"]) and np.allclose(x["t"], y["t"], atol=1e-6) and np.allclose(x["dep"], y["dep"], atol=0.05, equal_nan=True) for x, y in zip(a, b))


def moved(a, b):
    """change of the middle depth of every track, over the clicks that it keeps. nan: more than half of its clicks are gone"""
    out = []
    for k in a:
        for x in a[k]:
            t = np.round(x["t"], 4)
            shared = [np.intersect1d(t, np.round(y["t"], 4), return_indices=True) for y in b[k]]
            n = max(range(len(shared)), key=lambda q: len(shared[q][0]), default=None)
            if n is None or 2 * len(shared[n][0]) < len(t):
                out.append(np.nan)
            else:
                out.append(abs(np.nanmedian(x["dep"][shared[n][1]] - b[k][n]["dep"][shared[n][2]])))
    return np.array(out)


def main(name, clicks, audit=None, table=None):
    c = json.loads((Path(__file__).resolve().parent / "calibration-depth.json").read_text())[name]
    cal, depth = dict(c, T=np.array(c["T"]), up=np.array(c["up"])), lander.DEPTH[name[:3]]
    rows = {r["recording"].split(".flac")[0]: r.get("status") for r in csv.DictReader(open(audit))} if audit else None
    paths = [p for p in sorted(Path(clicks).glob("*.npz")) if rows is None or p.stem in rows]
    here = track(paths, cal, depth, np)
    if table == "--pickle":
        return pickle.dump(here, open(os.environ["TIES_OUT"], "wb"))
    print(f"{name}: {len(paths)} recordings, {sum(map(len, here.values()))} tracks as numpy {np.__version__} orders equal values on this machine")
    ways = {"equal values as they come": Ordered(False), "equal values from behind": Ordered(True), "every delay one float32 step off": "step", "numpy without AVX-512": None}
    for way, how in ways.items():
        if how is None:
            with tempfile.TemporaryDirectory() as tmp:
                out = str(Path(tmp) / "tracks.pkl")
                subprocess.run([sys.executable, __file__, name, clicks, audit or "", "--pickle"], check=True, env=dict(os.environ, NPY_DISABLE_CPU_FEATURES=WITHOUT, TIES_OUT=out))
                other = pickle.load(open(out, "rb"))
        else:
            other = track(paths, cal, depth, how)
        if way == "equal values as they come":
            first = other
        ch, m = {k: not same(here[k], other[k]) for k in here}, moved(here, other)
        said = f" | not repeated elsewhere {sum(ch[k] for k in ch if rows[k] != 'pass')} of {sum(v != 'pass' for k, v in rows.items() if k in ch)}, repeated {sum(ch[k] for k in ch if rows[k] == 'pass')} of {sum(v == 'pass' for k, v in rows.items() if k in ch)}" if rows and any(rows.values()) else ""
        print(f"  {way:33s} other tracks in {sum(ch.values())} of {len(ch)}{said} | depth of a track moves by less than {np.nanpercentile(m, 99):.1f} m in 99 of 100, {np.isnan(m).sum()} tracks lose half of their clicks")
    if table:
        with open(table, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["recording", "whale", "clicks", "with_echo", "first_s", "last_s", "middle_depth_m"])
            w.writerows((k, n, len(x["t"]), int(x["paired"].sum()), f"{x['t'][0]:.3f}", f"{x['t'][-1]:.3f}", f"{np.nanmedian(x['dep']):.1f}") for k, v in first.items() for n, x in enumerate(v))


if __name__ == "__main__":
    main(*sys.argv[1:])
