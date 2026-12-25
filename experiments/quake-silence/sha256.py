"""SHA-256 of the sound files behind the 18 scored earthquakes, asked for by @DenisSergeevitch in review.

    python3 -I sha256.py        from this folder; standard library, streams about 8 GB, keeps nothing

The files of the ten strong earthquakes (peak50 of 36 dB or more in low.csv, as in score.py) come first. Each file is read once from
start to end. Its size and MD5 must be those the archive lists (files.csv); only then is its SHA-256 written to sha256.csv."""
import csv
import hashlib
import pathlib
import time
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
loud = {r["id"]: float(r["peak50"]) >= 36 for r in csv.DictReader(open(HERE / "low.csv")) if r["peak50"]}
rows = [r for r in csv.DictReader(open(HERE / "files.csv")) if r["kind"] == "quake"]
rows.sort(key=lambda r: not loud[r["id"]])


def read(row):
    sha, md5, n = hashlib.sha256(), hashlib.md5(), 0
    with urllib.request.urlopen(URL + urllib.parse.quote(row["file"]), timeout=120) as f:
        while b := f.read(1 << 20):
            sha.update(b)
            md5.update(b)
            n += len(b)
    assert n == int(row["bytes"]) and md5.hexdigest() == row["md5_hex"], row["file"]
    return sha.hexdigest()


with open(HERE / "sha256.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["strong", "earthquake", "utc", "file", "bytes", "sha256"])
    for row in rows:
        for wait in (5, 20, 60, None):
            try:
                got = read(row)
                break
            except (OSError, AssertionError) as e:      # a broken download is read again from the start
                print("again", row["file"], e, flush=True)
                if wait is None:
                    raise
                time.sleep(wait)
        w.writerow([int(loud[row["id"]]), row["id"], row["utc"][:19], row["file"], row["bytes"], got])
        f.flush()
        print(int(loud[row["id"]]), row["file"].rsplit("/", 1)[1], row["bytes"], "size and MD5 as listed", flush=True)
