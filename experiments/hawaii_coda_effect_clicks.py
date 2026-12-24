"""Usage: python3 -I experiments/hawaii_coda_effect_clicks.py DATA_DIR [--fetch | --wiring] [--only DETECTION ...] [--procs N]

The held-out click tables of hawaii_coda_effect.py from NOAA's audio (S08), with the detector of #1090, unchanged.
hawaii-coda-effect-minutes.txt lists every minute (MD5 of NOAA's file, its name in the bucket, detections) and
hawaii-coda-effect-detections.csv every detection with its wiring: two neighbouring hydrophones, one of the other end of
the array (counted from 0) and the ratio of the long delay to the short one.

--fetch downloads the minutes, checks them and keeps them at 50 kHz in DATA_DIR/S08C. No flag makes the tables from them
and compares each with its SHA-256 in hawaii-coda-effect-clicks.txt; nothing is written. --wiring measures the wiring
again on loud clicks and ship noise and compares it with the list; it needs the minutes of every detection of the same
ship and array. Needs numpy, scipy and the flac command.
"""

import argparse
import csv
import hashlib
import multiprocessing
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import array_codas as ac

HERE = Path(__file__).resolve().parent
OWN = (20, 0.8, 3)  # loud clicks within 1 ms of the ratio, their share, and minutes with loud clicks
NOISE = ((0, 3), (0, 4), (1, 4))  # hydrophones between which ship noise is compared


def minutes():
    """{detection: [stem]} in order of time, and {stem: (MD5, name in the bucket)}."""
    out, files = defaultdict(list), {}
    for line in (HERE / "hawaii-coda-effect-minutes.txt").read_text().splitlines():
        md5, name, detections = line.split()
        files[Path(name).stem] = md5, name
        for d in detections.split(","):
            out[d].append(Path(name).stem)
    return {d: sorted(s, key=ac.when) for d, s in out.items()}, files


def listed():
    with (HERE / "hawaii-coda-effect-detections.csv").open() as f:
        return {f"{r['cruise']}-{r['detection']}": r for r in csv.DictReader(f)}


def fetch(job):
    """As #1090's fetch, but with NOAA's MD5."""
    data, stem, (md5, name) = job
    out = data / "S08C" / f"{stem}.flac"
    if out.exists():
        return
    raw = ac.urllib.request.urlopen(ac.BUCKET + name).read()
    if hashlib.md5(raw).hexdigest() != md5:
        raise SystemExit(f"MD5 mismatch for {name}")
    y = np.stack([ac.resample_poly(c, 1, 10) for c in ac.samples(raw).astype(np.float32)])
    y = np.clip(np.rint(y), -32768, 32767).astype("<i2").T
    flags = ["--force-raw-format", "--endian=little", "--sign=signed", "--channels=6", "--bps=16"]
    command = ["flac", "-s", "-3", *flags, f"--sample-rate={ac.FS}", "-o", str(out), "-"]
    subprocess.run(command, input=y.tobytes(), check=True)


# ---------------------------------------------------------------- tables


def clicks(job):
    """One minute as beat_clicks.py makes it. A file that stops early gives no clicks after its end."""
    data, start, wire, stem, before, after = job
    length = ac.samples(data / "S08C" / f"{stem}.flac").shape[1] / ac.FS
    c, _ = ac.clicks(ac.audio(data, stem, before, after), wire)
    t = c[:, 0] - ac.MARGIN
    keep = (t >= 0) & (t < (length if length < ac.MINUTE - 0.01 else ac.MINUTE)) & (c[:, 3] < ac.HIGH)
    return np.column_stack([np.rint((start + t[keep]) * 1e5), np.rint(c[keep, 2] * 1e4)]).astype("<i4")


def tables(data, some, pool):
    pinned = {x.split()[0]: x.split()[1] for x in (HERE / "hawaii-coda-effect-clicks.txt").read_text().splitlines()}
    stems, rows = minutes()[0], listed()
    same = 0
    for d in some:
        r = rows[d]
        name = f"{r['date']}-{r['detection']}"
        if name not in pinned:
            continue
        a, b = map(int, r["pair"].split())
        wire = (a, b), int(r["far"]), float(r["ratio"])
        first = ac.when(stems[d][0])
        jobs = [
            (data, (ac.when(x[0]) - first).total_seconds(), wire, *x)
            for part in ac.segments(stems[d])
            for x in ac.neighbours(part)
        ]
        x = np.concatenate(pool.map(clicks, jobs, chunksize=1))
        x = x[np.argsort(x[:, 0], kind="stable")]
        ok = hashlib.sha256(x.tobytes()).hexdigest() == pinned[name]
        same += ok
        print(f"{name}: {len(jobs)} minutes, {len(x)} clicks, {'same' if ok else 'NOT the same'} as the published table", flush=True)
    print(f"{same} tables the same")


# ---------------------------------------------------------------- wiring


def loud(job):
    data, stem = job
    rms, found = ac.loud((data, stem))
    return rms, [found[k] for k in ac.PAIRS]


