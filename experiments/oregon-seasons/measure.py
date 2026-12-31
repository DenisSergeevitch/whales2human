"""Does a file off Oregon hold a sperm whale? The rule of T-1778 for one hydrophone, on the files of slots.csv

python3 measure.py run LIST.csv RAW OUT      one small file for each file of sound. Prints no result. Run it again after a break, two may run side by side (add: back)
python3 measure.py table LIST.csv OUT        LIST-files.csv, once every file is there

A file counts if one of its five best trains of clicks passes as a whale (train = 1) and the station does not knock (knocks = 0). For each such train OUT keeps the click times and 26 ms around each click for later work.
"""

import pathlib
import sys

import numpy as np
import pandas as pd

import pilot
from fetch import outside, pinned, same, save

HERE = pathlib.Path(__file__).resolve().parent
FS = pilot.FS


def one(path, out, stem):
    x, odd = pilot.read(path)
    every, knocks, about = pilot.trains(x, pilot.ping(stem[:10]))
    good = [t for t, why in every if why == "whale"]
    level = [np.median(pilot.loud(pilot.cut(x, t)[0])) for t in good]
    row = dict(train=int(bool(good)), knocks=int(knocks), trains=len(good), loudest_db=round(max(level), 1) if level else np.nan, longest_s=round(max((t[-1] - t[0] for t in good), default=0), 1))
    row |= dict(noise_db=round(float(pilot.p.noise(x)), 1), floor_db=round(float(pilot.floor(x)), 1)) | about | odd
    if good:
        k = [np.round(t * FS).astype(int) for t in good]
        at = np.concatenate(k)
        w = np.pad(x, 2048)[at[:, None] + 2048 + np.arange(-256, 1408)]
        np.savez_compressed(out / f"{stem}.npz", train=np.repeat(range(len(k)), [len(v) for v in k]), sample=at, window=w.astype("i4"))
    return row


def run(name, raw, out, back=None):
    q, pins, out = pd.read_csv(name), pinned(name), outside(out)
    out.mkdir(parents=True, exist_ok=True)
    for n, r in enumerate(list(q.itertuples())[:: -1 if back else 1], 1):
        stem = f"{r.date}T{r.time[:5].replace(':', '')}"
        path = out / f"{stem}.csv"
        if not path.exists():
            part = path.with_suffix(".back" if back else ".part")
            row = one(same(raw / r.file.replace(":", ""), pins[r.file]), out, stem)
            pd.DataFrame([row | dict(sha256=pins[r.file])]).to_csv(part, index=False)
            part.rename(path)
        if n % 10 == 0:
            print(n, "of", len(q), flush=True)


def table(name, out):
    q, pins = pd.read_csv(name), pinned(name)
    rows = [pd.read_csv(out / f"{r.date}T{r.time[:5].replace(':', '')}.csv") for r in q.itertuples()]  # stops if one is missing
    assert all(len(x) == 1 and x.pop("sha256")[0] == pins[f] for x, f in zip(rows, q.file)), "a row of OUT is not from the file of the list"
    save(pd.concat([q[["season", "date", "time"]], pd.concat(rows, ignore_index=True)], axis=1), f"{pathlib.Path(name).stem}-files.csv")
    print(len(q), "files")


if __name__ == "__main__":
    {"run": run, "table": table}[sys.argv[1]](*map(pathlib.Path, sys.argv[2:]))
