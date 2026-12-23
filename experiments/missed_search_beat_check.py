"""Rebuild #832 from source, then compare with private --details output.

Alternate methods: Decimal, ordinary lists, binary searches, a five-dimensional
range query for overlap, and a separate logistic solver. No scorer imports.
"""

import argparse
import hashlib
import math
import shlex
from bisect import bisect_left as lower
from bisect import bisect_right as upper
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import permutations, product
from pathlib import Path
from statistics import pstdev

import numpy as np
from scipy.optimize import root
from scipy.spatial import cKDTree
from scipy.special import betaln, expit

NS = 10**9
# Relative centiseconds in #429 and #505. Clock strings from T-119.
PAIRS = {
    "sw14_119": (0, 187017),
    "sw15_061": (None, 0, 383384),
    "sw15_078": (0, 122422, 246684, 305339),
    "sw15_090": (0, 144972),
    "sw15_091": (0, 201147),
    "sw18_140": (0, 209346),
    "sw21_215": (0, 1357005),
    "sw19_241": (0, 423000),
    "sw19_248": (0, 658600),
}
TRAIN = list(PAIRS)[:6]
for d, times in [
    ("sw05_199", "110547 124315 145712"),
    ("sw17_182", "165553 171716"),
    ("sw17_186", "170351 230858"),
]:
    PAIRS[d] = tuple(
        100 * (3600 * int(t[:2]) + 60 * int(t[2:4]) + int(t[4:])) for t in times.split()
    )


def load(path, listing):
    pins = Path(__file__).with_name("missed-beat.sha256").read_text().splitlines()
    for file, idx in [(path, 0), (listing, 2)]:
        with file.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != pins[idx].split()[0]:
                raise ValueError("S429C file changed")
    by_day = defaultdict(list)
    for row in listing.read_text().splitlines()[1:]:
        _, tag, region, *_ = shlex.split(row)
        if region not in ("Azores", "Dominica", "Norway"):
            by_day[tag[:8]].append((tag, region))
    single = dict(min(g) for g in by_day.values())
    offsets = {
        d + chr(97 + i): k * 10**7
        for d, lags in PAIRS.items()
        for i, k in enumerate(lags)
        if k is not None
    }
    blocks = {tag: {} for tag in single | offsets}
    with path.open() as f:
        next(f)
        for line in f:
            ix, sec, tag, z = line.replace('"', "").split()
            if tag in blocks:
                t = round(Decimal(sec) * NS) + offsets.get(tag, 0)
                blocks[tag].setdefault(
                    t, (int(ix), float(z) if z != "NA" else math.nan)
                )
    return blocks, single


def regular(ts, i):
    if i < 5:
        return 0
    g = sorted(ts[k] - ts[k - 1] for k in range(i - 4, i + 1))
    p = g[2]
    if g[0] >= max(NS / 4, 0.8 * p) and g[-1] <= min(NS * 1.5, 1.2 * p):
        return p
    return 0


