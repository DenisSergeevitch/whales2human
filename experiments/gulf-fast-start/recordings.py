#!/usr/bin/env python3
"""The recordings from an hour before to an hour after the 120 encounters with calls, each with its size, MD5 and SHA-256 and with what it holds of our counts. The pages T-2871, T-2886 and T-2891 rest on them. Needs only Python. A recording is read once from NOAA's bucket and not kept.

    python3 recordings.py NAME ...                       reads the recordings whose names hold one of the words, and says whether they are those of recordings.csv
    python3 recordings.py all                            the same for all 676 (0.86 TB)
    python3 recordings.py make LIST > recordings.csv     the table, from a list of files, one name in each line

deep     deep callers of the second round (question 1 of whole-votes.csv)
votes    all votes of both rounds
ways     calls whose second arrival was followed: down, level, up or cannot tell
hunting  stretches of whales that hunt, the yardstick
calls    all calls that the reader found
"""
import base64
import collections
import csv
import hashlib
import pathlib
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
BUCKET, PREFIX = "noaa-passive-bioacoustic", "boem/audio/boem_ngomexpam/rockhopper/"
COLUMNS = "deployment start deep votes ways hunting calls bytes md5 sha256 file".split()
TABLES = {"votes": ("votes.csv", "whole-votes.csv"), "ways": ("ways.csv", "whole-ways.csv"), "hunting": ("control.csv", "control-practice.csv"), "calls": ("calls.csv", "whole.csv", "practice-calls.csv")}


def rows(name):
    return csv.DictReader(open(HERE / name))


def where(r):
    """Deployment and start of the recording that a row of one of our tables speaks of."""
    if "recording" in r:
        return r["recording"].split("/")[0], r["recording"][-21:-6]
    return r["deployment"], (r.get("file") or r.get("stretch") or r["call"])[:15]


def holds():
    """How many rows of each table lie in each recording."""
    H = collections.defaultdict(collections.Counter)
    for column, names in TABLES.items():
        for name in names:
            for r in rows(name):
                H[where(r)][column] += 1
                H[where(r)]["deep"] += r.get("question") == "1"
    return H


def read(name):
    """Bytes, MD5 as the bucket writes it, and SHA-256 of one recording."""
    md5, sha, n = hashlib.md5(), hashlib.sha256(), 0
    with urllib.request.urlopen(f"https://storage.googleapis.com/{BUCKET}/{urllib.parse.quote(PREFIX + name)}", timeout=120) as f:
        while part := f.read(1 << 20):
            md5.update(part)
            sha.update(part)
            n += len(part)
    return {"bytes": str(n), "md5": base64.b64encode(md5.digest()).decode(), "sha256": sha.hexdigest()}


def make(names, sums=None):
    H, out = holds(), csv.DictWriter(sys.stdout, COLUMNS, lineterminator="\n")
    out.writeheader()
    with ThreadPoolExecutor(8) as pool:
        for name, r in zip(names, pool.map(sums or read, names)):
            k = name.split("/")[0], name[-21:-6]
            out.writerow({"deployment": k[0], "start": k[1], **{c: H[k][c] for c in ("deep", "votes", "ways", "hunting", "calls")}, "file": name, **r})


def check(words):
    T = [r for r in rows("recordings.csv") if words == ["all"] or any(w in r["file"] for w in words)]
    with ThreadPoolExecutor(4) as pool:
        for r, x in zip(T, pool.map(lambda r: read(r["file"]), T)):
            print("same" if all(r[k] == x[k] for k in x) else "DIFFERENT", r["file"], x["bytes"], x["sha256"], flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["make"]:
        make(open(sys.argv[2]).read().split())
    elif sys.argv[1:]:
        check(sys.argv[1:])
    else:
        sys.exit(__doc__)
