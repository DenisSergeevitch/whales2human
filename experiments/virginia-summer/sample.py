#!/usr/bin/env python3
"""A sample of the source files of T-3830 with their names in the NOAA archives and SHA-256, to check our tables against the originals.

  sample.py heads     ../virginia-warmth/results/sample-heads.csv: the first 124 bytes of 12 thermometer files of each recorder, drawn at random, and of the hours around the lifting
  sample.py sound     results/sample-sound.csv: 6 night recordings with a row of double clicks, 6 without, 4 by day, drawn at random, and those around the lifting of 30 June 2020. Some 0.9 GB, none is kept

Every file is read again from the archive and measured again. The last column says whether our published table has the same value."""
import csv
import gzip
import hashlib
import io
import pathlib
import random
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import summer

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "virginia-warmth"))
import warmth  # noqa: E402

SEED = 3830
AROUND = {"VAC2018-510": ("2019071110", "2019071117"), "VAC2019-510": ("2020063013", "2020063020")}


def write(path, columns, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(columns); w.writerows(rows)
    print(path.name, len(rows), "files, the same as in our table:", sum(r[-1] == "yes" for r in rows))


def heads():
    todo = []
    for n, (folder, _) in warmth.STATIONS.items():
        ours = {r["hour"]: r for r in csv.DictReader(open(HERE.parent / f"virginia-warmth/results/{n}-floor.csv"))}; hours = sorted(ours); a, b = AROUND[n]
        drawn = [("random", h) for h in sorted(random.Random(SEED).sample(hours, 12))]
        todo += [(n, why, f"{warmth.FOLDER}{folder}/AZFP/{h[2:]}.01A", ours[h]) for why, h in drawn + [("around the lifting", h) for h in hours if a <= h <= b]]

    def one(job):
        n, why, name, r = job; b = warmth.fetch(warmth.ARCHIVE + urllib.parse.quote(name), 124); t = [int.from_bytes(b[i:i + 2], "big") for i in range(12, 24, 2)]; minute, c = warmth.when(b)
        return n, why, name, len(b), hashlib.sha256(b).hexdigest(), "{:04d}-{:02d}-{:02d}T{:02d}:{:02d}:{:02d}Z".format(*t), f"{c:.3f}", "yes" if (str(minute), f"{c:.3f}") == (r["minute"], r["celsius"]) else "no"

    with ThreadPoolExecutor(8) as pool:
        write(HERE.parent / "virginia-warmth/results/sample-heads.csv", ["recorder", "why", "object", "bytes_read", "sha256_of_these_bytes", "first_ping_utc", "celsius", "same_in_our_table"], list(pool.map(one, todo)))


def sound():
    listed = {(r["set"], r["recorder"], r["recording"]): r for r in csv.DictReader(gzip.open(HERE / "recordings.csv.gz", "rt"))}
    read = lambda folder: {(r["set"], r["recorder"], r["recording"]): r for s in ("night", "day", "june", "gate") for r in csv.DictReader(open(HERE / f"results/{folder}{s}.csv"))}
    now, first = read(""), read("either-step/"); ours = list(first.values()); rng = random.Random(SEED)     # drawn by the first count, so that the sample stays the same
    night = [r for r in ours if r["set"] == "night" and r["recorder"] == "VAC2018-506"]; row = lambda r: float(r["row"]) >= summer.ROW
    pick = lambda why, rows, n: [(why, r) for r in sorted(rng.sample(rows, n), key=lambda r: r["recording"])]
    todo = pick("night, with a row", [r for r in night if row(r)], 6) + pick("night, without", [r for r in night if not row(r)], 6)
    todo += pick("day", [r for r in ours if r["set"] == "day" and r["recorder"] == "VAC2018-506"], 4)
    todo += [("around the lifting", r) for r in sorted((r for r in ours if r["recorder"] == "VAC2019-510" and "20200630T00" <= r["recording"] < "20200702T03"), key=lambda r: r["recording"])]

    def one(job):
        why, r = job; k = r["set"], r["recorder"], r["recording"]; r, f = now[k], listed[k]; b = urllib.request.urlopen(summer.BUCKET + urllib.parse.quote(f["file"]), timeout=180).read()
        x, rate, _ = summer.first_piece(io.BytesIO(b)); m = summer.listen(x, rate); same = f"{m['background']:.4g}" == r["background"] and all(m[k] == int(r[k]) for k in ("pulses", "double", "row"))
        return r["recorder"], why, f["file"], len(b), hashlib.sha256(b).hexdigest(), f"{m['background']:.4g}", m["pulses"], m["double"], m["row"], "yes" if same and len(b) == int(f["bytes"]) else "no"

    with ThreadPoolExecutor(4) as pool:
        write(HERE / "results/sample-sound.csv", ["recorder", "why", "object", "bytes", "sha256", "background", "pulses", "double", "row", "same_in_our_table"], list(pool.map(one, todo)))


if __name__ == "__main__":
    {"heads": heads, "sound": sound}[sys.argv[1]]()
