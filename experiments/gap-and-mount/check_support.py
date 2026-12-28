"""Independent bin occupancy, and search for coda starts on 119b."""
from collections import defaultdict
from itertools import pairwise
from math import floor, isfinite
from pathlib import Path
from statistics import mean
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_tags
import inputs


def codas(root, dives, marks):
    files = ("S01/sperm-whale-dialogues.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv")
    pins = dict(inputs.pins("inputs.sha256"))
    left = max(t for t in marks if t < dives[2][0])
    right = min(t for t in marks if t >= dives[3][1])
    print("119b bracketing mark separation (s)", f"{right-left:.1f}")
    for path, alias in zip(files, ("sperm-whale-dialogues.csv", "retagged.csv")):
        file = root/path if (root/path).is_file() else root/alias
        rows = inputs.rows(inputs.verified(file, pins[path]))
        ts = [float(r["TsTo"]) for r in rows if r["REC"].strip().startswith("sw119b")
              and r["TsTo"] and isfinite(float(r["TsTo"]))]

        def tally(values):
            return f"{len(values)}/{len(set(values))}"

        print(path.split("/")[0], "rows/distinct all", tally(ts), "dives",
              *(tally([t for t in ts if a <= t < b]) for a, b in dives),
              "between 3 and 4", tally([t for t in ts if dives[2][1] <= t < dives[3][0]]),
              "inside gap", tally([t for t in ts if left < t < right]))


def independent(root):
    inputs.tags(root)
    names = {f'"{k}"': set() for k in inputs.TAGS}
    aliases = set()
    with (root/"clall.txt").open(encoding="ascii") as src:
        next(src)
        for line in src:
            _, seconds, name, _ = line.split()
            if "119b" in name:
                aliases.add(name)
            if name in names and isfinite(float(seconds)):
                names[name].add(float(seconds))
    print("119b labels", sorted(aliases))
    results, blanks, bins, empty = [], 0, 0, 0
    for quoted, times in names.items():
        name = quoted.strip('"')
        key = name[-4:]
        ledger = next(x for x in inputs.rows(inputs.WEAR) if x["tag"] == name)
        on, off = int(ledger["on_whale_s"])+30, int(ledger["off_whale_s"])-30
        rows = [r for r in inputs.rows(inputs.NOSE) if r["tag"] == name]
        ranges = [(int(r["start_s"]), int(r["end_s"])) for r in rows]
        if key == "119b":
            codas(root, ranges, times)
        if key == "091a":
            times = {t if t < 6432 else t-11.23 for t in times if t != 6432}
        data = loadmat(root/"S06"/(name+"prh10.mat"), variable_names=["p", "A", "fs"])
        assert data["fs"].item() == 10
        valid = np.isfinite(np.column_stack([data["p"], data["A"]])).all(axis=1)
        deep = valid & (data["p"].ravel() >= 200)
        for lo, hi in check_tags.BAD.get(key, ()):
            deep[lo-1:hi+1] = False
        if key in ("078c", "091a"):
            k = 16346 if key == "078c" else 6432
            deep[10*(k-30)-1:10*(k+30)+1] = False
        rates = []
        for j, (a, b) in enumerate(ranges):
            slots = {floor((t-a)/10) for t in times if a <= t < b}
            if not slots:
                blanks += 1
            if key == "119b" and j in (2, 3):
                print(key, j+1, "marks", len([t for t in times if a <= t < b]),
                      "sensor samples", int(valid[10*a:10*b].sum()), 10*(b-a))
            ids = [i for i in range(3, (b-a-30)//10) if on <= a+10*i <= off-10
                   and deep[10*a+100*i:10*a+100*(i+1)].all()]
            unmarked = sum(i not in slots for i in ids)
            empty += unmarked
            bins += len(ids)
            rates.append(unmarked/len(ids) if len(ids) >= 10 and rows[j]["readable"] == "1" else None)
        pairs = defaultdict(list)
        for i, (x, y) in enumerate(pairwise(rates)):
            if x is not None and y is not None:
                axes = [check_tags.axis(row) for row in rows[i:i+2]]
                pairs[check_tags.tilt(*axes) >= 10].append(y-x)
        if pairs[False]:
            for val in pairs[True]:
                results.append((name, val-mean(pairs[False])))
    print("empty dives bins empty_bins", blanks, bins, empty)
    print("test n dates groups mean drop_min drop_max")
    check_tags.group(results, "all")
    check_tags.group([(k, v) for k, v in results if k != "sw14_119b"], "without119b")


if __name__ == "__main__":
    independent(Path(sys.argv[1]))
