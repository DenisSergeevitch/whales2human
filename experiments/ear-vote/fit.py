"""Write a temporary table from three-channel reconstructions."""
import csv
import itertools
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "echo-ears"))
import ear_helpers as after
import ears


def fit(k):
    times, xyz, lines = after.load()
    found = ears.whales([times[i] for i in k], xyz[list(k)], [lines[i] for i in k])
    name = ''.join(list(after.SEVERAL)[i] for i in k)
    result = []
    for j, track in enumerate(found):
        path = track["way"]
        t = after.made(track)
        lo, hi = path["knots"][[0, -1]]
        t = t[(lo <= t) & (t <= hi) & (t >= 0) & (t < 1200)]
        result.extend((name, j, int(s // 60), s, *p) for s, p in zip(t, ears.at(path, t)))
    print(name, len(found), len(result), file=sys.stderr, flush=True)
    return result


if __name__ == "__main__":
    from multiprocessing import Pool
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("fit track minute emission X Y Z".split())
    with Pool(2) as pool:
        for rows in pool.imap(fit, itertools.combinations(range(5), 3)):
            writer.writerows(rows)
