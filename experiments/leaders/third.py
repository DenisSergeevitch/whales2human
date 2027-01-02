"""The test of @Anarh2404, does the whale behind copy the dive of the whale ahead (T-2295), on a season it did not have. See plan.md.

    python3 third.py FRONT_REAR.py design     counts and power, random front labels
    python3 third.py FRONT_REAR.py score      the planned score, once

FRONT_REAR.py is experiments/front-rear/front_rear.py of #2295, run unchanged. It reads the two old seasons itself. Here only the third is added:
third-windows, third-pairs and third-minutes, 2018-2019, made by ../adeon/heading_tables.py and vertical_tables.py with the right range of #2272."""
import csv
import datetime as dt
import gzip
import importlib.util
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE, NAME, STEP = Path(__file__).resolve().parent, "2018-2019", 30


def third():
    read = lambda x: csv.DictReader(gzip.open(HERE / f"third-{x}.csv.gz", "rt"))
    files = {}
    for r in read("windows"):
        stamp = dt.datetime.strptime(r["recording"].split(".")[-2][:15], "%Y%m%dT%H%M%S")
        f = files.setdefault(r["recording"], dict(name=r["recording"], season=NAME, day=r["station_day"], site=r["station_day"][:3],
                                                  hour=stamp.timestamp() / 3600, v=defaultdict(list), z=defaultdict(dict), pairs=[]))
        f["v"][int(r["whale"])].append(((int(r["window"]) + 1) * STEP, *(float(r[k]) for k in ("speed", "error", "bearing", "range"))))
    for r in read("minutes"):
        if r["recording"] in files:
            files[r["recording"]]["z"][int(r["whale"])][int(r["minute"])] = float(r["depth"])
    for r in read("pairs"):
        if r["recording"] in files:
            files[r["recording"]]["pairs"].append((int(r["whale_a"]), int(r["whale_b"])))
    return list(files.values())


def main(path, what):
    spec = importlib.util.spec_from_file_location("front_rear", path)
    F = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(F)
    F.ADEON = HERE.parent / "adeon"
    old, new = F.load(), third()
    seasons = F.SEASONS
    for label, files, S in (("2018-2019 alone", new, ((NAME,),)), ("three seasons", old + new, (*seasons, (NAME,)))):
        F.SEASONS = S
        c = F.cases(files)
        day = np.array([files[int(x)]["day"] for x in c[:, 0]])
        print(f"== {label}")
        dict(design=F.design, score=F.score)[what](files, c, day)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
