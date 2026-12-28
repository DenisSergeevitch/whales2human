"""SHA-256 of the first 42 bytes of every file in our two lists, so that anybody can fetch these bytes and compare.

    python3 pins.py make            writes first-42-bytes.csv, one minute, 3,636 files of the public bucket
    python3 pins.py check [N]       fetches the bytes again, all or N drawn at random, compares them with the list, and the
                                    length and MD5 of the sound in them with repeated.csv and east-coast.csv

The first 42 bytes of a FLAC file are the mark "fLaC" and the block that holds the number of samples and the MD5 of the decoded sound (RFC 9639, section 8.2)."""
import csv
import hashlib
import random
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
GULF = "boem/audio/boem_ngomexpam/rockhopper/"


def first(path):
    for k in range(7):
        try:
            r = urllib.request.Request(URL + urllib.parse.quote(path), headers={"Range": "bytes=0-41"})
            return urllib.request.urlopen(r, timeout=30).read(42)
        except OSError:
            time.sleep(1.5 ** k)
    raise SystemExit(f"no answer for {path}")


def lists():
    """path: samples and MD5 of the sound that our lists give for it"""
    out = {}
    for r in csv.DictReader(open("repeated.csv")):
        out[GULF + "dep01_s7/audio/" + r["file"]] = out[GULF + "dep04_s9/audio/" + r["same_sound_as"]] = int(r["samples"]), r["md5_of_the_sound"]
    for r in csv.DictReader(open("east-coast.csv")):
        if r["file"].endswith(".flac"):
            out[r["file"]] = int(r["samples"]), r["md5"]
    return out


if __name__ == "__main__":
    want = lists()
    pins = {} if sys.argv[1] == "make" else {r["file"]: r["sha256_of_first_42_bytes"] for r in csv.DictReader(open("first-42-bytes.csv"))}
    names = sorted(want)
    if len(sys.argv) > 2:
        names = random.Random(1).sample(names, int(sys.argv[2]))
    with ThreadPoolExecutor(32) as pool:
        got = dict(zip(names, pool.map(first, names)))
    sound = lambda b: (int.from_bytes(b[18:26], "big") & (1 << 36) - 1, b[26:42].hex())
    sha = {n: hashlib.sha256(b).hexdigest() for n, b in got.items()}
    if sys.argv[1] == "make":
        with open("first-42-bytes.csv", "w") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["file", "sha256_of_first_42_bytes"])
            w.writerows((n, sha[n]) for n in names)
        pins = sha
    print(f"{len(names)} files: {sum(sha[n] == pins[n] for n in names)} have the SHA-256 of the list, "
          f"{sum(sound(got[n]) == want[n] for n in names)} the length and MD5 of the sound of the list")
