#!/usr/bin/env python3
"""Pins the recordings without copying them, as NOAA's bucket lists them.

    python3 recordings.py list            in the folder of work.py, after beside.py: files.csv and recordings.csv, still without SHA-256
    python3 recordings.py sums            reads every recording of recordings.csv once and adds its SHA-256 (0.1 TB)
    python3 recordings.py recorders       in the folder of work.py, after beside.py and list: every-recorder.csv, every recorder that was read, also those without calls
    python3 recordings.py NAME ...        reads the recordings whose names hold one of the words, and says whether they are those of recordings.csv

files.csv: for every recorder that was read one SHA-256 over the lines "path bytes MD5" of all its files, in order of time.
recordings.csv: path, bytes, MD5 and SHA-256 of every file behind the count: those that hold a call of a pair that counts, with the number of these calls, and those that hold a whale that clicks alone (rule D), with the number of its runs.
"""
import base64, collections, csv, hashlib, pathlib, sys, urllib.request
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
import next as nx, rests, whale as w

FIELDS = "deployment file bytes md5 sha256 calls_that_count runs_of_whales_alone".split()


def write(name, fields, rows): f = open(name, "w", newline=""); W = csv.DictWriter(f, fields, lineterminator="\n", restval="", extrasaction="ignore"); W.writeheader(); W.writerows(rows); f.close()


def listing():
    vote = nx.voters(nx.tables("looks.csv")); calls = collections.Counter((r["deployment"], r["file"]) for r in nx.tables("every-call.csv") if r["counts"].startswith("yes")); runs = collections.Counter((r["deployment"], r["file"]) for r in nx.tables("alone.csv") if r["deployment"] in vote); known = {r["deployment"] for r in nx.tables("calls.csv")} | {r["deployment"] for r in nx.tables("recorders.csv")}; F, T = [], []
    for d in sorted(known):
        L = w.recordings(d); F.append(dict(deployment=d, files=len(L), bytes=sum(n for _, n, _ in L), first=w.stamp(L[0][0]), last=w.stamp(L[-1][0]), sha256_of_the_list=hashlib.sha256("".join(f"{a} {n} {m}\n" for a, n, m in L).encode()).hexdigest()))
        T += [dict(deployment=d, file=a, bytes=n, md5=m, calls_that_count=calls[d, w.stamp(a)], runs_of_whales_alone=runs[d, w.stamp(a)]) for a, n, m in L if calls[d, w.stamp(a)] or runs[d, w.stamp(a)]]
    write("files.csv", F[0], F); write("recordings.csv", FIELDS, T); print(len(F), "recorders,", len(T), "recordings,", sum(r["calls_that_count"] > 0 for r in T), "with calls that count")


def sound(a):
    """Share of the time in which the recorder had its ears open: seconds of sound in a file over the seconds up to the start of the next one."""
    P = rests.pieces(a[0]); return min(1., P[-1, 0] / (a[1] - P[0, 1]))


def recorders():
    """One row for each recorder. Its share of time with sound is the middle one of up to 15 of the files that we read there."""
    S, C, E = nx.tables("stretches.csv"), nx.tables("every-call.csv"), nx.tables("encounters.csv"); looks = nx.tables("looks.csv,samoa-looks.csv"); vote = nx.voters(looks); F = {r["deployment"]: r for r in nx.tables("files.csv")}; first = {r["deployment"]: int(r["order"]) for r in nx.tables("recorders.csv")}; T = []
    with Pool(16) as pool:
        for d in sorted(F, key=lambda d: first.get(d, 0)):
            L = w.recordings(d); at = {w.stamp(n): i for i, (n, _, _) in enumerate(L)}; mine = [r for r in S if r["deployment"] == d]; calls = [r for r in C if r["deployment"] == d]; I = sorted({at[r["file"]] for r in mine or calls} - {len(L) - 1}); I = [I[k] for k in sorted({int(k) for k in np.linspace(0, len(I) - 1, 15)})]; share = float(np.median(pool.map(sound, [(L[i][0], w.clock(L[i + 1][0])) for i in I]))); seen = [r for r in looks if r["deployment"] == d]; e = [r for r in E if r["deployment"] == d]
            T.append(dict(deployment=d, first=F[d]["first"][:8], last=F[d]["last"][:8], files=F[d]["files"], share_of_time_with_sound=f"{share:.2f}", read_for="this test" if d in first else "T-2994", stretches=len(mine) or "", minutes=round(sum(float(r["seconds"]) for r in mine) / 60) or "", calls=len(calls), looked_at=len(seen), struck_out=sum(r["eye"] == "not" for r in seen), vote="no calls" if not calls else "yes" if d in vote else "no" if seen else "not looked at, no pair", encounters=len(e), short_pairs=sum(int(r["short_pairs"]) for r in e), long_pairs=sum(int(r["long_pairs"]) for r in e))); print(*T[-1].values(), flush=True)
    write("every-recorder.csv", T[0], T)


def read(name):
    """Bytes, MD5 as the bucket writes it, and SHA-256 of one recording. It is not kept."""
    md5, sha, n = hashlib.md5(), hashlib.sha256(), 0
    with urllib.request.urlopen(w.BUCKET + name, timeout=120) as f:
        while part := f.read(1 << 20): md5.update(part); sha.update(part); n += len(part)
    return dict(bytes=str(n), md5=base64.b64encode(md5.digest()).decode(), sha256=sha.hexdigest())


def each(T):
    with ThreadPoolExecutor(4) as pool: yield from zip(T, pool.map(lambda r: read(r["file"]), T))


def sums():
    T = nx.tables("recordings.csv")
    for r, x in each(T):
        if any(r[k] != x[k] for k in ("bytes", "md5")): sys.exit(f"{r['file']} is not the file that the bucket lists")
        r.update(x)
    write("recordings.csv", FIELDS, T)


def check(words):
    for r, x in each([r for r in nx.tables(str(pathlib.Path(__file__).with_name("recordings.csv"))) if any(k in r["file"] for k in words)]): print("same" if all(r[k] == x[k] for k in x) else "DIFFERENT", r["file"], x["bytes"], x["sha256"], flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["list"]: listing()
    elif sys.argv[1:] == ["sums"]: sums()
    elif sys.argv[1:] == ["recorders"]: recorders()
    elif sys.argv[1:]: check(sys.argv[1:])
    else: sys.exit(__doc__)
