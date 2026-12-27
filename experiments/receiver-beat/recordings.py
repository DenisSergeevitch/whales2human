"""Fetch only the pinned local views needed for the plan's cued audio audit."""
import argparse
import csv
import hashlib
import sys
import time
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources

ROOT = "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/"
MANIFEST = sources.HERE.parent / "two-track-minutes" / "audit" / "noaa.sha256"


def selected(folder):
    pins = {name: digest for digest, name in
            (line.split() for line in MANIFEST.read_text().splitlines())}
    groups = defaultdict(list)
    with (folder / "audit.csv").open(newline="") as src:
        for r in csv.DictReader(src):
            if r["C"] == "1":
                groups[f"AMAR{r['unit'][-3:]}.{r['stamp']}.flac"].append(r)
    unpinned = groups.keys() - pins.keys()
    print("unpinned views", len(unpinned), "decisions", sum(len(groups[k]) for k in unpinned))
    return {f: (pins[f], groups[f]) for f in sorted(groups) if f in pins}


def recording(folder, name, digest, get=False):
    path = folder / "audio" / name
    if get and not path.exists():
        url = ROOT + f"adeon_ble_amar{name[4:7]}.1-2-3-4.16/audio/{name}"
        for i in range(4):
            try:
                with urllib.request.urlopen(url, timeout=180) as src:
                    data = src.read()
                if hashlib.sha256(data).hexdigest() != digest:
                    raise ValueError(f"Download differs: {name}")
                with path.open("xb") as dst:
                    dst.write(data)
                break
            except OSError:
                if i == 3:
                    raise
                time.sleep(2**i)
    with path.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != digest:
            raise ValueError(f"Wrong recording: {name}")
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=sources.external)
    parser.add_argument("--get", action="store_true", help="fetch missing audio from NOAA")
    args = parser.parse_args()
    sources.verify(args.folder)
    cases = selected(args.folder)
    (args.folder / "audio").mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        paths = pool.map(lambda f: recording(args.folder, f, cases[f][0], args.get), cases)
        for i, path in enumerate(paths, 1):
            print(i, "of", len(cases), path.name, path.stat().st_size, flush=True)
