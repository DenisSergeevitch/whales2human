"""T-775. Test a partner's recent log-gap change on held-out dates."""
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
    pace, z = [], []
    for lo, hi in zip(ix, ix[1:]):
        g = np.diff(times[lo:hi])
        valid = len(g) >= 5 and g.min() >= S//4 and g.max() <= 3*S//2
        pace.append(np.log(np.median(g)/S) if valid else np.nan)
        z.append(depth[hi-1] if hi > lo else np.nan)
    return times[ix[0]:ix[4]], np.array(pace), np.array(z), loc[ix[3]-1] if ix[3] else -1


def shared(x, y):
    delays = (x[:, None]-y).ravel()
    delays = np.sort(delays[abs(delays) <= 3*S])
    upper = delays.searchsorted(delays+4_000_000, side="right")
    return int(np.max(upper-np.arange(len(delays)), initial=0)), min(len(x), len(y))


def sample(data, shift=0, past_only=False):
    for day, pairs in PAIRS.items():
        for pair, offset in pairs.items():
            t, d, l = data[day+pair[0]]
            u, e, m = data[day+pair[1]]
            u = u+offset*(S//100)+shift*S
            counts = Counter()
            for start in range(int(max(t[0], u[0])//BLOCK)*BLOCK, int(min(t[-1], u[-1]))+1, BLOCK):
                left = measure(t, d, l, start)
                right = measure(u, e, m, start)
                if not all(np.isfinite(v[1][:3]).all() and np.isfinite(v[2][1:3]).all()
                           for v in (left, right)):
                    counts["history"] += 2
                    continue
                stop = start+(3 if past_only else 4)*BIN
                peak, n = shared(left[0][left[0] < stop], right[0][right[0] < stop])
                for a, b, order in ((left, right, pair), (right, left, pair[::-1])):
                    if not np.isfinite(b[1][3]):
                        counts["continuation"] += 1
                        continue
                    if peak >= 4 and 5*peak >= n:
                        counts["shared"] += 1
                        continue
                    strict = peak < 3 or 10*peak < n
                    counts["strict" if strict else "extra"] += 1
                    x, y = a[1], b[1]
                    da, db = a[2], b[2]
                    features = [*y[:3], *x[:2], da[2], db[2], da[2]-da[1], db[2]-db[1]]
                    yield (day, order, start//S, a[3], b[3], strict, features,
                           x[2]-x[1], y[3]-y[2])
            print(day, pair, dict(counts))


def ridge(x, y, train):
    sd = x[train].std(axis=0)
    z = (x-x[train].mean(axis=0))/np.where(sd == 0, 1, sd)
    beta = np.linalg.solve(z[train].T@z[train]+10*np.eye(x.shape[1]), z[train].T@y[train])
    return y[train].mean()+z[~train]@beta


def score(rows, details):
    day, order, start, ra, rb, strict, x, delta, y = map(np.array, zip(*rows))
    base = .25*(x[:, 1]-x[:, 2])
    pred = np.column_stack((base, base+.1*delta, np.zeros(len(y)),
                            base+.1*(x[:, 4]-x[:, 3]), np.zeros((len(y), 2))))
    for d in np.unique(day):
        for col, features in ((4, x), (5, np.c_[x, delta])):
            pred[day == d, col] = ridge(features, y, day != d)
    err = abs(pred-y[:, None])
    if details:
        for i in range(len(y)):
            print("case", day[i], order[i], start[i], ra[i], rb[i], int(strict[i]),
                  *x[i], delta[i], y[i], *pred[i])

    def report(label, keep, loss):
        values = []
        for d in np.unique(day[keep]):
            mask = keep & (day == d)
            pairs = [loss[mask & (order == p)].mean(axis=0) for p in np.unique(order[mask])]
            values.append(np.mean(pairs, axis=0))
        print(label, int(keep.sum()), len(values), *np.mean(values, axis=0))

    all_rows = np.ones(len(y), bool)
    terms = np.column_stack((2*(base-y)*delta, delta**2))
    for d in np.unique(day):
        report(d, day == d, err**2)
        report("terms "+d, day == d, terms)
        report("omit "+d, day != d, err**2)
    report("equal", all_rows, err**2)
    report("terms equal", all_rows, terms)
    report("absolute", all_rows, err)
    report("close", abs(x[:, 5]-x[:, 6]) <= 50, err**2)
    report("slowing", delta > 0, err**2)
    report("faster", delta < 0, err**2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    data = read(args.file)
    rows = list(sample(data))
    score(rows, args.rows)
    print("stricter screen")
    score([r for r in rows if r[5]], False)
    for shift, past_only in ((-2, False), (2, False), (0, True)):
        print("clock shift", shift, "history screen", past_only)
        score(list(sample(data, shift, past_only)), False)
    print("one pair per date")
    score([r for r in rows if r[0] != "sw15_078" or r[1] in ("ab", "ba")], False)
