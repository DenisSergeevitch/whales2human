"""Predict disagreement on a masked S120 mark. Run with IPI_dataset.xlsx."""
import argparse
import hashlib
from datetime import date, timedelta
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from collections import Counter, defaultdict
from pathlib import Path
from decimal import Decimal

import numpy as np


SHA = "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e"
SYS = "systematic recordings"


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the S120 workbook")
    groups, names, dates = defaultdict(list), defaultdict(set), set()
    # The hash fixes the Excel epoch, sheet order and column layout.
    # Read the stored decimals directly, including near-ties at 0.10 ms.
    with ZipFile(path) as z:
        strings = ["".join(s.itertext()).strip()
                   for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        sheets = ET.fromstring(z.read("xl/workbook.xml")).find("{*}sheets")
        for i, sheet in enumerate(sheets, 1):
            for _, row in ET.iterparse(z.open(f"xl/worksheets/sheet{i}.xml")):
                if not row.tag.endswith("}row") or row.get("r") == "1":
                    continue
                cells = {}
                for cell in row:
                    v = cell.findtext("{*}v")
                    if v is not None:
                        cells[cell.get("r")[0]] = strings[int(v)] if cell.get("t") == "s" else v
                day = date(1899, 12, 30) + timedelta(days=int(cells["C"]))
                key = sheet.get("name"), day, cells["B"], cells["D"]
                names[key[-1]].add(key)
                dates.add(day)
                t, *v = [Decimal(cells[c]) if cells.get(c) not in (None, "NA")
                         else Decimal("NaN") for c in "EFGH"]
                groups[key].append((t, int(row.get("r")), v))
                row.clear()
    repeated = {k for k, keys in names.items() if len(keys) > 1}
    cut = sorted(dates)[2 * len(dates) // 3]
    print("dates, first test, groups, names, repeated names", len(dates), cut,
          len(groups), len(names), len(repeated))
    return groups, repeated, cut


def valid(x):
    return x.is_finite()


def gap(dt):
    return int(dt >= (Decimal(".2") if isinstance(dt, Decimal) else .2)) + int(dt >= 2)


def examples(groups, repeated, cut, mode):
    counts = [Counter(), Counter()]
    for (sheet, day, kind, name), rows in sorted(groups.items()):
        c = counts[day >= cut]
        c["rows"] += len(rows)
        if kind != SYS:
            c["other protocol"] += len(rows)
            continue
        if name in repeated:
            c["reused name"] += len(rows)
            continue
        if any(not valid(t) for t, _, _ in rows):
            c["group without times"] += len(rows)
            continue
        c["files"] += 1
        rows.sort()
        c["warmup"] += min(len(rows), 5)
        for i in range(5, len(rows)):
            times, _, vals = zip(*rows[i-5:i+1])
            if any(a >= b for a, b in zip(times, times[1:])):
                c["ties"] += 1
                continue
            if not all(valid(x) and x > 0 for v in vals for x in v):
                c["incomplete"] += 1
                continue
            if mode == "binary":
                flags = [int(float(max(v))-float(min(v)) > .10) for v in vals]
                times = list(map(float, times))
            else:
                limit = Decimal(".10") + (Decimal("1e-12") if mode == "guard" else 0)
                flags = [int(max(v)-min(v) > limit) for v in vals]
            h = flags[4], sum(flags[1:5]), gap(times[4]-times[3])
            c["scored"] += 1
            c["yes"] += flags[5]
            yield (day, sheet, rows[i][1], i % 6 == 5, flags[5], h,
                   gap(times[5]-times[4]), gap(times[1]-times[0]))
    for label, c in zip(("train", "test"), counts):
        print(label, dict(c))
        assert c["rows"] == sum(n for k, n in c.items()
                                if k not in ("rows", "files", "yes"))
        assert 0 < c["yes"] < c["scored"]


def fit(train):
    p = sum(x[4] for x in train) / len(train)
    totals, hits = Counter(), Counter()
    for *_, y, h, now, old in train:
        for key in (h, ("now", h, now), ("old", h, old)):
            totals[key] += 1
            hits[key] += y

    def smooth(key, prior):
        return (hits[key] + 20 * prior) / (totals[key] + 20)

    def predict(h, now, old):
        q = smooth(h, p)
        return p, q, smooth(("now", h, now), q), smooth(("old", h, old), q)
    return predict


def score(test, predict):
    by_date = defaultdict(list)
    for d, s, line, disjoint, y, h, now, old in test:
        preds = predict(h, now, old)
        by_date[d].append((s, line, disjoint, y, preds))
    return by_date


def show(by_date, label, keep=lambda r: True, detail=False):
    days = []
    for d, rows in sorted(by_date.items()):
        chosen = [r for r in rows if keep(r)]
        if chosen:
            y = np.array([r[3] for r in chosen])
            pred = np.array([r[4] for r in chosen])
            days.append(np.mean((y[:, None] - pred)**2, axis=0))
            if detail:
                print(d, len(y), y.sum(), *("%.8f" % x for x in days[-1]))
    means = np.mean(days, axis=0)
    print(label, len(days), sum(1 for rows in by_date.values() for r in rows if keep(r)), *("%.9f" % x for x in means),
          "relative gain %", "%.6f" % (100 * (1-means[2]/means[1])))
    return np.array(days)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("workbook", type=Path)
    ap.add_argument("--misses", action="store_true", help="list every loss to history")
    ap.add_argument("--mode", choices=["decimal", "guard", "binary"], default="decimal")
    args = ap.parse_args()
    groups, names, cut = read(args.workbook)
    data = list(examples(groups, names, cut, args.mode))
    train, test = ([x for x in data if (x[0] >= cut) == k] for k in [False, True])
    print("training and test dates used", len({x[0] for x in train}),
          len({x[0] for x in test}))
    table = score(test, fit(train))
    print("day n events constant history current old")
    a = show(table, "primary", detail=True)
    if len(a) < 10:
        raise ValueError("inconclusive, too few dates")
    gain = a[:, 1] - a[:, 2]
    boot = np.random.default_rng(474).choice(gain, (10000, len(gain))).mean(1)
    loo = (gain.sum()-gain)/(len(gain)-1)
    print("wins, date interval, omission range", (gain > 0).sum(),
          np.quantile(boot, [.025, .975]), loo.min(), loo.max())
    p, h, cur, old = a.mean(axis=0)
    print("passes", bool(cur <= .99*h and cur < min(p, old) and min(loo) > 0))
    show(table, "nonoverlapping", lambda r: r[2])
    for s in sorted({x[1] for x in test}):
        show(table, "omit " + s, lambda r: r[0] != s)
    losses = 0
    for d, rows in sorted(table.items()):
        for s, line, _, y, (_, h, cur, old) in rows:
            if abs(cur-y) > abs(h-y):
                if not losses or args.misses:
                    print("miss", d, s, line, y, h, cur, old)
                losses += 1
    print("worse than history", losses, "of", len(test))


if __name__ == "__main__":
    main()
