"""ADEON 2017-2018 bottom landers: four mono 8 kHz files per recording, read with the click tracker of #1254 (commit 3bca269f).

    python3 early.py PARENT hours  PRESENCE.csv DEPLOYMENT WORK [--share 0.25]   recordings in hours marked for sperm whales
    python3 early.py PARENT detect WORK [--both]     stream the audio, keep click tables only
    python3 early.py PARENT track  WORK OUT.pkl      calibrate the array and build one train per whale

PARENT is experiments/adeon of that commit. Audio is upsampled to 16 kHz and band-passed at 1.6-3.8 kHz, so every threshold of the tracker keeps
its unit. --both (development, 16 kHz recordings) also runs the original 2-7.6 kHz detector on the same audio."""
import argparse, csv, datetime as dt, io, json, os, pickle, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k, "1")
sys.path.insert(0, sys.argv[1])
import numpy as np
from scipy.signal import butter, resample_poly
import lander

WIDE, NARROW = lander.SOS, butter(4, [1600, 3800], "band", fs=16000, output="sos").astype(np.float64)
API = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o"
MOST = 160000                 # detections in a recording. #1254 allowed 40,000 in 299 s
CHANNELS = {"ble/adeon_ble_amar501": ("1", "2tr", "3", "4")}

def folders(dep):
    return [dep] if ".1-2-3-4" in dep else [f"{dep}.{c}" for c in CHANNELS.get(dep, "1234")]

def listing(a):
    folder, day = a
    tag = folder.split("_")[-1].split(".")
    pre = tag[0].upper() + "." + ("" if "1-2-3-4" in folder else tag[1][0] + ".") + day
    out, tok = [], None
    while True:
        q = dict(prefix=f"adeon/audio/{folder}/audio/{pre}", maxResults=1000, fields="nextPageToken,items(name,size)")
        if tok: q["pageToken"] = tok
        with urllib.request.urlopen(API + "?" + urllib.parse.urlencode(q), timeout=60) as f: r = json.load(f)
        out += [(x["name"], int(x["size"])) for x in r.get("items", []) if int(x["size"]) > 1e5]; tok = r.get("nextPageToken")
        if not tok: return out

def stamp(name): return name.split(".")[-2][:15]
def when(s): return dt.datetime.strptime(s, "%Y%m%dT%H%M%S")

def hours(presence, dep, work, share):
    with open(presence, encoding="utf-8-sig") as f: r = list(csv.reader(f))
    h = [c.strip() for c in r[0]]; utc = 2; col = [i for i, c in enumerate(h) if "SpermWhale" in c]
    on = sorted({dt.datetime.strptime(x[utc], "%Y-%m-%d %H:%M") for x in r[1:] if any(x[i] == "1" for i in col)})
    if share < 1: on = [on[i] for i in sorted(np.random.default_rng(0).permutation(len(on))[:round(share * len(on))])]
    days = sorted({(t + dt.timedelta(minutes=m)).strftime("%Y%m%d") for t in on for m in (0, 59)}); fs = folders(dep)
    with ThreadPoolExecutor(24) as p: got = list(p.map(listing, [(f, d) for f in fs for d in days]))
    by = {}
    for l in got:
        for n, s in l: by.setdefault(stamp(n), {})[n.split("/")[-3]] = (n, s)
    rec = {s: [v[k.split("/")[-1]] for k in fs] for s, v in sorted(by.items()) if len(v) == len(fs) and any(t <= when(s) < t + dt.timedelta(hours=1) for t in on)}
    Path(work).mkdir(parents=True, exist_ok=True)
    json.dump(dict(deployment=dep, files=rec), open(Path(work) / "index.json", "w"))
    print(h[utc], "|", [h[i] for i in col], "|", len(on), "hours,", len(rec), "recordings,", len({s[:8] for s in rec}), "days,", round(sum(z for v in rec.values() for _, z in v) / 1e9, 1), "GB")

