"""One changed scalar on the original clock. Report week totals and phase totals."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from future import FS, KEYS, measure, selected, settings, sound, tables

COLUMNS = ["n", *KEYS[7:], "outsidePeak", "outsideGroup"]


def one(job):
    folder, work, r, reference = job
    k = r["recording"]
    cal = tables(r["season"])[0]
    x = sound(folder, r)
    with np.load(work / (k+".npz")) as f:
        positions = f["positions"]
    out, cache, chosen = defaultdict(Counter), {}, {}
    for case, sector, s in positions:
        chosen[s] = min(chosen.get(s, case), case)
    for case, sector, s in positions:
        for dt in (0, -2, 2):
            u = int(s)+dt*FS
            if u not in cache:
                cache[u] = settings(x, u, cal, native=True)
            row = reference[int(case), int(s), dt]
            for j, field in enumerate(("ordinaryBefore", "ordinary0", "ordinaryAfter")):
                start = 2*FS + u%FS + (j-1)*4000
                vals = measure(cache[u], sector, start)
                assert vals[0] == int(row[field])
                data = dict(zip(COLUMNS, [1, *vals], strict=True))
                for level in ("all", "one", "phase"):
                    if level == "one" and chosen[s] != case:
                        continue
                    key = ("all", u%FS//4000) if level == "phase" else (r["season"], r["week"])
                    out[level, *key, j-1, dt].update(data)
    return out


if __name__ == "__main__":
    folder, work = map(Path, sys.argv[1:3])
    with (work / "grid.csv").open() as fp:
        ref = defaultdict(dict)
        for v in csv.DictReader(fp):
            ref[v["recording"]][int(v["case"]), int(v["sample"]), int(v["displacement"])] = v
    totals = defaultdict(Counter)
    with ProcessPoolExecutor(int(sys.argv[3])) as pool:
        for group in pool.map(one, [(folder, work, r, ref[r["recording"]]) for r in selected()]):
            for tag, block in group.items():
                totals[tag].update(block)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["sample", "season", "unit", "quarter", "offset", *COLUMNS])
    for key, counts in sorted(totals.items()):
        writer.writerow([*key, *(counts[x] for x in COLUMNS)])
