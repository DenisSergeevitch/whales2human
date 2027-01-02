"""Post hoc. Where is the highest interior level in each double gap?"""
import csv
import sys
from itertools import groupby
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure import HERE, levels, frames


def inspect(folder):
    with (folder / 'cases.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if r['kind'] == 'double']
    digests = {name: sha for sha, name in
               (line.split() for line in (HERE / 'prefix.sha256').read_text().splitlines())}
    print('file,b,c,peak_offset,peak_db,center_db,score_db,weaker_neighbor_db')
    for name, group in groupby(rows, key=lambda r: r['file']):
        db = levels(frames(folder / name, digests[name]))
        for row in group:
            b, c = int(row['b']), int(row['c'])
            peak = b + 101 + np.argmax(db[b + 101:c - 100])
            print(name, b, c, peak - (b + c) // 2, round(db[peak], 3),
                  round(float(row['middle']), 3), round(float(row['score']), 3),
                  round(min(db[b], db[c]), 3), sep=',')


if __name__ == '__main__':
    inspect(Path(sys.argv[1]))