def read(names):
    import soundfile as sf
    def one(n):
        with sf.SoundFile(io.BytesIO(lander.fetch(n))) as f: return f.read(-1, dtype="float32", always_2d=True).T, f.samplerate
    with ThreadPoolExecutor(4) as p: got = list(p.map(one, names))
    n = min(x.shape[1] for x, _ in got)
    return np.concatenate([x[:, :n] for x, _ in got]), got[0][1]

def table(x, sos):
    lander.SOS = sos; silent, nf = lander.quiet(x); d = np.zeros((0, 10))
    if not silent: d, nf = lander.detect(x); d = lander.usable(d)
    return d.astype("f4"), (10 * np.log10(nf + 1e-20)).astype("f4")

def detect(a):
    s, names, work, both = a; done = work / "clicks" / f"{s}.done"
    if done.exists(): return 0
    try:
        x, fs = read(names)
        for y, name in ((x, s),):
            low = y if fs == 8000 else resample_poly(y, 1, 2, axis=1)
            d, nf = table(resample_poly(low, 2, 1, axis=1).astype("f4"), NARROW); np.savez(work / "clicks" / f"X.{name}Z.npz", d=d, noise=nf)
            if both: d, nf = table(y, WIDE); np.savez(work / "wide" / f"X.{name}Z.npz", d=d, noise=nf)
        done.touch(); return 1
    except Exception as e:
        with open(work / "errors.txt", "a") as f: f.write(f"{s} {e!r}\n")
        return -1

def one_track(a):
    path, cal, depth = a
    with np.load(path) as z: d, noise = z["d"], z["noise"].astype(float)
    if not 100 <= len(d) <= MOST: return path.stem, None
    w, _ = lander.whales(d, cal, depth); return path.stem, (w, len(d), noise) if w else None

def track(folder, dep, out, jobs):
    depth = lander.DEPTH[dep.split("/")[0]]; paths = sorted(Path(folder).glob("*.npz")); tables = []
    for q in paths:
        with np.load(q) as z:
            d = z["d"]; tables += [c for q0 in range(0, 1200, 300) for c in [d[(d[:, 0] >= q0) & (d[:, 0] < q0 + 300)]] if 30 <= len(c) <= 40000]   # calibrate on 5 min pieces
    cal = lander.fit_up(tables, lander.fit_array(tables))
    for _ in range(2): cal = lander.refine_up(tables, cal, depth)
    print({k: (np.round(v, 3).tolist() if isinstance(v, (np.ndarray, float)) else v) for k, v in cal.items()})
    with Pool(jobs) as p: r = dict(p.imap_unordered(one_track, [(q, cal, depth) for q in paths], chunksize=4))
    files = {k + ".flac": v for k, v in r.items() if v}
    with open(out, "wb") as f: pickle.dump(dict(depth=depth, station=dep, cal=cal, files=files), f)
    print(len(paths), "segments,", len(files), "with whales,", sum(len(v[0]) for v in files.values()), "trains")

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("parent"); p.add_argument("stage"); p.add_argument("args", nargs="+"); p.add_argument("--share", type=float, default=1); p.add_argument("--both", action="store_true"); p.add_argument("--first", type=int); p.add_argument("--jobs", type=int, default=8)
    a = p.parse_args()
    if a.stage == "hours": hours(*a.args, a.share)
    elif a.stage == "detect":
        w = Path(a.args[0]); m = json.loads((w / "index.json").read_text()); [(w / q).mkdir(exist_ok=True) for q in ("clicks", "wide")]
        todo = [(s, [n for n, _ in v], w, a.both) for s, v in m["files"].items()][:a.first]; t = time.time()
        with Pool(a.jobs) as pool: r = list(pool.imap_unordered(detect, todo))
        print(len(todo), "recordings,", r.count(1), "new,", r.count(-1), "errors,", round(time.time() - t), "s")
    else:
        w = Path(a.args[0]); track(w / (a.args[2] if len(a.args) > 2 else "clicks"), json.loads((w / "index.json").read_text())["deployment"], a.args[1], a.jobs)
