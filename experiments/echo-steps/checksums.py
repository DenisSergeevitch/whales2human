#!/usr/bin/env python3
"""Every recording behind a number of this test, with its size and MD5 as NOAA's bucket lists them and with its SHA-256. No sound is kept.

    python3 checksums.py                     writes recordings.csv, or completes it. What has a SHA-256 already is not read again
    python3 checksums.py NAME ...            reads the recordings whose names hold one of the words, and says whether they are those of recordings.csv

use: hours, lot: read whole for this test, their sums were taken then (new/, lot/; before these tables are there, the places stay empty). calls: four minutes or more around calls were read for this test (stretches2.csv), so they are read whole here. no calls: the same for the first list (stretches.csv, 113 GB), where there was no call (plan.md, note of 27 December).
     known: we had read them before, and the settings or the rehearsal rest on them. strangers: the clicks that are laid in come from them. Most of these sums stand in tables of our earlier tests.
"""
import csv, gzip, hashlib, base64, pathlib, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import places
import whale as w

HERE, OUT = places.HERE, places.HERE / "recordings.csv"; FIELDS, USES = "use deployment file bytes md5 sha256".split(), ["hours", "lot", "calls", "no calls", "known", "strangers"]
EARLIER = "deep-callers who-calls-next own-clicks echo-tells-who distil-echoes seabed-copy rocky-islands".split()
rows = lambda f: list(csv.DictReader(gzip.open(f, "rt") if str(f).endswith(".gz") else open(f))) if pathlib.Path(f).exists() else []


def listed():
    """file -> what it was used for, the first of the uses below that fits; and the sums that are known already."""
    T = [("hours", "hours.csv"), ("lot", "lot.csv"), ("calls", "stretches2.csv"), ("no calls", "stretches.csv"), ("known", "known_recordings.csv"), ("strangers", "bank.csv")]; use, sums = {}, {}
    for name, f in T: [use.setdefault(r["file"], name) for r in rows(HERE / f)]
    for f in [HERE / "new/recordings.csv.gz", HERE / "lot/recordings.csv.gz", HERE / "known/recordings.csv.gz", OUT] + [HERE.parent / d / "recordings.csv" for d in EARLIER]:
        for r in rows(f):
            s, name = r.get("sha256") or "", (r.get("file") or r.get("path") or "").split("/")[-1]
            if name and re.fullmatch("[0-9a-f]{64}", s) and sums.setdefault(name, s) != s: sys.exit(f"two sums for {name}")
    return use, sums


def read(name):
    """Bytes, MD5 as the bucket writes it, and SHA-256 of one recording."""
    for go in range(3):
        try:
            md5, sha, n = hashlib.md5(), hashlib.sha256(), 0
            with urllib.request.urlopen(w.BUCKET + name, timeout=120) as f:
                while part := f.read(1 << 20): md5.update(part); sha.update(part); n += len(part)
            return dict(bytes=str(n), md5=base64.b64encode(md5.digest()).decode(), sha256=sha.hexdigest())
        except OSError:
            if go == 2: raise


def write(R):
    with open(OUT, "w", newline="") as f: q = csv.DictWriter(f, FIELDS, lineterminator="\n"); q.writeheader(); q.writerows(R)


def main():
    use, sums = listed(); dep = {f: re.search(r"/pipan_(.+)_200/", f).group(1) for f in use}; L = {n: (s, m) for d in sorted(set(dep.values())) for n, s, m in w.recordings(d)}
    R = [dict(use=use[f], deployment=dep[f], file=f, bytes=str(L[f][0]), md5=L[f][1], sha256=sums.get(f.split("/")[-1], "")) for f in sorted(use, key=lambda f: (USES.index(use[f]), f))]; todo = [r for r in R if not r["sha256"] and (r["use"] not in ("hours", "lot") or (HERE / "new").exists())]; write(R); print(len(R), "recordings,", len(todo), "to read,", round(sum(int(r["bytes"]) for r in todo) / 1e9), "GB", flush=True)
    with ThreadPoolExecutor(4) as pool:
        for i, (r, x) in enumerate(zip(todo, pool.map(lambda r: read(r["file"]), todo)), 1):
            if x["bytes"] != r["bytes"] or x["md5"] != r["md5"]: sys.exit(f"{r['file']} is not the file that the bucket lists")
            r["sha256"] = x["sha256"]; i % 20 and i < len(todo) or (write(R), print(i, "of", len(todo), flush=True))


def check(words):
    for r in rows(OUT):
        if any(x in r["file"] for x in words): x = read(r["file"]); print("same" if all(r[k] == x[k] for k in x) else "DIFFERENT", r["file"], x["bytes"], x["sha256"], flush=True)


if __name__ == "__main__": check(sys.argv[1:]) if sys.argv[1:] else main()
