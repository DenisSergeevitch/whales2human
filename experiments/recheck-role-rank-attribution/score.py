"""Audit fixed caller/form recording ranks under admissible missing-ID assignments."""

import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from statistics import mean, median
from xml.etree import ElementTree as ET
from zipfile import ZipFile

DIGEST = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
DAYS = (
    "2005-02-07", "2008-05-03", "2009-01-31", "2010-01-24",
    "2010-02-02", "2010-02-12", "2010-03-04",
)
EPOCH = date(1899, 12, 30)
SERIALS = {(date.fromisoformat(day) - EPOCH).days: day for day in DAYS}


def rows(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("unexpected S82R workbook digest")
    with ZipFile(path) as book:
        names = ET.fromstring(book.read("xl/workbook.xml")).findall(".//{*}sheet")
        if names[0].get("name") != "allcodas":
            raise ValueError("unexpected first sheet")
        strings = [
            "".join(item.itertext())
            for item in ET.fromstring(book.read("xl/sharedStrings.xml"))
        ]
        with book.open("xl/worksheets/sheet1.xml") as sheet:
            titles = None
            for _, row in ET.iterparse(sheet):
                if not row.tag.endswith("}row"):
                    continue
                cells = {}
                for cell in row:
                    value = cell.findtext("{*}v")
                    if value is not None:
                        column = cell.get("r").rstrip("0123456789")
                        cells[column] = strings[int(value)] if cell.get("t") == "s" else value
                row.clear()
                if titles is None:
                    titles = cells
                else:
                    yield {titles[col]: value for col, value in cells.items() if col in titles}


def integer(text):
    value = Decimal(text)
    if not value.is_finite() or value != value.to_integral_value():
        raise ValueError("nonintegral field")
    return int(value)


def read(path):
    groups = defaultdict(list)
    counts = {day: Counter() for day in DAYS}
    for row in rows(path):
        try:
            day = SERIALS.get(integer(row.get("Date") or "0"))
        except (ValueError, InvalidOperation):
            continue
        if day is None:
            continue
        panel = counts[day]
        try:
            key = integer(row.get("codaNUM2018") or "0")
        except (ValueError, InvalidOperation):
            panel["invalid_key"] += 1
            continue
        if not 1 <= key <= 4930:
            panel["off_key_panel"] += 1
            continue
        panel["in_key_panel"] += 1
        unit, rec = row.get("Unit"), row.get("REC")
        try:
            n = integer(row.get("nClicks") or "0")
        except (ValueError, InvalidOperation):
            n = 0
        if not unit or not rec or not 3 <= n <= 10:
            panel["bad_metadata_or_count"] += 1
            continue
        try:
            gaps = tuple(round(Decimal(row[f"ICI{i}"]) * 10**7) for i in range(1, n))
        except (KeyError, ValueError, InvalidOperation, OverflowError):
            panel["bad_gaps"] += 1
            continue
        if min(gaps) <= 0:
            panel["bad_gaps"] += 1
            continue
        raw_id = row.get("IDN", "")
        idn = int(raw_id) if raw_id.isdecimal() else None
        tokens = row.get("ELKI2name", "").split()
        label = tokens[-1] if tokens and tokens[-1].upper() != "NOISE" else None
        groups[day, gaps].append((unit, rec, key, idn, raw_id, label))
    keys = set()
    parent, known, unknown = defaultdict(list), defaultdict(list), defaultdict(list)
    for (day, gaps), records in groups.items():
        panel = counts[day]
        if len(records) > 1:
            panel["duplicate_vector"] += len(records)
            continue
        unit, rec, key, idn, raw_id, label = records[0]
        if key in keys:
            raise ValueError(f"duplicate surviving key {key}")
        keys.add(key)
        n = len(gaps) + 1
        span = sum(gaps)
        if idn:
            bits = tuple(2 * gap >= 3 * median(gaps[:i] + gaps[i+1:])
                         for i, gap in enumerate(gaps))
            parent[day, unit, rec, idn, (n, bits)].append((span, key))
        if label is None:
            panel["missing_or_noise_type"] += 1
        elif raw_id == "" or idn in (0, 9999):
            unknown[day, unit, rec, (n, label)].append((span, key))
            panel["unknown"] += 1
            if idn == 9999:
                panel["sentinel_9999"] += 1
        elif idn is not None:
            known[day, unit, rec, idn, (n, label)].append((span, key))
            panel["known"] += 1
        else:
            panel["other_id_label"] += 1
    return parent, known, unknown, counts


def roster(cells, distinct_counts):
    forms = defaultdict(set)
    files = defaultdict(set)
    for day, unit, rec, idn, form in cells:
        forms[day, unit, rec].add((idn, form))
        files[day, unit].add(rec)
    for (day, unit), recordings in sorted(files.items()):
        for left, right in combinations(sorted(recordings), 2):
            common = forms[day, unit, left] & forms[day, unit, right]
            for (a, one), (b, two) in combinations(sorted(common), 2):
                if a == b or one == two or (distinct_counts and one[0] == two[0]):
                    continue
                yield ((day, unit, left, a, one), (day, unit, right, a, one),
                       (day, unit, left, b, two), (day, unit, right, b, two))


def doubled_median(spans):
    values = sorted(spans)
    return values[(len(values) - 1)//2] + values[len(values)//2]


def differences(values):
    return values[0] - values[1], values[2] - values[3]


def pair_key(quartet):
    left, right = quartet[:2]
    return *left[:3], right[2]


def strict(values):
    first, second = differences(values)
    return int(first * second > 0)


def metrics(bucket):
    if not bucket:
        return None
    day_means = defaultdict(list)
    for key, scores in bucket.items():
        day_means[key[0]].append(mean(Fraction(score) for score in scores))
    return {
        "days": len(day_means), "pairs": len(bucket),
        "choices": sum(map(len, bucket.values())),
        "date": str(mean(mean(scores) for scores in day_means.values())),
        "pair": str(mean(score for scores in day_means.values() for score in scores)),
        "pooled": str(mean(Fraction(score) for scores in bucket.values() for score in scores)),
    }


def parent_summary(parent):
    scores = defaultdict(list)
    for quartet in roster(parent, False):
        p, q = differences([doubled_median(span for span, _ in parent[cell]) for cell in quartet])
        score = Fraction(1, 2) if p*q == 0 else int(p*q > 0)
        scores[pair_key(quartet)].extend((score, score))
    return metrics(scores)


def choices(known_rows, possible_rows, high):
    known_spans = [span for span, _ in known_rows]
    ordered = sorted(possible_rows, key=lambda row: ((-1 if high else 1)*row[0], row[1]))
    return [(doubled_median(known_spans + [span for span, _ in ordered[:k]]),
             tuple(sorted(key for _, key in ordered[:k]))) for k in range(len(ordered) + 1)]


def witness(left, right, positive, extrema):
    a = extrema[left][int(positive)]
    b = extrema[right][int(not positive)]
    valid = []
    for (i, (x, left_keys)), (j, (y, right_keys)) in product(enumerate(a), enumerate(b)):
        if (x - y) * (1 if positive else -1) > 0:
            assignment = tuple(sorted((key, left[3]) for key in left_keys + right_keys))
            valid.append((i + j, i, j, assignment))
    return min(valid)[-1] if valid else None


def analyze(known, unknown):
    base = {}
    extrema = {}
    candidate_keys = {}
    for cell, known_rows in known.items():
        day, unit, rec, _, form = cell
        candidates = unknown.get((day, unit, rec, form), ())
        candidate_keys[cell] = {key for _, key in candidates}
        extrema[cell] = [choices(known_rows, candidates, high) for high in (False, True)]
        base[cell] = extrema[cell][0][0][0]
    quartets = defaultdict(list)
    candidates_by_day = defaultdict(set)
    details = []
    for quartet in roster(known, True):
        p, q = differences([base[cell] for cell in quartet])
        bounds = []
        for left, right in (quartet[:2], quartet[2:]):
            lo = min(value for value, _ in extrema[left][0]) - max(value for value, _ in extrema[right][1])
            hi = max(value for value, _ in extrema[left][1]) - min(value for value, _ in extrema[right][0])
            bounds.append((lo, hi))
        x, y = bounds
        lower = int((x[0] > 0 and y[0] > 0) or (x[1] < 0 and y[1] < 0))
        upper = int((x[1] > 0 and y[1] > 0) or (x[0] < 0 and y[0] < 0))
        original = int(p*q > 0)
        maps = []
        if original:
            for left, right in (quartet[:2], quartet[2:]):
                allocation = witness(left, right, p < 0, extrema)
                if allocation is not None:
                    maps.append(allocation)
        day = quartet[0][0]
        candidates_by_day[day].update(maps)
        quartets[day].append((quartet, original, lower, upper, int(p*q == 0), maps))
        details.append({"quartet": quartet, "original_directions": (p, q),
                        "direction_bounds": bounds, "reversal_assignments": maps})

    unknown_by_key = {
        key: (day, unit, rec, form, span)
        for (day, unit, rec, form), vals in unknown.items() for span, key in vals
    }
    base_buckets, low_buckets, high_buckets, joint_buckets = (defaultdict(list) for _ in range(4))
    daily = {}
    for day, records in sorted(quartets.items()):
        winners = []
        for assignment in candidates_by_day[day] | {()}:
            if len(dict(assignment)) != len(assignment):
                continue
            additions = defaultdict(list)
            for key, idn in assignment:
                new_day, unit, rec, form, span = unknown_by_key[key]
                if new_day != day:
                    raise ValueError("assignment crossed a date")
                additions[new_day, unit, rec, idn, form].append(span)
            updated = base.copy()
            for cell, spans in additions.items():
                updated[cell] = doubled_median(spans + [span for span, _ in known[cell]])
            scores = defaultdict(list)
            for quartet, *_ in records:
                scores[pair_key(quartet)].append(strict([updated[cell] for cell in quartet]))
            weighted = mean(mean(Fraction(x) for x in pair) for pair in scores.values())
            winners.append((weighted, len(assignment), assignment, scores))
        _, _, assignment, joint = min(winners, key=lambda item: item[:3])
        joint_buckets.update(joint)
        for quartet, original, lower, upper, _, _ in records:
            pair = pair_key(quartet)
            for bucket, value in zip((base_buckets, low_buckets, high_buckets), (original, lower, upper)):
                bucket[pair].append(value)
        daily[day] = {
            "pairs": len(joint), "quartets": len(records), "ties": sum(row[4] for row in records),
            "agreements": sum(row[1] for row in records), "forced": sum(row[2] for row in records),
            "reversible": sum(bool(row[5]) for row in records),
            "minimum_additions": sorted(min(map(len, row[5])) for row in records if row[5]),
            "joint_additions": len(assignment),
            "eligible_unknown_rows": len(set().union(*(
                candidate_keys[cell] for quartet, *_ in records for cell in quartet
            ))),
            "quartets_with_candidates": sum(any(candidate_keys[cell] for cell in quartet)
                                             for quartet, *_ in records),
        }
        details.append({"date": day, "joint_assignment": assignment})
    all_buckets = dict(known=base_buckets, lower=low_buckets, upper=high_buckets, joint=joint_buckets)
    for day in daily:
        daily[day].update({
            name: metrics({pair: scores for pair, scores in bucket.items() if pair[0] == day})["date"]
            for name, bucket in all_buckets.items()
        })
    overall = {name: metrics(bucket) for name, bucket in all_buckets.items()}
    omitted = {
        day: {name: metrics({key: scores for key, scores in bucket.items() if key[0] != day})
              for name, bucket in all_buckets.items()}
        for day in DAYS
    }
    dominant = min(daily, key=lambda day: (-daily[day]["quartets"], day)) if daily else None
    return dict(daily=daily, overall=overall, omissions=omitted, dominant=dominant), details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    parent, known, unknown, counts = read(args.workbook)
    out, details = analyze(known, unknown)
    out["coverage"] = counts
    out["parent"] = parent_summary(parent)
    out["parent_without_9999"] = parent_summary({cell: vals for cell, vals in parent.items() if cell[3] != 9999})
    if args.cases:
        out["cases"] = details
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
