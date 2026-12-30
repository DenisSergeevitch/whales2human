"""Extract Norway controls using the same picker as Lake Zurich.

Reads only the two digest-pinned files in the private directory.
Python 3.10+, NumPy, SciPy and h5py (imported by measure.py).
"""
import argparse
import csv
from pathlib import Path

import numpy as np

from measure import FS, N, MAX, HIGH, filter_track, candidates
from norway_meta import NAME, WANTED, report


BANDS = {"main": HIGH, "wide": (8000, 20000), "narrow": (10000, 18000)}
LEVELS = (10, 50, 200)
ROLES = ("main", "shift", "single", "wide", "narrow")


def volts(path, chunks, chan):
    """Contiguous, little-endian, single precision by the segment checks."""
    result = np.empty(sum(block[chan][1] for block in chunks))
    with path.open("rb") as f:
        pos = 0
        for block in chunks:
            start, n = block[chan]
            f.seek(start)
            result[pos:pos+n] = np.frombuffer(f.read(n*4), dtype="<f4", count=n)
            pos += n
    return result


def rms(x):
    return 1000 * np.sqrt(np.mean(x*x))


def get_rows(path):
    assert (FS, N, MAX, HIGH) == (50000, 10000, 20000, (10000, 20000))
    chunks, intervals = report(path)
    x = volts(path, chunks, WANTED[0])
    slots = {}
    level_rms = {}
    for level in LEVELS:
        a,b = intervals[f"{level} mV"]
        level_rms[level] = rms(x[a:b])
        for j in range(1,9):
            t = a + j*FS
            assert t+max(N+MAX,N+FS//2) <= b
            slots[level,j] = t
    rows = []
    for band, hz in BANDS.items():
        ref = filter_track(x, hz)
        for chan in WANTED[1:] + (("single",) if band=="main" else ()):
            if chan == "single":
                raw = np.r_[np.zeros(109), x[:-109]]
                methods = ["single"]
            else:
                raw = volts(path, chunks, chan)
                methods = [band, "shift"] if band=="main" else [band]
            y = filter_track(raw, hz)
            del raw
            for method in methods:
                for (level,j),t in slots.items():
                    s = t + (FS//2 if method=="shift" else 0)
                    drive = ref[s:s+N]
                    pressure = y[t:t+N+MAX]
                    found = sorted(candidates(drive, pressure))
                    first = " ".join(f"{lag:.12f},{height:.12f}" for lag,height in found)
                    gap = f"{found[1][0]-found[0][0]:.12f}" if len(found)>=2 else "-"
                    rows.append((level,method,chan.split()[-1],j,
                                 f"{level_rms[level]:.12f}",f"{rms(x[s:s+N]):.12f}",
                                 first or "-",gap))
            del y
    assert len(rows)==408
    return sorted(rows, key=lambda r:(r[0], ROLES.index(r[1]), r[2:4]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache",type=Path)
    p.add_argument("output",type=Path)
    args = p.parse_args()
    args.output.mkdir(exist_ok=False,parents=True)
    out = args.output / "norway.tsv"
    rows = get_rows(args.cache / NAME)
    with out.open("x",newline="",encoding="utf-8") as f:
        w=csv.writer(f,delimiter="\t",lineterminator="\n")
        w.writerow(["mV","method","channel","j","level_rms_mV","window_rms_mV",
                    "peaks_samples_height","first_gap_samples"])
        w.writerows(rows)
    print(len(rows),"rows")


if __name__ == "__main__":
    main()
