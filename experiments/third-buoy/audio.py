"""Verify archive and slice identities, then convert each 240 s slice to the detector grid."""
import csv
import hashlib
import io
from pathlib import Path
import sys

import numpy as np
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ranges import Recording, ROOT, request

CATALOG = "d7287c580b60cfe8e07f210d67327cd11735b0e2ad9eb6a4e5183366ac4fa699"


def rows(path):
    with path.open(encoding="ascii", newline="") as f:
        return list(csv.DictReader(f))


def check(data, digest, label):
    actual = hashlib.sha256(data).hexdigest()
    if actual != digest:
        raise ValueError(f"{label} differs, got {actual}")


def manifest(folder=HERE):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        check((HERE.parent / name).read_bytes().replace(b"\r\n", b"\n"), digest, name)
    return rows(folder / "slices.csv")


def catalog(cache):
    path = cache / "SHA256SUMS.txt"
    if not path.exists():
        data = request(ROOT + path.name, None, 3_000_000)
        check(data, CATALOG, path.name)
        path.write_bytes(data)
    check(path.read_bytes(), CATALOG, path.name)
    return {s.split()[1]: s.split()[0] for s in path.read_text(encoding="utf8").splitlines()
            if "  Recordings/" in s}


def convert(cache, row, previous):
    day, dev = row["date"], row["device"]
    src = Recording(cache, row["file"])
    raw = np.empty((4, 24_000_000), "<f4")
    for i, root in enumerate(src.channels(dev)):
        raw[i] = src.read(root, int(row["start"]))
    assert np.isfinite(raw).all()
    check(raw, row["raw"], (day, dev))
    if previous:
        buf = io.BytesIO()
        np.save(buf, raw if dev == "B" else raw[0], allow_pickle=False)
        key = f"{day}/Rec-" + ("B_4ch.npy" if dev == "B" else dev+"_top.npy")
        check(buf.getbuffer(), previous[key], key)
    else:
        # In the supplement one earlier ten-second excerpt falls inside Dec 29.
        with (HERE.parent / "s09-3of4-pace-slices.tsv").open(encoding="utf8") as f:
            for entry in csv.DictReader(f, delimiter="\t"):
                if (entry["file"] == row["file"] and
                        entry["channel"] == f"recorders/Rec-{dev}/channels/Tetra-Top"):
                    lo = int(entry["first_sample"]) - int(row["start"])*100000
                    hi = int(entry["last_sample"]) - int(row["start"])*100000
                    if 0 <= lo < hi <= raw.shape[1]:
                        check(raw[0, lo:hi], entry["sha256"], (day, dev, lo))
    wave = np.empty((4, 240*16000), "<f4")
    for j, i in enumerate((1, 2, 3, 0)):
        wave[j] = resample_poly(raw[i].astype(float), 4, 25, window=("kaiser", 5.0),
                                padtype="constant", cval=0) / 512
    return wave


def path_for(cache, row):
    return cache / f"{row['date']}-{row['device']}.npy"


def read(cache, row):
    path = path_for(cache, row)
    x = np.load(path, allow_pickle=False)
    assert x.shape == (4, 240*16000) and x.dtype == "<f4"
    check(x, row["converted"], path.name)
    return x


def main(cache, folder, only=None):
    assert not cache.is_relative_to(HERE.parents[1])
    cache.mkdir(parents=True, exist_ok=True)
    # The independent checker must know which inputs produced the local tables.
    inputs = manifest(folder)
    pinned = (folder / "slices.csv").read_text(encoding="ascii")
    target = cache / "slices.csv"
    if target.exists():
        if target.read_text(encoding="ascii") != pinned:
            raise ValueError("Different panel in cache. Use a separate directory.")
    else:
        target.write_text(pinned, encoding="ascii", newline="\n")
    if only is not None:
        row, = [r for r in inputs if (r["date"], r["device"]) == only]
        inputs = [row]
    recordings = catalog(cache)
    previous = {s.split()[1]: s.split()[0] for s in
                (HERE.parent / "s09-wideband-slices.sha256").read_text().splitlines()}
    for row in inputs:
        assert recordings["Recordings/"+row["file"]] == row["source"]
        path = path_for(cache, row)
        if not path.exists():
            x = convert(cache, row, previous if folder == HERE else None)
            check(x, row["converted"], path.name)
            np.save(path, x, allow_pickle=False)
        read(cache, row)
        print("checked", path.name, flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE)
