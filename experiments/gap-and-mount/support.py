"""Coverage check prompted by the independent T-3858 recount. No D counts needed."""
from collections import Counter
from itertools import pairwise
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inputs
import tags
import windows


def possible_h(stamps):
    gaps = np.lib.stride_tricks.sliding_window_view(np.diff(stamps), 8)
    sides = np.sort(gaps[:, [0, 1, 2, 5, 6, 7]], 1)
    h = (sides[:, 2]+sides[:, 3])/2
    width = (stamps[5:-3]-stamps[3:-5])/h
    good = ((h >= .4) & (h <= 1) & (h-sides[:, 0] <= .1*h)
            & (sides[:, 5]-h <= .1*h) & (width >= 1.9) & (width <= 2.1))
    for k in (3, 4):
        good &= (gaps[:, k] >= .9*h) & (gaps[:, k] <= 1.1*h)
    return int(good.sum())


def inspect(row, times, finite, p, wear, stays):
    key = row["tag"][-4:]
    start, end = int(row["start_s"]), int(row["end_s"])
    match = [k for k, s in enumerate(stays) if s["tag"] == row["tag"]
             and int(s["from_s"]) <= start and int(s["to_s"]) >= end]
    assert len(match) <= 1
    n = int(np.searchsorted(times, end)-np.searchsorted(times, start))
    available = finite[10*start:10*end]
    assert len(available) == 10*(end-start)
    step = windows.STEP.get(key, -1000)
    empty = count = 0
    for s in range(start+30, end-39, 10):
        if s < wear[0] or s+10 > wear[1] or (s <= step+30 and s+10 >= step-30):
            continue
        if any(s*10 <= b+10 and (s+10)*10 >= a-10 for a, b in windows.FAULT.get(key, ())):
            continue
        src = slice(10*s, 10*(s+10))
        if finite[src].all() and p[src].min() >= 200:
            count += 1
            empty += int(np.searchsorted(times, s) == np.searchsorted(times, s+10))
    return dict(n=n, limit=max(0, n-7)+max(0, n-8), stay=match[0] if match else None,
                finite=int(available.sum()), total=len(available), bins=count, empty=empty)


def groups(rows):
    return len({{"091": "090", "100": "097"}.get(k[:3], k[:3]) for k in rows})


def run(root):
    inputs.tags(root)
    path = inputs.verified(inputs.EXP/"nose-axis/stays.csv",
                           "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82")
    stays = inputs.rows(path)
    times = windows.ticks(root/"clall.txt")
    wear = {r["tag"]: (int(r["on_whale_s"])+30, int(r["off_whale_s"])-30)
            for r in inputs.rows(inputs.WEAR)}
    nose = inputs.rows(inputs.NOSE)
    changes, possible, pairs = [], [], []
    counts = Counter()
    print("changed tag dive degrees marks_before marks_after bound_before bound_after new_stay")
    for tag in inputs.TAGS:
        key = tag[-4:]
        rows = sorted([d for d in nose if d["tag"] == tag], key=lambda x: int(x["start_s"]))
        stamps = times[tag]
        counts["H_before_wear"] += possible_h(stamps)
        if key == "091a":
            stamps = stamps[stamps != 6432]
            stamps = np.sort(np.where(stamps > 6432, stamps-11.23, stamps))
        m = loadmat(root/"S06"/(tag+"prh10.mat"), squeeze_me=True, variable_names=["fs","A","p"])
        assert m["fs"] == 10
        valid = np.isfinite(m["p"]) & np.isfinite(m["A"]).all(1)
        info = [inspect(d, stamps, valid, m["p"], wear[tag], stays) for d in rows]
        for j, r in enumerate(info):
            counts["dives"] += 1
            counts["bins"] += r["bins"]
            counts["empty_bins"] += r["empty"]
            if not r["n"] or key == "119b":
                before = info[j-1]["n"] if j else "-"
                after = info[j+1]["n"] if j+1 < len(rows) else "-"
                print("inventory", key, j+1, "marks prev next", r["n"], before, after,
                      "finite", r["finite"], r["total"], "empty bins", r["empty"], r["bins"])
            counts["empty_dives"] += int(not r["n"])
        for j, (one, two) in enumerate(pairwise(rows)):
            if one["readable"] != "1" or two["readable"] != "1":
                continue
            counts["readable_pairs"] += 1
            a, b = info[j], info[j+1]
            angle = float(tags.angle(tags.axis(one), tags.axis(two)))
            switched = None if None in (a["stay"], b["stay"]) else a["stay"] != b["stay"]
            if angle >= 10:
                print("change", key, j+1, f"{angle:.3f}", a["n"], b["n"], a["limit"], b["limit"], switched)
                changes.append(key)
                if min(a["limit"], b["limit"]) >= 100:
                    possible.append(key)
            if min(a["bins"], b["bins"]) >= 10:
                delta = b["empty"]/b["bins"] - a["empty"]/a["bins"]
                pairs.append((key, angle >= 10, switched, delta))
    print("counts", sorted(counts.items()))
    print("changes groups", len(changes), groups(changes), "upper bound", len(possible), groups(possible))
    for label, ix, exclude in (("axes", 1, False), ("without119b", 1, True), ("stays", 2, False)):
        obs = [r for r in pairs if r[ix] is not None and not (exclude and r[0] == "119b")]
        result = []
        for x in obs:
            stable = [r[-1] for r in obs if r[0] == x[0] and not r[ix]]
            if x[ix] and stable:
                result.append((x[0], np.array([x[-1]-np.mean(stable), x[-1], np.mean(stable)])))
        print(label, "eligible changed stable", len(obs), sum(r[ix] for r in obs), sum(not r[ix] for r in obs))
        print("excess changed stable (fractions)")
        tags.compare(result, label, detail=label == "axes")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
