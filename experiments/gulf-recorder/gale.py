"""Before a gale, 2018 to 2020, with the wind where the third S1 stood. Only the wind of this one recorder is changed. Needs numpy.

    python3 -I experiments/before-gale/files.py > FILES.csv              # the public list of the archive, two minutes
    python3 experiments/gulf-recorder/gale.py FILES.csv                  # seconds
    python3 experiments/gulf-recorder/gale.py FILES.csv --ask            # asks Open-Meteo for the wind again and compares"""
import csv
import gzip
import hashlib
import importlib.util
import sys
import tempfile
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
WIND = HERE / "wind-dep03_s1.csv.gz"
QUERY = ("https://archive-api.open-meteo.com/v1/archive?latitude=27.9271&longitude=-88.5604&start_date=2018-05-01&end_date=2020-10-31"
         "&hourly=wind_speed_10m,wind_gusts_10m,pressure_msl&wind_speed_unit=ms&models=era5&format=csv")      # as in before-gale/wind.py
REPLY = "5ea80c89f9aa7a97ebef6d56f73b5d0f01b094faede6810b24651f778a64a7ac"       # SHA-256 of the whole reply, 2 January 2027
FILES = "50fb9be9bd1fffd247e4095a63c8dc96c59461caef0b85ea3008bc303a153ee8"       # of FILES.csv, 72,901 files
NAME = "dep03_s1"


def load(files):
    """before.py as it is. Its first half, 2010 to 2017, gets an empty table and is not counted"""
    with tempfile.TemporaryDirectory() as folder:
        empty = Path(folder) / "HOURS.csv"
        empty.write_text("site,hour,pos,effort\n")
        sys.argv = ["before.py", str(empty), files, str(EXPERIMENTS / "deep-gulf/trains.csv.gz"), str(EXPERIMENTS / "before-gale/wind.csv.gz")]
        spec = importlib.util.spec_from_file_location("before", EXPERIMENTS / "before-gale/before.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return module


def show(title, b, s):
    print(title)
    print(f"  gales from 12.5 m/s at {NAME}: {len(b.ZN[1, 12.5, s][4])}")
    for who, only in (("2018 to 2020", None), (NAME + " alone", (s,))):
        heard, usual = b.tally(1, 12.5, only=only)
        print(f"  three days before, {who}: {100 * (heard / usual - 1):+.1f}% ({heard:.0f} hours with whales, usual {usual:.1f})")


if __name__ == "__main__":
    files, ask = sys.argv[1], "--ask" in sys.argv
    if hashlib.sha256(Path(files).read_bytes()).hexdigest() != FILES:
        sys.exit("FILES.csv is not the list we counted with. The archive may have changed")
    rows = list(csv.DictReader(gzip.open(WIND, "rt")))
    if ask:
        reply = urllib.request.urlopen(QUERY, timeout=120).read()
        fresh = [line.split(",")[:2] for line in reply.decode().split("\n") if line.startswith("20")]
        print("wind asked again:", "the same hours and values" if fresh == [[r["utc_hour"], r["wind"]] for r in rows] else "DIFFERENT",
              "| whole reply", "as pinned" if hashlib.sha256(reply).hexdigest() == REPLY else "differs from the pinned one")
    b = load(files)
    names, _, winds = b.SET[1]
    s = names.index(NAME)
    show("As published, wind of point D", b, s)
    others = np.delete(winds, s, 0).copy()
    winds[s] = [float(r["wind"]) for r in rows][:winds.shape[1]]
    for limit in b.LIM:
        b.ZN[1, limit, s] = b.zones(winds[s], limit)
    assert (np.delete(winds, s, 0) == others).all()
    show("Wind at 27.9271 N, 88.5604 W", b, s)
