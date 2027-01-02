"""From click lists to rows and cases at 16 starts of the bearing grid. No change at a beginning is computed here.

    python3 table.py WORK NAME [NAME ...]      WORK/NAME/rows.csv.gz, cases.csv.gz, recordings.csv.gz
    python3 table.py count WORK NAME [...]     gate G4: cases, weeks, steady rows, beats at the published start. Counts only

A case is one listener at one beginning. start 0 is the published grid, start k adds k quarter degrees to every bearing."""
import csv
import gzip
import json
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / x) for x in ("slow-listeners", "adeon", "near-quiet")]
import lander
import slow
from beat import chains

STEADY, BEAT = 0.06, 0.10
SEASON = dict(AMAR511="2022", AMAR700="2023", AMAR370="2024")
CAL = {k: {x: np.array(y) for x, y in v.items()} for k, v in json.loads((HERE.parent / "slow-listeners/array.json").read_text()).items()}
turn = slow.turn


def located(path):
    """Times, bearings, SNR and low share of the clicks that lie on the array, as slow.recording() takes them"""
    with np.load(path) as z:
        d, noise = z["d"], z["noise"]
    if len(d) >= 5:
        cal = CAL[SEASON[path.stem.split(".")[0]]]
        d, u = lander.directions(d, cal, 11.8)
        if len(d) >= 5:
            return d[:, 0].astype(float), lander.azel(u, cal["up"])[0], d[:, 1], d[:, 9], noise
    return None, None, None, None, noise


def steps(x, seconds):
    return np.histogram(x, np.arange(0, seconds + slow.BIN, slow.BIN))[0]


def code(n):
    return "".join(np.base_repr(min(k, 35), 36) for k in n)


def beat(x, seed):
    """Share of the clicks in a chain beyond chance, as beat.py"""
    r = np.random.default_rng(seed)
    return (chains(x) - np.mean([chains(x + r.uniform(-0.15, 0.15, len(x))) for _ in range(3)])) / len(x)


def extract(name, t, az, snr, low, seconds, seed=0):
    """Rows, listeners and the caller's own usual clicks, at one grid start"""
    b = slow.bouts(t, az, snr, low)
    who = [("listener", c, x) for c, x in slow.listeners(t, az, [v[5] for v in b])]
    for v in b:
        x = np.sort(t[abs(turn(az - v[5])) < 6])
        i = np.diff(x)
        near = (np.r_[9, i] < 1.6) | (np.r_[i, 9] < 1.6)
        who.append(("caller", v[5], x[near & (np.minimum(np.r_[9, i], np.r_[i, 9]) > 0.25)]))
    def gaps(x):                                                 # usual intervals, in the step in which each ends: a listener needs 20 of them
        d = np.diff(x)
        return steps(x[1:][(d > 0.25) & (d < 1.6)], seconds)
    return b, [(w, c, steps(x, seconds), beat(x, seed) if w == "listener" and len(x) else 0.0, gaps(x)) for w, c, x in who]


def one(path):
    t, az, snr, low, noise = located(path)
    seconds = len(noise)
    rows, heard, whales = [], [], 0
    if t is not None:
        whales = len(slow.listeners(t, az, []))
        seed = zlib.crc32(path.stem.encode())
        turns = [turn(az + 0.25 * k) for k in range(16)]
        if not any(slow.bouts(t, a, snr, low) for a in turns):    # listeners are written at all starts if there is a row at any, for the moved rows of rule 8
            turns = []
        for k in range(len(turns)):
            b, h = extract(path.stem, t, turns[k], snr, low, seconds, seed)
            rows += [(path.stem, k, *v) for v in b]
            heard += [(path.stem, k, *v) for v in h]
    lost = int((~np.isfinite(noise[:-1]) | (noise[:-1] < -150)).sum())                 # seconds without any sound: the recording is left out (rule 13)
    return path.stem, 0 if lost else seconds, whales, float(np.median(noise)) if len(noise) else 0.0, rows, heard


