"""Recount the photo-ID agreement cases using openpyxl and direct date searches."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime, time, timedelta
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

from openpyxl import load_workbook


def selected_cells(filename, digest, fields):
    if sha256(Path(filename).read_bytes()).hexdigest() != digest:
        raise ValueError("Unexpected workbook SHA-256")
    workbook = load_workbook(filename, read_only=True, data_only=True)
    try:
        contents = workbook.worksheets[0].values
        header = next(contents)
        positions = [header.index(field) for field in fields]
        for row in contents:
            yield tuple(row[p] for p in positions)
    finally:
        workbook.close()


def name(value):
    text = "" if value is None else str(value).strip()
    return int(text) if text.isascii() and text.isdecimal() and int(text) > 0 else None


def to_date(value):
    if isinstance(value, datetime):
        return value.date() if value.time() == time() else None
    if isinstance(value, date):
        return value
    if value is not None:
        days = Decimal(str(value))
        if days == days.to_integral_value():
            return date(1899, 12, 30) + timedelta(days=int(days))
    return None


def to_seconds(value):
    if value is None or value == "":
        return None
    if isinstance(value, time):
        seconds = (value.hour * 3600 + value.minute * 60 + value.second
                   + Decimal(value.microsecond) / 1000000)
    else:
        seconds = Decimal(str(value)) * 86400
    if not 0 <= seconds < 86400:
        return None
    rounded = int(seconds.to_integral_value(rounding=ROUND_HALF_UP))
    return rounded if rounded < 86400 else None


def read_family(path):
    units = defaultdict(set)
    fingerprint = "8311bd2328b095054605a8bc30f3512b4fb5318d2ebbfd34bb4b7859f1908fd1"
    for identifier, unit in selected_cells(path, fingerprint, ("ID#", "Social Unit")):
        label = str(identifier).strip()
        if not unit or not str(unit).strip():
            continue
        if name(label) is not None:
            identities = [name(label)]
        elif "_" in label:
            numbers = re.findall(r"[0-9]+", label)
            identities = [name(n) for n in numbers] if list(map(len, numbers)) in (
                [4, 4], [4, 5], [5, 4], [5, 5]) else []
        else:
            identities = []
        for identity in filter(None, identities):
            units[identity].add(str(unit).strip())
    return {i: sorted(u)[0] for i, u in units.items() if len(u) == 1}


def observations(path, unit_by_whale):
    fingerprint = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
    fields = ("Date", "Organization", "IDN", "Class", "Cluster", "TrueTime")
    rows_by_date = defaultdict(list)
    organizations = defaultdict(set)
    for value, agency, whale, cls, cluster, value_time in selected_cells(path, fingerprint, fields):
        when = to_date(value)
        if when is None:
            continue
        org = str(agency).strip() if agency is not None else ""
        if org:
            organizations[when].add(org)
        rows_by_date[when].append((name(whale), str(cls or "").strip().upper()[:1],
                                   "" if cluster is None else str(cluster).strip(),
                                   value_time))
    visits = {}
    year_history = defaultdict(list)
    for day, rows in sorted(rows_by_date.items()):
        allowed = "DAL" if 2005 <= day.year <= 2012 else "AU" if 2014 <= day.year <= 2016 else ""
        if organizations[day] != {allowed}:
            continue
        grouped = defaultdict(list)
        times = defaultdict(set)
        for whale, cls, cluster, value in rows:
            if whale is not None:
                year_history[day.year, whale].append(cls)
            stamp = to_seconds(value) if cluster else None
            if stamp is not None:
                grouped[cluster].append((stamp, whale))
                if whale in unit_by_whale:
                    times[whale].add(stamp)
        memberships = defaultdict(set)
        for label, records in grouped.items():
            start = None
            segment = 0
            for stamp, whale in sorted(records, key=lambda row: row[0]):
                if start is not None and stamp > start + 7200:
                    segment += 1
                if whale in unit_by_whale:
                    memberships[whale].add((label, segment))
                start = stamp
        adults = set()
        for whale in memberships:
            samples = year_history[day.year, whale]
            if (2 * samples.count("C") <= len(samples)
                    and 2 * samples.count("M") <= len(samples)):
                adults.add(whale)
        visits[day] = (allowed, memberships, adults, times)
    return visits


def together(memberships, x, y):
    return bool(memberships[x] & memberships[y])


def window(times, trio):
    return any(all(any(start <= t <= start + 3600 for t in times[x]) for x in trio)
               for whale in trio for start in times[whale])


def recount(visits, units):
    dates_by_whale = defaultdict(set)
    for day, (_, members, _, _) in visits.items():
        for whale in members:
            dates_by_whale[whale].add(day)
    results = []
    for day, (team, members, adults, times) in visits.items():
        for focal in sorted(adults):
            unit = units[focal]
            candidates = {i for i in adults if i != focal and units[i] == unit}
            near = {i for i in candidates if together(members, focal, i)}
            for recent in sorted(near):
                for alternative in sorted(candidates - near):
                    trio = (focal, recent, alternative)
                    common = set.intersection(*(dates_by_whale[i] for i in trio))
                    prior = [visits[d][1] for d in common if d < day
                             and visits[d][0] == team and set(trio) <= visits[d][2]]
                    if len(prior) < 3:
                        continue
                    old_alt = sum(together(m, focal, alternative) for m in prior)
                    old_recent = sum(together(m, focal, recent) for m in prior)
                    if old_alt <= old_recent:
                        continue
                    upcoming = [d for d in common if 1 <= (d - day).days <= 14
                                and visits[d][0] == team]
                    if not upcoming:
                        continue
                    followup = min(upcoming)
                    _, follow_members, _, follow_times = visits[followup]
                    same_roster = ({i for i in members if units[i] == unit}
                                   == {i for i in follow_members if units[i] == unit})
                    results.append((
                        day, followup, unit, focal, alternative, recent, len(prior), old_alt,
                        old_recent, int(together(follow_members, focal, alternative)),
                        int(together(follow_members, focal, recent)), same_roster,
                        window(times, trio) and window(follow_times, trio),
                    ))
    return sorted(results)


def summary(cases):
    categories = Counter((row[9], row[10]) for row in cases)
    days = Counter(row[0] for row in cases)
    hit = [sum(Fraction(row[i], days[row[0]]) for row in cases) / len(days)
           for i in (9, 10)] if days else []
    return {
        "cases": len(cases), "index_dates": len(days),
        "return_dates": len({r[1] for r in cases}),
        "earlier_only": categories[1, 0], "latest_only": categories[0, 1],
        "both": categories[1, 1], "neither": categories[0, 0],
        "earlier_hit_share": float(hit[0]) if hit else None,
        "latest_hit_share": float(hit[1]) if hit else None,
        "difference": float(hit[0] - hit[1]) if hit else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photos")
    parser.add_argument("families")
    parser.add_argument("--compare-private-cases", type=Path)
    args = parser.parse_args()
    units = read_family(args.families)
    visits = observations(args.photos, units)
    checked = recount(visits, units)
    if args.compare_private_cases:
        with args.compare_private_cases.open(newline="", encoding="utf-8") as source:
            expected = [tuple(row) for row in list(csv.reader(source))[1:]]
        if [tuple(map(str, row)) for row in checked] != expected:
            raise ValueError("Independent case reconstruction disagrees")
    print(json.dumps({
        "eligible_source_dates": Counter(row[0] for row in visits.values()),
        "main": summary(checked),
        "same_unit_roster": summary([r for r in checked if r[11]]),
        "common_hour": summary([r for r in checked if r[12]]),
        "paired_case_file_checked": bool(args.compare_private_cases),
    }, indent=2))


if __name__ == "__main__":
    main()
