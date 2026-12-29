"""The pace of tagged sperm whales, five minutes by five minutes: python3 windows.py clall.txt ListOfTagsUsed.txt > windows.csv

clall.txt and ListOfTagsUsed.txt: every click of tagged whales, and the tags, from Tiago A. Marques and the tag teams (SOURCES.md, S429C). They have no licence, so no row, click time or depth of theirs is
here: windows.csv has two derived numbers for each five minutes, the fullest band of the times between clicks by two sets of bands. Needs numpy and pandas"""

import csv
import hashlib
import sys

import numpy as np
import pandas as pd

SHA = {1: "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2", 2: "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"}
# 11 m or longer by the pulses of their clicks, a table of the same authors. Shorter males and those without a length are left out
MALES = """sw05_196a sw09_153a sw10_147a sw10_149a sw10_150a sw16_131a sw16_134a sw19_253b sw19_259a pm13_050a pm13_051a pm13_056a pm13_057a pm13_061a pm13_061b sw03_197a sw03_197b""".split()
# under 11 m by their pulses, sex mostly unknown, from places where groups of females live
SMALL = """pm10_211b pm10_222a pm10_222b pm10_226a pm10_228a pm10_228b pm10_230a sw21_196a sw21_209a sw21_211a sw21_215a sw21_215b sw21_221a sw21_230a sw21_242a
sw02_239b sw02_254c sw03_162a sw03_163a sw03_164a sw03_165b sw03_173b""".split()
# sw19_243a holds the clicks of sw19_241a. sw19_248a sat on the same animal as sw19_248b, sw19_253c on that of sw19_253b (Wensveen and others 2025, table 1)
TWICE = {"sw19_243a", "sw19_248a", "sw19_253c"}
WINDOW, LEAST = 300, 15  # s, and so many times between clicks at least
BANDS = np.arange(0.35, 1.46, 0.1), np.arange(3, 15) / 10  # edges in s: as Solsona-Berga 2022 centres them, and as our plan had them


def fullest(t, edges):
    """The middle of the fullest band in each five minutes from the first click on, or nothing"""
    gap, at, out = np.diff(t), t[1:] - t[0], []
    for w in range(int(at[-1] // WINDOW) + 1):
        h = np.histogram(gap[(at >= w * WINDOW) & (at < (w + 1) * WINDOW)], edges)[0]
        out.append(f"{edges[h.argmax()] + .05:.2f}" if h.sum() >= LEAST else "-")
    return " ".join(out)


for i, right in SHA.items():
    assert hashlib.sha256(open(sys.argv[i], "rb").read()).hexdigest() == right, sys.argv[i]
times = {tag: np.unique(v) for tag, v in pd.read_csv(sys.argv[1], sep=" ", header=None, skiprows=1, names=["row", "t", "tag", "z"], usecols=["t", "tag"]).groupby("tag").t}
known = pd.read_csv(sys.argv[2], sep=" ", header=None, skiprows=1, names=["row", "tag", "place", "year", "sex", "duration", "clicks", "rate", "dives"]).set_index("tag")
group = {t: {"Kaikoura": "male, Kaikoura", "Norway": "male, Norway"}.get(known.place[t], "male, Georges Bank") for t in MALES}
group |= {t: "male, Norway, more" for t in times if t not in known.index and t not in TWICE}
group |= dict.fromkeys(known.index[known.place == "Mediterranean"], "unknown, Mediterranean") | dict.fromkeys(known.index[known.sex.isin(["F", "AF"])], "female") | dict.fromkeys(SMALL, "small")
out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["tag", "group", "pace_s", "pace_s_planned_bands"])
for t in sorted(group, key=lambda t: (group[t], t)):
    out.writerow([t, group[t], *(fullest(times[t], e) for e in BANDS)])
