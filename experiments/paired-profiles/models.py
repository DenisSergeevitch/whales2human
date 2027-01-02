"""Predict the masked IPI of a matched series in either direction."""
from functools import lru_cache
from itertools import combinations
from statistics import median


@lru_cache(maxsize=8192)
def fit(rows):
    """Optimal cuts by training x only. Leading cuts win ties."""
    pairs = sorted(rows, key=lambda z: z[0])
    n = len(pairs)
    cuts = [i for i in range(3, n-2) if pairs[i-1][0] < pairs[i][0]]

    @lru_cache(None)
    def piece(a, b):
        x, y = zip(*pairs[a:b])
        mid = median(x)
        return sum(abs(v-mid) for v in x), mid, median(y)

    out = []
    for k in (1, 2, 3):
        best = None
        for starts in combinations(cuts, k-1):
            spans = list(zip((0,)+starts, starts+(n,)))
            if any(b-a < 3 for a, b in spans):
                continue
            groups = [piece(a, b) for a, b in spans]
            loss = sum(z[0] for z in groups)
            if best is None or loss < best[0]:
                best = loss, tuple((x, y) for _, x, y in groups)
        if best is None:
            return None
        out.append(best[1])
    return tuple(out), median(y-x for x, y in rows), rows[-1][1]


def predict(model, x):
    groups, drift, last = model
    preds, ranks, margins = [], [], []
    for centers in groups:
        chosen = min(range(len(centers)), key=lambda i: abs(x-centers[i][0]))
        preds.append(centers[chosen][1])
        ranks.append(chosen+1)
        if len(centers) > 1:
            margins.append(min(abs(x-(a[0]+b[0])/2)
                               for a, b in zip(centers, centers[1:])))
    return preds+[x, x+drift, last], ranks[1:], margins


def earlier(end, start):
    return all(x < y for x, y in zip(end, start))


def evaluate(bout, blocked=False, parity=None, drop=None):
    vals = {r.a: v for r in bout if r.a != drop and (v := r.values(parity)) is not None}
    windows = {}
    for q in range(4):
        seg = [r for r in bout if r.q == q]
        windows[q] = (tuple(map(min, zip(*(r.start for r in seg)))),
                      tuple(map(max, zip(*(r.end for r in seg)))))
    records = []
    for row in bout:
        if row.a not in vals:
            continue
        if blocked:
            lo, hi = windows[row.q]
            train = [r for r in bout if r.a in vals and
                     (earlier(r.end, lo) or earlier(hi, r.start))]
        else:
            train = [r for r in bout if r.a in vals and earlier(r.end, row.start)]
        assert row.a not in [r.a for r in train]
        if blocked:
            assert all(r.q != row.q for r in train)
        if len(train) < 9:
            continue
        xy = tuple(vals[r.a] for r in train)
        models = fit(xy), fit(tuple((y, x) for x, y in xy))
        if None not in models:
            records.append((row, vals[row.a], models, len(train)))
    return len(vals), records
