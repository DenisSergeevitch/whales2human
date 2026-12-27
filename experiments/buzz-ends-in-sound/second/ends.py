"""Which ends can be read by the program that hears the side? Three signs, yes or no, all blind to the rhythm of the end. Writes ends.csv, one line for each series of both lists.
Usage: python3 ends.py FIRST NEW     (folders with the pieces of ../series.csv and of series.csv; about three minutes on eight cores)

  middle      at least 12 clicks in the middle third of the series and at least 12 after it, and their median gap is that of the list to 15%
  silence     no click of this whale for 1 s after the last one, whatever its shape
  agreement   the last click of the searcher's program (end_s in the list) is one of our clicks to 12 ms; ours may go on after it"""
import csv
import sys
from multiprocessing import Pool

import numpy as np

import net
import reader
from four import HERE

SIGNS = "middle", "silence", "agreement"


def both(first, new):
    """All series of the two lists, each with the folder of its piece, and whether its end was read in the first test."""
    done = {r["id"] for r in reader.rows(HERE.parent / "read.csv")}
    return [(first, r, int(r["id"] in done)) for r in reader.rows(HERE.parent / "series.csv")] + [(new, r, 0) for r in reader.rows(HERE / "series.csv")]


def follow(folder, r, nets):
    """Sound, middle, what is usual for the whale, reader and all clicks from the middle on; None if the middle or the end is not followed."""
    z = reader.ready(folder, r)
    if z is None:
        return None
    s, middle, own = z
    n = reader.Reader(s, own, nets)
    c = n.follow(middle)
    return (s, middle, own, n, c) if len(c) >= len(middle) + 12 else None


def signs(job):
    folder, r, before, nets = job
    out = dict(id=r["id"], station=r["station"], date=r["date"], read_before=before) | dict.fromkeys(SIGNS, 0) | dict(goes_on=0)
    z = follow(folder, r, nets)
    if z is None:
        return out
    s, middle, own, n, c = z
    last, c = (float(r["end_s"]) - int(r["first_sample"]) / 16000) * s.rate, np.array(c)
    near = .012 * s.rate
    return out | dict(middle=int(abs(np.median(np.diff(middle)) / s.rate * 1000 / float(r["middle_gap_ms"]) - 1) < .15), silence=int(n.silent(list(c))), agreement=int(c[-1] > last - near and np.abs(c - last).min() < near), goes_on=int(c[-1] > last + near))


if __name__ == "__main__":
    N = net.Networks()
    with Pool(8) as p:
        out = p.map(signs, [(*j, N.of(reader.day(j[1]))) for j in both(*sys.argv[1:3])], chunksize=1)
    with open(HERE / "ends.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    for text, q in (("read in the first test", [r for r in out if r["read_before"]]), ("never read", [r for r in out if not r["read_before"]])):
        g = [r for r in q if all(r[k] for k in SIGNS)]
        print(f"{text}: {len(q)} series. " + ", ".join(f"{k} {sum(r[k] for r in q)}" for k in SIGNS) + f". All three: {len(g)} on {len({(r['station'], r['date']) for r in g})} days")
