"""How much of each click list of S429C stands in rapid runs, and which lists were checked against independently marked buzzes?

python3 -I holds.py CLALL TAGS [holds.csv]

CLALL is clall.txt, TAGS is ListOfTagsUsed.txt (both S429C). A rapid run is five or more gaps in a row under 0.2 s. Prints, for each
sea, how many lists have less than 5%, 5% to under 10% and at least 10% of their clicks in such runs, and can write a row for each list.
The share alone does not tell whether a list leaves buzzes out. The checks come from recordings.csv (lists.py) and azores.csv
(azores.py) beside this file. Needs NumPy and pandas, takes ten seconds.
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LONG, FAST = 5, .2                       # gaps in a row, seconds
GROUPS = ((0, .05, "below 5%"), (.05, .1, "5% to under 10%"), (.1, 1.1, "at least 10%"))


def in_run(t):
    """For clicks in order of time: does each stand in a rapid run? And how many runs are there?"""
    edges = np.flatnonzero(np.diff(np.r_[0, np.diff(t) < FAST, 0].astype(int)))
    inside, n = np.zeros(len(t), bool), 0
    for a, b in zip(edges[::2], edges[1::2]):
        if b - a >= LONG:
            inside[a:b + 1], n = True, n + 1
    return inside, n


def checks():
    """What the lists hold of the buzzes that others marked or counted, for the lists where somebody did."""
    known = {r["recording"]: f"{r['on_the_list']} of {r['marked']} marked buzzes are on the list ({r['marked_by']})" for r in csv.DictReader(open(HERE / "recordings.csv"))}
    known |= {r["recording"]: f"{r['rapid_runs']} rapid runs on the list where {r['buzzes_counted']} buzzes were counted (S340A)" for r in csv.DictReader(open(HERE / "azores.csv"))}
    return known


def main(clicks, tags, out=None):
    rows = [[w.strip('"') for w in line.split()] for line in open(tags, errors="replace").readlines()[1:]]
    sea = {w[1]: w[2] for w in rows if len(w) >= 5}
    d = pd.read_csv(clicks, sep=" ", header=0, names=["row", "sss", "tag", "z"], usecols=["sss", "tag"], dtype={"tag": "category"})
    table, known = [], checks()
    for tag, g in d.dropna().groupby("tag", observed=True):
        inside, n = in_run(np.sort(g.sss.to_numpy()))
        group = next(k for a, b, k in GROUPS if a <= inside.mean() < b)
        table.append((tag, sea.get(tag, "not listed, sonar"), len(inside), n, f"{inside.mean():.3f}", group, known.get(tag, "")))
    for place in sorted({r[1] for r in table}):
        these = [r for r in table if r[1] == place]
        print(f"{place}: {len(these)} lists,", ", ".join(f"{sum(r[5] == k for r in these)} {k}" for _, _, k in GROUPS))
    listed = [r for r in table if r[1] != "not listed, sonar"]
    for _, _, k in GROUPS:
        these = [r for r in listed if r[5] == k]
        print(f"118 listed tags, {k}: {len(these)}, with {min(float(r[4]) for r in these):.3f} to {max(float(r[4]) for r in these):.3f} of the clicks in rapid runs."
              f" {sum(r[3] > 0 for r in these)} hold a rapid run, at most {max(r[3] for r in these)}. {sum(bool(r[6]) for r in these)} checked against independently marked buzzes")
    print("listed tags with at least 10%:", *(r[0] for r in listed if r[5] == "at least 10%"))
    print("checked, below 5%:", "; ".join(f"{r[0]}: {r[6]}" for r in listed if r[5] == "below 5%" and r[6]))
    if out:
        with open(out, "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([("recording", "place", "clicks", "rapid_runs", "share_in_runs", "group", "checked"), *table])


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4) or "--help" in sys.argv:
        sys.exit(__doc__)
    main(*sys.argv[1:])
