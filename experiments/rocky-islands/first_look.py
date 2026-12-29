#!/usr/bin/env python3
"""A first look for loud whales, before any hour is chosen.

    python3 first_look.py files.csv looked.csv [PROCESSES]          four pieces of 2.5 MB (about 18 s) of each recording: an eighth, three, five and seven eighths of the way through the file
    python3 first_look.py files.csv looked.csv PROCESSES once       one piece of 1.25 MB (about 9 s) from the middle of the file

files.csv lists recordings (deployment, file, bytes, md5). In each piece the clicks of 28 dB or more over the noise are counted.
Nothing else is measured: no echo, and nothing that has to do with the ground. What stands in looked.csv already is not read again.
A file under 30 MB is silence for the most part (a good one has 230 MB or more) and is not read, it gets no loud clicks.
"""
import csv, pathlib, sys, time
from multiprocessing import get_context
import numpy as np
import islands
import whale as w

CLICK, SILENT = 28., 30_000_000; ONCE = sys.argv[4:] == ["once"]; PIECE, PLACES = (1_250_000, (1 / 2,)) if ONCE else (2_500_000, (1 / 8, 3 / 8, 5 / 8, 7 / 8))


def look(r):
    name, size = r["file"], int(r["bytes"]); o = []
    if size < SILENT: return dict(r, loud=" ".join("0" for _ in PLACES), why="silence")
    try:
        for q in PLACES: at = int(size * q) - PIECE // 2; x, _ = w.decode(w.fetch(name, max(0, at), min(size, at + PIECE)), name, at <= 0); s = w.clicks(x)["s"] if len(x) > w.FS else np.zeros(0); o.append(int((s >= CLICK).sum()))
    except Exception as e: return dict(r, loud="", why=repr(e)[:80])
    return dict(r, loud=" ".join(map(str, o)), why="")


def save(out, had):
    had.sort(key=lambda r: (r["deployment"], w.stamp(r["file"])))
    with open(out, "w", newline="") as f: o = csv.DictWriter(f, list(had[0])); o.writeheader(); o.writerows(had)


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[2]); had = list(csv.DictReader(open(out))) if out.exists() else []; seen = {r["file"] for r in had if r["loud"]}; R = [r for r in csv.DictReader(open(sys.argv[1])) if r["file"] not in seen]; t = time.time(); w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3); had = [r for r in had if r["loud"]]
    with get_context("fork").Pool(int(sys.argv[3]) if sys.argv[3:] else 8) as pool:
        for i, r in enumerate(pool.imap_unordered(look, R, 4), 1):
            had.append(r)
            if i % 500 == 0: print(i, "of", len(R), round(time.time() - t), "s", flush=True)
            if i % 5000 == 0: save(out, had)
    save(out, had); print(len(had), "recordings,", sum(not r["loud"] for r in had), "could not be read;", round(time.time() - t), "s")
