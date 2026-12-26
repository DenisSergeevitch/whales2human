#!/usr/bin/env python3
"""Pins the recordings without copying them, as NOAA's bucket lists them.

    python3 recordings.py OUT        in the folder of work.py, after whole.py. OUT is its folder of results
    python3 recordings.py sums       reads every recording of recordings.csv once and adds its SHA-256 (0.1 TB)
    python3 recordings.py NAME ...   reads the recordings whose names hold one of the words, and says whether they are those of recordings.csv

files.csv: for every deployment that was read one SHA-256 over the lines "path bytes MD5" of all its files, in order of time.
recordings.csv: path, bytes, MD5 and SHA-256 of every file with a stretch of the second pass, an hour before to an hour after the calls, or of the third count, 68 minutes before to 72 minutes after its call. All numbers of the page come from these.
"""
import base64, csv, datetime, hashlib, json, pathlib, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import whale as w

BEFORE, AFTER = 68 * 60, 72 * 60           # s, third count
clock = lambda s: datetime.datetime.strptime(s, "%Y%m%d_%H%M%S").replace(tzinfo=datetime.timezone.utc).timestamp()


def main(out):
    read, call = {}, {}
    for r in csv.DictReader(open("around.csv")): a, b = r["call"].split("@"); call.setdefault(r["deployment"], []).append(clock(a) + float(b))
    for p in pathlib.Path(out).glob("*.calls.json"): d = json.loads(p.read_text()); read.setdefault(d["deployment"], set()).update(w.stamp(n) for n, _ in d["new"])
    with open("files.csv", "w", newline="") as f, open("recordings.csv", "w", newline="") as g:
        F, G = csv.writer(f, lineterminator="\n"), csv.writer(g, lineterminator="\n"); F.writerow(["deployment", "files", "bytes", "first", "last", "sha256_of_the_list"]); G.writerow(["deployment", "file", "bytes", "md5"])
        for d in [r["deployment"] for r in csv.DictReader(open("deployments.csv"))]:
            L = w.recordings(d); T = [clock(w.stamp(x[0])) for x in L] + [float("inf")]; read.setdefault(d, set()).update(w.stamp(x[0]) for x, a, b in zip(L, T, T[1:]) if any(a < c + AFTER and min(b, a + 4500) > c - BEFORE for c in call.get(d, []))); F.writerow([d, len(L), sum(n for _, n, _ in L), w.stamp(L[0][0]), w.stamp(L[-1][0]), hashlib.sha256("".join(f"{a} {n} {m}\n" for a, n, m in L).encode()).hexdigest()]); mine = [x for x in L if w.stamp(x[0]) in read[d]]; G.writerows((d, *x) for x in mine); print(d, len(L), "files,", len(mine), "of them read around calls,", round(sum(n for _, n, _ in mine) / 1e9), "GB")


def read(name):
    """Bytes, MD5 as the bucket writes it, and SHA-256 of one recording. It is not kept."""
    md5, sha, n = hashlib.md5(), hashlib.sha256(), 0
    with urllib.request.urlopen(w.BUCKET + name, timeout=120) as f:
        while part := f.read(1 << 20): md5.update(part); sha.update(part); n += len(part)
    return dict(bytes=str(n), md5=base64.b64encode(md5.digest()).decode(), sha256=sha.hexdigest())


def sums():
    T = list(csv.DictReader(open("recordings.csv")))
    with ThreadPoolExecutor(4) as pool:
        for r, x in zip(T, pool.map(lambda r: read(r["file"]), T)):
            if any(r[k] != x[k] for k in ("bytes", "md5")): sys.exit(f"{r['file']} is not the file that the bucket lists")
            r.update(x)
    with open("recordings.csv", "w", newline="") as f: W = csv.DictWriter(f, "deployment file bytes md5 sha256".split(), lineterminator="\n"); W.writeheader(); W.writerows(T)


def check(words):
    T = [r for r in csv.DictReader(open(pathlib.Path(__file__).with_name("recordings.csv"))) if any(x in r["file"] for x in words)]
    with ThreadPoolExecutor(4) as pool:
        for r, x in zip(T, pool.map(lambda r: read(r["file"]), T)): print("same" if all(r[k] == x[k] for k in x) else "DIFFERENT", r["file"], x["bytes"], x["sha256"], flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["sums"]: sums()
    elif len(sys.argv) == 2 and pathlib.Path(sys.argv[1]).is_dir(): main(sys.argv[1])
    elif sys.argv[1:]: check(sys.argv[1:])
    else: sys.exit(__doc__)
