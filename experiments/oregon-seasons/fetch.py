"""Fetches the files of slots.csv, pilot.csv or another list from OOI and compares them with LIST-inputs.csv, their SHA-256 as they were fetched first

python3 fetch.py LIST.csv RAW [CONNECTIONS]     Run it again after a break, files that are there stay

No program here writes into the repository (outside). New tables go into the folder oregon-seasons of the system's place for temporary files (save), to be compared with those that are here
"""

import hashlib
import pathlib
import sys
import tempfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

ROOT = "https://rawdata.oceanobservatories.org/files/CE04OSBP/LJ01C/HYDBBA105/"


def fetch(raw, date, file):
    """Path of the file on the disk. A file that is cut off is asked for again"""
    path = raw / file.replace(":", "")
    for k in range(8):
        if path.exists():
            return path
        try:
            with urllib.request.urlopen(ROOT + date.replace("-", "/") + "/" + file, timeout=120) as f:
                data = f.read()
                if len(data) != int(f.headers["Content-Length"]):
                    raise OSError("cut off")
            part = path.with_suffix(".part")
            part.parent.mkdir(parents=True, exist_ok=True)  # files that came late lie in addendum/
            part.write_bytes(data)
            part.rename(path)
            return path
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise
        except OSError:
            pass
        time.sleep(2**k)
    raise SystemExit(f"{file} does not come")


def outside(path):
    """A place to write to. Never in the repository"""
    path = pathlib.Path(path).resolve()
    if pathlib.Path(__file__).resolve().parents[2] in (path, *path.parents):
        raise SystemExit(f"{path} lies in the repository, take a place outside of it")
    return path


def save(table, name):
    folder = outside(tempfile.gettempdir()) / "oregon-seasons"
    folder.mkdir(exist_ok=True)
    table.to_csv(folder / name, index=False)
    print("written:", folder / name)


def pinned(name):
    """{file: SHA-256} as they were fetched first"""
    return pd.read_csv(name.with_name(name.stem + "-inputs.csv")).set_index("file").sha256.to_dict()


def known(name, raw, r):
    """Path of a file of LIST.csv, fetched if it is not there, and the same as when it was fetched first. Stops at a file that LIST-inputs.csv does not know. Without LIST-inputs.csv nothing is compared"""
    if not name.with_name(name.stem + "-inputs.csv").exists():
        return fetch(raw, r.date, r.file)
    pins = pinned(name)
    if r.file not in pins:
        raise SystemExit(f"{r.file} of {name.name} was not read then")
    return same(fetch(raw, r.date, r.file), pins[r.file])


def same(path, sha256):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha256:
        raise SystemExit(f"{path.name} is not the file that was fetched first")
    return path


def main(name, raw, connections=5):
    q, raw = pd.read_csv(name), outside(raw)
    raw.mkdir(parents=True, exist_ok=True)

    def one(r):
        data = fetch(raw, r.date, r.file).read_bytes()
        return r.file, len(data), hashlib.sha256(data).hexdigest()

    with ThreadPoolExecutor(connections) as pool:
        got = []
        for x in pool.map(one, q.itertuples()):
            got.append(x)
            if len(got) % 20 == 0:
                print(time.strftime("%H:%M:%S", time.gmtime()), len(got), "of", len(q), flush=True)
    print(len(got), "files", sum(x[1] for x in got) / 1e9, "GB")
    if name.with_name(name.stem + "-inputs.csv").exists():
        pins = pinned(name)
        other = [f for f, _, sha in got if pins[f] != sha]
        raise SystemExit(f"not the files that were fetched first: {other}" if other else 0)
    save(pd.DataFrame(got, columns=["file", "bytes", "sha256"]), name.stem + "-inputs.csv")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), *map(int, sys.argv[3:]))
