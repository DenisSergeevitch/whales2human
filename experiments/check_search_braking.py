"""Reconstruct T-472 from source lines and compare with both --rows files."""
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

# Pair labels, seconds on the first recorder when the other clock started.
PAIRS = dict(zip(("14_119ab", "15_061bc", "15_078ac", "15_090ab",
                  "15_091ab", "18_140ab", "21_215ab"),
                 ("1870.17", "3833.84", "2466.84", "1449.72", "2011.47", "2093.46", "13570.05")))
N = 1_000_000_000
STOP = {"119a": 33440, "119b": 31590, "061b": 26800, "078a": 35570, "090b": 32455}


def veto(x, y):
    # Project all nearly identical five-click runs to forbidden issue times.
    forbidden = set()
    for i in range(len(x)-4):
        for j in range(bisect_left(y, x[i]-3*N), min(bisect_right(y, x[i]+3*N), len(y)-4)):
            if all(abs((x[i+k]-y[j+k]) - (x[i+k-1]-y[j+k-1])) <= 3000000 for k in range(1, 5)):
                end = max(x[i+4], y[j+4])
                first = math.ceil((end+5*N)/(20*N))*20
                for t in range(first, first+60, 20):
                    if (t-55)*N <= end:
                        forbidden.add(t)
    return forbidden


def pace(times, t):
    end = bisect_right(times, (t-5)*N)
    a, b = [], []
    for i in range(max(1, bisect_right(times, (t-25)*N)), end):
        gap = times[i]-times[i-1]
        if 200000000 <= gap <= 1500000000:
            (a if times[i] <= (t-15)*N else b).append(gap)
            last = times[i]
    if min(len(a), len(b)) >= 5 and last >= (t-7)*N:
        return end-1, math.log(median(a)/N), math.log(median(b)/median(a))


