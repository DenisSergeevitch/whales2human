"""Known geometric shift at emission second 45. Simulation only."""
import csv
from hashlib import sha256
from itertools import product
from math import dist
from pathlib import Path
from random import Random
from runpy import run_path
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
PIN = "c75ebc52319af2edc60f34964f7c0744e0bfe3d8f54c636384b573873cb2cfc3"


def delay(seed,speed):
    rng = Random(seed)
    x,y = rng.uniform(650,950),rng.uniform(1350,1750)+45*speed
    receiver = (1000,0,-850)
    delta = dist(receiver,(x,y,-500))-dist(receiver,(-x,y,-500))
    return round(delta/1500*1000000)


def replay(path):
    if sha256(path.read_bytes()).hexdigest()!=PIN:
        raise ValueError("Check deficit implementation")
    m = run_path(str(path))
    sim = m["sim"]
    for name,rng in (("original",Random),("wide",m["parent"]["Wide"])):
        with patch.object(sim,"Random",rng):
            for cell in product(("exclusive","two"),(.05,.35),(0,2)):
                eligible = gains = losses = both = neither = 0
                for seed in range(102256,102384):
                    windows = m["windows"](sim.scene(seed,*cell)[0][0])
                    ok,fitted,_ = m["trial"](windows)
                    if not ok:
                        continue
                    eligible += 1
                    known = m["warn"](windows[1],delay(seed,cell[2]))
                    gains += known>fitted
                    losses += known<fitted
                    both += known and fitted
                    neither += not (known or fitted)
                assert eligible==both+neither+gains+losses
                yield [name,*cell,128,eligible,both+losses,both+gains,gains,losses,both,neither]


if __name__=="__main__":
    rows = list(replay(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"deficit.py"))
    with (HERE/"doracle.csv").open("w",newline="") as out:
        writer = csv.writer(out,lineterminator="\n")
        writer.writerow("spacing regime miss speed minutes eligible fitted known gains losses both neither".split())
        writer.writerows(rows)
