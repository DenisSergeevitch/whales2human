"""Invented clips for a trial of sound.py: the three whales, each moved in time, call in noise with echoes.
  python3 -I fake.py FOLDER NEWFOLDER CASE SEED      CASE: complete (no link, all calls listed), lost (calls heard within 60 s after a neighbour's are not
  listed, but are in the sound), quiet (such calls were never made)
"""
import os, shutil, sys
from datetime import datetime, timezone
import numpy as np
from scipy.io import savemat
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import panama as P
import sound as S

folder, new, case, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
rng = np.random.default_rng(seed)
os.makedirs(new + "/clips", exist_ok=True)
shutil.copy(folder + "/instrument_positions.txt", new)
sta = S.recorders(folder)
tr = P.moved(P.tracks(P.places(folder)), rng)
keep = P.change(tr, rng, "lost", 60)
made = keep if case == "quiet" else tr
listed = tr if case == "complete" else keep
L = sorted((t, x, y) for q in listed for t, x, y in zip(*q))
M = np.array(sorted((t, x, y) for q in made for t, x, y in zip(*q)))
with open(new + "/NonLinLoc_locations.txt", "w") as f:
    for t, x, y in L:
        d = datetime.fromtimestamp(t, timezone.utc)
        lon, lat = 83.78 - x / 111.1, 3.27 + y / 110.6
        f.write(f"{d:%y%m%d} {d:%H%M} {d.second + d.microsecond / 1e6:.2f} {int(lat)} {lat % 1 * 60:.3f} -{int(lon)} -{lon % 1 * 60:.3f} 0 9 0.1 0.4 1.0\n")
dt, n = .01, 3000
for t, _, _ in L:
    a = t - rng.uniform(2, 7)
    dath, names = np.empty((25, 1), object), np.empty((1, 25), object)
    for k, (name, (u, v, w)) in enumerate(sta.items()):
        d = rng.normal(0, 1, n)
        q = np.arange(n) * dt + a
        for s, x, y in M[np.abs(M[:, 0] - t) < 80]:
            r = np.sqrt((x - u) ** 2 + (y - v) ** 2 + w ** 2)
            for late, loud in ((0, 1), (4, .3), (8, .1)):
                z = q - s - r / P.C - late
                d += loud * 60 / r * (np.sin(2 * np.pi * 36 * z) * ((z > 0) & (z < 1)) + .6 * np.sin(2 * np.pi * 20 * z) * ((z > .8) & (z < 3.8)))
        dath[k, 0], names[0, k] = d[:, None], name
    savemat(f"{new}/clips/2015_01_29_{datetime.fromtimestamp(a, timezone.utc):%H_%M_%S}.mat",
            {"dath": dath, "hdr": {"st": np.full((1, 25), dt), "tbeg": np.full((1, 25), a / 86400 + 719529), "sta": names}}, do_compression=True)
