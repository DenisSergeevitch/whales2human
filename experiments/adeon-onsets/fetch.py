"""Download only the selected split to external storage. Check GCS MD5 and pinned SHA-256."""

import base64
import hashlib
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from inventory import BUCKET, HERE, digest, get, read_rows


def fetch(a):
    root, row = a
    f = root / Path(row["path"]).name
    data = f.read_bytes() if f.exists() else get(BUCKET + row["path"])
    if (
        len(data) != int(row["size"])
        or base64.b64encode(hashlib.md5(data).digest()).decode() != row["md5"]
    ):
        raise ValueError(f)
    sha = digest(data)
    if (HERE / "audio.sha256").exists():
        hashes = {
            s.split()[1]: s.split()[0] for s in (HERE / "audio.sha256").read_text().splitlines()
        }
        if hashes[f.name] != sha:
            raise ValueError(f)
    if not f.exists():
        f.write_bytes(data)
    return sha + "  " + f.name


def inputs(split):
    return [r for r in read_rows(HERE / "files.csv") if r["split"] == split]


if __name__ == "__main__":
    root = Path(sys.argv[2])
    root.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(4) as pool:
        for r in pool.map(fetch, [(root, r) for r in inputs(sys.argv[1])]):
            print(r, flush=True)
