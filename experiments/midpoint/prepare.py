"""Rebuild S09 inputs from original HDF5s or their public HTTP byte ranges. No notebooks."""

import argparse
import csv
import hashlib
import io
import os
import time
from collections import defaultdict
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
RATE = 100000
GRIDS = {
    "074506": "2024-01-12--07-45-06--01-33-37.hdf5",
    "094029": "2024-01-12--09-40-29--01-18-54.hdf5",
    "111658": "2024-01-12--11-16-58--01-20-09.hdf5",
}
EXTRA = {
    "labels": (
        "2023-12-19--21-55-13--01-42-19_1310_B.f32",
        "00ce7afbeb429733bd4890ae86c933df6662eea06bcdac93d15c0e61c02756a5",
    )
}
SETS = ("buoys-dev", "buoys-test", "extension", "check-windows", "witness", "labels", "calibration", "triangle")
JAN11 = "2024-01-11--08-00-48--04-35-27.hdf5"
TRACK_SHA = "eeb2198a9c7d4b0ab0dc3e8389ffdc5e2912c9a9c46b2ba9980a4b3ee0407455"


class Ranges(io.RawIOBase):
    """A bounded read-only file for h5py. Check each response before consuming it."""

    block = 2**21

    def __init__(self, name):
        import requests

        base = os.environ["WHALESONIC_RECORDINGS"].rstrip("/")
        if not base.startswith("https://libdrive.ethz.ch/") or not base.endswith("/Recordings"):
            raise ValueError("Use the public HTTPS Recordings directory from the ETH repository")
        self.url = base + "/" + name
        self.http = requests.Session()
        self.size, self.pos = None, 0
        self.get = lru_cache(maxsize=12)(self.fetch)
        self.get(0)

    def fetch(self, start):
        last = start + self.block - 1
        for retry in range(5):
            try:
                headers = {"Range": f"bytes={start}-{last}", "Accept-Encoding": "identity"}
                with self.http.get(self.url, headers=headers, stream=True, timeout=(15, 90)) as r:
                    if r.status_code != 206:
                        raise OSError(f"Expected a range response, got HTTP {r.status_code}")
                    value = r.headers["Content-Range"]
                    total = int(value.split("/")[-1])
                    end = min(last, total - 1)
                    if value != f"bytes {start}-{end}/{total}" or self.size not in (None, total):
                        raise OSError("Incorrect byte range")
                    data = r.content
                    if len(data) != end + 1 - start:
                        raise OSError("Incomplete range")
                    self.size = total
                    return data
            except OSError:
                if retry == 4:
                    raise OSError(f"Cannot read archive at byte {start}") from None
                time.sleep(2**retry)

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def tell(self):
        return self.pos

    def readinto(self, buffer):
        n = min(self.size - self.pos, len(buffer))
        if n <= 0:
            return 0
        first = self.pos // self.block * self.block
        data = b"".join(self.get(k) for k in range(first, self.pos + n, self.block))
        buffer[:n] = data[self.pos - first : self.pos - first + n]
        self.pos += n
        return n

    def close(self):
        if hasattr(self, "get"):
            self.get.cache_clear()
            self.http.close()
        super().close()


@contextmanager
def archive(folder, name, remote):
    source = Ranges(name) if remote else (folder / "Recordings" / name).open("rb")
    with source as raw, h5py.File(raw, "r") as f:
        yield f


def manifest(groups):
    tasks = defaultdict(list)
    for group in groups:
        if group == "triangle":
            tasks[JAN11].append(("triangle.npz", None, 6300, 180, None))
        elif group == "calibration":
            with (HERE / "calibration.csv").open() as f:
                for row in csv.DictReader(f):
                    tasks[GRIDS[row["recording"]]].append(
                        ("calibration/" + row["file"], row["sha256"], int(row["second"]) + 6, 2, row)
                    )
        else:
            if group == "labels":
                digest = [EXTRA[group]]
            else:
                lines = (HERE / (group + ".sha256")).read_text().splitlines()
                digest = [(Path(p).name, sha) for sha, p in map(str.split, lines)]
            for name, sha in digest:
                stem, start, _ = name.split("_")
                length = {"buoys-dev": 240, "labels": 300}.get(group, 180)
                tasks[stem + ".hdf5"].append((name, sha, int(start), length, None))
    return tasks


def triangle(f, path):
    # Keep only relative horizontal positions and negative depths, outside the checkout.
    tracks = {}
    for k in "BACD":
        g = f["recorders/Rec-" + k + "/track"]
        tracks[k] = np.stack([g[v][6300:6480] for v in ("x", "y", "depth")], axis=1)
        tracks[k][:, 2] *= -1
    origin = tracks["B"][0, :2].copy()
    for p in tracks.values():
        p[:, :2] -= origin
    if hashlib.sha256(np.array(list(tracks.values()), dtype="<f8").tobytes()).hexdigest() != TRACK_SHA:
        raise ValueError("Different track data")
    np.savez(path, **tracks)


def signals(f, name, start, length, grid):
    station = grid["station"] if grid else name[-5]
    rec = f["recorders/Rec-" + station]
    if grid:
        emissions = f["emissions"]
        event = emissions[sorted(emissions)[int(grid["number"]) - 1]]
        d = np.linalg.norm([event["track"][k][6] - rec["track"][k][start] for k in "xyz"])
        if round(d / 1470 * RATE) != int(grid["expected"]):
            raise ValueError("Calibration metadata changed")
        yield event["channels/speaker"][6 * RATE : 8 * RATE]
    for label in ("Top", "A", "B", "C"):
        ch = rec["channels/Tetra-" + label]
        if ch.attrs["sample_rate"] != RATE or not ch.fletcher32:
            raise ValueError("Review channel version")
        yield ch[start * RATE : (start + length) * RATE]


def check(path, sha):
    if sha is None:
        with np.load(path, allow_pickle=False) as d:
            digest = hashlib.sha256(np.array([d[k] for k in "BACD"], dtype="<f8").tobytes()).hexdigest()
        sha = TRACK_SHA
    else:
        with path.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != sha:
        raise ValueError(f"Different decoded data for {path.name}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", type=Path)
    p.add_argument("--sets", nargs="+", choices=SETS, default=SETS)
    p.add_argument("--remote", action="store_true", help="read from the public WHALESONIC_RECORDINGS base URL")
    p.add_argument("--only", help="limit to one output name")
    args = p.parse_args()
    folder = args.inputs / "S09"
    seen = 0
    for source, jobs in manifest(args.sets).items():
        need = []
        for task in jobs:
            name, sha = task[:2]
            if args.only and name != args.only:
                continue
            seen += 1
            if (folder / name).is_file():
                check(folder / name, sha)
            else:
                need.append(task)
        if not need:
            continue
        with archive(folder, source, args.remote) as f:
            for name, sha, start, length, grid in need:
                path = folder / name
                path.parent.mkdir(exist_ok=True, parents=True)
                tmp = path.with_suffix(".part" + path.suffix)
                if name == "triangle.npz":
                    triangle(f, tmp)
                else:
                    with tmp.open("wb") as g:
                        for y in signals(f, name, start, length, grid):
                            np.asarray(y, dtype="<f4").tofile(g)
                check(tmp, sha)
                tmp.replace(path)
                print("extracted", name, flush=True)
    if not seen:
        p.error("No matching task")
    print("Checked", seen, "inputs")


if __name__ == "__main__":
    main()
