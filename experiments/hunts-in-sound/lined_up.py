"""A trial made after the answer was known, on practice sound only: hunting rows as loud as whales off Norway really are around the wide gap.

python3 lined_up.py CLALL.txt SHEET2,SHEET3 KEEP ../own-clicks/practice.csv FIRST LAST PROCESSES OUT.csv

lay.py stretches the loudness of a real hunting row over the whole laid row, so a sudden change at the wide gap gets lost. Here the two are lined up at the gap:
the click that ends the gap of the laid row is as loud as the click that ends the gap of the real row, the next one as the next one, and so on, before the gap as well.
Where the real row has no more clicks, its last value is held. The real rows are those of S243C in which three clicks or more follow the gap. They are drawn by lot, one for each laying,
from those that go on at about the same pace: whales that go on slowly are more often louder. The pace is the middle of the three gaps after the wide one, below 60, 100 or 150 ms, or above.
The middle one of the first nine clicks lies 24 to 38 dB over the noise, as in the test. All else is lay.py, unchanged, with the draws of the practice."""
import csv
import sys
from multiprocessing import Pool

import numpy as np

import lay


STEPS = .06, .1, .15                                                 # s


def goes_on(t, k):
    """How fast a row goes on after the wide gap, 0 (quick) to 3 (slow). None if fewer than three clicks follow."""
    return int(np.searchsorted(STEPS, np.median(np.diff(t)[k:k + 3]), "right")) if len(t) > k + 3 else None


def courses(sheets):
    """Loudness of real hunting rows, which click ends the wide gap, and how fast they go on."""
    out = []
    for t, db in lay.loud_rows(sheets):
        _, k, _ = lay.words.forecast(t)
        ok = np.isfinite(db)
        if k is not None and len(t) > k + 3 and ok.sum() > 1:
            out.append((np.interp(np.arange(len(db)), np.flatnonzero(ok), db[ok]), k, goes_on(t, k)))
    return out


def lined_up(t, trial, since):
    """In place of lay.bent, which gives dB fainter: so the sign is turned round. since is a number from 0 to 1 that lay.py draws for each row."""
    _, k, _ = lay.words.forecast(t)
    if k is None:
        return np.zeros(len(t))
    pace = goes_on(t, k)
    alike = [c for c in COURSES if pace in (None, c[2])]
    db, end, _ = alike[int(since * len(alike))]
    course = db[np.clip(np.arange(len(t)) - k + end, 0, len(db) - 1)]
    return -(course - np.median(course[:9]))


def start(rows, loud, keep, table, real):
    global COURSES
    lay.start(rows, loud, keep, table)
    COURSES, lay.bent, lay.stretched = real, lined_up, lambda curve, n: np.zeros(n)


if __name__ == "__main__":
    clicks, sheets, keep, table, begin, end, processes, out = sys.argv[1:]
    assert "practice" in table, "the loudness is bent on practice sound only"
    real = courses(sheets.split(","))
    print(f"{len(real)} real hunting rows with three clicks or more after the wide gap, from quick to slow {[sum(c[2] == q for c in real) for q in range(4)]}", flush=True)
    with Pool(int(processes), start, (lay.hunts(clicks), lay.curves(sheets.split(",")), keep, table, real)) as pool:
        done = sorted(pool.imap_unordered(lay.one, [("hunts", i, "real") for i in range(int(begin), int(end))]), key=lambda o: o["number"])
    print(f"{len(done)} rows laid, {sum('error' in o for o in done)} without sound")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, lay.COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(o for o in done if "error" not in o)
