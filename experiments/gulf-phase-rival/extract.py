#!/usr/bin/env python3
"""Read the 140 minutes around each date-fresh leftover call. Whole hourly files are hashed and not kept.

    python3 experiments/gulf-phase-rival/extract.py KEEP [PROCESSES]

KEEP is a folder outside the repository. A finished encounter is not read again.
"""
import csv, hashlib, json, pathlib, sys, base64
from multiprocessing import Pool

HERE = pathlib.Path(__file__).resolve().parent
TURNS = HERE.parent / "group-turns"
sys.path.insert(0, str(TURNS))
sys.path.insert(0, str(TURNS.parent / "gulf-fast-start"))

from sea import whale as w
import leaving as l
from score import key, load
from turn import BEFORE, LONG

PART, HEAD = 64 << 20, 20000
WHOLE, SUMS, FROM_ARCHIVE, SIZES = {}, {}, w.fetch, {}


def fetch(name, a, b):
    if name not in WHOLE:
        if b <= HEAD:
            return FROM_ARCHIVE(name, a, b)
        size = SIZES[name]
        d = bytearray(size)
        m, s = hashlib.md5(), hashlib.sha256()
        WHOLE.clear()
        for i in range(0, size, PART):
            x = FROM_ARCHIVE(name, i, min(i + PART, size))
            d[i:i + len(x)] = x
            m.update(x)
            s.update(x)
        WHOLE[name] = d
        SUMS[name] = [size, base64.b64encode(m.digest()).decode(), s.hexdigest()]
    return bytes(memoryview(WHOLE[name])[a:b])


def one(job):
    dep, clock, keep = job
    f = pathlib.Path(keep) / f"{dep}_{clock:.3f}_{BEFORE:.0f}.npz"
    note = f.with_suffix(".json")
    if not (f.exists() and note.exists()):
        SIZES.clear(); SUMS.clear()
        SIZES.update({name: size for name, size, _ in w.recordings(dep)})
        w.fetch = fetch
        w.HEAD.clear()
        z = l.span(dep, clock, BEFORE, LONG - BEFORE)
        half = f.with_name("half_" + f.name)
        import numpy as np
        np.savez_compressed(half, before=BEFORE, **z)
        half.replace(f)
        note.write_text(json.dumps(SUMS))
        WHOLE.clear()
        w.fetch = FROM_ARCHIVE
    import numpy as np
    return dep, clock, json.loads(note.read_text()), int(len(np.load(f)["t"]))


def chosen():
    inv = [r for r in csv.DictReader(open(HERE / "inventory.csv")) if r["keep"] == "1"]
    calls = {key(r): r for r in load(TURNS / "calls.csv")}
    out = []
    for r in inv:
        c = calls[r["call"]]
        out.append((c, l.middle(c)))
    return out


def main(keep, procs=2):
    pathlib.Path(keep).mkdir(parents=True, exist_ok=True)
    E = chosen()
    jobs = [(c["deployment"], clock, keep) for c, clock in E]
    got = {}
    with Pool(int(procs)) as pool:
        for n, (dep, clock, sums, clicks) in enumerate(pool.imap_unordered(one, jobs, chunksize=1)):
            got[dep, round(clock, 3)] = sums, clicks
            print(n + 1, "of", len(jobs), dep, f"{clock:.3f}", clicks, "clicks", flush=True)
    around = HERE / "around.csv"
    with open(around, "w", newline="") as f:
        W = csv.writer(f, lineterminator="\n")
        W.writerow(["encounter", "call", "deployment", "kind", "clicks"])
        for i, (c, clock) in enumerate(E):
            W.writerows([[i, key(c), c["deployment"], c["kind"], got[c["deployment"], round(clock, 3)][1]]])
    md5 = {}
    rows = []
    for c, clock in E:
        dep = c["deployment"]
        if dep not in md5:
            md5[dep] = {name: m for name, _, m in w.recordings(dep)}
        for name, v in sorted(got[dep, round(clock, 3)][0].items()):
            rows.append([key(c), dep, name, *v, int(md5[dep][name] == v[1])])
    with open(HERE / "recordings.csv", "w", newline="") as f:
        W = csv.writer(f, lineterminator="\n")
        W.writerow(["call", "deployment", "file", "bytes", "md5", "sha256", "as_in_archive"])
        W.writerows(rows)
    print(len(E), "encounters,", len(rows), "recordings,", sum(r[3] for r in rows) / 1e12, "TB,", sum(not r[6] for r in rows), "with another MD5 than the archive gives")


if __name__ == "__main__":
    main(*sys.argv[1:])
