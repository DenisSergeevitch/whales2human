"""Rebuild the primary comparisons directly from #202 row locators."""
from itertools import combinations
from pathlib import Path
import sys

import soundfile as sf
import xlrd


def read(root, name, rows):
    samples, rate = sf.read(root/(name+".flac"), dtype="int32")
    assert rate == 60000
    sheet = xlrd.open_workbook(root/(name+".xls")).sheet_by_index(0)
    for row in rows:
        energy, starts = 0, []
        for col in (4, 5, 6):
            t = round(rate*sheet.cell_value(row-1, col))
            x = list(map(abs, samples[t-120:t+121].tolist()))
            cutoff = max(x)
            starts.append(t+next(k for k, v in enumerate(x) if 5*v >= cutoff))
            if col != 6:
                energy += sum(v*v for v in x)
        yield energy, starts


def sign(n):
    return (n > 0)-(n < 0)


root = Path(sys.argv[1])
for left, right, a, b in [
    (15, 19, [2,3,4,5,6,7,10,13,18], [2,3,5,4,6,7,8,10,14]),
    (16, 21, [11,12,13,14,15,16,17,18,19,20,21,22,24],
     [7,8,10,9,12,11,13,14,15,16,17,18,20])
]:
    data = {}
    for i, (u, x), (v, y) in zip(a, read(root, f"sw140a_Coda_{left}", a),
                                 read(root, f"sw140b_Coda_{right}", b)):
        data[i] = (u, v, y[0]+y[1]-x[0]-x[1], y[2]-x[2])
    for i, j in combinations(a, 2):
        u, v, early, late = data[i]
        s, t, first, last = data[j]
        target = late-last
        print("pair", i, j, target, (1+sign((u*t-s*v)*target))*.5,
              (1+sign((early-first)*target))*.5)
