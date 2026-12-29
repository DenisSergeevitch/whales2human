"""Independently rebuild the registered photo-ID risk sets and coverage gate."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from csv import DictReader
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
from json import dumps, loads
from pathlib import Path

from openpyxl import load_workbook


FILES = {
    "acoustic": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "sightings": "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f",
    "membership": "705d73a1af8801c5d916b5f822e1d307fc2b8b52cc15e8ba292feaabf9e54103",
}


def integer(value):
    if isinstance(value, str):
        token = value.strip()
        return int(token) if token.isdecimal() and int(token) > 0 else 0
    if isinstance(value, (int, float)) and value > 0 and value == int(value):
        return int(value)
    return 0


def sheet(path, columns):
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        workbook_rows = iter(workbook.worksheets[0].values)
        header = next(workbook_rows)
        positions = tuple(header.index(name) for name in columns.split("|"))
        for cells in workbook_rows:
            yield tuple(cells[i] for i in positions)
    finally:
        workbook.close()


def social_groups(path):
    memberships = defaultdict(set)
    for value, group in sheet(path, "Individual|Social Unit"):
        ident = integer(value)
        if ident and group and str(group).strip():
            memberships[ident].add(str(group).strip())
    return {ident: tuple(groups)[0] for ident, groups in memberships.items() if len(groups) == 1}


def photo_rosters(path):
    unique = set()
    for year, month, day, stamp, encounter, ident, kind in sheet(
        path, "Year|Month|Day|DateTime|Encounter|IDN|Class",
    ):
        if not isinstance(stamp, datetime) or not integer(ident) or not integer(encounter):
            continue
        if (str(kind).strip().upper() == "M"
            or (year, month, day) != (stamp.year, stamp.month, stamp.day)):
            continue
        unique.add((stamp.date().toordinal(), integer(encounter), integer(ident), stamp))
    daily = defaultdict(set)
    sightings = defaultdict(set)
    encounter_groups = defaultdict(set)
    for day, event, ident, _ in unique:
        daily[day].add(ident)
        sightings[ident].add(day)
        encounter_groups[day, event].add(ident)
    return daily, sightings, encounter_groups, len(unique)


def acoustic_rosters(path, groups):
    allowed = set(groups.values())
    signatures = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in DictReader(stream):
            if not 1 <= int(row["codaNUM2018"]) <= 4930:
                continue
            day, month, year = map(int, row["Date"].replace("-", "/").split("/"))
            unit = row["Unit"].strip()
            if unit not in allowed or year < 2005 or year > 2012:
                continue
            type_label = row["CodaType"].strip().lower()
            try:
                size = int(row["nClicks"])
                if size not in range(2, 11) or type_label in ("", "noise"):
                    continue
                intervals = tuple(Decimal(row[f"ICI{k}"]) for k in range(1, size))
            except (ValueError, InvalidOperation):
                continue
            if all(value.is_finite() and value > 0 for value in intervals):
                signatures.add((date(year, month, day).toordinal(), unit, row["IDN"].strip(), size, intervals))
    days = defaultdict(set)
    calls = defaultdict(set)
    all_labels = defaultdict(set)
    for day, unit, raw_id, _, _ in signatures:
        days[unit].add(day)
        ident = integer(raw_id)
        if ident:
            all_labels[ident].add((day, unit))
            if groups.get(ident) == unit:
                calls[ident].add(day)
    return days, calls, all_labels, len(signatures)


def cohort(groups, photos, sightings, encounters, unit_days, calls, all_labels, historical):
    anchors = []
    coverage = Counter()
    possible = []
    for unit, dates in unit_days.items():
        observed = [ident for ident, label in groups.items() if label == unit]
        for anchor in sorted(dates):
            if anchor not in photos:
                coverage["anchor_no_photos"] += 1
                anchors.append({"anchor": str(date.fromordinal(anchor)), "unit": unit, "reason": "anchor_no_photos"})
                continue
            coverage["anchor_unit_dates"] += 1
            unit_roster = {
                ident for ident in observed if not historical or
                {label for day, label in all_labels[ident] if day < anchor} == {unit}
            }
            previous = {
                ident: sum(anchor - 365 <= day < anchor for day in sightings[ident])
                for ident in unit_roster
            }
            witnesses = sorted(
                (ident for ident in previous if previous[ident]),
                key=lambda ident: (-previous[ident], ident),
            )[:2]
            roster = sorted((unit_roster & photos[anchor]) - set(witnesses))
            entry = {"anchor": str(date.fromordinal(anchor)), "unit": unit, "witnesses": witnesses, "roster": roster}
            anchors.append(entry)
            if len(witnesses) < 2 or not roster:
                reason = "too_few_witnesses" if len(witnesses) < 2 else "empty_roster"
                coverage[reason] += 1
                entry["reason"] = reason
                continue

            year = date.fromordinal(anchor).year
            anchor_events = {event for when, event in encounters if when == anchor}
            witness_pair = set(witnesses)
            follow = defaultdict(set)
            for (when, event), members in encounters.items():
                if anchor + 7 <= when <= anchor + 45 and date.fromordinal(when).year == year and witness_pair <= members:
                    follow[when].add(event)
            target = None
            for when, events in sorted(follow.items()):
                if events.isdisjoint(anchor_events):
                    target = when
                    break
                coverage["shared_outing_dates_skipped"] += 1
            if target is None:
                coverage["no_covered_photo_day"] += 1
                entry["reason"] = "no_covered_photo_day"
                continue
            coverage["anchored_unit_with_followup"] += 1
            entry["end"] = str(date.fromordinal(target))
            coda_days = {day for day in dates if anchor - 89 <= day <= anchor}
            for ident in roster:
                fraction = Fraction(len(coda_days & calls[ident]), len(coda_days))
                possible.append((ident, target, anchor, unit, ident in photos[target], fraction))
    unique = []
    for _, options in groupby(sorted(possible), key=lambda row: row[:2]):
        options = list(options)
        unique.append(options[0])
        coverage["duplicate_id_target"] += len(options) - 1
    return sorted(unique, key=lambda row: (row[2], row[3], row[0])), dict(coverage), anchors


def gate(rows):
    evaluated = []
    prior = set()
    breakdown = {}
    for year, cases in groupby(sorted(rows, key=lambda row: row[1]), key=lambda row: date.fromordinal(row[1]).year):
        cases = list(cases)
        if prior == {False, True}:
            evaluated.extend(cases)
        prior.update(row[4] for row in cases)
        breakdown[year] = {"cases": len(cases), "dates": len({row[1] for row in cases}),
                           "positive": sum(row[4] for row in cases)}
    targets = defaultdict(set)
    for row in evaluated:
        targets[row[1]].add(row[4])
    measures = {
        "cases": len(rows), "positives": sum(row[4] for row in rows),
        "anchor_dates": len({row[2] for row in rows}), "end_dates": len({row[1] for row in rows}),
        "evaluable_cases": len(evaluated), "evaluable_positives": sum(row[4] for row in evaluated),
        "evaluable_dates": len(targets), "mixed_dates": sum(len(values) == 2 for values in targets.values()),
        "evaluable_units": len({row[3] for row in evaluated}), "by_year": breakdown,
    }
    if measures["mixed_dates"] >= 20 and measures["evaluable_units"] >= 2:
        raise RuntimeError("Coverage gate cleared. This replay only audits the registered gate.")
    return measures


def verify_rows(rows, expected):
    tuples = {
        (case["id"], date.fromisoformat(case["end"]).toordinal(),
         date.fromisoformat(case["anchor"]).toordinal(), case["unit"],
         bool(case["seen"]), case["fraction"])
        for case in expected
    }
    independent = [(*row[:5], float(row[5])) for row in rows]
    if len(independent) != len(expected) or set(independent) != tuples:
        raise ValueError("Independent candidate reconstruction differs from the case list")


def main():
    cli = ArgumentParser(description=__doc__)
    for name in FILES:
        cli.add_argument(name, type=Path)
    cli.add_argument("--cases", type=Path, help="Compare to the scorer's private case file")
    args = cli.parse_args()
    for name, expected in FILES.items():
        path = getattr(args, name)
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected SHA-256 for {path.name}")
    groups = social_groups(args.membership)
    photos, sightings, encounters, photo_rows = photo_rosters(args.sightings)
    unit_days, calls, labels, coda_rows = acoustic_rosters(args.acoustic, groups)
    expected = loads(args.cases.read_text(encoding="utf-8")) if args.cases else None
    report = {"input_counts": {"coda_kept": coda_rows, "photo_kept": photo_rows}}
    for label, strict in (("registered", False), ("earlier_membership", True)):
        rows, counts, anchors = cohort(groups, photos, sightings, encounters, unit_days, calls, labels, strict)
        report[label] = {"flow": counts}
        if expected is not None:
            key = lambda row: (row["anchor"], row["unit"])
            if sorted(anchors, key=key) != sorted(expected[label]["anchors"], key=key):
                raise ValueError("Independent anchor and omission reconstruction differs")
        for name, cases in (("primary", [row for row in rows if row[5] > 0]), ("wider", rows)):
            if expected is not None:
                verify_rows(cases, expected[label][name])
            report[label][name] = gate(cases)
    report["matched_private_cases"] = expected is not None
    print(dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
