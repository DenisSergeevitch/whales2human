"""Dispersion in 1+1+3 calls on the same named panel as #4043."""
from collections import Counter, defaultdict
import csv
import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
import math
from pathlib import Path
from statistics import fmean, variance
import sys


def source(path, expected):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f"Unexpected version of {Path(path).name}")
    return csv.DictReader(raw.decode("utf-8-sig").splitlines())


def panels(path):
    twins, second = defaultdict(set), set()
    for row in source("tools/coda-pairs.csv",
                      "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"):
        if row["table"] == "DominicaCodas":
            a, b = int(row["line"]), int(row["other_line"])
            second.add(int(row["click_twice"] or max(a, b)))
            twins[a].add(b)
            twins[b].add(a)
    rows, denied = {}, Counter()
    data = source(path, "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    for line, r in enumerate(data, 2):
        if r["nClicks"] != "5" or r["CodaType"].strip() != "1+1+3":
            denied["length or label"] += 1
            continue
        unit, who = r["Unit"].strip(), r["IDN"].strip()
        gaps = tuple(Decimal(r[f"ICI{i}"] or "0") for i in range(1, 10))
        if (not all(x.is_finite() and x > 0 for x in gaps[:4]) or not r["Date"]
                or unit.upper() in ("", "NA", "#N/A", "NAN", "NONE")):
            denied["incomplete"] += 1
        elif who in ("", "0", "NA", "9999"):
            denied["unnamed"] += 1
        else:
            day = datetime.datetime.strptime(r["Date"].replace("/", "-"), "%d-%m-%Y")
            rows[line] = ((day.date().isoformat(), unit, who), gaps)
    cells = defaultdict(list)
    first = rows.keys() - second
    for line, (key, g) in rows.items():
        if line in second and twins[line] & first:
            denied["duplicate"] += 1
        elif any(rows[i][0][2] != key[2] for i in twins[line] & rows.keys()):
            denied["conflict after duplicates"] += 1
        else:
            cells[key].append((line, g))
    denied["cell below 10"] = sum(len(v) for v in cells.values() if len(v) < 10)
    out = {}
    for key, group in cells.items():
        if len(group) >= 10:
            if any(min(g[:4]) < Decimal(".015") or max(g[4:]) > 0 for _, g in group):
                raise ValueError("Unexpected gap in named panel")
            out[key] = [(g[1]+g[2], line, math.log(g[0]), math.log(g[3]))
                        for line, g in group]
    print("Exclusions", dict(denied))
    print("Retained rows, cells, dates, units, names",
          sum(map(len, out.values())), len(out), *(len(set(v)) for v in zip(*out)))
    assert (sum(map(len, out.values())), len(out), len({k[0] for k in out})) == (1233, 38, 26)
    return out


def ss(x):
    m = fmean(x)
    ans = math.fsum((v-m)**2 for v in x)
    # Independent identity, using no mean.
    pair = math.fsum((a-b)**2 for a, b in combinations(x, 2)) / len(x)
    assert math.isclose(ans, pair, rel_tol=1e-11, abs_tol=1e-15)
    return ans


def score(rows):
    n = len(rows)
    j = n // 2
    a, b = (variance(c) for c in list(zip(*rows))[2:])
    values = [math.log(b/a)/2, (a-b)/(a+b)]
    for direction in (1, -1):
        ordered = sorted(rows, key=lambda r: (r[0], direction*r[1]))
        x, y = list(zip(*ordered))[2:]
        val = (ss(x[:j])+ss(x[j:])-ss(y[:j])-ss(y[j:])) / (n-2) / (a+b)
        # Alternative using the squared change of the two half means.
        def within(z):
            jump = (sum(z[:j])/j - sum(z[j:])/(n-j))
            return (ss(z)-jump**2*j*(n-j)/n)/(n-2)

        assert abs(val-(within(x)-within(y))/(a+b)) < 1e-11
        values.append(val)
    return values + [int(ordered[j-1][0] == ordered[j][0]), n]


def aggregate(cells):
    daily = defaultdict(list)
    for k, v in cells.items():
        daily[k[0]].append(v[:4])
    dates = [list(map(fmean, zip(*rows))) for rows in daily.values()]
    raw, d, w, rev = map(fmean, zip(*dates))
    return raw, d, w, rev, w-d/2, rev-d/2


def fmt(seq):
    return " ".join(f"{value:+.6f}" for value in seq)


def simulate():
    # Equal dispersions before and after, then only opening depends on pace.
    z = [-1, 1]*6
    for shift in (0, 3):
        res = score([(i, i, r+shift*(i//6), r) for i, r in enumerate(z)])
        if shift:
            assert res[1] > 0 and abs(res[2]) < 1e-12
        else:
            assert res[1:4] == [0, 0, 0]


def main():
    simulate()
    cells = {k: score(r) for k, r in panels(sys.argv[1]).items()}
    print("Split ties", sum(v[4] for v in cells.values()))
    print("group cells calls | log SD ratio, D, W, Wrev, W-D/2, Wrev-D/2")
    assert round(aggregate(cells)[0], 4) == -0.1713
    groups = [("all", cells), ("early", {k:v for k,v in cells.items() if k[0] < "2013"}),
              ("late", {k:v for k,v in cells.items() if k[0] >= "2013"})]
    for day in sorted(set(k[0] for k in cells)):
        groups.append((day, {k:v for k,v in cells.items() if k[0] == day}))
    for label, group in groups:
        print(label, len(group), sum(v[5] for v in group.values()), fmt(aggregate(group)))
    for i, label in enumerate(("date", "name", "unit")):
        index = [0, 2, 1][i]
        counts = Counter()
        for k, v in sorted(cells.items()):
            counts[k[index]] += v[5]
        deletions = {q:aggregate({k:v for k,v in cells.items() if k[index] != q})
                     for q in counts}
        heavy, n = counts.most_common(1)[0]
        print("drop", label, "min", fmt(map(min, zip(*deletions.values()))))
        print("drop", label, "max", fmt(map(max, zip(*deletions.values()))))
        print("drop", label, "largest by calls", n, fmt(deletions[heavy]))


if __name__ == "__main__":
    main()
