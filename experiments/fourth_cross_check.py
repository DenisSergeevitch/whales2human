"""Independent reconstruction and original-unit ridge check for T-887."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from itertools import pairwise
from math import log
from pathlib import Path
from statistics import fmean, pstdev

import numpy as np
import xlrd


def records(table, root):
    digest = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    if sha256(table.read_bytes()).hexdigest() != digest:
        raise ValueError("Expected the pinned S19A data")
    dates = defaultdict(list)
    with table.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            year = int(r["Date"][-4:])
            day = date(year, 1, 1) + timedelta(days=int(r["Tag"][2:5])-1)
            name = int(r["IDN"])
            focal = (r["Focal"], r["Whale"]) == ("1.0", "1") and name > 0
            other = (r["Focal"], r["Whale"], name) == ("0.0", "2", 0)
            n = int(r["nClicks"])
            gaps = []
            if 3 <= n <= 41:
                gaps = [round(Decimal(r[f"ICI{j}"] or "0")*10**7) for j in range(1, n)]
                if any(t <= 0 for t in gaps):
                    gaps = []
            dates[day].append(dict(tag=r["Tag"], rec=r["REC"], row=i, first=round(Decimal(r["TsTo"])*10**7),
                                   g=gaps, wearer=focal, other=other, animal=name))
    manifest = Path(__file__).with_name("inputs.sha256")
    sheets = 0
    for pair in manifest.read_text().splitlines():
        hashval, filename = pair.split()
        if filename.startswith("S04/") and filename.endswith(".xls"):
            path = root / filename
            if sha256(path.read_bytes()).hexdigest() != hashval:
                raise ValueError(path.name)
            book = xlrd.open_workbook(str(path))
            sheet = book.sheet_by_name(book.sheet_names()[0])
            day = date(2018, 1, 1) + timedelta(days=int(path.stem[2:5])-1)
            for j in range(1, sheet.nrows):
                marks = [round(sheet.cell_value(j, k)*60000) for k in range(4, sheet.ncols)
                         if sheet.cell_value(j, k) != ""]
                flag = sheet.cell_value(j, 1)
                dates[day].append(dict(tag=path.stem[:6], rec=path.stem, row=j+1, first=marks[0],
                                       g=[b-a for a, b in pairwise(marks)], wearer=flag == 1,
                                       other=flag == 0, animal=1))
            sheets += 1
    assert sheets == 27
    return dates


def triples(day, rows):
    may = day.year == 2018
    tick = 60000 if may else 10**7
    weights = Counter(c["tag"] for c in rows if c["wearer"] and c["animal"] != 9999
                      and c["g"] and "_" in c["rec"])
    tag = min((c["tag"] for c in rows), key=lambda t: (-weights[t], t))
    recordings = defaultdict(list)
    for c in rows:
        if may or (c["tag"] == tag and "_" in c["rec"]):
            recordings[c["rec"]].append(c)
    for rec, group in recordings.items():
        if rec in ("sw140b_Coda_27", "sw143a_Coda_8"):
            continue
        sequence = sorted(group, key=lambda r: r["first"])
        begins = [r["first"] for r in sequence]
        for j in range(1, len(group)-1):
            p, a, b = tri = sequence[j-1:j+2]
            if not (p["wearer"] and a["other"] and b["wearer"]):
                continue
            if p["animal"] != b["animal"] or p["animal"] == 9999:
                continue
            if any(begins.count(r["first"]) != 1 or len(r["g"]) < 3 or
                   100*min(r["g"][:3]) < tick for r in tri):
                continue
            pa = a["first"] - p["first"]
            ab = b["first"] - a["first"]
            if pa <= sum(p["g"]) or 20*(ab-sum(a["g"])) < tick or max(pa, ab) > 30*tick:
                continue
            # Check all possible copies directly for each surviving row.
            if any(c["tag"] != v["tag"] and (may or c["wearer"] and v["wearer"])
                   and len(c["g"]) == len(v["g"])
                   and 500*max(abs(x-y) for x, y in zip(c["g"], v["g"])) < tick
                   for c in tri for v in rows):
                continue
            loc = (rec, *(r["row"] for r in tri))
            order = (rec, b["first"]) if may else (b["first"], rec)
            yield (order, loc, p["g"], a["g"], b["g"], pa, ab-sum(a["g"]), tick)


def design(dates, mode):
    for day, rows in dates.items():
        seen, keep = set(), []
        for _, loc, p, a, b, pa, ab, tick in sorted(triples(day, rows)):
            ids = {(loc[0], k) for k in loc[1:]}
            if mode == "disjoint" and seen.intersection(ids):
                continue
            seen |= ids
            lo, m, hi = sorted(p[:3])
            base = [log(t/tick) for t in p[:3]+b[:2]]
            base += [log(sum(p)/tick), log(1+len(p)), log(sum(a)/tick), log(1+len(a)),
                     log(pa/tick), log(ab/tick)]
            if mode != "screen":
                base += [log(m/tick), log(hi)-log(lo), sorted(p[:3]).index(p[2]), p[2] > m]
                for v in b[:2]:
                    base += [v > m, abs(log(v)-log(m))]
            key = (mode, day.isoformat(), loc[0], *map(str, loc[1:]))
            keep.append((key, base+[int(a[2] > m)], int(b[2] > m), a[2], m))
        if len(keep) >= 2:
            yield day, keep


def regression(train, full):
    # In unscaled units the penalty uses the training SD of each column.
    x = [v[1] if full else v[1][:-1] for v in train]
    sd = [s if s >= 1e-12 else 1 for s in map(pstdev, zip(*x))]
    mat = np.c_[np.ones(len(x)), x]
    penalty = np.diag([0]+sd)*np.sqrt(10)
    rhs = [v[2] for v in train] + [0]*(len(sd)+1)
    beta = np.linalg.lstsq(np.vstack((mat, penalty)), rhs, rcond=None)[0]
    return lambda row: min(1., max(0., np.dot([1]+row, beta))), beta[-1]*sd[-1]


def verify(data, reference, mode):
    samples = dict(design(data, mode))
    worst, n = 0, 0
    for day, test in samples.items():
        if day.year == 2018 and mode == "screen":
            continue
        train = [t for d, cases in samples.items() if d != day and d.year < 2018 for t in cases]
        base, _ = regression(train, False)
        full, slope = regression(train, True)
        frequency = fmean(v[2] for v in train)
        for key, x, target, _, m in test:
            donors = [v[3] > m for v in test if v[0] != key]
            switch = any(d != x[-1] for d in donors)
            loss = fmean((full(x[:-1]+[d])-target)**2 for d in donors)
            check = (x[-1], target, switch, (base(x[:-1])-target)**2,
                     (full(x)-target)**2, loss, (frequency-target)**2, slope)
            expected = reference.pop(key)
            worst = max(worst, max(abs(t-float(u)) for t, u in zip(check, expected, strict=True)))
            n += 1
    if worst > 1e-9:
        raise AssertionError((mode, worst))
    print(mode, n, "cases matched, max error", worst)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("s19a", "data", "details"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    with args.details.open(encoding="utf-8") as f:
        rows = list(csv.reader(f, delimiter="\t"))[1:]
    reference = {tuple(r[:6]): r[6:] for r in rows}
    assert len(rows) == len(reference)
    data = records(args.s19a, args.data)
    for mode in ("screen", "strong", "disjoint"):
        verify(data, reference, mode)
    assert not reference
