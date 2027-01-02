"""The test year in weeks drawn at random, the same weeks at all four places, until there are enough runs of dates. Prints counts only, never a drift.

    python3 weeks.py order                       # the 52 weeks of 2024 in the order they are read
    python3 weeks.py read ROOT JOBS [WEEKS]      # ROOT/PLACE holds sets.json of hear.py index. Goes on where it stopped

Each step: the next FOUR weeks. seek.py looks through five minutes every three hours at each place, hear.py reads what lies within 90 minutes of a whale, at most three pieces of
40 minutes a day, together.py follows the whales. Then the runs of dates with two whales at once are counted, over all places. Stops at ENOUGH of them, or after the year.
Whether to go on depends on nothing but this count."""
import csv
import datetime as dt
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import seek

HERE = Path(__file__).resolve().parent
PLACES = ("BACNH", "CQSH", "CBCH", "KEMFH")
FOUR, ENOUGH, MOST, HOURS, SEED = 4, 48, 12, 3, 2024
HEAD = "file rate seconds clicks low_clicks in_trains longest longest_by_chance in_machine_trains noise pace".split()


def order(year=2024):
    """first days of the full weeks of a year, shuffled. The last one or two days of the year belong to none"""
    first = dt.date(year, 1, 1)
    return [first + dt.timedelta(7 * int(k)) for k in np.random.default_rng(SEED).permutation(52)]


def search(root, place, week, jobs):
    """adds one week to ROOT/PLACE/seek.csv, once"""
    path, done = root / place / "seek.csv", root / place / "weeks.txt"
    if done.exists() and str(week) in done.read_text().split():
        return
    todo = seek.names(place, str(week), str(week + dt.timedelta(7)), HOURS)
    with ProcessPoolExecutor(jobs) as ex:
        got = list(ex.map(seek.one, todo, chunksize=1))
    new = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if new:
            w.writerow(HEAD)
        w.writerows(got)
    with open(done, "a") as f:
        f.write(f"{week}\n")


def run(*a):
    r = subprocess.run([sys.executable, *map(str, a)], cwd=HERE, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-2000:])
    return r.stdout.strip()


def main(root, jobs, limit=52, year=2024, places=PLACES):
    root, weeks = Path(root), order(year)[:limit]
    for i in range(0, len(weeks), FOUR):
        for place in places:
            for week in weeks[i:i + FOUR]:
                search(root, place, week, jobs)
            print(run("hear.py", "detect", root / place, root / place / "seek.csv", jobs, MOST).splitlines()[-1], flush=True)
            run("together.py", "track", root / place, min(jobs, 4))
        text = run("together.py", "count", *(root / p for p in places))
        print(f"{dt.datetime.now(dt.timezone.utc):%d %H:%M} UTC, {min(i + FOUR, len(weeks))} weeks\n{text}", flush=True)
        if int(text.split(" runs of dates with pairs")[0].split()[-1]) >= ENOUGH:
            print("enough", flush=True)
            return
    print("all weeks read", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "order":
        print(*order(), sep="\n")
    else:
        main(sys.argv[2], int(sys.argv[3]), *map(int, sys.argv[4:5]))
