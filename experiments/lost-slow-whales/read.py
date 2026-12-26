"""Click times and levels of six recordings of each of the fourteen deployments, from the public sound. See plan.md.   python3 read.py FOLDER

Needs scipy, numba and ffmpeg, about 3.4 GB of traffic. Nothing but click times and levels is kept. Every recording must give the trains of the published table."""
import csv
import gzip
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DEEP = HERE.parent / "deep-gulf"
sys.path.insert(0, str(DEEP))
ROOT, BUCKET = "boem/audio/boem_ngomexpam/rockhopper", "https://storage.googleapis.com"
REPEATS, EACH, SEED = ("dep04_s9", "20200402"), 6, 11


def table():
    T = {}
    for r in csv.DictReader(gzip.open(DEEP / "trains.csv.gz", "rt")):
        if r["recorder"][:5] in ("dep02", "dep03", "dep04") and not (r["recorder"] == REPEATS[0] and r["file"] >= REPEATS[1]):
            T.setdefault((r["recorder"], r["file"]), []).append((r["start"], r["clicks"], r["pace"], r["jitter"]))
    return T


def one(a):
    import rock
    folder, d, f, old = a
    p = Path(folder) / f"{d}_{f}.npz"
    if p.exists():
        return str(np.load(p)["note"])
    for k in range(5):
        try:
            q = urllib.parse.urlencode({"prefix": f"{ROOT}/{d}/audio/", "matchGlob": f"**{f}.flac", "fields": "items(name)"})
            n = json.load(urllib.request.urlopen(f"{BUCKET}/storage/v1/b/noaa-passive-bioacoustic/o?{q}", timeout=60))["items"][0]["name"]
            b = urllib.request.urlopen(urllib.request.Request(f"{BUCKET}/noaa-passive-bioacoustic/{n}", headers={"Range": "bytes=0-39999999"}), timeout=120).read()
            break
        except OSError:
            time.sleep(2 ** k)
    else:
        return f"{d} {f}: not read"
    x = rock.decode(b)
    t, a, noise, _ = rock.clicks(x)
    used, new = np.zeros(len(t), np.bool_), []
    for _ in range(6):
        c, _ = rock.chain(t, a, used)
        if len(c) < 14:
            break
        used[c] = True
        g = np.diff(t[c])
        m = np.median(g)
        w = g[g < 1.5 * m]
        if len(c) >= 25:
            new.append((f"{t[c[0]]:.1f}", str(len(c)), f"{m:.4f}", f"{np.median(abs(np.diff(np.log(w)))) if len(w) > 3 else 9:.4f}"))
    note = f"{d} {f}: {len(t)} clicks in {len(x) / rock.FS:.0f} s, {sum(o in new for o in old)} of {len(old)} trains of the table the same, {len(new)} found"
    np.savez(p, t=t, a=a, noise=noise, seconds=len(x) / rock.FS, note=note)
    return note


if __name__ == "__main__":
    T, rng, todo = table(), np.random.default_rng(SEED), []
    for d in sorted({k[0] for k in T}):
        F = sorted(f for e, f in T if e == d)
        todo += [(sys.argv[1], d, f, T[d, f]) for f in sorted(rng.choice(F, min(EACH, len(F)), replace=False))]
    with Pool(6) as P:
        for n in P.imap(one, todo):
            print(n, flush=True)
