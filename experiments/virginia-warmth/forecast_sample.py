#!/usr/bin/env python3
"""A sample of the source files behind the forecast for the summer of 2018, read again from the NOAA archives: names, SHA-256 and what we measure in them.

  forecast_sample.py     results/forecast-sample-heads.csv: the first 124 bytes of 12 thermometer files of en626-vac-55144, drawn at random
                         results/forecast-sample-sound.csv: 12 recordings with a row and 4 without, drawn at random. Some 0.2 GB, none is kept

The last column says whether our published table has the same value."""
import csv
import gzip
import hashlib
import io
import random
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile

import forecast
import summer
import warmth

SEED = 3830


def write(name, columns, rows):
    with open(forecast.OUT / name, "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(columns); w.writerows(rows)
    print(name, len(rows), "files, the same as in our table:", sum(r[-1] == "yes" for r in rows))


def head(r):
    name = f"{warmth.FOLDER}{forecast.FOLDER}/AZFP/{r['hour'][2:]}.01A"; b = warmth.fetch(warmth.ARCHIVE + urllib.parse.quote(name), 124); t = [int.from_bytes(b[i:i + 2], "big") for i in range(12, 24, 2)]; minute, c = warmth.when(b)
    return forecast.NEW, name, len(b), hashlib.sha256(b).hexdigest(), "{:04d}-{:02d}-{:02d}T{:02d}:{:02d}:{:02d}Z".format(*t), f"{c:.3f}", "yes" if (str(minute), f"{c:.3f}") == (r["minute"], r["celsius"]) else "no"


def sound(job):
    r, name = job; b = urllib.request.urlopen(summer.BUCKET + urllib.parse.quote(name), timeout=180).read()
    with soundfile.SoundFile(io.BytesIO(b)) as f: rate = f.samplerate; x = f.read(summer.PIECE * rate, dtype="float32", always_2d=True)[:, 0]
    d = forecast.gaps(x, rate); row = summer.rows(d[:, 0], *summer.STEP, summer.EVEN)[0] if len(d) > 1 else 0; got = str(len(d)), str(row), f"{np.median(d[:, 1]):.4f}" if len(d) else ""
    return forecast.NEW, name, len(b), hashlib.sha256(b).hexdigest(), *got, "yes" if got == (r["double"], r["row"], r["gap"]) else "no"


if __name__ == "__main__":
    rng = random.Random(SEED); hours = list(csv.DictReader(open(forecast.OUT / f"{forecast.NEW}-floor.csv"))); pieces = list(csv.DictReader(open(forecast.OUT / "new-pieces.csv")))
    files = {r["recording"]: r["file"] for r in csv.DictReader(gzip.open(forecast.HERE.parent / "virginia-summer/recordings.csv.gz", "rt")) if (r["set"], r["recorder"]) == ("night", forecast.NEW)}
    drawn = sorted(rng.sample(hours, 12), key=lambda r: r["hour"]); row = lambda r: int(r["row"]) >= forecast.ROW
    heard = [r for some, n in (([r for r in pieces if row(r)], 12), ([r for r in pieces if not row(r)], 4)) for r in sorted(rng.sample(some, n), key=lambda r: r["recording"])]
    with ThreadPoolExecutor(4) as pool:
        write("forecast-sample-heads.csv", ["recorder", "object", "bytes_read", "sha256_of_these_bytes", "first_ping_utc", "celsius", "same_in_our_table"], list(pool.map(head, drawn)))
        write("forecast-sample-sound.csv", ["recorder", "object", "bytes", "sha256", "double", "row", "gap", "same_in_our_table"], list(pool.map(sound, [(r, files[r["recording"]]) for r in heard])))
