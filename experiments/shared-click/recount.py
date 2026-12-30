"""A second count of the pairs that share a click, written another way: python3 -I recount.py S19A.csv [shared-clicks.csv]

All marks of a tag go into one sorted list, and neighbours less than 1 ms apart are looked at. Nothing is taken from tools/shared_clicks.py."""
import sys
import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1])
gaps = d[[f"ICI{k}" for k in range(1, 41)]].fillna(0).to_numpy()
n = d.nClicks.to_numpy()
for name, use in (("gaps up to nClicks, a gap of 0 is a click", lambda i: gaps[i, :n[i] - 1]), ("only gaps above 0, whatever nClicks says", lambda i: gaps[i][gaps[i] > 0])):
    pairs, over, lines = set(), set(), set()
    for tag, g in d.groupby("Tag"):
        t = {i: d.TsTo[i] + np.concatenate([[0], np.cumsum(use(i))]) for i in g.index}
        time = np.concatenate([t[i] for i in g.index])
        row = np.concatenate([[i] * len(t[i]) for i in g.index])
        order = np.argsort(time, kind="stable")
        time, row = time[order], row[order]
        for step in range(1, 12):                                  # up to 12 marks can crowd in 1 ms, because of gaps of 0
            for k in np.nonzero(time[step:] - time[:-step] < 1e-3)[0]:
                a, b = sorted((int(row[k]), int(row[k + step])))
                if d.Whale[a] != d.Whale[b]:
                    pairs.add((a, b))
        first, end = np.array([t[i][0] for i in g.index]), np.array([t[i][-1] for i in g.index])
        rows, whale = g.index.to_numpy(), g.Whale.to_numpy()
        both = (first[:, None] <= end[None]) & (first[None] <= end[:, None]) & (whale[:, None] != whale[None])
        over |= {(int(rows[a]), int(rows[b])) for a, b in zip(*np.nonzero(np.triu(both, 1)))}
    lines = {x for p in pairs for x in p}
    print(f"{name}: {len(pairs)} pairs share a click, {len(lines)} of {len(d)} rows on {d.Tag[list(lines)].nunique()} tags. "
          f"{len(pairs & over)} of them are among the {len(over)} pairs that overlap, {len({x for p in pairs & over for x in p})} rows")
    if name.startswith("gaps") and len(sys.argv) > 2:
        p = pd.read_csv(sys.argv[2]).query("table == 'S19A'")
        print("the same pairs as the list:", {tuple(sorted(x)) for x in zip(p.line - 2, p.other_line - 2)} == pairs)
