"""Which files of a public archive hold the same sound under two names? Reads 42 bytes of every FLAC file.

    python3 check.py FOLDER [FOLDER ...] > output.txt      writes repeated.csv too

A FLAC file begins with the number of its samples and the MD5 of its decoded sound (RFC 9639, section 8.2). Two files with the same
MD5 and number of samples hold the same recording, even if they were packed anew and differ in name, size and file checksum."""
import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

HOST, BUCKET = "https://storage.googleapis.com", "noaa-passive-bioacoustic"


def listed(prefix):
    token = ""
    while True:
        q = {"prefix": prefix, "maxResults": 1000, "fields": "nextPageToken,items(name,size)", **({"pageToken": token} if token else {})}
        d = json.load(urllib.request.urlopen(f"{HOST}/storage/v1/b/{BUCKET}/o?{urllib.parse.urlencode(q)}", timeout=120))
        yield from (x["name"] for x in d.get("items", []) if x["name"].endswith(".flac"))
        token = d.get("nextPageToken")
        if not token:
            return


def head(name):
    for k in range(7):
        try:
            r = urllib.request.Request(f"{HOST}/{BUCKET}/{urllib.parse.quote(name)}", headers={"Range": "bytes=0-41"})
            b = urllib.request.urlopen(r, timeout=30).read()
            if len(b) < 42 or b[:4] != b"fLaC":
                return name, 0, None
            return name, int.from_bytes(b[18:26], "big") & (1 << 36) - 1, b[26:42].hex()
        except OSError:
            time.sleep(1.5 ** k)
    raise SystemExit(f"no answer for {name}")


folder = lambda n: n.rsplit("/", 1)[0]
names = [n for p in sys.argv[1:] for n in listed(p)]
groups, empty = defaultdict(list), []
with ThreadPoolExecutor(48) as pool:
    for n, samples, md5 in pool.map(head, names):
        if samples and md5 and md5.strip("0"):
            groups[md5, samples].append(n)
        else:
            empty.append(n)
twins = sorted(sorted(v, key=lambda n: n.rsplit("/", 1)[1]) for v in groups.values() if len(v) > 1)
print(f"{len(names)} files in {len(set(map(folder, names)))} folders, {len(empty)} without a length or a checksum of the sound, so not compared:")
for k, v in sorted(Counter(map(folder, empty)).items()):
    print(f"   {v} in {k}")
print(f"{len(twins)} recordings are stored more than once:")
for k, v in Counter(tuple(sorted(map(folder, t))) for t in twins).items():
    print(f"   {v} in", " and ".join(k))
with open("repeated.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["samples", "md5_of_the_sound", "file", "same_sound_as"])
    at = {n: k for k, v in groups.items() for n in v}
    for t in twins:
        w.writerow([at[t[0]][1], at[t[0]][0], *(n.rsplit("/", 1)[1] for n in t)])
