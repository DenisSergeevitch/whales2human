"""Check order within a lander, before the marks and across landers."""
from collections import defaultdict
import csv
from pathlib import Path
import runpy
import sys

import numpy as np

root = Path(__file__).parent
score = runpy.run_path(str(root/"score.py"))
views = [(2, 0), (1, 0), (2, -512), (1, -512)]
labels = ["near", "earlier", "across", "near384", "near705", "earlier384", "earlier705"]


def nonoverlap(panel):
    """Never select a match reusing a marked window from a selected match."""
    used = defaultdict(set)
    positions = defaultdict(list)
    with (score["BLE"]/"echo-pairs.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = row["day"], int(row["pair"])
            if key in panel:
                for station, names in [("384","ab"), ("705","cd")]:
                    file = station, row["file"+station]
                    for v in names:
                        for i in range(3):
                            positions[key].append((file, int(row[f"raw_{v}_{i}"])))
    chosen = []
    for key in sorted(panel, key=lambda k: k[1]):
        if any(abs(t-u)<128 for f,t in positions[key] for u in used[f]):
            continue
        chosen.append(key)
        for f,t in positions[key]:
            used[f].add(t)
    return np.array([k in chosen for k in panel])


def diagnose(events, invalid, metric):
    # Axes per comparison: E/D, X/Y, diagnostic, order, method.
    panel = {}
    for key in sorted({k[0] for k in events} - invalid):
        values = []
        for role in "ED":
            for subset in [slice(0,3), slice(3,6)]:
                a, b = (events[key,role,s][subset] for s in ["384", "705"])
                links = [(a[:,:,0], b[:,:,0])]
                links.extend((z[:,:,k], z[:,:,k+1]) for k in (0,2) for z in (a,b))
                for left, right in links:
                    for order in score["ORDERS"]:
                        values.append(metric(left[:,:,None], right[list(order),:,None],
                                             [(0,1), (0,2), (1,2)], (0,1,2)))
        if any(v is None for v in values):
            invalid.add(key)
        else:
            raw = np.array(values).reshape(2,2,5,6,4)
            near = (raw[:,:,1:2] + raw[:,:,2:3])/2
            before = (raw[:,:,3:4] + raw[:,:,4:5])/2
            panel[key] = np.concatenate([near, before, raw], axis=2)
    return panel


def summary(panel, xy):
    disjoint = nonoverlap(panel)
    days = np.array([k[0] for k in panel])
    print("panel", len(panel), "nonoverlap", disjoint.sum(),
          "retained pairs", [k[1] for k, keep in zip(panel, disjoint) if keep])

    def hits(v):
        return v[...,0,:] - v[...,1:,:].max(axis=-2) > score["TOL"]

    hit = hits(np.array(list(panel.values())))
    original = hits(np.array([xy[k][:,:,0].mean(axis=1) for k in panel]))
    print("Methods:", *score["NAMES"])
    print("full count | equal dates (%) | nonoverlap count")
    for i, name in enumerate(labels):
        for t, track in enumerate("XY"):
            value = hit[:,:,t,i]
            means = np.mean([value[days==d].mean(axis=0) for d in np.unique(days)], axis=0)
            for j, reference in enumerate("ED"):
                print(name, track, reference, score["arrays"](value[:,j].sum(axis=0)),
                      "|", score["arrays"](100*means[j]),
                      "|", score["arrays"](value[disjoint,j].sum(axis=0)))
    print("Q across stations by date: n, E-X, E-Y, D-X, D-Y")
    for d in np.unique(days):
        select = days == d
        print(d, select.sum(), score["arrays"](hit[select,:,:,2,0].sum(axis=0)))
    print("Q on X by date: n, near, earlier, across, original XY (E/D pooled)")
    rows = []
    for d in np.unique(days):
        pairhits = np.column_stack([hit[days==d,:,0,:3,0].mean(axis=1),
                                    original[days==d,:,0].mean(axis=1)])
        print(d, len(pairhits), score["arrays"](pairhits.sum(axis=0)))
        rows.append(pairhits.mean(axis=0))
    rates = np.array(rows)
    print("equal dates (%)", score["arrays"](100*rates.mean(axis=0)))
    contrasts = rates[:,::2] - rates[:,1::2]
    print("differences (%)", score["arrays"](100*contrasts.mean(axis=0)))
    print("deletions (%)")
    for i,d in enumerate(np.unique(days)):
        print(d, score["arrays"](100*np.delete(contrasts,i,axis=0).mean(axis=0)))


if __name__ == "__main__":
    events, invalid = score["field_rows"](Path(sys.argv[1]), views)
    original = score["field"]({k:v[:,:,:1] for k,v in events.items()}, invalid)
    panel = diagnose(events, invalid, score["features"])
    print("extra exclusions", sorted(invalid))
    summary(panel, original)
    second = runpy.run_path(str(root/"check.py"))["alternate"]
    replay = diagnose(events, invalid.copy(), second)
    assert panel.keys() == replay.keys()
    for k in panel:
        np.testing.assert_allclose(panel[k], replay[k], rtol=0, atol=1e-10)
    print("time-domain convolution agrees on diagnostic scores")
