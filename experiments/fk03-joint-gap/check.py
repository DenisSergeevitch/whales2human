"""Audit nominal coverage without downloading complete recordings."""
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

ROOT = "https://storage.googleapis.com/"
BUCKET = "noaa-passive-bioacoustic"
PREFIX = "sanctsound/audio/fk03/sanctsound_fk03_01/audio/"
TABLE = Path(__file__).with_name("headers.csv")
FIRST = datetime(2018, 12, 19)


def stamp(name):
    return datetime.strptime(re.search(r"\d{8}T\d{6}Z", name)[0], "%Y%m%dT%H%M%SZ")


def get(url, *options):
    return subprocess.check_output(["curl", "-fsS", "--retry", "4", "--max-time",
                                    "35", *options, url])


def header(item):
    name, generation = item["name"], item["generation"]
    data = get(f"{ROOT}{BUCKET}/{name}?generation={generation}", "-r", "0-41",
               "--max-filesize", "42")
    if len(data) != 42 or data[:4] != b"fLaC" or data[4] & 127 or data[5:8] != b"\0\0\x22":
        raise ValueError(name)
    format_bits, samples = divmod(int.from_bytes(data[18:26], "big"), 2**36)
    if format_bits != (48000 << 8 | 15) or not samples:
        raise ValueError(name)
    return name.removeprefix(PREFIX), generation, hashlib.sha256(data).hexdigest(), samples


def fetch():
    url = f"{ROOT}storage/v1/b/{BUCKET}/o?prefix={PREFIX}&fields=nextPageToken,items(name,generation)"
    listing = json.loads(get(url))
    if listing.get("nextPageToken"):
        raise ValueError("Incomplete listing")
    files = sorted((x for x in listing["items"] if x["name"].lower().endswith(".flac")),
                   key=lambda x: stamp(x["name"]))
    times = [stamp(x["name"]) for x in files]
    start, stop = [next(i for i, t in enumerate(times) if t.date() == day.date())
                   for day in (FIRST, FIRST + timedelta(days=98))]
    if times.count(times[stop]) != 1:
        raise ValueError("Ambiguous last start")
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["file", "generation", "sha256_42", "samples"])
    with ThreadPoolExecutor(6) as pool:
        writer.writerows(pool.map(header, files[start:stop + 1]))
    return out.getvalue().encode()


def score():
    data = TABLE.read_bytes()
    if hashlib.sha256(data).hexdigest() != "b2a609ffba20f45d43ccf0d73637fbcca2193acde4ac6b0bc5166d69d336b87e":
        raise ValueError("Changed inventory")
    rows = [(stamp(x["file"]), int(x["samples"])) for x in csv.DictReader(data.decode().splitlines())]
    joins = []
    for (a, n), (b, _) in zip(rows, rows[1:]):
        if b <= a:
            raise ValueError(a)
        residual = int((b - a).total_seconds()) * 48000 - n
        joins.append(((a - FIRST).days, residual / 48000))
        if abs(residual) > 96000:
            print(a, n, a + timedelta(seconds=n / 48000), b, residual / 48000)
    print(len(rows), "files", len(joins), "joins", rows[0], rows[-1])
    missing = set(range(98)) - {d for d, r in joins}
    print(len(missing), "missing dates")
    if missing:
        return
    worst = max(range(len(joins)), key=lambda i: abs(joins[i][1]))
    print("largest", joins[worst])
    for sample in (joins, joins[:worst] + joins[worst + 1:]):
        for test in (lambda r: 21000 <= r <= 22200, lambda r: r > 3600):
            days = [d for d, r in sample if test(r)]
            counts = [sum((d - i) % 98 < 4 for d in days) for i in range(98)]
            anchor = (datetime(2019, 3, 9) - FIRST).days
            print(len(sample), days, "in window", counts[anchor],
                  "placements", sum(c > 0 for c in counts))


if __name__ == "__main__":
    if sys.argv[1:] == ["--fetch"]:
        sys.stdout.buffer.write(fetch())
    else:
        score()
