"""Find the 512 kHz recordings of ADEON and AEON that hold one value only. About ten minutes.

Usage: python3 scan.py files-without-sound.csv > scan.txt
Needs ffmpeg and nothing else. A minute of sound takes 20 MB or more here, so only files under 1 MB are opened.
A tenth of a second (51,200 samples) is flat if all its samples are the same. The rest at the end of a file is not counted.
Folders that hold only WAV are named and left to wav.py: there a silent file is as large as any other.
"""

import collections
import concurrent.futures
import csv
import json
import subprocess
import sys
import urllib.parse
import urllib.request

BUCKET = "noaa-passive-bioacoustic"
SMALL, RATE, TENTH = 1_000_000, 512_000, 51_200


def listed(prefix, **more):
    """All folders and all (name, size) under a prefix"""
    folders, files, token = [], [], {}
    while True:
        query = urllib.parse.urlencode({"prefix": prefix, "maxResults": 1000, "fields": "prefixes,items(name,size),nextPageToken", **more, **token})
        with urllib.request.urlopen(f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o?{query}", timeout=120) as page:
            page = json.load(page)
        folders += page.get("prefixes", [])
        files += [(f["name"], int(f["size"])) for f in page.get("items", [])]
        if "nextPageToken" not in page:
            return folders, files
        token = {"pageToken": page["nextPageToken"]}


def look(name):
    """Value that most flat tenths hold, samples, flat tenths with it, all tenths, and whether the whole file is that value"""
    with urllib.request.urlopen(f"https://storage.googleapis.com/{BUCKET}/{urllib.parse.quote(name)}", timeout=120) as file:
        file = file.read()
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-f", "s32le", "-"], input=file, stdout=subprocess.PIPE, check=True).stdout
    samples, flat = len(raw) // 4, collections.Counter()
    for t in range(samples // TENTH):
        part = raw[t * TENTH * 4:(t + 1) * TENTH * 4]
        if part == part[:4] * TENTH:
            flat[part[:4]] += 1
    if not flat:
        return None, samples, 0, samples // TENTH, False
    value, n = flat.most_common(1)[0]
    return int.from_bytes(value, "little", signed=True) >> 8, samples, n, samples // TENTH, raw == value * samples


def main(path):
    folders = [d for archive in ("adeon", "aeon") for site in listed(f"{archive}/audio/", delimiter="/")[0]
               for d in listed(site, delimiter="/")[0] if d.endswith((".512/", ".512000/"))]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        found = {d: files for d, (_, files) in zip(folders, pool.map(listed, folders))}
        files = {d: [f for f in found[d] if f[0].endswith(".flac")] for d in folders}
        small = [name for d in folders for name, size in files[d] if size < SMALL]
        seen = dict(zip(small, pool.map(look, small)))
    print("folder, recordings, under 1 MB, one value throughout, some flat tenths")
    for d in folders:
        here = [seen[name] for name, size in files[d] if size < SMALL]
        if not files[d]:
            print(f"{d}, only WAV, see wav.py: {sum(f[0].endswith('.wav') for f in found[d])}")
            continue
        print(f"{d}, {len(files[d])}, {len(here)}, {sum(s[4] for s in here)}, {sum(s[2] > 0 and not s[4] for s in here)}")
    whole = [s for s in seen.values() if s[4]]
    print(f"{sum(map(len, files.values()))} recordings, {len(small)} under 1 MB, {len(whole)} hold one value throughout: "
          f"{dict(collections.Counter(s[0] for s in whole))}, {sum(s[1] for s in whole) / RATE:.1f} seconds")
    with open(path, "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow([f"File in the NOAA archive, bucket {BUCKET}", "Value of the samples (24 bits)", "Samples", "Seconds", "Tenths of a second that hold this value only"])
        for name, (value, samples, n, tenths, all_of_it) in sorted(seen.items(), key=lambda s: (not s[1][4], s[0])):
            if n:
                out.writerow([name, value, samples, f"{samples / RATE:.3f}", "all" if all_of_it else f"{n} of {tenths}"])


if __name__ == "__main__":
    main(sys.argv[1])
