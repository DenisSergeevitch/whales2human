"""Where was each whale in the first and in the last seconds of its track?

    python3 ends.py ends.csv.gz ../lander-moved/tables/whales.csv NAME=tracks.pkl [...]      the tracks of ../depth-ahead/whales.py, ble384 as followed again in ../lander-moved

A place is the median of the clicks with an echo in the first (last) 40 s in which such clicks came, at least five. If there are fewer in 40 s, of the first (last) five.
from0, till0: s of the first and the last of these clicks at the start, from1, till1 at the end. off0, off1: how far they lie from their median, middle value, m."""
import csv
import gzip
import pickle
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "depth-ahead"))
from whales import hunting  # noqa: E402

LONG, FEWEST = 40.0, 5


def place(t, x, y):
    n = max(int((abs(t - t[0]) <= LONG).sum()), FEWEST)
    u, v = np.median(x[:n]), np.median(y[:n])
    return u, v, t[:n].min(), t[:n].max(), np.median(np.hypot(x[:n] - u, y[:n] - v)), n


def main(out, table, *sources):
    old = [(r["deployment"], r["file"], r["depth"], r["range"], r["bearing"], r["first"], r["last"]) for r in csv.DictReader(open(table))]
    rows = []
    for s in sources:
        name, path = s.split("=")
        files = pickle.load(open(path, "rb"))["files"]
        for k in sorted(files):
            for w in files[k][0]:
                z = hunting(w)
                if z is None:
                    continue
                p, a = w["paired"], np.radians(w["az"])
                t, x, y = w["t"][p], (w["r"] * np.cos(a))[p], (w["r"] * np.sin(a))[p]
                o = np.argsort(t)
                t, x, y = t[o], x[o], y[o]
                same = (name, re.search(r"\d{8}T\d{6}", k).group(), f"{z:.0f}", f"{np.median(w['r'][p]):.0f}", f"{np.degrees(np.arctan2(np.sin(a[p]).mean(), np.cos(a[p]).mean())):.1f}", f"{w['t'].min():.0f}", f"{w['t'].max():.0f}")
                b, e = place(t, x, y), place(t[::-1], x[::-1], y[::-1])
                rows.append((*same, *(f"{q:.1f}" for q in (*b[:5], *e[:5]))))
    if [r[:7] for r in rows] != old:
        sys.exit(f"not the tracks of the table: {sum(a[:7] != b for a, b in zip(rows, old))} of {len(old)} rows differ, {len(rows)} made")
    with gzip.GzipFile(out, "wb", mtime=0) as g:
        g.write(("deployment,file,depth,range,bearing,first,last,x0,y0,from0,till0,off0,x1,y1,from1,till1,off1\n" + "".join(",".join(r) + "\n" for r in rows)).encode())
    print(len(rows), "whales, the seven columns as in", Path(table).name)


if __name__ == "__main__":
    main(*sys.argv[1:])
