"""SHA-256 of the recordings used by in_sound.py that ../slow-listeners/sha256.csv does not list, read as a stream, nothing is stored.

    python3 in_sound_sha256.py in-sound-sha256.csv

Every length and MD5 is checked against what the archive itself says of the file. `stored` is the day the archive last wrote it."""
import base64
import csv
import gzip
import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from in_sound import address

BUCKET = "noaa-passive-bioacoustic"


def one(name):
    path = address(name)
    for turn in range(6):
        try:
            with urllib.request.urlopen(f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o/{urllib.parse.quote(path, safe='')}", timeout=60) as f:
                says = json.load(f)
            sha, md5, n = hashlib.sha256(), hashlib.md5(), 0
            with urllib.request.urlopen(f"https://storage.googleapis.com/{BUCKET}/{urllib.parse.quote(path)}", timeout=120) as f:
                while part := f.read(1 << 20):
                    sha.update(part), md5.update(part)
                    n += len(part)
            assert n == int(says["size"]) and base64.b64encode(md5.digest()).decode() == says["md5Hash"], path
            return name, path, n, sha.hexdigest(), says["updated"][:10]
        except Exception as e:
            if turn == 5:
                raise
            print(name, repr(e), file=sys.stderr, flush=True)
            time.sleep(2 ** turn)


if __name__ == "__main__":
    listed = {r["recording"] for r in csv.DictReader(open("../slow-listeners/sha256.csv"))}
    names = sorted({r["recording"] for r in csv.DictReader(gzip.open("in-sound.csv.gz", "rt"))} - listed)
    print(len(names), "recordings without a checksum", flush=True)
    with ThreadPoolExecutor(8) as p, open(sys.argv[1], "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("recording file bytes sha256 stored".split())
        for r in p.map(one, names):
            w.writerow(r), f.flush()
    print("done")
