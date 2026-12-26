"""Ships near four recorders in the Gulf of Maine, on the days that @abarsegov named before anybody had looked (his plan-ships-gulf.md, 464ca6973aa). Rules and steps are those of ships.py.

  python3 gulf.py days WORK [RECORDER]   ships near the recorders on the 31 days, about 300 MB pass through for a day
  python3 gulf.py passes WORK    the recordings in which one ship passes and no other is near
  python3 gulf.py hear WORK [RECORDER]   listens to the 16 nearest ships of each recorder. No sound is kept
  python3 gulf.py keep WORK      gulf/ships-passed.csv.gz and gulf/ships-heard.csv.gz
  python3 gulf.py north          do the directions point to where the ships are? North as in ships.py

gulf/recorders.csv: places and depths from the archive. Arms of 504 and 507 from the matrices of @abarsegov (arrays.json), of the other two the mean of our 30 recorders with the same corner. The lean of
none of them is known, so they stand upright here."""

import csv
import pathlib
import sys

import listen
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "gulf"
with (OUT / "recorders.csv").open() as f:
    ROWS = {r["recorder"]: r for r in csv.DictReader(f)}
listen.recorders = lambda: ROWS
listen.ARRAYS = listen.arrays()

import ships

ships.HERE = OUT
ships.FAR_PLACES |= {"Jordan Basin": 10, "Wilkinson Basin": 10}  # km, as for the other places of the Gulf
FOLDER, MOST = "aeon/audio/{0}/aeon_{0}_{1}.1-2-3-4.16000/audio/", 16
DAYS = {
    "AEON4-504": ("aeon4", "2022", "0425 0426 0524 0529 0603 0613 0618 0814 0824 0825 0908"),
    "AEON4JOB-929": ("aeon4-job", "2023", "0411 0413 0613 0622 0623 0709 0714 0722 0912"),
    "AEON2ECS-507": ("aeon2-ecs", "2024", "0807 0811 0819 0919 0926 0930 1002 1004 1018"),
    "AEON5WIB-696": ("aeon5-wib", "2023", "0610 0812"),
}
WANTED = {r: [year + d for d in days.split()] for r, (_, year, days) in DAYS.items()}


def north():
    for recorder, some in ships.load().items():
        row = ships.score(recorder, some)
        *_, good = ships.settle(some)
        mirrored = ships.solve(good, -1) if good else None
        row["mirrored_miss"] = ships.middle(np.abs(np.concatenate(ships.missed(mirrored[0].x, good, mirrored[1], -1)))) if mirrored else ""
        print(
            " ".join(f"{k} {v}" for k, v in row.items() if v != ""), "| by the rule of ships.py north is", "sure" if ships.sure(row) else "not sure", flush=True
        )


if __name__ == "__main__":
    what, work, only = sys.argv[1], pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None, sys.argv[3] if len(sys.argv) > 3 else None
    if what == "days":
        ships.days(work, sorted(d for r, v in WANTED.items() for d in v if only in (None, r)))
    elif what == "passes":
        ships.passes(work, {r: ([FOLDER.format(DAYS[r][0], ROWS[r]["amar"].lower())], set(WANTED[r]).__contains__) for r in ROWS})
    elif what == "hear":
        ships.hear(work, MOST, only)
    elif what == "keep":
        ships.keep(work)
    elif what == "north":
        north()
