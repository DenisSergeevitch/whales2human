"""Independent S02 eligibility, matched dates and loss recount."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
import hashlib
from itertools import groupby
import json
from math import isclose
from pathlib import Path
from statistics import median

SHA256 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
BLANK = ("", "NA", "#N/A", "NaN")
CLANS = ("FP", "PALI", "PO", "REG", "RI", "SH", "SI")


def unpack(path, checked_repeats):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA256
    repertoire_years = defaultdict(set)
    seen, rows = set(), []
    counts = Counter(dict.fromkeys(("input", "date", "labels", "count", "intervals", "repeat", "valid", "singleton"), 0))
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        assert next(reader)[12:] == [f"ICI{i}" for i in range(1, 31)]
        for number, fields in enumerate(reader, 2):
            counts["input"] += 1
            clan, _, form, repertoire, area = [x.strip() for x in fields[:5]]
            year, raw_date = fields[5:7]
            try:
                date = datetime.strptime(raw_date, "%Y-%m-%d").date()
                consistent = date.isoformat() == raw_date and date.year == int(year)
            except ValueError:
                consistent = False
            if not consistent:
                counts["date"] += 1
                continue
            if repertoire not in BLANK:
                repertoire_years[date.year].add(repertoire)
            if clan not in CLANS or any(x in BLANK for x in (form, repertoire, area)):
                counts["labels"] += 1
                continue
            try:
                n = int(fields[10])
            except ValueError:
                n = 0
            if not 3 <= n <= 10:
                counts["count"] += 1
                continue
            try:
                gaps = tuple(Decimal(x) for x in fields[12:11 + n])
                remaining = fields[11 + n:]
                usable = all(x.is_finite() and x > 0 for x in gaps)
                usable &= all(x.strip() in BLANK or Decimal(x) == 0 for x in remaining)
            except InvalidOperation:
                usable = False
            if not usable or len(gaps) != n - 1:
                counts["intervals"] += 1
                continue
            duplicate = date, tuple(map(float, gaps))
            if checked_repeats and duplicate in seen:
                counts["repeat"] += 1
                continue
            seen.add(duplicate)
            rows.append(((raw_date, area, clan, n, form), number, repertoire, (sum(gaps) / (n - 1)).ln()))
            counts["valid"] += 1
    return repertoire_years, rows, counts


def verify(source, audit, retain_repeats):
    repertoires, raw, counts = unpack(source, not retain_repeats)
    cells = {}
    for key, items in groupby(sorted(raw), key=lambda x: x[0]):
        calls = list(items)
        if len(calls) == 1:
            counts["singleton"] += 1
            continue
        cells[key] = (tuple(item[1] for item in calls), {item[2] for item in calls},
                      median(item[3] for item in calls))
    assert counts == audit["counts"]
    assert {tuple(key): tuple(rows) for key, rows in audit["cells"]} == {
        key: item[0] for key, item in cells.items()
    }
    logged = {tuple(row["key"]): row for row in audit["rows"]}
    by_form = defaultdict(list)
    for key in cells:
        by_form[key[3:]].append(key)
    day_sums, coverage, max_residual = defaultdict(list), set(), 0.0
    for target, (lines, _, observed) in cells.items():
        day, area, clan, n, form = target
        year = int(day[:4])
        target_day = datetime.strptime(day[5:] + "-2000", "%m-%d-%Y").timetuple().tm_yday
        pools = defaultdict(list)
        for entry in by_form[n, form]:
            d, a, c, *_ = entry
            y = int(d[:4])
            if y == year or d in (f"{year - 1}-12-31", f"{year + 1}-01-01"):
                continue
            if any(grp in repertoires[year] for grp in cells[entry][1]):
                continue
            match = (c == clan, a == area)
            if match in ((True, False), (False, True)):
                pools[y, match[0]].append(entry)
        paired = sorted(y for y, matched in pools if matched and (y, False) in pools)
        if not paired:
            continue

        def rank(entry):
            donor_day = datetime.strptime(entry[0][5:] + "-2000", "%m-%d-%Y").timetuple().tm_yday
            return abs(target_day - donor_day), entry[:3]

        choices = [[sorted(pools[y, matched], key=rank)[0] for y in paired] for matched in (True, False)]
        assert choices == [list(map(tuple, donors)) for donors in logged[target]["donors"]], target
        predictions = [sum(cells[key][2] for key in arm) / len(arm) for arm in choices]
        predictions.append(sum(predictions) / 2)
        assert lines == tuple(logged[target]["lines"])
        recorded = logged[target]
        values = [observed, *predictions]
        reference = [recorded["observed"], *recorded["forecast"]]
        delta = max(abs(float(x) - y) for x, y in zip(values, reference))
        max_residual = max(max_residual, delta)
        assert delta <= 5e-15, target
        coverage.add(target)
        day_sums[day].append(tuple(abs(x - observed) for x in predictions))
    assert coverage == logged.keys()
    recounted = date_means(day_sums)
    check_by_day = defaultdict(list)
    for row in logged.values():
        check_by_day[row["key"][0]].append([abs(x - row["observed"]) for x in row["forecast"]])
    recorded = date_means(check_by_day)
    assert all(isclose(a, b, abs_tol=5e-15, rel_tol=0) for a, b in zip(recounted, recorded))
    print(f"Matched {len(cells)} cells, {len(coverage)} scored targets, {len(day_sums)} dates; "
          f"max tempo or forecast difference {max_residual:.3g}")
    print("Independently recounted date MAEs:", *(f"{value:.9f}" for value in recounted))


def date_means(by_day):
    daily = [[sum(column) / len(day) for column in zip(*day)] for day in by_day.values()]
    return [float(sum(column) / len(daily)) for column in zip(*daily)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("audit", type=Path)
    parser.add_argument("--retain-repeats", action="store_true")
    args = parser.parse_args()
    verify(args.source, json.loads(args.audit.read_text(encoding="utf-8")), args.retain_repeats)


if __name__ == "__main__":
    main()
