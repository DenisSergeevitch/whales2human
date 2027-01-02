"""Independent workbook, quartet, and completion recount for the S82R audit."""

from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from statistics import mean, median
import sys

from openpyxl import load_workbook

DIGEST = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
DATES = (
    "2005-02-07", "2008-05-03", "2009-01-31", "2010-01-24",
    "2010-02-02", "2010-02-12", "2010-03-04",
)


def inventory(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("unexpected workbook digest")
    wb = load_workbook(path, read_only=True, data_only=True)
    vectors = defaultdict(list)
    coverage = {day: Counter() for day in DATES}
    try:
        stream = wb["allcodas"].values
        columns = next(stream)
        for cells in stream:
            row = dict(zip(columns, cells))
            serial = row["Date"]
            if isinstance(serial, datetime) and serial.time() == time():
                day = serial.date().isoformat()
            elif isinstance(serial, (int, float)) and serial == int(serial):
                day = (date(1899, 12, 30) + timedelta(days=serial)).isoformat()
            else:
                continue
            if day not in coverage:
                continue
            tally = coverage[day]
            key = row["codaNUM2018"]
            if not isinstance(key, (int, float)) or key != int(key):
                tally["invalid_key"] += 1
                continue
            if not 1 <= key <= 4930:
                tally["off_key_panel"] += 1
                continue
            tally["in_key_panel"] += 1
            n = row["nClicks"]
            if not row["Unit"] or not row["REC"] or not isinstance(n, int) or not 3 <= n <= 10:
                tally["bad_metadata_or_count"] += 1
                continue
            try:
                gaps = tuple(round(Fraction(str(row[f"ICI{i}"])) * 10**7) for i in range(1, n))
            except (ValueError, OverflowError):
                tally["bad_gaps"] += 1
                continue
            if not all(gap > 0 for gap in gaps):
                tally["bad_gaps"] += 1
                continue
            vectors[day, gaps].append(row)
    finally:
        wb.close()
    relative = defaultdict(dict)
    fixed = defaultdict(dict)
    missing = defaultdict(dict)
    seen = set()
    for (day, gaps), records in vectors.items():
        tally = coverage[day]
        if len(records) != 1:
            tally["duplicate_vector"] += len(records)
            continue
        row = records[0]
        key = row["codaNUM2018"]
        if key in seen:
            raise ValueError("repeated row key")
        seen.add(key)
        source = (day, row["Unit"], row["REC"])
        raw = "" if row["IDN"] is None else str(row["IDN"])
        idn = int(raw) if raw.isdecimal() else 0
        if idn > 0:
            pattern = tuple(Fraction(gap) >= Fraction(3, 2) * Fraction(median(gaps[:i] + gaps[i+1:]))
                            for i, gap in enumerate(gaps))
            relative[source, idn, (row["nClicks"], pattern)][key] = sum(gaps)
        labels = (row["ELKI2name"] or "").split()
        if not labels or labels[-1].upper() == "NOISE":
            tally["missing_or_noise_type"] += 1
            continue
        form = row["nClicks"], labels[-1]
        if not raw or (raw.isdecimal() and idn in (0, 9999)):
            missing[source, form][key] = sum(gaps)
            tally["unknown"] += 1
            if idn == 9999:
                tally["sentinel_9999"] += 1
        elif idn:
            fixed[source, idn, form][key] = sum(gaps)
            tally["known"] += 1
        else:
            tally["other_id_label"] += 1
    return relative, fixed, missing, coverage


def opportunities(cells, require_different_counts):
    by_form = defaultdict(list)
    for source, who, form in cells:
        by_form[source[:2], who, form].append(source)
    by_view = defaultdict(list)
    for (_, who, form), sources in by_form.items():
        for left, right in combinations(sorted(sources), 2):
            by_view[left, right].append((who, form))
    for (left, right), available in sorted(by_view.items()):
        for (one, fa), (two, fb) in combinations(sorted(available), 2):
            if one == two or fa == fb or (require_different_counts and fa[0] == fb[0]):
                continue
            yield (left, right), ((left, one, fa), (right, one, fa),
                                  (left, two, fb), (right, two, fb))


def middle(spans):
    return Fraction(median(list(spans))) * 2


def order_bounds(observed, optional, k, upper):
    observed = sorted(observed)
    optional = sorted(optional)
    grid = sorted(set(observed + optional))
    merged_n = len(observed) + k

    def at_least(index, rank):
        value = grid[index]
        base = bisect_right(observed, value)
        opt = bisect_right(optional, value)
        left = max(0, opt + k - len(optional)) if upper else min(k, opt)
        return base + left >= rank

    answer = 0
    for rank in ((merged_n + 1)//2, (merged_n + 2)//2):
        start, end = 0, len(grid) - 1
        while start < end:
            mid = (start + end)//2
            if at_least(mid, rank):
                end = mid
            else:
                start = mid + 1
        answer += grid[start]
    return answer


def measures(pairs):
    if not pairs:
        return None
    grouped = defaultdict(list)
    for view, values in pairs.items():
        grouped[view[0][0]].append(mean(Fraction(v) for v in values))
    return dict(days=len(grouped), pairs=len(pairs), choices=sum(map(len, pairs.values())),
                date=str(mean(map(mean, grouped.values()))),
                pair=str(mean(v for slots in grouped.values() for v in slots)),
                pooled=str(mean(Fraction(v) for slots in pairs.values() for v in slots)))


def parent(cells):
    votes = defaultdict(list)
    for view, (a, b, c, d) in opportunities(cells, False):
        product = ((middle(cells[a].values()) - middle(cells[b].values())) *
                   (middle(cells[c].values()) - middle(cells[d].values())))
        score = int(product > 0) if product else Fraction(1, 2)
        votes[view] += [score, score]
    return measures(votes)


def recount(fixed, missing):
    observed = {cell: middle(rows.values()) for cell, rows in fixed.items()}
    eligible = {cell: missing.get((source, form), {}) for cell in fixed for source, _, form in [cell]}
    order = {cell: [(order_bounds(fixed[cell].values(), pool.values(), k, False),
                     order_bounds(fixed[cell].values(), pool.values(), k, True))
                    for k in range(len(pool) + 1)] for cell, pool in eligible.items()}
    panels = defaultdict(list)
    maps = defaultdict(set)
    coverage = defaultdict(set)
    for view, cells in opportunities(fixed, True):
        a, b, c, d = cells
        p = observed[a] - observed[b]
        q = observed[c] - observed[d]
        can = []
        forced = []
        found = []
        for first, second, rank in ((a, b, p), (c, d, q)):
            possible = [(lo - hi2, hi - lo2, j, k)
                        for j, (lo, hi) in enumerate(order[first])
                        for k, (lo2, hi2) in enumerate(order[second])]
            floor = min(case[0] for case in possible)
            ceiling = max(case[1] for case in possible)
            can.append({sign for sign, flag in [(-1, floor < 0), (1, ceiling > 0)] if flag})
            forced.append(-1 if ceiling < 0 else 1 if floor > 0 else 0)
            if p*q <= 0:
                continue
            reversal = [(j + k, j, k) for lo, hi, j, k in possible
                        if (rank > 0 and lo < 0) or (rank < 0 and hi > 0)]
            if reversal:
                _, j, k = min(reversal)
                assignment = {}
                for cell, amount, sign in ((first, j, rank), (second, k, -rank)):
                    pool = eligible[cell]
                    keys = sorted(pool, key=lambda key: (pool[key] if sign > 0 else -pool[key], key))
                    for key in keys[:amount]:
                        if key in assignment:
                            raise AssertionError("a candidate was assigned twice")
                        assignment[key] = cell[1]
                found.append(tuple(sorted(assignment.items())))
        day = view[0][0]
        maps[day].update(found)
        choices = set().union(*(eligible[cell] for cell in cells))
        coverage[day].update(choices)
        panels[day].append((view, cells, int(p*q > 0), int(forced[0] == forced[1] != 0),
                            int(bool(can[0] & can[1])), int(p*q == 0), found, bool(choices)))

    pools = {key: (source, form, span) for (source, form), entries in missing.items()
             for key, span in entries.items()}
    tables = {name: defaultdict(list) for name in ("known", "lower", "upper", "joint")}
    daily = {}
    for day, panel in panels.items():
        attainable = []
        for allocation in maps[day] | {()}:
            assigned = dict(allocation)
            if len(assigned) != len(allocation):
                raise AssertionError("a candidate was assigned twice")
            changed = defaultdict(list)
            for key, who in assigned.items():
                source, form, span = pools[key]
                if source[0] != day:
                    raise AssertionError("a candidate crossed a date")
                changed[source, who, form].append(span)
            medians = observed | {cell: middle([*fixed[cell].values(), *new])
                                  for cell, new in changed.items()}
            votes = defaultdict(list)
            for view, (a, b, c, d), *_ in panel:
                votes[view].append(int((medians[a] - medians[b]) * (medians[c] - medians[d]) > 0))
            rank = mean(mean(Fraction(v) for v in values) for values in votes.values())
            attainable.append((rank, len(allocation), allocation, votes))
        _, count, _, chosen = min(attainable, key=lambda item: item[:3])
        tables["joint"].update(chosen)
        for view, _, k, lo, hi, *_ in panel:
            for name, vote in zip(("known", "lower", "upper"), (k, lo, hi)):
                tables[name][view].append(vote)
        daily[day] = {
            "pairs": len(chosen), "quartets": len(panel),
            "agreements": sum(record[2] for record in panel),
            "forced": sum(record[3] for record in panel),
            "ties": sum(record[5] for record in panel),
            "reversible": sum(bool(record[6]) for record in panel),
            "minimum_additions": sorted(min(map(len, record[6])) for record in panel if record[6]),
            "joint_additions": count, "eligible_unknown_rows": len(coverage[day]),
            "quartets_with_candidates": sum(record[7] for record in panel),
        }
        daily[day].update({
            name: measures({view: values for view, values in table.items() if view[0][0] == day})["date"]
            for name, table in tables.items()
        })
    return {
        "daily": daily, "overall": {name: measures(table) for name, table in tables.items()},
        "dominant": min(daily, key=lambda day: (-daily[day]["quartets"], day)) if daily else None,
        "omissions": {
            day: {name: measures({view: values for view, values in table.items() if view[0][0] != day})
                  for name, table in tables.items()} for day in DATES
        },
    }


def main():
    relative, fixed, missing, coverage = inventory(Path(sys.argv[1]))
    result = recount(fixed, missing)
    result["coverage"] = coverage
    result["parent"] = parent(relative)
    result["parent_without_9999"] = parent({cell: rows for cell, rows in relative.items() if cell[1] != 9999})
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
