#!/usr/bin/env python3
"""The sound around the call of every encounter, from 68 min before it to 72 min after it. Whole recordings are read, so that each has its SHA-256.

    python3 around.py calls.csv looks.csv KEEP around.csv recordings.csv [PROCESSES]

The call is the cleaner one of the votes of the encounter (rule 1 of plan.md). KEEP gets levels and clicks, one file for each encounter; what is there is not read again. A recording is held in memory while it is read, 1.3 GB, and not kept.
"""
import base64, csv, hashlib, json, os, pathlib, sys
from multiprocessing import Pool
import numpy as np

from sea import whale as w
import leaving as l
from score import encounters, key, load, votes
from turn import BEFORE, LONG

PART, HEAD = 64 << 20, 20000                     # bytes in one request, bytes at the start of a file
WHOLE, SUMS, FROM_ARCHIVE = {}, {}, w.fetch


def fetch(name, a, b):
    """Bytes a to b of a recording, out of the whole of it. Only its first bytes are fetched alone."""
    if name not in WHOLE:
        if b <= HEAD: return FROM_ARCHIVE(name, a, b)
        size = SIZES[name]; d = bytearray(size); m, s = hashlib.md5(), hashlib.sha256(); WHOLE.clear()
        for i in range(0, size, PART): x = FROM_ARCHIVE(name, i, min(i + PART, size)); d[i:i + len(x)] = x; m.update(x); s.update(x)
        WHOLE[name] = d; SUMS[name] = [size, base64.b64encode(m.digest()).decode(), s.hexdigest()]
    return bytes(memoryview(WHOLE[name])[a:b])


SIZES = {}


def one(a):
    dep, clock, keep = a; f = pathlib.Path(keep) / f"{dep}_{clock:.3f}_{BEFORE:.0f}.npz"; note = f.with_suffix(".json")
    if not (f.exists() and note.exists()):
        SIZES.clear(); SUMS.clear(); SIZES.update({name: size for name, size, _ in w.recordings(dep)}); w.fetch = fetch; w.HEAD.clear(); z = l.span(dep, clock, BEFORE, LONG - BEFORE); half = f.with_name("half_" + f.name); np.savez_compressed(half, before=BEFORE, **z); half.replace(f); note.write_text(json.dumps(SUMS)); WHOLE.clear(); w.fetch = FROM_ARCHIVE
    return dep, clock, json.loads(note.read_text()), len(np.load(f)["t"])


def main(calls, looks, keep, around, recordings, procs=5):
    pathlib.Path(keep).mkdir(parents=True, exist_ok=True); R = encounters(load(calls)); eye = {r["call"]: r["eye"] for r in csv.DictReader(open(looks))}; V = votes(R, eye); E = [min((V[e, k] for k in ("fast", "slower") if (e, k) in V), key=lambda r: (r["clutter"], r["clock"])) for e in sorted({e for e, _ in V})]; J = [(r["deployment"], l.middle(r), keep) for r in E]; got = {}
    with Pool(int(procs)) as pool:
        for n, (dep, clock, sums, clicks) in enumerate(pool.imap_unordered(one, J, chunksize=1)):
            got[dep, clock] = sums, clicks
            if n % 10 == 9: print(n + 1, "of", len(J), flush=True)
    with open(around, "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["encounter", "call", "deployment", "kind", "clicks"]); W.writerows([i, key(r), r["deployment"], r["kind"], got[r["deployment"], l.middle(r)][1]] for i, r in enumerate(E))
    md5 = {name: m for dep in {r["deployment"] for r in E} for name, _, m in w.recordings(dep)}; rows = [[key(r), r["deployment"], name, *v, int(md5[name] == v[1])] for r in E for name, v in sorted(got[r["deployment"], l.middle(r)][0].items())]
    with open(recordings, "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["call", "deployment", "file", "bytes", "md5", "sha256", "as_in_archive"]); W.writerows(rows)
    print(len(E), "encounters,", len(rows), "recordings,", sum(r[3] for r in rows) / 1e12, "TB,", sum(not r[6] for r in rows), "with another MD5 than the archive gives")


if __name__ == "__main__": main(*sys.argv[1:])