def ahead(job):
    """Is hydrophone 0 nearer the ship? Peak of the whitened correlation at 10 to 32 ms, for both signs of the lag."""
    data, stem = job
    size = 8192
    x = ac.samples(data / "S08C" / f"{stem}.flac").astype(np.float32)
    n = x.shape[1] // size
    s = np.fft.rfft(x[:, : n * size].reshape(6, n, size) * np.hanning(size), axis=2)
    f = np.fft.rfftfreq(size, 1 / ac.FS)
    s = np.where((f > 300) & (f < 4000), s / np.maximum(np.abs(s), 1e-6), 0)
    ms = ((np.arange(size) + size // 2) % size - size // 2) / ac.FS * 1000
    out = []
    for a, b in NOISE:
        r = np.fft.irfft((np.conj(s[a]) * s[b]).mean(0), size)
        out.append([np.abs(r[(sign * ms > 10) & (sign * ms < 32)]).max() / np.abs(r).std() for sign in (1, -1)])
    return out


def combinations(found):
    """Every pair and far hydrophone with its ratio, best first (the rule of array_codas.calibrate)."""
    out = []
    for i, (pair, far) in enumerate(ac.PAIRS):
        q = np.array([row for _, rows in found for row in rows[i]]).reshape(-1, 2)
        if len(q) > 9:
            ratio = np.median(q[:, 1] / q[:, 0])
            agree = int((np.abs(q[:, 1] - ratio * q[:, 0]) * 1000 / ac.FS < ac.AGREE).sum())
            seen = sum(len(rows[i]) > 0 for _, rows in found)
            out.append((agree, len(q), seen, pair, far, round(float(ratio), 2)))
    return sorted(out, key=lambda c: c[:2], reverse=True)


def usable(rms):
    """Hydrophones that are neither dead nor three times noisier than their own array."""
    out = []
    for i, v in enumerate(rms):
        array = [x for x in rms[i // 3 * 3 : i // 3 * 3 + 3] if x > 5]
        if v > 5 and v < 3 * np.median(array):
            out.append(i)
    return out


def quiet(rms, pair, far):
    """Noise only: is the far hydrophone within 3 times its array's quietest, and within 5 times of the pair?"""
    low = min((v for v in rms[far // 3 * 3 : far // 3 * 3 + 3] if v > 10), default=0)
    two = [rms[k] for k in pair]
    return rms[far] < 3 * low and rms[far] < 5 * min(two) and max(two) < 5 * rms[far]


def wiring(data, some, pool):
    """A detection's own loud clicks decide if there are enough. Otherwise those of all detections with the same ship,
    array and order of the hydrophones do. Otherwise it is left out. Published wirings are kept as they are."""
    stems, rows = minutes()[0], listed()
    enough = lambda c: c[0] >= OWN[0] and c[0] / c[1] >= OWN[1] and c[2] >= OWN[2]
    info, shared = {}, defaultdict(list)
    for d in some:
        r = rows[d]
        if r["left_out"].startswith("three"):
            continue
        found = pool.map(loud, [(data, s) for s in stems[d]], chunksize=1)
        pick = sorted(set(np.linspace(0, len(stems[d]) - 1, min(12, len(stems[d]))).round().astype(int)))
        plus, minus = np.median(np.median(pool.map(ahead, [(data, stems[d][i]) for i in pick]), 0), 0)
        order = None if max(plus, minus) < 7 or max(plus, minus) <= 1.2 * min(plus, minus) else int(plus <= minus)
        rms = [round(float(v), 1) for v in np.median([f[0] for f in found], 0)]
        good = [c for c in combinations(found) if enough(c) and {*c[3], c[4]} <= set(usable(rms))]
        if good:
            order = int((good[0][5] > 0) != (good[0][3][0] < 3))
            shared[r["cruise"], r["array_from"], order] += found
        info[d] = rms, good, order
    differ = 0
    for d, (rms, good, order) in info.items():
        r, best, how = rows[d], None, "none"
        if r["wiring"] == "published":
            continue
        if good:
            best, how = good[0], "own"
        elif order is not None and len(usable(rms)) > 3:
            for c in combinations(shared.get((r["cruise"], r["array_from"], order), [])):
                if enough(c) and {*c[3], c[4]} <= set(usable(rms)) and quiet(rms, *c[3:5]):
                    best, how = c, "period"
                    break
        now = (how, f"{best[3][0]} {best[3][1]}", str(best[4]), best[5]) if best else ("none", "", "", None)
        then = (r["wiring"] or "none", r["pair"], r["far"], float(r["ratio"]) if r["ratio"] else None)
        differ += now != then
        print(d, *now, "as listed" if now == then else f"LISTED AS {then}", flush=True)
    print(f"{differ} detections differ from the list")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--fetch", action="store_true")
    mode.add_argument("--wiring", action="store_true")
    ap.add_argument("--only", nargs="+", metavar="DETECTION", help="such as 1705-98")
    ap.add_argument("--procs", type=int, default=1)
    a = ap.parse_args()
    stems, files = minutes()
    some = a.only or list(listed())
    with multiprocessing.get_context("fork").Pool(a.procs) as pool:
        if a.fetch:
            (a.data / "S08C").mkdir(parents=True, exist_ok=True)
            names = dict.fromkeys(s for d in some for s in stems[d])
            pool.map(fetch, [(a.data, s, files[s]) for s in names], chunksize=1)
        elif a.wiring:
            wiring(a.data, some, pool)
        else:
            tables(a.data, some, pool)


if __name__ == "__main__":
    main()
