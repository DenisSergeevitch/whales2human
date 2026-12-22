"""T-870. Size and recording balance of same-day reference sets for T-859."""
import csv
import hashlib
import sys
from itertools import combinations
from collections import Counter, defaultdict
from datetime import date, datetime
from fractions import Fraction as F
from math import comb
from pathlib import Path
from statistics import mean

import openpyxl

CSV = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
XLSX = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"


MED = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
EPS = 1e-12


def dominica(catalogue, archive):
    for path, wanted in [(catalogue, CSV), (archive, XLSX)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != wanted:
            raise ValueError("Use the pinned S01 and S82R revisions")
    with catalogue.open(encoding="utf-8-sig", newline="") as f:
        raw = {int(r["codaNUM2018"]): r for r in csv.DictReader(f)
               if 1 <= int(r["codaNUM2018"]) <= 4930}
    assert len(raw) == 4930
    book = openpyxl.load_workbook(archive, read_only=True, data_only=True)
    it = book["allcodas"].values
    fields = next(it)
    rows = []
    for values in it:
        r = dict(zip(fields, values))
        k = r["codaNUM2018"]
        if not isinstance(k, int) or not 1 <= k <= 4930:
            continue
        c = raw.pop(k)
        d = datetime.strptime(c["Date"], "%d/%m/%Y").date()
        assert (d, c["Unit"], c["IDN"], int(c["nClicks"])) == (
            r["Date"].date(), r["Unit"], str(r["IDN"]), r["nClicks"])
        assert abs(float(c["ICI1"]) - r["ICI1"]) < 1e-7 and r["REC"]
        if int(c["nClicks"]) in (5, 6):
            gaps = tuple(float(c[f"ICI{i}"]) for i in range(1, int(c["nClicks"])))
            rows.append((c["Unit"], d, r["REC"], k, gaps))
    book.close()
    assert not raw
    return rows


def med(path, area):
    if hashlib.sha256(path.read_bytes()).hexdigest() != MED:
        raise ValueError("Use S782M analyzed codas")
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nclicks"])
            if r["loc"] == area and n in (5, 6):
                d = date(*(int(r[x]) for x in ("year", "month", "day")))
                rec = area, r["grpvar"], r["file"]
                yield area, d, rec, line, tuple(float(r[f"ICI{i}"]) for i in range(1, n))


def dist(a, b):
    x, y = sum(a), sum(b)
    return sum(abs(i/x-j/y) for i, j in zip(a, b))


def wins(a, b, m):
    # At each possible minimum of a, exclude subsets with b too close.
    # Count subsets hitting this minimum by subtracting those strictly above.
    result = 0
    for d in set(a):
        valid = [x for x, y in zip(a, b) if y-d > EPS and x >= d]
        result += comb(len(valid), m)-comb(len(valid)-valid.count(d), m)
    return result


def score(a, b, m):
    total = comb(len(a), m)
    ans = F(total + wins(a, b, m)-wins(b, a, m), 2*total)
    if len(a) <= 10:
        outcomes = []
        for ids in combinations(range(len(a)), m):
            diff = min(b[i] for i in ids)-min(a[i] for i in ids)
            outcomes.append(F(1, 2) if abs(diff) <= EPS else F(diff > 0))
        assert ans == mean(outcomes)
    return ans


def compare(g, refs, reverse):
    by_file = defaultdict(list)
    a, b = [], []
    for rec, gaps in refs:
        h = gaps[::-1] if reverse else gaps
        left, right = dist(g[:-1], h), dist(g[1:], h)
        a.append(left)
        b.append(right)
        by_file[rec].append(0.5 if abs(left-right) <= EPS else float(left < right))
    file_mean = mean(mean(v) for v in by_file.values())
    return [float(score(a, b, 1)), file_mean, float(score(a, b, len(refs))),
            *(float(score(a, b, k)) if k <= len(a) else None for k in (2, 5, 10))]


def average(rows, col):
    days = defaultdict(lambda: defaultdict(list))
    for day, refday, rec, size, scores in rows:
        days[day][rec if col % 6 == 1 else None].append(scores[col])
    return round(100*mean(mean(mean(v) for v in files.values()) for files in days.values()), 6)


def report(area, items):
    groups = defaultdict(lambda: defaultdict(list))
    counts = Counter()
    for key, day, rec, line, gaps in items:
        if min(gaps) > 0:
            groups[key, day][len(gaps)+1].append((rec, line, gaps))
            counts[len(gaps)+1] += 1
    prior = {}
    rows = []
    for (key, day), calls in sorted(groups.items()):
        if key in prior:
            refday, refs = prior[key]
            for rec, line, gaps in calls[6]:
                scores = compare(gaps, refs, False) + compare(gaps, refs, True)
                rows.append((day, refday, rec, len(refs), scores))
                if "--details" in sys.argv:
                    print("case", area, line, day, refday, len(refs), *scores)
        if calls[5]:
            prior[key] = day, [(r, g) for r, _, g in calls[5]]
    print(area, "valid", counts, "abstained", counts[6]-len(rows))
    for m, col in [(1, 0), (2, 3), (5, 4), (10, 5)]:
        subset = [r for r in rows if r[3] >= m]
        print("budget, targets, dates, single/file/full/m and reversals", m,
              len(subset), len({r[0] for r in subset}),
              *(average(subset, i+j) for j in (0, 6) for i in (0, 1, 2, col)))
    for year in sorted({d.year for r in rows for d in r[:2]}):
        keep = [r for r in rows if year not in (r[0].year, r[1].year)]
        print(area, "omit", year, len(keep), average(keep, 0), average(keep, 1))


if __name__ == "__main__":
    dom, book, med_path = map(Path, sys.argv[1:4])
    report("DOM", dominica(dom, book))
    for region in ("HEL", "BAL"):
        report(region, med(med_path, region))
