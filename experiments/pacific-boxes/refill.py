"""Reads the files that the screening of hear.py threw out although they are full of clicks.

    python3 refill.py WORK NEW JOBS         WORK of hear.py or weeks.py. NEW gets links to its files, and the thrown out ones read in full

hear.py first listens to one hydrophone. It goes on only if there is a row of ten clicks or more that is longer than any row in the same clicks moved at random by up to 0.2 s. Where many
whales click at once, rows come by chance too, and the file was taken for empty. Found on 28 December 2026, when whales seemed to fall silent together just where a file ended.
Here every set with at least LEAST clicks at that hydrophone is read. Whether there are whales in it is left to the tracker."""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import archive as A
import box
import hear

LEAST = 100


def lost(p):
    with np.load(p) as z:
        return not bool(z["heard"]) and z["screen"][0] >= LEAST


def read(a):
    names, target, screen, how = a
    if target.exists():
        return 0
    try:
        d, nf = hear.L.detect(hear.load(names), **how)
        d = hear.L.usable(d)
        tmp = target.with_suffix(".tmp.npz")
        np.savez(tmp, d=d.astype("f4"), noise=(10 * np.log10(nf + 1e-20)).astype("f4"), screen=screen, heard=True)
        tmp.rename(target)
        return 1
    except Exception as e:                                                   # recorded and counted
        with open(target.parent.parent / "errors.txt", "a") as f:
            f.write(f"{names[0]} {type(e).__name__}\n")
        return -1


def main(work, new, jobs):
    work, new = Path(work).resolve(), Path(new).resolve()
    (new / "clicks").mkdir(parents=True, exist_ok=True)
    s = json.loads((work / "sets.json").read_text())
    if not (new / "sets.json").exists():
        os.symlink(work / "sets.json", new / "sets.json")
    todo = []
    for p in sorted((work / "clicks").glob("*.npz")):
        if ".tmp" in p.name:
            continue
        q = new / "clicks" / p.name
        if lost(p):
            with np.load(p) as z:
                todo.append((s["sets"][p.stem], q, z["screen"], dict(box.use(A.PLACES[s["place"]]), thr=hear.THR)))
        elif not q.exists():
            os.symlink(p, q)
    with ProcessPoolExecutor(int(jobs)) as pool:
        got = list(pool.map(read, todo))
    print(f"{s['place']}: {len(todo)} sets of four thrown out with {LEAST} clicks or more, {sum(g >= 0 for g in got)} read, {sum(g < 0 for g in got)} not")


if __name__ == "__main__":
    main(*sys.argv[1:4])
