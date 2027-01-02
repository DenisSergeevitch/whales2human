"""Do hunting whales go on hunting when slow clicks begin, in the hours that T-2038 never read? See plan.md.

    python3 hours.py list WORK                 the archive's own listing of the three recorders: inputs.csv.gz, batches.csv.gz
    python3 hours.py clicks WORK NAME          from the audio: clicks with directions for the recordings of WORK/NAME.txt, sound not kept

Clicks, directions, rows and listeners are those of ../slow-listeners/slow.py, unchanged."""
import csv
import gzip
import hashlib
import base64
import io
import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "slow-listeners"
sys.path[:0] = [str(OLD), str(HERE.parent / "adeon")]
API = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o"
SEASON = dict(AMAR511="2022", AMAR700="2023", AMAR370="2024")


def listing(amar):
    import slow
    out, token = [], None
    while True:
        q = dict(prefix=f"aeon/audio/{slow.FOLDER[amar]}.1-2-3-4.16000/audio/", maxResults=1000, fields="nextPageToken,items(name,size,md5Hash)")
        if token:
            q["pageToken"] = token
        with urllib.request.urlopen(API + "?" + urllib.parse.urlencode(q), timeout=120) as f:
            r = json.load(f)
        out += [(x["name"], int(x["size"]), x["md5Hash"]) for x in r.get("items", []) if x["name"].endswith((".wav", ".flac"))]
        token = r.get("nextPageToken")
        if not token:
            return sorted(out)


def make_list(work):
    """inputs: every file, read by T-2038 or not. batches: unread hours of both test recorders, shuffled once, cut in ten"""
    with gzip.open(work / "inputs.csv.gz", "wt", newline="") as g:
        w = csv.writer(g)
        w.writerow(["recording", "path", "bytes", "md5", "read_by_T2038", "hour"])
        hours = {}
        for amar, s in SEASON.items():
            read = {r["recording"] for r in csv.DictReader(open(OLD / f"{s}-recordings.csv"))}
            files = [(Path(n).stem, n, b, m) for n, b, m in listing(amar)]
            known = {f[0] for f in files}
            assert read <= known, f"{amar}: {len(read - known)} read recordings are not listed"
            used = {r[:-5] for r in read}
            for name, n, b, m in files:
                w.writerow([name, n, b, m, int(name in read), name[:-5]])
                if name[:-5] not in used:
                    hours.setdefault(name[:-5], []).append((name, b))
            own = [h for h in hours if h.startswith(amar)]
            part = sum(f[0] not in read and f[0][:-5] in used for f in files)
            print(f"{amar}: {len(files)} files, {len(read)} read by T-2038, {sum(len(hours[h]) for h in own)} in {len(own)} unread hours, {part} unread files in partly read hours left out")
    with gzip.open(work / "batches.csv.gz", "wt", newline="") as g:
        w = csv.writer(g)
        w.writerow(["batch", "recording", "bytes"])
        for what, amars, seed in (("trial", ("AMAR700",), 3), ("test", ("AMAR511", "AMAR370"), 20270102)):
            u = sorted((h for h in hours if h.startswith(amars)), key=lambda h: h.split(".")[1])
            order = np.random.default_rng(seed).permutation(len(u))
            for k, part in enumerate(np.array_split(order, 10)):
                for i in part:
                    for name, b in hours[u[i]]:
                        w.writerow([f"{what}{k}", name, b])


def one(a):
    """Clicks of one recording as slow.clicks() makes them, with the SHA-256 of the file and a check of the archive's MD5"""
    import lander
    import soundfile as sf
    name, path, md5, target = a
    if target.exists():
        return None
    raw = lander.fetch(path)
    if base64.b64encode(hashlib.md5(raw).digest()).decode() != md5:
        raise SystemExit(f"{name}: MD5 differs from the listing")
    with sf.SoundFile(io.BytesIO(raw)) as f:
        if f.samplerate != lander.FS or f.channels != 4:
            raise SystemExit(f"{name}: {f.samplerate} Hz, {f.channels} channels")
        x = f.read(-1, dtype="float32").T
    zero = 0                                                     # longest block of exactly repeated samples on hydrophone 1, in samples
    same = np.flatnonzero(np.diff(np.r_[1, np.diff(x[0]), 1] != 0))
    if len(same):
        zero = int(np.diff(same).max()) if len(same) > 1 else 0
    silent, nf = lander.quiet(x, lander.SOS)
    d = np.zeros((0, 10))
    if not silent:
        d, nf = lander.detect(x)
        d = lander.usable(d)
    tmp = target.with_suffix(".tmp.npz")
    np.savez(tmp, d=d.astype("f4"), noise=(10 * np.log10(nf + 1e-20)).astype("f4"))
    tmp.rename(target)
    return name, hashlib.sha256(raw).hexdigest(), x.shape[1], zero, len(d)


def clicks(work, name):
    todo = [x.strip() for x in open(work / f"{name}.txt") if x.strip()]
    info = {r["recording"]: r for r in csv.DictReader(gzip.open(work / "inputs.csv.gz", "rt"))}
    (work / name / "clicks").mkdir(parents=True, exist_ok=True)
    jobs = [(r, info[r]["path"], info[r]["md5"], work / name / "clicks" / f"{r}.npz") for r in todo]
    jobs = [j for j in jobs if not j[3].exists()]
    t = time.time()
    with open(work / name / "files.csv", "a") as g, ProcessPoolExecutor(8, mp_context=get_context("fork")) as p:
        for i, r in enumerate(p.map(one, jobs, chunksize=2)):
            if r:
                g.write(",".join(map(str, r)) + "\n")
                g.flush()
            if i % 500 == 499:
                print(i + 1, f"{time.time() - t:.0f} s", flush=True)
    print(f"{name}: {len(jobs)} files in {time.time() - t:.0f} s")


if __name__ == "__main__":
    what, work, *a = sys.argv[1:]
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    make_list(work) if what == "list" else clicks(work, *a)
