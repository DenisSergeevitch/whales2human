#!/usr/bin/env python3
"""The two regions of this test, and the programs of the earlier tests that it stands on.

    python3 region.py          fills the folder PACIFIC with the programs of ../gulf-fast-start for the recordings of the Pacific (200,000 samples a second)

PACIFIC=folder (pacific-work) and KEEP=folder (levels) say where these programs and the levels of the Gulf meetings lie. The levels are those that ../gulf-fast-start/leaving.py around keeps.
"""
import csv, os, pathlib, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent
WORK = pathlib.Path(os.environ.get("PACIFIC", "pacific-work")).resolve(); LEVELS = pathlib.Path(os.environ.setdefault("KEEP", "levels"))
PLACES = {r["deployment"]: r for r in csv.DictReader(open(HERE / "moorings.csv"))}
MIC = {"PHR B": 14.5}                                   # m above the bottom. NOAA writes 10 m for every recorder. At Pearl and Hermes B the copy comes up to 19.3 ms late, and 10 m allow 13.3 only


def pacific(name): return pathlib.Path(name).name.startswith("p_")
def deployment(name): return pathlib.Path(name).name.split(".")[0][2:-16]            # p_wake_s_04_20121011_090230.npz
def place(name): return PLACES[deployment(name)]["place"]
def depth(name): return float(PLACES[deployment(name)]["depth_m"])
def mic(p): return MIC.get(p, 10.)


def use(pac):
    """Earlier programs of one region. A process keeps to one region."""
    for q in [str(WORK)] if pac else [str(HERE.parent / "gulf-fast-start"), str(HERE.parent / "echo-and-waves")]:
        if q not in sys.path: sys.path.insert(1, q)


if __name__ == "__main__":
    WORK.mkdir(parents=True, exist_ok=True)
    for p in (HERE.parent / "gulf-fast-start").glob("*.py"): (WORK / p.name).write_text(p.read_text().replace("197368", "200000"))
    shutil.copy(HERE / "whale_pacific.py", WORK / "whale.py")
    with open(WORK / "deployments.csv", "w", newline="") as f:
        o = csv.writer(f); o.writerow(["order", "deployment", "place", "depth_m", "dives_seen"]); [o.writerow([i, d, r["place"], r["depth_m"], 1]) for i, (d, r) in enumerate(PLACES.items()) if not d.startswith("dep0")]
    print(len(list(WORK.glob("*.py"))), "programs in", WORK)
