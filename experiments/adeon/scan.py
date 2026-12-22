"""Turn one ADEON deployment into whale tracks. Audio is streamed and never stored.

    python3 scan.py index   ble/adeon_ble_amar705.1-2-3-4.16 WORK
    python3 scan.py screen  WORK          first 45 s of one file per hour
    python3 scan.py detect  WORK          every file of the hours that passed
    python3 scan.py track   WORK out.pkl  calibrate the array, find the vertical, build one train per whale

WORK is a new directory outside the checkout. Each stage resumes where it stopped."""
import argparse
import json
import os
import pickle
import sys
import urllib.parse
import urllib.request
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np  # noqa: E402

import lander  # noqa: E402

API = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o"


def index(deployment):
    """All four-channel files larger than 5 MB, as [name, bytes]."""
    out, token = [], None
    while True:
        q = dict(prefix=f"adeon/audio/{deployment}/audio/", maxResults=1000, fields="nextPageToken,items(name,size)")
        if token:
            q["pageToken"] = token
        with urllib.request.urlopen(API + "?" + urllib.parse.urlencode(q), timeout=60) as f:
            r = json.load(f)
        out += [[x["name"], int(x["size"])] for x in r.get("items", []) if int(x["size"]) > 5e6]
        token = r.get("nextPageToken")
        if not token:
            return sorted(out)


def hour(name):
    return name.split(".")[-2][:11]


def screen(a):
    name, size = a
    try:
        x = lander.load(name, 45, size)
        if lander.quiet(x)[0]:
            return name, (0, 0.0)
        d = lander.usable(lander.detect(x)[0])
        return name, (len(d), float(np.median(d[:, 8])) if len(d) else 0.0)
    except Exception as e:                                                   # recorded and counted, never skipped silently
        return name, repr(e)


def detect(a):
    name, target = a
    if target.exists():
        return 0
    try:
        x = lander.load(name)
        silent, nf = lander.quiet(x)
        d = np.zeros((0, 10))
        if not silent:
            d, nf = lander.detect(x)
            d = lander.usable(d)
        tmp = target.with_suffix(".tmp.npz")
        np.savez(tmp, d=d.astype("f4"), noise=(10 * np.log10(nf + 1e-20)).astype("f4"))
        tmp.rename(target)
        return 1
    except Exception as e:
        with open(target.parent.parent / "errors.txt", "a") as f:
            f.write(f"{name} {e!r}\n")
        return -1


def track(a):
    path, cal, depth = a
    with np.load(path) as z:
        d, noise = z["d"], z["noise"].astype(float)
    if not 100 <= len(d) <= 40000:
        return path.stem, None
    w, _ = lander.whales(d, cal, depth)
    return path.stem, (w, len(d), noise) if w else None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=["index", "screen", "detect", "track"])
    p.add_argument("args", nargs="+")
    p.add_argument("--jobs", type=int, default=6)
    a = p.parse_args()
    if a.stage == "index":
        work = Path(a.args[1])
        work.mkdir(parents=True)
        files = index(a.args[0])
        (work / "index.json").write_text(json.dumps(dict(deployment=a.args[0], files=files)))
        print(len(files), "files", hour(files[0][0]), hour(files[-1][0]))
        return
    work = Path(a.args[0])
    meta = json.loads((work / "index.json").read_text())
    if a.stage == "screen":
        first = {}
        for name, size in meta["files"]:
            first.setdefault(hour(name), (name, size))
        done = json.loads((work / "screen.json").read_text()) if (work / "screen.json").exists() else {}
        todo = [v for v in first.values() if v[0] not in done]
        with Pool(2 * a.jobs) as pool:
            for i, (n, r) in enumerate(pool.imap_unordered(screen, todo, chunksize=4)):
                done[n] = r
                if i % 1000 == 999:
                    (work / "screen.json").write_text(json.dumps(done))
        (work / "screen.json").write_text(json.dumps(done))
        bad = sum(isinstance(r, str) for r in done.values())
        print(len(done), "hours,", bad, "errors,", sum(passed(r) for r in done.values()), "passed")
    elif a.stage == "detect":
        done = json.loads((work / "screen.json").read_text())
        hours = {hour(n) for n, r in done.items() if passed(r)}
        (work / "clicks").mkdir(exist_ok=True)
        todo = [(n, work / "clicks" / (Path(n).stem + ".npz")) for n, _ in meta["files"] if hour(n) in hours]
        with Pool(a.jobs) as pool:
            r = list(pool.imap_unordered(detect, todo, chunksize=2))
        print(len(todo), "files,", r.count(-1), "errors")
    else:
        site = meta["deployment"].split("/")[0]
        paths = sorted((work / "clicks").glob("*.npz"))
        tables = []
        for q in paths:
            with np.load(q) as z:
                if 30 <= len(z["d"]) <= 40000:
                    tables.append(z["d"])
        cal = lander.fit_up(tables, lander.fit_array(tables))
        for _ in range(2):
            cal = lander.refine_up(tables, cal, lander.DEPTH[site])
        print({k: (np.round(v, 3).tolist() if isinstance(v, (np.ndarray, float)) else v) for k, v in cal.items()})
        with Pool(a.jobs) as pool:
            r = dict(pool.imap_unordered(track, [(q, cal, lander.DEPTH[site]) for q in paths], chunksize=4))
        files = {k + ".flac": v for k, v in r.items() if v}
        with open(a.args[1], "wb") as f:
            pickle.dump(dict(depth=lander.DEPTH[site], station=meta["deployment"], cal=cal, files=files), f)
        print(len(paths), "files,", len(files), "with whales,", sum(len(v[0]) for v in files.values()), "trains")


def passed(r):
    return not isinstance(r, str) and r[0] >= 15 and r[1] < 4.4


if __name__ == "__main__":
    main()
