"""Every recording searched for dive starts and ends, with size and SHA-256, also those without a whale or an event.

    python3 scanned.py list TRACKER_FOLDER [...] > files.txt    from the working folders of scan.py: recorder, recording, seconds, archive files
    python3 scanned.py hash files.txt hashes.csv                read every file from the public archive and hash it, nothing is stored
    python3 scanned.py pack files.txt hashes.csv > recordings.csv    one row per recording. Recorders of 2017-2018 kept four files per recording, their sizes and hashes are in one cell, in order of the hydrophones
    python3 scanned.py paths recordings.csv                     the archive path, size and SHA-256 of every file
    python3 scanned.py check recordings.csv events.csv          totals, and whether every event lies in a listed recording"""
import csv
import datetime
import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ARCHIVE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
FOLDERS = {"amar501": "1 2tr 3 4"}
HEAD = ["recorder", "recording", "seconds", "file", "bytes", "sha256"]


def listed(folder):
    import numpy as np
    folder = Path(folder)
    index = json.loads((folder / "index.json").read_text())
    known = {r[0].split("/")[-1].removesuffix(".flac"): r for r in index["files"]}
    for path in sorted((folder / "clicks").glob("*.npz")):
        if path.name.endswith(".tmp.npz"):
            continue
        name, size, *low = known[path.stem]
        with np.load(path) as z:
            seconds = len(z["noise"])
        for f, n in zip(low[0], low[1]) if low else [(name, size)]:
            yield index["deployment"].split("/")[-1].split(".")[0].removeprefix("adeon_"), path.stem + ".flac", seconds, f, n


def paths(recorder, recording, n):
    """Where the archive keeps the files of a recording"""
    site, amar = recorder.split("_")
    if n == 1:
        return [f"adeon/audio/{site}/adeon_{recorder}.1-2-3-4.16/audio/{recording}"]
    head, rest = recording.split(".", 1)
    return [f"adeon/audio/{site}/adeon_{recorder}.{folder}/audio/{head}.{c}.{rest}" for c, folder in zip("1234", FOLDERS.get(amar, "1 2 3 4").split())]


def digest(row):
    for wait in (1, 4, 16, 60, 0):
        try:
            h, n = hashlib.sha256(), 0
            with urllib.request.urlopen(ARCHIVE + urllib.parse.quote(row[3]), timeout=60) as f:
                while part := f.read(1 << 20):
                    h.update(part)
                    n += len(part)
            if n == int(row[4]):
                return [*row, h.hexdigest()]
        except OSError as e:
            print(row[3], repr(e), file=sys.stderr, flush=True)
        time.sleep(wait)
    raise SystemExit(f"cannot read {row[3]}")


def main():
    what, *a = sys.argv[1:]
    if what == "list":
        for folder in a:
            for r in listed(folder):
                print(*r, sep="\t")
    elif what == "hash":
        rows = [x.rstrip("\n").split("\t") for x in open(a[0])]
        new = not os.path.exists(a[1])
        done = set() if new else {r["file"] for r in csv.DictReader(open(a[1]))}
        with open(a[1], "a", newline="") as f, ThreadPoolExecutor(16) as pool:
            w = csv.writer(f, lineterminator="\n")
            if new:
                w.writerow(HEAD)
            for r in pool.map(digest, [x for x in rows if x[3] not in done]):
                w.writerow(r)
                f.flush()
    elif what == "pack":
        sha = {r["file"]: r["sha256"] for r in csv.DictReader(open(a[1]))}
        together = {}
        for recorder, recording, seconds, f, n in (x.rstrip("\n").split("\t") for x in open(a[0])):
            together.setdefault((recorder, recording, seconds), []).append((f, n, sha[f]))
        print("recorder,recording,seconds,bytes,sha256")
        for (recorder, recording, seconds), files in together.items():
            assert [f for f, _, _ in files] == paths(recorder, recording, len(files)), files
            print(recorder, recording, seconds, " ".join(n for _, n, _ in files), " ".join(h for _, _, h in files), sep=",")
    elif what == "paths":
        for r in csv.DictReader(open(a[0])):
            sizes, sha = r["bytes"].split(), r["sha256"].split()
            for row in zip(paths(r["recorder"], r["recording"], len(sizes)), sizes, sha):
                print(*row)
    else:
        rows, events = (list(csv.DictReader(open(x))) for x in a)
        names = {(r["recorder"], r["recording"]): float(r["seconds"]) for r in rows}

        def part(recorder, recording):
            """As in starts.py: the season of 2018-2019 was used to write the rules, of 2017-2018 only odd ISO weeks without Mondays are the test"""
            if recorder in ("ble_amar384", "sav_amar509", "wil_amar504"):
                return "development"
            when = datetime.datetime.strptime(recording.split(".")[1][:8], "%Y%m%d")
            _, week, day = when.isocalendar()
            return "test" if when > datetime.datetime(2018, 11, 1) or week % 2 == 1 and day != 1 else "set aside"

        for k in sorted({x[0] for x in names}):
            s = [v for x, v in names.items() if x[0] == k]
            e = {r["file"] for r in events if r["station"] == k}
            print(f"{k:12s} {len(s):5d} recordings, {sum(s) / 3600:6.1f} hours, {len(e):4d} with an event")
        for p in ("development", "test", "set aside"):
            s = [v for x, v in names.items() if part(*x) == p]
            print(f"{p:12s} {len(s):5d} recordings, {sum(s) / 3600:6.1f} hours, {len({(r['station'], r['file']) for r in events if part(r['station'], r['file']) == p}):4d} with an event")
        print(f"{'all':12s} {len(names):5d} recordings, {sum(names.values()) / 3600:6.1f} hours, {sum(len(r['bytes'].split()) for r in rows)} files, {sum(int(n) for r in rows for n in r['bytes'].split()) / 1e9:.0f} GB")
        lost = {(r["station"], r["file"]) for r in events} - set(names)
        print("events outside the list:", len(lost), *sorted(lost)[:3])


if __name__ == "__main__":
    main()
