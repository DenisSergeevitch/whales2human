"""How often does the station itself ping? The strictest period from 1 to 3 s in the 300 loudest pulses at 26.5 to 30.5 kHz of a file, where sperm whales have little sound. It is the same as long as an instrument is there

python3 period.py files ARCHIVE.csv     period.csv: files on which nothing else is looked at. Two of each stretch of winter.csv from the end of its list, and eight of February, March, May and June 2018
python3 period.py tell LIST.csv RAW [EVERY]     fetches the files of a list, or every n-th of them, and prints the period and in how many of the cycles there was a pulse. Writes nothing
"""

import pathlib
import sys

import numba
import numpy as np
import pandas as pd

import days
import pilot
from fetch import known, save

HERE = pathlib.Path(__file__).resolve().parent
PERIODS, WIDTH = np.arange(1.0, 3.0, 1e-5), 0.002  # s


@numba.njit(cache=True)
def fullest(t, periods, width):
    """For each period: how many of the times t lie in the fullest two neighbouring parts of the cycle"""
    out = np.zeros(len(periods), np.int64)
    for m, period in enumerate(periods):
        n = int(period / width) + 1
        h = np.zeros(n + 1, np.int64)
        for s in t:
            h[int((s % period) / width)] += 1
        for q in range(n):
            out[m] = max(out[m], h[q] + h[(q + 1) % n])
    return out


def period(x):
    """The shortest period that has a pulse in 0.9 times as many of its cycles as the best one, or more, and that share"""
    i, level = pilot.p.peaks(next(pilot.analytic(x, (26500.0, 30500.0))), 5.0, 1500)
    share = fullest(np.sort(i[np.argsort(level)[-300:]] / pilot.FS), PERIODS, WIDTH) * PERIODS / (len(x) / pilot.FS)
    near = np.abs(PERIODS - PERIODS[np.flatnonzero(share >= 0.9 * share.max())[0]]) < 0.0005
    k = np.flatnonzero(near)[share[near].argmax()]
    return PERIODS[k], share[k]


def files(archive):
    q = pd.read_csv(HERE / "winter-pilot.csv").sort_values("rank")
    q = q.assign(part=q.season + q.date.str[:4]).groupby("part").tail(2)
    f = days.whole(archive)
    f = f[f.date.str[:7].isin(["2018-02", "2018-03", "2018-05", "2018-06"])]
    f = f.groupby(f.date.str[:7]).sample(2, random_state=2018).assign(season="February to June 2018")
    save(pd.concat([q, f])[["season", "date", "time", "file"]], "period.csv")


def tell(name, raw, every=1):
    for r in pd.read_csv(name).iloc[:: int(str(every))].itertuples():
        a, share = period(pilot.read(known(name, raw, r))[0])
        print(f"{r.season}, {r.date} {r.time[:5]}: {a:.4f} s in {share:.0%} of the cycles", flush=True)


if __name__ == "__main__":
    {"files": files, "tell": tell}[sys.argv[1]](*map(pathlib.Path, sys.argv[2:]))
