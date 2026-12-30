"""Source rows from T-3615. Verify the original files and the decoded PCM."""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import time
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "six-in-mixtures"
FS = 16000
BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"


def rows(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def sample():
    chosen = []
    for table, metadata, prefix, ids in [
        ("selection.csv", "archive.csv", "", [1, 2, 3, 7, 8, 9, 13, 14, 15]),
        ("held.csv", "test-metadata.csv", "test-", [1, 3, 5]),
    ]:
        meta = {r["recording"]: r for r in rows(SOURCE / metadata)}
        hashes = dict(line.split()[::-1] for line in (SOURCE / (prefix+"audio.sha256")).read_text().splitlines())
        for x in rows(SOURCE / table):
            if int(x["pair"]) not in ids:
                continue
            r = meta[x["recording"]]
            assert r["recorder"] == x["recorder"]
            name = Path(r["name"]).name
            assert name.endswith(".flac") and r["name"].startswith("adeon/audio/")
            chosen.append(dict(id=x["recorder"][:3]+x["pair"], recording=x["recording"],
                               site=x["recorder"], week=x["week"], start=int(x["start"]),
                               key=r["name"], file=name, size=int(r["bytes"]), sha=hashes[name]))
    assert len(chosen) == len({r["week"] for r in chosen}) == len({r["sha"] for r in chosen}) == 24
    return chosen


def validate(row, buf):
    if len(buf) != row["size"] or hashlib.sha256(buf).hexdigest() != row["sha"]:
        raise ValueError(row["file"])
    stream = int.from_bytes(buf[18:26], "big")
    if buf[:4] != b"fLaC" or buf[4] & 127 or stream >> 44 != FS or (stream >> 41) & 7 != 3:
        raise ValueError("Unexpected stream: " + row["file"])
    frames, bits = stream & (2**36-1), 1 + ((stream >> 36) & 31)
    assert bits == 24 and frames >= (row["start"] + 122)*FS
    return frames, bits, buf[26:42]


def fetch(folder, row):
    path = folder / row["file"]
    if not path.exists():
        for i in range(4):
            try:
                with urlopen(BASE + row["key"], timeout=120) as res:
                    buf = res.read(row["size"]+1)
                validate(row, buf)
                path.write_bytes(buf)
                break
            except (OSError, ValueError):
                if i == 3:
                    raise
                time.sleep(2**i)
    frames, bits, _ = validate(row, path.read_bytes())
    return path.name, frames, bits


def checked_pcm(row, packed, info):
    frames, bits, digest = info
    if len(packed) != frames * 4 * (bits // 8) or hashlib.md5(packed, usedforsecurity=False).digest() != digest:
        raise ValueError("PCM mismatch: " + row["file"])
    first = (row["start"]-4)*FS
    return packed[first*(bits//2):(first+126*FS)*(bits//2)]


def decode(folder, row):
    import soundfile as sf
    import numpy as np

    path = folder / row["file"]
    info = validate(row, path.read_bytes())
    data, rate = sf.read(path, dtype="int32")
    assert rate == FS and data.shape == (info[0], 4)
    b = data.astype("<i4", copy=False).view("u1").reshape(-1, 4)
    packed = np.ascontiguousarray(b[:, 4-info[1]//8:]).tobytes()
    return checked_pcm(row, packed, info)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    if args.folder.resolve().is_relative_to(HERE.parents[1]):
        raise ValueError("Keep audio outside the repository")
    if args.fetch:
        args.folder.mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(4) as pool:
            for status in pool.map(lambda r: fetch(args.folder, r), sample()):
                print(*status, flush=True)
    else:
        for row in sample():
            print(row["id"], row["file"], row["start"], row["size"])
