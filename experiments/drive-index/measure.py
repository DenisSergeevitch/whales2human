"""Measure signed peaks in two white-noise windows. No search by geometry."""

from collections import defaultdict
import csv
from hashlib import sha256
import math
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, correlate, sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import recount as rc


BAND = butter(4, [3000, 22000], fs=100000, btype="bandpass", output="sos")


def filtered(path):
    x = np.fromfile(path, dtype="<f4").astype(float)
    assert x.shape == (125000,) and np.isfinite(x).all()
    if np.ptp(x) == 0:
        print("flat", path.name)
        return x * 0, True
    return sosfiltfilt(BAND, x), False


def pair(x, y, lo, hi, shift):
    results = []
    for start in (3000, 20000):
        length = 10000
        a = x[start:start + length]
        b = y[start + lo + shift:start + hi + shift + length]
        assert len(b) == hi - lo + length
        a = a - a.mean()
        b = b - b.mean()
        cum = np.r_[0., np.cumsum(b)]
        sq = np.r_[0., np.cumsum(b * b)]
        den2 = sq[length:] - sq[:-length] - (cum[length:] - cum[:-length]) ** 2 / length
        den = np.sqrt(np.maximum(0, den2) * np.sum(a * a))
        num = correlate(b, a, mode="valid", method="fft")
        scores = np.divide(num, den, where=den > 0, out=np.zeros_like(num))
        q = int(np.argmax(np.abs(scores)))
        assert abs(scores[q]) <= 1 + 1e-8
        results.append((q + lo, float(scores[q])))
    return (results[0][0], results[1][0], results[0][1], results[1][1])


def verify(source):
    files = {}
    with (HERE / "cuts.tsv").open("r", encoding="ascii") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            name = row["cut"]
            if Path(name).name != name:
                raise ValueError(name)
            assert files.setdefault(name, row["sha256"]) == row["sha256"]
    assert len(files) == 130
    by_sha = defaultdict(list)
    for name, sha in files.items():
        if sha256((source / name).read_bytes()).hexdigest() != sha:
            raise ValueError(f"Mismatch in {name}")
        by_sha[sha].append(name)
    print("verified", len(files), "distinct cuts or position tables")
    print("exact duplicates", [v for v in by_sha.values() if len(v) > 1])
    return files


def measure(source, output):
    files = verify(source)
    v, p, distinct, model = {}, {}, {}, {}
    for i in rc.SLOTS:
        seen = set()
        for h in ("speaker", *rc.INPUTS):
            name = f"v{i}.{h}.f32"
            v[i, h], flat = filtered(source / name)
            distinct[i, h] = int(not flat and files[name] not in seen)
            seen.add(files[name])
        x = np.fromfile(source / f"x{i}.f64", "<f8").reshape(5, 3)
        for b, pos in zip(rc.BUOYS, x[1:], strict=True):
            p[i, b], _ = filtered(source / f"p{i}.{b}.f32")
            model[i, b] = math.dist(x[0], pos) * 100000 / 1469.1 + 95
    with output.open("w", encoding="ascii", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(rc.FIELDS)
        for i in rc.SLOTS:
            for h in rc.INPUTS:
                for shift in rc.SHIFTS:
                    peaks = pair(v[i, "speaker"], v[i, h], -20, 400, shift)
                    writer.writerow((i, i, "-", h, shift, distinct[i, h], *peaks, 0))
        for i, j in rc.CELLS:
            for b in rc.BUOYS:
                for h in ("speaker", *rc.INPUTS):
                    for shift in rc.SHIFTS:
                        peaks = pair(v[i, h], p[j, b], -1000, 65000, shift)
                        writer.writerow((i, j, b, h, shift, distinct[i, h], *peaks, model[j, b]))
    rc.report(rc.read(output))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled.")
    source, output = map(Path, sys.argv[1:])
    if output.exists():
        raise ValueError("Choose a new features path")
    measure(source, output)
