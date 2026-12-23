"""T-799. Predict a measured gap over 1.5 s. Reader and clocks adapted from T-775."""
import argparse
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# Relative offsets from #429, second run. Add centiseconds to the second tag.
PAIRS = {
    "sw14_119": {"ab": 187017}, "sw15_061": {"bc": 383384},
    "sw15_078": {"ab": 122422, "ac": 246684, "ad": 305339,
                 "bc": 124262, "bd": 182917, "cd": 58655},
    "sw15_090": {"ab": 144972}, "sw15_091": {"ab": 201147},
    "sw18_140": {"ab": 209346}, "sw19_241": {"ab": 423011},
    "sw21_215": {"ab": 1357005}}
S = 10**9
BIN = 10*S
BLOCK = 4*BIN


def read(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Check clall.txt release")
    needed = {day+c for day, pairs in PAIRS.items() for pair in pairs for c in pair}
    tags = {('"'+tag+'"').encode(): tag for tag in needed}
    data = defaultdict(list)
    with path.open("rb") as f:
        next(f)
        for line in f:
            row, s, tag, z = line.split()
            if tag in tags:
                tick = int(round(Decimal(s.decode())*S))
                data[tags[tag]].append((tick, float(z) if z != b"NA" else np.nan,
                                        int(row.strip(b'"'))))
    result = {}
    for tag in sorted(needed):
        rows = sorted(data[tag])
        t, d, loc = zip(*rows)
        result[tag] = np.array(t), np.array(d), np.array(loc)
        print(tag, len(t), "nonincreasing", sum(np.diff(t) <= 0))
    return result


def measure(times, depth, loc, start):
    ix = times.searchsorted(start+np.arange(5)*BIN)
    stats, z = [], []
    for lo, hi in zip(ix, ix[1:]):
        g = np.diff(times[lo:hi])
        valid = len(g) >= 5 and g.min() >= S//4 and g.max() <= 3*S//2
        stats.append((hi-lo, np.median(g)/S if len(g) else np.nan,
                      g.max()/S if len(g) else np.nan, valid))
        z.append(depth[hi-1] if hi > lo else np.nan)
    return times[ix[0]:ix[4]], stats, np.array(z), loc[ix[3]-1] if ix[3] else -1


def shared(x, y):
    delays = (x[:, None]-y).ravel()
    delays = np.sort(delays[abs(delays) <= 3*S])
    upper = delays.searchsorted(delays+4_000_000, side="right")
    return int(np.max(upper-np.arange(len(delays)), initial=0)), min(len(x), len(y))


def sample(data):
    for day, pairs in PAIRS.items():
        for pair, offset in pairs.items():
            t, d, l = data[day+pair[0]]
            u, e, m = data[day+pair[1]]
            u = u+offset*(S//100)
            counts = Counter()
            for start in range(int(max(t[0], u[0])//BLOCK)*BLOCK, int(min(t[-1], u[-1]))+1, BLOCK):
                left = measure(t, d, l, start)
                right = measure(u, e, m, start)
                if not all(all(r[3] for r in v[1][:3]) and np.isfinite(v[2][1:3]).all()
                           for v in (left, right)):
                    counts["history"] += 2
                    continue
                stop = start+3*BIN
                peak, n = shared(left[0][left[0] < stop], right[0][right[0] < stop])
                for a, b, order in ((left, right, pair), (right, left, pair[::-1])):
                    if peak >= 4 and 5*peak >= n:
                        counts["shared"] += 1
                        continue
                    x, y = a[1], b[1]
                    if y[3][0] < 2:
                        counts["few"] += 1
                        continue
                    counts["scored"] += 1
                    da, db = a[2], b[2]
                    features = [k for r in y[:3]+x[:2] for k in r[:3]]
                    features.extend([da[2], db[2], da[2]-da[1], db[2]-db[1]])
                    yield (day, order, start//S, a[3], b[3], features, y[3][0],
                           y[3][2], x[2][2]-x[1][2], x[1][2]-x[0][2])
            print(day, pair, dict(counts))


def ridge(x, y, train):
    sd = x[train].std(axis=0)
    z = (x-x[train].mean(axis=0))/np.where(sd == 0, 1, sd)
    beta = np.linalg.solve(z[train].T@z[train]+10*np.eye(x.shape[1]), z[train].T@y[train])
    return y[train].mean()+z[~train]@beta


def score(rows, details):
    day, order, t, a, b, x, n, gap, delta, stale = map(np.array, zip(*rows))
    y = (gap > 1.5).astype(float)
    base = np.zeros(len(y))
    dates = sorted(set(day))
    groups = []
    loss_by_date = []
    weight = np.zeros(len(y))
    for d in dates:
        mask = day == d
        base[mask] = ridge(x, y, ~mask)
        dirs = sorted(set(order[mask]))
        for p in dirs:
            idx = np.flatnonzero(mask & (order == p))
            groups.append(idx)
            weight[idx] = 1/(len(dates)*len(dirs)*len(idx))
            print("direction", d, p, len(idx), int(y[idx].sum()))
    pred = np.clip(np.column_stack((base, base+.1*delta, base+.1*stale)), 0, 1)
    loss = (pred-y[:, None])**2
    for d in dates:
        m = day == d
        loss_by_date.append(np.average(loss[m], axis=0, weights=weight[m]))
        print("date", d, m.sum(), int(y[m].sum()), *loss_by_date[-1])
    print("total", len(rows), int(y.sum()), len(set(b)), *list(weight@loss))
    for i, d in enumerate(dates):
        print("omit", d, *np.delete(loss_by_date, i, axis=0).mean(axis=0))
    rng = np.random.default_rng(799)
    shifts = []
    shuffled = np.empty_like(delta)
    for _ in range(999):
        for idx in groups:
            shuffled[idx] = np.roll(delta[idx], rng.integers(len(idx)))
        shifts.append(weight@((np.clip(base+.1*shuffled, 0, 1)-y)**2))
    print("shift mean, quantiles and as good", np.mean(shifts),
          np.quantile(shifts, [.025, .975]), sum(shifts <= (weight@loss)[1]))
    if details:
        for i in range(len(y)):
            print("case", day[i], order[i], t[i], a[i], b[i], n[i], gap[i],
                  delta[i], stale[i], base[i], *pred[i])


def supported(row):
    """Post hoc #429 correction. Keep whole blocks on measured links."""
    day, order, t = row[:3]
    if day != "sw15_078":
        return True
    pair = "".join(sorted(order))
    if pair in ("ac", "bc"):
        return (t+40)*100-PAIRS[day][pair] <= 1634600
    if pair == "cd":
        return t >= 16346
    return pair == "ab"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    rows = list(sample(read(args.path)))
    score(rows, args.details)
    print("six or more marks")
    score([r for r in rows if r[6] >= 6], False)

    print("post hoc measured clocks, refit all folds")
    score([r for r in rows if supported(r)], False)
