"""Which ends can be read? Four signs, all blind to the rhythm of the end. Writes ends.csv, one line for each series of series.csv.
Usage: python3 ends.py PIECES     (folder with the pieces of fetch.py; needs NumPy, about a minute on eight cores)

  middle      at least 12 clicks in the middle third of the series and at least 12 after it, and their median gap is that of the list to 15%
  silence     no click of this shape for 1 s after the last one
  agreement   the last click of the searcher's program (end_s in series.csv) is one of our clicks to 12 ms; ours may go on after it
  open        between the last six clicks a copy of the last click is found at 80% of the places or more"""
import csv
import os
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from clicks import pace, series

HERE, OPEN, NEAR = Path(__file__).resolve().parent, .8, .012
SIGNS = "middle", "silence", "agreement", "open"


def rows(name="series.csv"):
    return list(csv.DictReader(open(HERE / name)))


def clicks_of(folder, r):
    """Sound and clicks of a series, from its middle third on, or None if the middle is not followed."""
    start = float(r["start_s"]) - int(r["first_sample"]) / 16000
    end = start + float(r["end_s"]) - float(r["start_s"])
    s, a, b = series(Path(folder) / f"{r['id']}.wav", start, end, float(r["middle_gap_ms"]) / 1000)
    middle = s.first(a, b)
    if len(middle) < 12:
        return s, None, None, end
    s.settle(middle)
    return s, middle, s.follow(middle), end


def signs(job):
    folder, r = job
    s, middle, c, end = clicks_of(folder, r)
    out = dict.fromkeys(SIGNS, 0) | dict(id=r["id"], same_last_click=0, found_share="", limit="")
    if c is None or len(c) < len(middle) + 12:
        return out
    last = np.array([k for k, _, _ in c]) / s.rate
    out["middle"] = int(abs(1000 * pace(middle) / float(r["middle_gap_ms"]) - 1) < .15)
    out["silence"] = int(s.silent(c))
    out["agreement"] = int(last[-1] > end - NEAR and np.abs(last - end).min() < NEAR)
    out["same_last_click"] = int(abs(last[-1] - end) < NEAR)
    share = s.open(c)[0]
    return out | dict(open=int(share >= OPEN), found_share=round(share, 3), limit=round(s.limit, 3))


if __name__ == "__main__":
    R = rows()
    with Pool(max(1, (os.cpu_count() or 2) - 2)) as pool:
        out = pool.map(signs, [(sys.argv[1], r) for r in R], chunksize=1)
    with open(HERE / "ends.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["id", "station", "date", *SIGNS, "found_share", "limit", "same_last_click", "all_signs"], lineterminator="\n")
        w.writeheader()
        for r, o in zip(R, out):
            w.writerow(o | dict(station=r["station"], date=r["date"], all_signs=int(all(o[k] for k in SIGNS))))
    good = [r for r, o in zip(R, out) if all(o[k] for k in SIGNS)]
    print(f"{len(R)} series. " + ", ".join(f"{k} {sum(o[k] for o in out)}" for k in SIGNS) + f". All four signs: {len(good)} ends on {len({(r['station'], r['date']) for r in good})} days")
    print("ends a day:", *sorted(Counter((r["station"], r["date"]) for r in good).values(), reverse=True), "| stations:", dict(Counter(r["station"] for r in good)))
    print("our last click is the searcher's last click in", sum(o["same_last_click"] for o in out if all(o[k] for k in SIGNS)))
