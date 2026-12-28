"""Look for opposite B10 decisions under identical extra margins."""

from itertools import groupby
from pathlib import Path
from runpy import run_path

model = run_path(str(Path(__file__).with_name("bounds.py")))
groups = model["margins"]()
test = groups.pop("10")
train = [row for group in groups.values() for row in group]
tables = model["splits"](test, train, sorted(set(model["retained"]())))
best = None
for (raw, pooled), chunks in groupby(tables, key=lambda row: row[1][:2]):
    pairs = {}
    for key, (_, _, held) in chunks:
        E, C, e, c = key
        if not C or not e + c:
            continue
        r, g, d = model["score"](*key)
        if not (g > 0 and d > 0 or g < 0 and d < 0):
            continue
        # The smallest feasible held neither maximizes the training N.
        # Also try larger held neither counts to satisfy the control guard.
        for neither in range(held[3], min(raw[3], pooled[3]) + 1):
            cells = (*held[:3], neither)
            n = sum(pooled) - sum(cells)
            if 2 * C < n or (best and n < -best[0]):
                continue
            sides = pairs.setdefault((n, E + C), {})
            sides.setdefault(g > 0, cells)  # splits iterates cells in lexical order
            if len(sides) == 2:
                candidate = (-n, -E - C, raw, pooled, sides[True], sides[False])
                if best is None or candidate < best:
                    best = candidate

if best is None:
    print("No witnesses")
else:
    neg_n, neg_hits, raw, pooled, win, loss = best
    print("training pairs, hits", -neg_n, -neg_hits)
    print("B10 raw", raw, "pooled kept", pooled)
    for held in (win, loss):
        training = tuple(p - h for p, h in zip(pooled, held))
        counts = (*model["hits"](training), *model["hits"](held))
        print("training", training, "B10", held, "hits", counts)
        print("r and gains", *(round(v, 6) for v in model["score"](*counts)))
