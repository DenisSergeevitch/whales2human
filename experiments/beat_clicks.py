"""Usage: python3 -I experiments/beat_clicks.py DATA_DIR [--fetch] [--only DATE ...] [--minutes N] [--procs N]

The click tables of beat_pace.py: every sperm whale click of four close encounters in NOAA's towed-array recordings off
Hawaii (S08, HICEAS 2017), with its time and the direction it came from. The detector is that of #1090, unchanged:
DATA_DIR/t1090/array_codas.py, checked by SHA-256. Needs numpy, scipy and the flac command.

--fetch downloads the minutes listed in beat-clicks.md5 that are not in DATA_DIR/S08C yet and keeps them at 50 kHz (167 GB
pass through, about 20 GB stay). Without it, those minutes become DATA_DIR/S08K/DATE.npy: one row per click, its time since the
first minute in 10 us and its delay between the two ends of the array in 0.1 us. --minutes N takes only the first N
minutes of each encounter and compares their clicks with the published table instead of writing one.
"""

import argparse
import hashlib
import importlib.util
import multiprocessing
import subprocess
import urllib.request
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

DETECTOR = "e410175582eb2c56515230920f919802656f1e2fa5f701708216fcd93b480f1f"
# Two neighbouring hydrophones, one at the other end of the array (counted from 0), and the ratio of the long delay to the
# short one, measured on loud clicks as in #1090.
WIRING = {
    "2017-07-16": ((3, 4), 1, -38.05),
    "2017-07-31": ((3, 4), 1, -38.70),
    "2017-09-18": ((0, 1), 3, 44.79),
    "2017-10-28": ((4, 5), 2, -28.32),
}


def detector(data):
    path = data / "t1090" / "array_codas.py"
    if hashlib.sha256(path.read_bytes()).hexdigest() != DETECTOR:
        raise SystemExit("SHA-256 mismatch for array_codas.py")
    spec = importlib.util.spec_from_file_location("array_codas", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def manifest():
    """{date: [(name without extension, MD5 of NOAA's file, its name in the bucket)]}, in order of time."""
    out = {}
    for line in Path(__file__).with_name("beat-clicks.md5").read_text().splitlines():
        md5, name, date = line.split()
        out.setdefault(date, []).append((Path(name).stem, md5, name))
    return out


def fetch(job):
    """One minute from NOAA, checked and written at 50 kHz as #1090's fetch does."""
    data, stem, md5, name = job
    out = data / "S08C" / f"{stem}.flac"
    if out.exists():
        return
    ac = detector(data)
    raw = urllib.request.urlopen(ac.BUCKET + name).read()
    if hashlib.md5(raw).hexdigest() != md5:
        raise SystemExit(f"MD5 mismatch for {name}")
    y = np.stack([resample_poly(c, 1, 10) for c in ac.samples(raw).astype(np.float32)])
    y = np.clip(np.rint(y), -32768, 32767).astype("<i2").T
    flags = ["--force-raw-format", "--endian=little", "--sign=signed", "--channels=6", "--bps=16"]
    command = ["flac", "-s", "-3", *flags, f"--sample-rate={ac.FS}", "-o", str(out), "-"]
    subprocess.run(command, input=y.tobytes(), check=True)


def minute(job):
    """The clicks of one minute that are not another species' (as #1090 decides by their high frequencies)."""
    data, date, start, stem, before, after = job
    ac = detector(data)
    c, _ = ac.clicks(ac.audio(data, stem, before, after), WIRING[date])
    t = c[:, 0] - ac.MARGIN
    c, t = c[(t >= 0) & (t < ac.MINUTE)], t[(t >= 0) & (t < ac.MINUTE)]
    keep = c[:, 3] < ac.HIGH
    return np.column_stack([np.rint((start + t[keep]) * 1e5), np.rint(c[keep, 2] * 1e4)]).astype("<i4")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--only", nargs="+", default=list(WIRING), metavar="DATE")
    ap.add_argument("--minutes", type=int, metavar="N")
    ap.add_argument("--procs", type=int, default=1)
    args = ap.parse_args()
    files, ac = manifest(), detector(args.data)
    for folder in ("S08C", "S08K"):
        (args.data / folder).mkdir(exist_ok=True)
    with multiprocessing.get_context("fork").Pool(args.procs) as pool:
        for date in args.only:
            some = files[date][: args.minutes + 1 if args.minutes else None]  # one more, for the end of the last minute
            if args.fetch:
                pool.map(fetch, [(args.data, *x) for x in some], chunksize=1)
                continue
            stems = [stem for stem, *_ in some]
            jobs = [
                (args.data, date, (ac.when(x[0]) - ac.when(stems[0])).total_seconds(), *x)
                for part in ac.segments(stems)
                for x in ac.neighbours(part)
            ]
            clicks = np.concatenate(pool.map(minute, jobs[: args.minutes], chunksize=1))
            clicks = clicks[np.argsort(clicks[:, 0], kind="stable")]
            path = args.data / "S08K" / f"{date}.npy"
            if args.minutes:
                table = np.load(path)
                same = np.array_equal(clicks, table[table[:, 0] < args.minutes * ac.MINUTE * 1e5])
                print(
                    f"{date}: {len(clicks)} clicks in the first {args.minutes} minutes, identical to the table: {same}"
                )
            else:
                np.save(path, clicks)
                print(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}  {len(clicks)} clicks", flush=True)


if __name__ == "__main__":
    main()
