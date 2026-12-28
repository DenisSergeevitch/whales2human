"""Local copy of the #1857 measurement protocol. No reserved sound."""

import base64
import csv
import hashlib
import io
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np


def csvrows(path, h):
    if hashlib.sha256(path.read_bytes()).hexdigest() != h:
        raise ValueError(f"{path.name} differs from #1857")
    return list(csv.DictReader(path.read_text().splitlines()))


def roster(folder, all_dev=False):
    files = csvrows(
        folder / "files.csv", "7f1c1060241fc6d11641a21a96fafeb68595d27ec22ae1b1984b283da8686bf0"
    )
    trains = csvrows(
        folder / "trains.csv",
        "f4b9157ae8ef92ea8d8648e6f2d140e4404afef1535514aae50cf602ec96e533",
    )
    dates = csvrows(
        folder / "dates.csv", "ccdeff6202496391d4bf63a02b21dca0a54322ca935405f9e9f64faebf9cbeb6"
    )
    eligible = {(r["site"], r["date"].replace("-", "")) for r in dates if r["part"] == "dev"}
    by = defaultdict(list)
    for r in trains:
        by[r["file"]].append(r)
    for f in files:
        name = Path(f["path"]).stem
        rows = by[name]
        if (f["recorder"][:3], name.split(".")[1][:8]) not in eligible:
            raise ValueError(f"{name} outside allowed development dates")
        good = [r for r in rows if r["echo"] == "no"]
        if all_dev or any(
            min(float(v["end_s"]) for v in a) - max(float(v["start_s"]) for v in a) >= 60
            for a in combinations(good, 2)
        ):
            yield name, f, rows


def reconstruct(x, repo):
    sys.path.insert(0, str(repo / "experiments/adeon-onsets"))
    import acoustic

    d = acoustic.detect(x)
    d = d[(d[:, 4] > 4.6) & (d[:, 4] < 5.9) & (d[:, 5] <= 0.2) & (d[:, 6] >= 0.45)]
    a = np.column_stack(
        [d[:, 0] / 16000, 20 * np.log10(d[:, 7]), d[:, 8:10], d[:, 1:4] / d[:, 4:5]]
    )
    keep = []
    for i, row in enumerate(a):
        dup = False
        for j in reversed(keep):
            if row[0] - a[j, 0] >= 0.025:
                break
            if row[4:] @ a[j, 4:] >= np.cos(np.deg2rad(8)):
                dup = True
                break
        if not dup:
            keep.append(i)
    return a[keep]


def tracks(x, partial=False):
    alive = []
    done = []
    gate = np.cos(np.deg2rad(6.5))
    for i, row in enumerate(x):
        done.extend(k for k in alive if row[0] - k[0] > 12)
        alive = [k for k in alive if row[0] - k[0] <= 12]
        u = row[4:]
        dots = np.array([k[1] for k in alive]) @ u if alive else [-1]
        best = np.argmax(dots)
        if dots[best] > gate:
            k = alive[best]
            z = 0.85 * k[1] + 0.15 * u
            k[0], k[1] = row[0], z / np.linalg.norm(z)
            k[2].append(i)
        else:
            alive.append([row[0], u, [i]])
    chains = [
        k[2]
        for k in done + alive
        if len(k[2]) >= 18 and (partial or np.median(x[k[2], 2]) >= 6)
    ]
    chains = [np.asarray(ix)[np.r_[True, np.diff(x[ix, 0]) > 0.03]] for ix in chains]
    if partial:
        return sorted(chains, key=lambda ix: ix[0])
    return sorted(chains, key=lambda ix: (x[ix[0], 0], x[ix[-1], 0]))


def checked_labels(c, f, rows):
    if (
        len(c) != int(f["clicks"])
        or hashlib.sha256(c.tobytes()).hexdigest() != f["clicks_sha256"]
    ):
        raise ValueError("detected clicks differ from #1857")
    chains = tracks(c)
    if len(chains) != len(rows) or len(chains) != int(f["trains"]):
        raise ValueError("number of tracks differs from #1857")
    labels = np.zeros(len(c), int)
    for j, (ix, r) in enumerate(zip(chains, rows), 1):
        if j != int(r["train"]) or len(ix) != int(r["clicks"]):
            raise ValueError(f"track {j} size or index differs from #1857")
        if any(
            abs(c[ix[i], 0] - float(r[key])) > 0.00051
            for i, key in [(0, "start_s"), (-1, "end_s")]
        ):
            raise ValueError(f"track {j} boundary differs from #1857")
        labels[ix] = j
    return labels


def job(args):
    folder, repo, (name, f, rows) = args
    dst = folder / (name + ".npz")
    if dst.exists():
        with np.load(dst, allow_pickle=False) as z:
            c = z["x"]
            if not np.array_equal(z["y"], checked_labels(c, f, rows)):
                raise ValueError(f"{name} cached labels differ from reconstruction")
        return name, "cached-verified", len(c), len(rows)
    x = download(name, f)
    c = reconstruct(x, repo)
    labels = checked_labels(c, f, rows)
    np.savez(dst, x=c, y=labels)
    return name, "verified", len(c), len(rows)


def download(name, f):
    import soundfile as sf

    url = "https://storage.googleapis.com/noaa-passive-bioacoustic/" + f["path"]
    data = subprocess.check_output(["curl", "-fsSL", "--max-time", "90", "--retry", "2", url])
    if (
        len(data) != int(f["bytes"])
        or base64.b64encode(hashlib.md5(data).digest()).decode() != f["md5"]
    ):
        raise ValueError(f"{name} FLAC size or MD5 mismatch")
    x, fs = sf.read(io.BytesIO(data), dtype="float32", always_2d=True)
    if fs != 16000 or x.shape[1] != 4 or abs(len(x) / fs - float(f["seconds"])) > 0.00051:
        raise ValueError(f"{name} sample rate, channel count or duration mismatch")
    return x


if __name__ == "__main__":
    folder, repo = map(Path, sys.argv[1:3])
    all_dev = "all-dev" in sys.argv
    files = list(roster(folder, all_dev))
    if len(files) != (624 if all_dev else 355):
        raise ValueError("unexpected roster size")
    if "single" in sys.argv:
        print(job((folder, repo, files[0])))
    else:
        with ProcessPoolExecutor(max_workers=3) as pool:
            for r in pool.map(job, [(folder, repo, f) for f in files]):
                print(*r, flush=True)
