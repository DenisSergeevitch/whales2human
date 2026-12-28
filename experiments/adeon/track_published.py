"""Tracks of a lander with the published fit of its array, not with a new one.

    python3 track_published.py NAME CLICKS TRACKS.pkl

NAME is an entry of calibration-depth.json, such as bleAMAR705. CLICKS is a folder with the .npz files that `scan.py detect` writes, all of them or some. `scan.py track` fits the array to the recordings it is given, so with a few recordings it finds other whales."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

import lander
import scan


def main(name, clicks, out):
    c = json.loads((Path(__file__).resolve().parent / "calibration-depth.json").read_text())[name]
    cal, depth = dict(c, T=np.array(c["T"]), up=np.array(c["up"])), lander.DEPTH[name[:3]]
    files = {k + ".flac": v for k, v in (scan.track((q, cal, depth)) for q in sorted(Path(clicks).glob("*.npz"))) if v}
    with open(out, "wb") as f:
        pickle.dump(dict(depth=depth, station=c["station"], cal=cal, files=files), f)
    print(f"{name}: {len(files)} recordings with whales, {sum(len(v[0]) for v in files.values())} trains")


if __name__ == "__main__":
    main(*sys.argv[1:4])
