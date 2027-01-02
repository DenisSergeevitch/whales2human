#!/usr/bin/env python3
"""The hours of mended.py once more, with the grounds that #2959 finds once the same fault is mended there (26 December 2026).

    python3 grounds.py HOURS [PROCESSES]        as mended.py, 35 minutes on four cores; HOURS must be a folder of its own
    python3 grounds.py HOURS join               HOURS/* -> grounds-minutes.csv.gz, grounds-whales.csv

lengths.py got the grounds from the first count of #2959 (places.txt of ../seabed-copy). Here they come from places_mended.txt there. Only the columns "right", early, late and sham can change. S7 was not measured and stays mud.
Everything else is lengths.py with the call finder of mended.py, imported and unchanged.
"""
import csv, gzip, io, pathlib, sys, time
from multiprocessing import get_context
import numpy as np
import lengths, mended, whale as w

HERE = pathlib.Path(__file__).resolve().parent
FIRST = dict(lengths.GROUND)
MENDED = {"S3": (1.12, .99), "S6": (1.18, .9875), "S1": (1.34, .98), "S3 moved": (1.20, .98), "S9": (1.18, .98), "S1 moved": (1.20, .9775), "S9 moved": (1.10, .9925), "S7": FIRST["S7"]}      # density and speed of sound over those of the water


def join(out, H):
    load = lambda f: [r for h in H for r in csv.DictReader(open(out / f"{h['deployment']}_{h['start']}.{f}.csv"))]; order = lambda r: (r["deployment"], r["file"], int(r["whale"]), float(r.get("minute", 0))); O, V = sorted(load("minutes"), key=order), sorted(load("whales"), key=order)
    def curves(k): z = np.load(out / f"{k[0]}_{k[1]}.curves.npz"); return z["x"], z["c" + k[2]]
    lengths.sham(O, V, curves)
    for f, Q in (("minutes.csv.gz", O), ("whales.csv", V)):
        g = io.StringIO(); o = csv.DictWriter(g, list(Q[0]), lineterminator="\n"); o.writeheader(); o.writerows(Q); b = g.getvalue().encode(); (HERE / f"grounds-{f}").write_bytes(gzip.compress(b, 9, mtime=0) if f.endswith("gz") else b)
    print(len(H), "hours read,", len(O), "minutes,", len(V), "whales read twice")


if __name__ == "__main__":
    lengths.GROUND.update(MENDED); out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); H = list(csv.DictReader(open(HERE / "hours.csv")))
    if sys.argv[2:] == ["join"]: join(out, H); sys.exit()
    names = {}; [names.update({(d, w.stamp(n)): (n, s) for n, s, _ in w.recordings(d)}) for d in sorted({h["deployment"] for h in H})]; J = [(h["deployment"], h["start"], *names[h["deployment"], h["start"]], out) for h in H if not (out / f"{h['deployment']}_{h['start']}.noise.csv").exists()]; t = time.time()
    with get_context("fork").Pool(int(sys.argv[2]) if sys.argv[2:] else 3) as pool:
        for i, s in enumerate(pool.imap_unordered(mended.one, J, 1)): print(i + 1, "of", len(J), s, "|", round(time.time() - t), "s", flush=True)
