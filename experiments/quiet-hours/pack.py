"""Put the tables of a run into the branch, so that every number comes back without sound.

    python3 pack.py WORK                 tables/test/: recordings, rows, listeners; files read with the archive's MD5, SHA-256 where there is a row
    python3 pack.py sample WORK [N]      read N recordings with a row again from the archive, compare SHA-256 and the packed rows and listeners"""
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

import hours
import table

OUT = table.HERE / "tables"


def put(path, head, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(path, "wb", compresslevel=9, mtime=0) as f:
        f.write((head + "\n" + "".join(",".join(r) + "\n" for r in rows)).encode())
    print(path.relative_to(table.HERE), path.stat().st_size, len(rows))


def pack(work):
    names = [f"test{k}" for k in range(10)]
    for f in ("recordings", "rows", "listeners"):
        head, rows = None, []
        for n in names:
            with gzip.open(work / n / f"{f}.csv.gz", "rt") as g:
                head, *more = g.read().splitlines()
            rows += [r.split(",") for r in more]
        rows.sort(key=lambda r: r[0] if f == "recordings" else (r[0], int(r[1])))
        if f != "listeners":
            put(OUT / "test" / f"{f}.csv.gz", head, rows)
        else:                                                        # start 0 alone and the other 15 in parts: files stay under 1 MB
            for k in range(16):
                put(OUT / "test" / f"listeners-{k:02d}.csv.gz", head, [r for r in rows if int(r[1]) == k])
    with gzip.open(OUT / "test" / "rows.csv.gz", "rt") as g:
        has = {r["recording"] for r in csv.DictReader(g)}
    info = {r["recording"]: r for r in csv.DictReader(gzip.open(work / "inputs.csv.gz", "rt"))}
    sha = {}
    for n in names:
        for r in csv.reader(open(work / n / "files.csv")):
            sha[r[0]] = r[1]
    for n in ("part0", "part1", "part2"):                            # the first hour of reading wrote its checksums here
        if (work / n / "files.csv").exists():
            sha.update({r[0]: r[1] for r in csv.reader(open(work / n / "files.csv"))})
    batch = {r["recording"]: r["batch"] for r in csv.DictReader(gzip.open(work / "batches.csv.gz", "rt"))}
    for a in ("AMAR511", "AMAR370"):
        put(OUT / f"files-{a}.csv.gz", "recording,bytes,md5,batch", [(r, info[r]["bytes"], info[r]["md5"], batch[r][4:]) for r in sorted(batch) if r.startswith(a)])
    put(OUT / "sha256.csv.gz", "recording,path,sha256", [(r, info[r]["path"], sha.get(r, "")) for r in sorted(has)])
    print("recordings with a row and no SHA-256:", sum(r not in sha for r in has))


def sample(work, n=12):
    rows = list(csv.DictReader(gzip.open(OUT / "sha256.csv.gz", "rt")))
    pick = [rows[i] for i in np.sort(np.random.default_rng(5).choice(len(rows), n, False))]
    (work / "again" / "clicks").mkdir(parents=True, exist_ok=True)
    R, B, L = table.load(OUT, ["test"])
    import base64, hashlib, lander
    for r in pick:
        raw = lander.fetch(r["path"])
        target = work / "again" / "clicks" / f"{r['recording']}.npz"
        target.unlink(missing_ok=True)
        hours.one((r["recording"], r["path"], base64.b64encode(hashlib.md5(raw).digest()).decode(), target))
        _, _, _, _, b, h = table.one(target)
        same = sorted((k, round(float(v[0]), 2)) for _, k, *v in b) == sorted((k, v["begin"]) for (k, m), q in B.items() if m == r["recording"] for v in q)
        heard = sorted((x[1], x[2], table.code(x[4])) for x in h) == sorted((k, w, table.code(c)) for (k, m), q in L.items() if m == r["recording"] for w, _, _, c, _ in q)
        print(r["recording"], "SHA-256", "same" if hashlib.sha256(raw).hexdigest() == r["sha256"] else "DIFFERS", "rows", "same" if same else "DIFFER", "listeners", "same" if heard else "DIFFER")


if __name__ == "__main__":
    pack(Path(sys.argv[1])) if sys.argv[1] != "sample" else sample(Path(sys.argv[2]), *map(int, sys.argv[3:]))
