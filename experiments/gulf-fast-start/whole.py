#!/usr/bin/env python3
"""Second round (plan-whole.md): read every minute from an hour before the first call of each encounter to an hour after its last one.

    KEEP=folder python3 whole.py calls.csv OUT PROCESSES [FIRST]     FIRST: the folder that scan.py wrote; its stretches are taken from there
    python3 collect.py OUT KEEP whole.csv                             then makes one table of all calls, old and new
"""
import json, pathlib, sys, time
import numpy as np
from multiprocessing import Pool
import whale as w
from scan import STEP, read
from score import encounters, load

AROUND = 3600.


def stretches(calls):
    """{deployment: {(number of the file, stretch)}} and the list of files."""
    E = {}
    for r in encounters(load(calls)): E.setdefault(r["encounter"], []).append(r)
    todo, files = {}, {}
    for v in E.values():
        d = v[0]["deployment"]; F = files.setdefault(d, w.recordings(d)); a, b = min(r["clock"] for r in v) - AROUND, max(r["clock"] for r in v) + AROUND
        for i, (n, _, _) in enumerate(F):
            c = w.clock(n)
            if a - 3700 < c < b: todo.setdefault(d, set()).update((i, k) for k in range(int(np.ceil(3600 / STEP))) if c + k * STEP < b and c + (k + 1) * STEP > a)
    return todo, files


def main(calls, out, procs, first=None):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); todo, files = stretches(calls); print(sum(map(len, todo.values())), "stretches in", len(todo), "deployments", flush=True); w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3)
    with Pool(int(procs)) as pool:
        for d in sorted(todo, key=lambda d: len(todo[d])):
            f = out / f"{d}.calls.json"; t = time.time()
            if f.exists(): continue
            F = files[d]; at = {n: i for i, (n, _, _) in enumerate(F)}; old = json.loads((pathlib.Path(first) / f.name).read_text()) if first else dict(read=[], calls=[], lost=[]); seen = {(at[n], k): v for n, k, *v in old["read"]}; C, lost = old["calls"], old["lost"]; new = sorted(todo[d] - set(seen))
            for m, (n, k, sec, h, c) in enumerate(pool.imap_unordered(read, [(d, F[i][0], F[i][1], k) for i, k in new])):
                seen[at[n], k] = [sec, h]
                if isinstance(c, str): lost.append([n, k, c])
                else: C += c
                if m % 200 == 199: print(d, m + 1, "of", len(new), round(time.time() - t), "s", flush=True)
            f.write_text(json.dumps(dict(deployment=d, hours=len(F), lost=lost, new=[[F[i][0], k] for i, k in new], read=[[F[i][0], k, *v] for (i, k), v in sorted(seen.items())], calls=sorted(C, key=lambda c: (c["file"], c["start"])))))
            print(d, len(new), "new stretches,", sum(seen[x][0] < 0 for x in new), "failed,", len(C), "calls,", round(time.time() - t), "s", flush=True)


if __name__ == "__main__": main(*sys.argv[1:5])
