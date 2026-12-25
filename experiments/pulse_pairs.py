"""Can estimates from the same marks identify two masked Phase values?"""
import argparse
import hashlib
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from itertools import pairwise
from pathlib import Path
from zipfile import ZipFile

import numpy as np


SHA = "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e"
SYS = "systematic recordings"


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the S120 workbook")
    groups, names, dates = defaultdict(list), defaultdict(set), set()
    # The hash fixes the Excel epoch, sheet order and column layout.
    # Work with the source decimals before comparing the two marks.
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


def blocks(groups, repeated, cut, precision):
    counts = [Counter(), Counter()]
    data = [[], []]
    for (sheet, day, kind, name), rows in sorted(groups.items()):
        k = int(day >= cut)
        c = counts[k]
        c["rows"] += len(rows)
        if kind != SYS or name in repeated:
            c["other protocol" if kind != SYS else "repeated name"] += len(rows)
            continue
        if any(not t.is_finite() for t, _, _ in rows):
            c["bad file rows"] += len(rows)
            continue
        c["files"] += 1
        c["tail"] += len(rows) % 6
        rows.sort()
        for j in range(0, len(rows)-5, 6):
            part = rows[j:j+6]
            if any(a[0] >= b[0] for a, b in pairwise(part)):
                c["time tie"] += 1
                continue
            if any(not v.is_finite() or v <= 0 for _, _, vs in part for v in vs):
                c["bad values"] += 1
                continue
            if precision is not None:
                part = [(t, i, [round(v, precision) for v in vs]) for t, i, vs in part]
            p, cep, ac = zip(*(v for _, _, v in part))
            total = [a+b for a, b in zip(cep, ac)]
            truth = p[3]-p[2]
            dirs = [0, p[4]-p[1], total[1]-total[0], total[5]-total[4],
                    total[3]-total[2], cep[3]-cep[2], ac[3]-ac[2]]
            scores = [0.5 if not truth or not z else int(truth*z > 0) for z in dirs]
            c["equal" if not truth else "unequal"] += 1
            data[k].append((day, sheet, name, part[2][1], part[3][1],
                            bool(truth), dirs[1]*dirs[4] < 0, scores))
    print("exclusions and coverage", *map(dict, counts))
    return data


def means(days, marks):
    dates, day_id = np.unique(days, return_inverse=True)
    return dates, np.array([marks[day_id == j].mean(axis=0) for j in range(len(dates))])


def margin(x):
    return x[..., 4] - x[..., :4].max(axis=-1)


def fmt(v):
    return " ".join("%.7f" % x for x in v)


def report(label, records, details):
    print(label, "chance flank earlier later same cepstrum autocorrelation")
    days, sheets, files, _, _, unequal, disagree, scores = map(np.asarray, zip(*records))
    def score(mask, name):
        if not np.any(mask):
            print(name, "no cases")
            return
        dates, a = means(days[mask], scores[mask])
        avg = a.mean(axis=0)
        print(name, int(mask.sum()), len(dates), len(np.unique(files[mask])),
              fmt(avg), "margin %.7f" % margin(avg))
        return dates, a
    dates, a = score(unequal, "primary")
    print("pooled credits", fmt(scores[unequal].sum(axis=0)))
    print("ties", (scores[unequal] == .5).sum(axis=0))
    score(unequal & disagree, "opposite directions")
    score(np.ones(len(days), dtype=bool), "with equal targets")
    # Exploratory after the primary comparison. On unequal targets, both
    # auxiliaries agree iff their two non-tied correctness indicators match.
    votes = (scores[:, 5]-.5) * (scores[:, 6]-.5)
    for label2, mask in (("agree", votes > 0), ("opposite", votes < 0), ("tie", votes == 0)):
        selected = unequal & mask
        if not np.any(selected):
            continue
        _, sub = score(selected, "auxiliary " + label2)
        if len(sub) > 1:
            submargin = margin((sub.sum(axis=0)-sub)/(len(sub)-1))
            print("omissions", fmt([submargin.min(), submargin.max()]))
    for s in sorted(set(sheets)):
        score(unequal & (sheets != s), "omit sheet " + s)
    deleted = (a.sum(axis=0)-a)/(len(a)-1)
    print("date omission range", fmt([margin(deleted).min(), margin(deleted).max()]))
    if label == "later":
        rng = np.random.default_rng(4742)
        b = a[rng.integers(len(dates), size=(10000, len(dates)))].mean(axis=1)
        print("date bootstrap 95%", fmt(np.percentile(margin(b), [2.5, 97.5])))
    for day, x, z in zip(dates, a, deleted):
        print(day, int(((days == day) & unequal).sum()), fmt(x), "omit %.7f" % margin(z))
    misses = [(r[0], r[1], r[3], r[4]) for r in records
              if r[5] and r[7][4] == 0 and r[7][1] == 1]
    print("flank correct and same wrong", len(misses))
    for loc in (misses if details else misses[:2]):
        print("miss", *loc)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("workbook", type=Path)
    ap.add_argument("--misses", action="store_true")
    ap.add_argument("--round9", action="store_true", help="Sensitivity at 1e-9 ms")
    args = ap.parse_args()
    data = blocks(*read(args.workbook), 9 if args.round9 else None)
    for name, subset in zip(("earlier", "later"), data):
        report(name, subset, args.misses)