class History:
    def __init__(self, rows):
        self.t = t = sorted(rows)
        self.ix, self.z = zip(*(rows[u] for u in t))
        self.risk = []
        self.trials = {}
        hits = total = 0
        for i, u in enumerate(t):
            self.risk.append(math.log((1 + hits) / (5 + total - hits)))
            if i + 1 == len(t) or t[i + 1] - u <= 400000000:
                continue
            p = regular(t, i)
            if p and (t[i + 1] - u) * 5 > 8 * p:
                y = 9 * p <= 5 * (t[i + 1] - u) <= 11 * p
                self.trials[i] = (p, int(y), int(total < 20))
                total += 1
                hits += y

    def measure(self, i, p, cut):
        t, z = self.t, self.z
        ratios = [(t[k] - t[k - 1]) / p for k in range(i - 4, i + 1)]
        recent = t[lower(t, cut - 30 * NS) : i + 1]
        occupied = len({(cut - u) // NS for u in recent if u > cut - 30 * NS})
        x = [
            p / NS,
            *ratios,
            pstdev(ratios),
            len(recent),
            z[i],
            NS * (z[i] - z[i - 5]) / (t[i] - t[i - 5]),
        ]
        return x, occupied, self.risk[i]


def copies(a, b, cut):
    def points(t):
        z = np.array(t[lower(t, cut - 30 * NS) : upper(t, cut + 30 * NS)])
        if len(z) < 5:
            return None, None
        g = np.diff(z)
        return np.stack(
            [
                (z[:-4] - cut) / (5 * NS),
                *(g[h : len(z) - 4 + h] / 2000000 for h in range(4)),
            ],
            axis=1,
        ), z[4:]

    p, x = points(a)
    q, y = points(b)
    if p is None or q is None:
        return False, False
    dist, _ = cKDTree(p).query(q, p=np.inf)
    if min(dist) > 1 + 1e-10:
        return False, False
    if sum(x <= cut) == 0 or sum(y <= cut) == 0:
        return False, True
    return min(cKDTree(p[x <= cut]).query(q[y <= cut], p=np.inf)[0]) <= 1 + 1e-10, True


def check_gap(a, b, i, p, delta):
    at, bt = a.t, b.t
    if i + 4 >= len(bt):
        return None
    u = bt[i] - delta
    width = bt[i + 1] - bt[i]
    pairs = []
    for j in range(max(3, lower(at, u - 5 * NS)), upper(at, u + 5 * NS)):
        mid = at[j] + width
        for k in range(
            max(j + 1, lower(at, mid - 5000000)),
            min(len(at) - 3, upper(at, mid + 5000000)),
        ):
            if abs(at[k] - u - width) > 5 * NS:
                continue
            good = True
            for m, n in [(i - r, j - r) for r in (1, 2, 3)] + [
                (i + r, k + r - 1) for r in (1, 2, 3)
            ]:
                gx, gy = at[n + 1] - at[n], bt[m + 1] - bt[m]
                if not (
                    NS // 5 <= min(gx, gy) <= max(gx, gy) <= 2 * NS
                    and abs(gx - gy) <= 2000000
                ):
                    good = False
            if good:
                pairs.append((j, k))
    if len(pairs) != 1:
        return None
    j, k = pairs[0]
    if k - j == 2:
        z = at[j + 1] - at[j]
        label = next(
            (
                name
                for frac, name in [(0.25, "early"), (0.5, "center"), (0.75, "late")]
                if abs(z - frac * (at[k] - at[j])) <= p / 5
            ),
            "other",
        )
    else:
        label = "empty" if k == j + 1 else "many"
    return a.ix[j], a.ix[k], label


def rebuild(streams):
    cases = []
    links = []
    for first, last in sorted(permutations(streams, 2), key=lambda p: (sorted(p), p)):
        a, b = streams[first], streams[last]
        for i, (p, y, _) in b.trials.items():
            if y:
                for sec in [-120, 0, 120]:
                    match = check_gap(a, b, i, p, sec * NS)
                    if match:
                        links.append(
                            " ".join(map(str, (b.ix[i], first + last, sec, *match)))
                        )
            last_b = b.t[i]
            # Compare fifths of a nanosecond to avoid rounding the issue.
            issue5 = 5 * last_b + 8 * p
            deadline5 = issue5 - NS // 2
            j = upper(a.t, last_b) - 1
            q = regular(a.t, j)
            if not q or 2 * (last_b - a.t[j]) > 3 * q or 5 * a.t[-1] < deadline5:
                continue
            if a.t[j] > last_b or 5 * last_b + 6 * p > deadline5:
                raise ValueError("A mark would be too late")
            x, o, r = b.measure(i, p, last_b)
            h, v, w = a.measure(j, q, last_b)
            if not all(map(math.isfinite, x + h)):
                continue

            def hit(mid):
                k = lower(a.t, mid - p // 5)
                return k < len(a.t) and abs(a.t[k] - mid) <= p // 5

            proj = any(abs(a.t[j] + n * q - last_b - p) <= p // 5 for n in range(1, 12))
            cases.append(
                [
                    b.ix[i],
                    y,
                    *copies(a.t, b.t, last_b),
                    *x,
                    *h,
                    abs(x[8] - h[8]),
                    (last_b - a.t[j]) / q,
                    proj,
                    hit(last_b - p),
                    hit(last_b + p),
                    hit(last_b + p - 10 * NS),
                    o,
                    v,
                    r,
                    w,
                ]
            )
    return np.array(cases), sorted(links)


def fitted(train, test, columns):
    if columns is None:
        return test[:, 4 + 28]
    counts = Counter(train[:, 0])
    w = np.array([1 / counts[i] for i in train[:, 0]])
    y = train[:, 1]
    x = train[:, np.array(columns, dtype=int) + 4]
    v = test[:, np.array(columns, dtype=int) + 4]
    mu = w @ x / w.sum()
    scale = np.sqrt(w @ ((x - mu) ** 2) / w.sum())
    scale[scale < 1e-10] = 1
    a = np.column_stack([np.ones(len(x)), (x - mu) / scale])

    def equation(b):
        result = (w * (expit(a @ b) - y)) @ a
        result[1:] += 10 * b[1:]
        return result

    beta = root(equation, np.zeros(a.shape[1]), method="lm").x
    if max(abs(equation(beta))) > 1e-7:
        raise ArithmeticError("fit residual")
    return beta[0] + ((v - mu) / scale) @ beta[1:]


def read_table(file):
    return np.loadtxt(file, ndmin=2)


def verify(rootdir, blocks):
    tables = {}
    pairs = total = gaps = 0
    high = 0
    for day in PAIRS:
        streams = {
            k[-1]: History(blocks.pop(k)) for k in list(blocks) if k.startswith(day)
        }
        table, links = rebuild(streams)
        source = read_table(rootdir / f"{day}-all.txt")
        np.testing.assert_array_equal(table[:, :4], source[:, :4])
        np.testing.assert_allclose(table, source, rtol=1e-7, atol=1e-7)
        if links != sorted((rootdir / f"{day}-links.txt").read_text().splitlines()):
            raise ValueError(f"{day} gap mismatch")
        gaps += len(links)
        pairs += len(table)
        tables[day] = table[table[:, 2] == 0]
        print(day, len(table), len(tables[day]), len(links))
    raw = list(range(10))
    activity = [*range(7), 26, 8, 9]
    both = activity + [*range(10, 17), 27, *range(18, 24)]
    specs = {
        "primary": [[], raw, list(range(24)), [*range(24), 25], list(range(25))],
        "occupied": [[], activity, both, both + [25], both + [24]],
        "previous": [
            [],
            activity + [28],
            both + [28],
            both + [28, 25],
            both + [28, 24],
        ],
        "controls": [
            None,
            [28],
            activity + [29],
            activity[:-2] + [28],
            activity + [28],
        ],
    }
    summaries = defaultdict(list)
    for d, table in tables.items():
        if not len(table):
            continue
        train = np.vstack([tables[k] for k in TRAIN if k != d])
        total += len(table)
        forecasts = []
        for name, models in specs.items():
            ref = read_table(rootdir / f"{d}-{name}.txt")
            pred = np.column_stack(
                [table[:, [0, 1, 28, 29]], *(fitted(train, table, m) for m in models)]
            )
            np.testing.assert_array_equal(pred[:, :4], ref[:, :4])
            np.testing.assert_allclose(pred[:, 4:], ref[:, 4:], atol=1e-6, rtol=0)
            high = max(high, float(np.max(abs(pred - ref))))
            freq = Counter(table[:, 0])
            losses = np.logaddexp(0, pred[:, 4:] * (1 - 2 * table[:, 1:2]))
            forecasts.append(
                np.average(losses, weights=[1 / freq[k] for k in table[:, 0]], axis=0)
            )
        raw_scores, occupied, history, checks = forecasts
        summaries["develop" if d in TRAIN else "away"].append(
            [
                raw_scores[1] - occupied[1],
                occupied[1] - history[1],
                checks[2] - history[1],
                checks[3] - history[1],
                raw_scores[2] - raw_scores[4],
                history[2] - history[4],
            ]
        )
    for panel, vals in summaries.items():
        for label, g in zip(
            (
                "activity",
                "earlier_B",
                "swap_histories",
                "motion",
                "cue",
                "cue_with_history",
            ),
            np.array(vals).T,
        ):
            omit = (sum(g) - g) / (len(g) - 1)
            tail = sum(
                np.dot(g, s) >= sum(g) - 1e-12 for s in product((-1, 1), repeat=len(g))
            )
            print(
                panel,
                label,
                "gain",
                round(g.mean(), 8),
                "loo",
                round(min(omit), 8),
                round(max(omit), 8),
                "sign",
                tail,
                2 ** len(g),
            )
    print(
        "paired before screen, after, flank links, max discrepancy",
        pairs,
        total,
        gaps,
        high,
    )
    if high > 1e-6:
        raise ArithmeticError("paired disagreement")
    return np.vstack([tables[k] for k in TRAIN]), [
        [],
        raw,
        activity,
        activity + [28],
        None,
        activity[:-2],
        activity[:-2] + [28],
    ]


def single_test(directory, blocks, areas, train, spec):
    regions = defaultdict(list)
    delta = check = 0
    for tag, region in areas.items():
        stream = History(blocks.pop(tag))
        tests = []
        for i, (p, y, early) in stream.trials.items():
            x, o, r = stream.measure(i, p, stream.t[i])
            if all(map(math.isfinite, x)):
                tests.append([stream.ix[i], y, early, 0, *x, *([0] * 16), o, 0, r])
        test = np.array(tests)
        y = test[:, 1]
        raw = np.column_stack([fitted(train, test, m) for m in spec])
        ref = read_table(directory / f"{tag}-single.txt")
        np.testing.assert_array_equal(test[:, :3], ref[:, :3])
        np.testing.assert_allclose(raw, ref[:, 3:], atol=1e-6, rtol=0)
        delta = max(delta, float(abs(np.column_stack([test[:, :3], raw]) - ref).max()))
        err = np.logaddexp(0, raw * (1 - 2 * y[:, None]))
        n, k = len(y), int(sum(y))
        if n != len(stream.trials):
            raise ValueError("order identity assumes complete delays")
        # Predict sequentially in reverse order and also use the integrated probability.
        yes, no = 1, 5
        rev = 0
        for outcome in y[::-1]:
            rev -= math.log((yes if outcome else no) / (yes + no))
            yes += outcome
            no += 1 - outcome
        exact = betaln(1, 5) - betaln(1 + k, 5 + n - k)
        check = max(check, abs(exact - err[:, 4].sum()), abs(exact - rev))
        regions[region].append((n, k, err.mean(0)))
    print("single max discrepancy", delta, "sequence sum discrepancy", check)
    if max(delta, check) > 1e-6:
        raise ArithmeticError("regional disagreement")
    entries = sum(regions.values(), [])
    print(
        "single dates, decisions, doubles",
        len(entries),
        sum(e[0] for e in entries),
        sum(e[1] for e in entries),
    )
    by_date = np.array([r for n, k, r in entries])
    print("equal date", by_date.mean(0))
    print("pooled", np.average(by_date, weights=[n for n, k, r in entries], axis=0))
    for omit in [False, True]:
        area_means = []
        for area, rows in sorted(regions.items()):
            keep = np.array([r for n, k, r in rows if k or not omit])
            print(area, "dates", len(keep), "wins", sum(keep[:, 6] < keep[:, 5]))
            area_means.append(keep.mean(0))
        print("omit zero" if omit else "full", np.mean(area_means, 0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("listing", type=Path)
    parser.add_argument("details", type=Path)
    args = parser.parse_args()
    blocks, areas = load(args.file, args.listing)
    single_test(args.details, blocks, areas, *verify(args.details, blocks))