def rebuild(root, data, pair):
    names = ["sw"+pair[:-2]+c for c in pair[-2:]]
    origins = [0, int(Decimal(PAIRS[pair])*N)]
    clicks = [[round(Decimal(t)*N) + off for t, z, line in data[n]]
              for n, off in zip(names, origins)]
    assert all(all(a < b for a, b in zip(s, s[1:])) for s in clicks)
    pressure = []
    if pair[:2] in ("14", "15"):
        for n in names:
            p = loadmat(root/"S06"/(n+"prh10.mat"), variable_names=["p"])["p"].ravel()
            pressure.append(p[:10*STOP.get(n[-4:], len(p))])

    def at(i, t):
        if pressure:
            j = 10*t-origins[i]//100000000 - bool(origins[i]%100000000)
            if 4 <= j < len(pressure[i]):
                return median(pressure[i][j-4:j+1])
        else:
            j = bisect_right(clicks[i], t*N)-1
            if j >= 0 and clicks[i][j] >= (t-2)*N:
                return data[names[i]][j][1]
        return math.nan

    skip = veto(*clicks)
    for t in range(0, 8+max(c[-1] for c in clicks)//N, 20):
        if t in skip:
            continue
        info = [pace(s, t) for s in clicks]
        if None in info:
            continue
        for a, b in ((1, 0), (0, 1)):
            depth = [at(a, t-5), at(b, t)]
            recent = [at(b, t-5), at(b, t-10)]
            sign = 1 if depth[1] > recent[1] else -1
            if min(depth) < 100 or abs(depth[1]-recent[1]) < 3:
                continue
            v = [(at(i, t-right)-at(i, t-left))/(left-right)
                 for i in (a, b) for left, right in ((45, 25), (25, 15), (15, 5))]
            v.extend((depth[1]-s)/h for s, h in zip(recent, (5, 10)))
            x = depth + [abs(depth[1]-depth[0]), sign] + v + list(map(abs, v))
            x.extend([info[a][1], info[b][1], info[b][2], info[a][2]])
            y = sign*(at(b, t+20)-depth[1])
            ids = [data[n][k[0]][2] for n, k in zip(names, info)]
            if all(map(math.isfinite, x+[y])):
                yield (pair, names[b][-1], t, ids[a], ids[b]), (x, y)


def solve(x, y, groups, test):
    count = Counter(groups)
    w = np.sqrt([1/(len(count)*count[d]) for d in groups])
    mean = np.average(x, axis=0, weights=w*w)
    sd = np.linalg.norm(w[:, None]*(x-mean), axis=0)
    columns = x.shape[1]
    ridge = np.eye(columns+1)*.1
    ridge[0, 0] = 0
    design = np.column_stack([w, w[:, None]*(x-mean)/sd])
    coeff = np.linalg.lstsq(np.vstack((design, ridge)), np.r_[w*y, np.zeros(columns+1)], rcond=None)[0]
    return coeff[0] + (test-mean) @ (coeff[1:]/sd)


def monotone_cuts(rows):
    """Weighted adjacent pooling, greatest shortening last. Block sums give the saving."""
    counts = Counter(d for d, _, _ in rows)
    total = sum(residual**2/counts[d] for d, _, residual in rows)
    stack = []
    for d, change, residual in sorted(rows, key=lambda r: -r[1]):
        if change >= 0:
            continue
        weight = 1/counts[d]
        amount = weight*residual
        while stack and (stack[-1][0] == change or stack[-1][1]*weight > amount*stack[-1][2]):
            _, old_amount, old_weight = stack.pop()
            amount += old_amount
            weight += old_weight
        stack.append((change, amount, weight))
    return 100 * sum(max(s, 0)**2/w for _, s, w in stack) / total


def check(root, logs):
    data, expected = defaultdict(list), {}
    names = {("sw"+p[:-2]+suffix).encode() for p in PAIRS for suffix in p[-2:]}
    with (root/"clall.txt").open("rb") as f:
        next(f)
        for line, s in enumerate(f, 2):
            _, time, tag, z = s.split()
            if tag[1:-1] in names:
                data[tag[1:-1].decode()].append((time.decode(), float(z), line))
    for path in logs:
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            parts = line.split()
            if len(parts) == 11 and parts[0] in PAIRS and parts[1] in "abc":
                expected[(*parts[:2], *map(int, parts[2:5]))] = list(map(float, parts[5:]))
    cases = dict(item for pair in PAIRS for item in rebuild(root, data, pair))
    assert cases.keys() == expected.keys(), len(cases.keys() ^ expected.keys())
    day = np.array([k[0] for k in cases])
    x = np.array([r[0] for r in cases.values()])
    y = np.array([r[1] for r in cases.values()])
    obs = np.array([expected[k] for k in cases])
    dev = list(PAIRS)[:4]
    moments, cuts = [], []
    for d in PAIRS:
        test = day == d
        train = np.isin(day, dev) & ~test
        p = [solve(x[train, :i], y[train], day[train], x[test, :i]) for i in (22, 23, 24)]
        e = y[test] - p[1]
        loss = (p[2]-y[test])**2-e**2
        np.testing.assert_allclose(np.column_stack([y[test], 20*x[test, 19], *p, loss]),
                                   obs[test], rtol=0, atol=1e-8)
        cue = x[test, -1]
        cuts.extend((d, r, -error) for r, error in zip(cue, e))
        moments.append([np.mean(e*cue), np.mean(cue**2), np.mean(e**2)])
        times = {key[2] for key in cases if key[0] == d}
        print(d, test.sum(), "forecasts over", len(times), "intervals")
    for selected in [dev, list(PAIRS)[4:]]:
        keep = [row for row in cuts if row[0] in selected]
        omit = [monotone_cuts([r for r in keep if r[0] != d]) for d in selected]
        print("Best monotone saving % and omissions", round(monotone_cuts(keep), 6), np.round(omit, 6))
    print("Reproduced", len(cases), "rows. Best nonnegative direct slope and % saved:")
    for name, (a, b, c) in zip([*PAIRS, "dev", "later"],
                               [*moments, np.mean(moments[:4], 0), np.mean(moments[4:], 0)]):
        k = max(0., a/b)
        print(name, f"{k:.6f} {100*k*k*b/c:.6f}")


if __name__ == "__main__":
    check(Path(sys.argv[1]), list(map(Path, sys.argv[2:])))
