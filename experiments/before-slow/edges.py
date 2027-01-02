"""Which seconds are unique to each of two forecasts for the same cone?"""
from collections import defaultdict
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
s = runpy.run_path(str(HERE/"score.py"))
b = runpy.run_path(str(HERE/"build.py"))


def links(root, names, v):
    singles = defaultdict(list)
    pairs = defaultdict(list)
    for k, (name, row) in enumerate(zip(names, v)):
        if row[4]:
            pairs[name].append(k)
        else:
            singles[name, row[1], row[3]].append(k)
    for year in s["YEARS"]:
        for name, duration, slow, raw, data in b["files"](root, year):
            t, az = data[:2]
            for k in pairs[name]:
                row = v[k]
                matches = singles[name, row[2], row[3]]
                if len(matches) != 1:
                    if matches:
                        print("ambiguous", name, k)
                    continue
                i = matches[0]
                times = t[b["angle"](az, row[3]) < 6]
                start = b["event"](t, az, data[3], int(row[0]))
                assert start is not None and t[start] == row[2]
                bearings = az[[int(v[i, 0]), start]]
                common = any(abs(first-row[2]) <= .7 and max(b["angle"](bearings, c)) <= 10
                             for first, c in slow)
                for j, offset in enumerate((3.1, -30)):
                    left = row[2]+offset
                    right = row[1]+offset
                    first, shared, last = np.diff(times.searchsorted([left, right, left+20, right+20]))
                    assert first+shared == v[i, 6+j] and last+shared == row[6+j]
                    assert row[6+j]-v[i, 6+j] == last-first
                    yield j, i, k, common, right-left, first, shared, last


def measures(totals):
    n, y1, y2, p1, p2, d, first, overlap, last = totals.T
    r1, r2 = y1/p1-1, y2/p2-1
    return np.array([y1/n, y2/n, p1/n, p2/n, r1, r2, r2-r1, first/d, overlap/(20*n-d),
                     last/d, (last-first)/d])


def report(seasons, weeks, ids, totals):
    rng = np.random.default_rng(3274)
    draws = np.zeros((10000, 9))
    for k in s["YEARS"]:
        ww = np.unique(weeks[seasons == k])
        agg = np.zeros((len(ww), 9))
        keep = seasons[ids] == k
        np.add.at(agg, ww.searchsorted(weeks[ids[keep]]), totals[keep])
        draws += agg[rng.integers(len(ww), size=(10000, len(ww)))].sum(1)
    print(len(ids), len(set(weeks[ids])), s["fmt"](*measures(totals.sum(0))))
    for idx, label in [(4, "first"), (5, "second"), (6, "ratio_diff"), (10, "rate_diff")]:
        values = measures(draws)[idx]
        print(label, s["fmt"](*np.nanpercentile(values, [2.5, 97.5])))


def main(root):
    seasons, files, weeks, v = s["load"](root)
    rows = list(links(root, files, v))
    for j, p in enumerate(s["forecasts"](seasons, v)):
        print(("after", "before")[j], "n weeks y1 y2 p1 p2 bias1 bias2 diff first_hz shared_hz last_hz rate_diff")
        for group in ("all", "shared", "rest"):
            ids, scores = [], []
            for part, i, k, common, d, first, middle, last in rows:
                if part != j or (group != "all" and common != (group == "shared")):
                    continue
                ids.append(k)
                scores.append([1, v[i, 6+j], v[k, 6+j], p[i], p[k], d, first, middle, last])
            print(group, end=" ")
            report(seasons, weeks, np.array(ids), np.array(scores))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