def write(path, head, rows):
    with gzip.GzipFile(path, "wb", mtime=0) as f:
        f.write((head + "\n" + "".join(",".join(r) + "\n" for r in rows)).encode())


def table(work, name):
    paths = sorted((work / name / "clicks").glob("*.npz"))
    want = {x.strip() for x in open(work / f"{name}.txt") if x.strip()}
    assert {p.stem for p in paths} == want, f"{name}: {len(paths)} of {len(want)} recordings have clicks"
    with ProcessPoolExecutor(4, mp_context=get_context("fork")) as p:
        out = list(p.map(one, paths, chunksize=16))
    write(work / name / "recordings.csv.gz", "recording,seconds,whales,noise", [(n, str(s), str(w), f"{q:.1f}") for n, s, w, q, _, _ in out])
    write(work / name / "rows.csv.gz", "recording,start,begin,end,clicks,gap,scatter,bearing,snr,low",
          [(r[0], str(r[1]), f"{r[2]:.2f}", f"{r[3]:.2f}", str(r[4]), f"{r[5]:.2f}", f"{r[6]:.3f}", f"{r[7]:.1f}", f"{r[8]:.1f}", f"{r[9]:.2f}") for o in out for r in o[4]])
    write(work / name / "listeners.csv.gz", "recording,start,who,bearing,beat,clicks_in_5s,gaps_in_5s", [(h[0], str(h[1]), h[2], f"{h[3]:.1f}", f"{h[5]:.3f}", code(h[4]), code(h[6])) for o in out for h in o[5]])
    print(f"{name}: {len(out)} recordings, {sum(o[1] == 0 for o in out)} with lost seconds, {sum(0 < o[1] < 240 for o in out)} shorter than 240 s, {sum(any(r[1] == 0 for r in o[4]) for o in out)} with a row at start 0")


def load(work, names):
    """Recordings, rows and listeners by (start, recording). Recordings under 240 s are left out (rule 13)"""
    R, B, L = {}, {}, {}
    for n in names:
        rd = lambda f: csv.DictReader(gzip.open(work / n / f, "rt"))
        for r in rd("recordings.csv.gz"):
            if int(r["seconds"]) >= 240:
                R[r["recording"]] = int(r["seconds"])
        for r in rd("rows.csv.gz"):
            if r["recording"] in R:
                B.setdefault((int(r["start"]), r["recording"]), []).append({k: float(v) for k, v in r.items() if k not in ("recording", "start")})
        parts = sorted(p.name for p in (work / n).glob("listeners*.csv.gz"))      # one file, or one for each grid start
        for r in (r for p in parts for r in rd(p)):
            if r["recording"] in R:
                L.setdefault((int(r["start"]), r["recording"]), []).append((r["who"], float(r["bearing"]), float(r["beat"]), *(np.array([int(c, 36) for c in r[x]]) for x in ("clicks_in_5s", "gaps_in_5s"))))
    return R, B, L


def beginnings(b, seconds, window=60):
    last = -1e9
    for v in sorted(b, key=lambda v: v["begin"]):
        if v["begin"] - last > slow.QUIET and window <= v["begin"] <= seconds - window:
            yield v
        last = v["begin"]


def count(work, names):
    R, B, L = load(work, names)
    C = [(n, v["begin"], v["scatter"] < STEADY, bt >= BEAT) for (k, n), b in B.items() if k == 0 for v in beginnings(b, R[n]) for w, c, bt, *_ in L[k, n] if w == "listener"]
    weeks = {slow.minute(c[0]) // 10080 for c in C}
    rows = sum(len(b) for (k, n), b in B.items() if k == 0)
    print(f"{' '.join(names)}: {len(R)} recordings, {rows} rows, {len({c[:2] for c in C})} beginnings with a listener, {len(C)} cases in {len(weeks)} weeks, {sum(c[2] for c in C)} at steady rows, {sum(c[3] for c in C)} with a beat")
    return len(C), len(weeks)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "count":
        count(Path(a[1]), a[2:])
    else:
        for n in a[1:]:
            table(Path(a[0]), n)
