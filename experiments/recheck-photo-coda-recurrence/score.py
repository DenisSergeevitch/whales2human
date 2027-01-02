"""Audit coverage for the registered Dominica photo-ID comparison."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path

import openpyxl


DIGESTS = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f",
    "705d73a1af8801c5d916b5f822e1d307fc2b8b52cc15e8ba292feaabf9e54103",
)
PRIOR_WINDOW = timedelta(days=365)
CODA_WINDOW = timedelta(days=89)


def positive(cell):
    try:
        value = int(cell)
        return value if value > 0 and (str(cell).strip().isdecimal() or cell == value) else None
    except (ValueError, TypeError, OverflowError):
        return None


def book_rows(path):
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        rows = book.worksheets[0].values
        names = next(rows)
        for row in rows:
            yield dict(zip(names, row))
    finally:
        book.close()


def photo_inputs(photos, units, report):
    by_id = defaultdict(set)
    for row in book_rows(units):
        ident = positive(row["Individual"])
        group = str(row["Social Unit"] or "").strip()
        if ident and group:
            by_id[ident].add(group)
    mapping = {ident: next(iter(groups)) for ident, groups in by_id.items() if len(groups) == 1}
    report["conflicting_unit_ids"] = sum(len(groups) > 1 for groups in by_id.values())
    seen = set()
    data = defaultdict(lambda: defaultdict(Counter))
    for row in book_rows(photos):
        try:
            day = date(row["Year"], row["Month"], row["Day"])
        except (TypeError, ValueError):
            report["photo_bad_date"] += 1
            continue
        stamp = row["DateTime"]
        ident, encounter = positive(row["IDN"]), positive(row["Encounter"])
        label = str(row["Class"] or "").strip().casefold()
        if not isinstance(stamp, datetime) or stamp.date() != day:
            report["photo_bad_timestamp"] += 1
        elif ident is None or encounter is None or label == "m":
            report["photo_bad_id_encounter_or_class"] += 1
        elif (event := (day, encounter, ident, stamp)) in seen:
            report["photo_duplicate"] += 1
        else:
            seen.add(event)
            data[day][ident][encounter] += 1
            report["photo_kept"] += 1
    return data, mapping


def coda_inputs(path, mapping, report):
    units = set(mapping.values())
    by_cell = defaultdict(Counter)
    label_days = defaultdict(lambda: defaultdict(set))
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key = int(row["codaNUM2018"])
            if not 1 <= key <= 4930:
                continue
            day = datetime.strptime(row["Date"].strip().replace("-", "/"), "%d/%m/%Y").date()
            group = row["Unit"].strip()
            if not 2005 <= day.year <= 2012 or group not in units:
                report["coda_bad_date_or_unit"] += 1
                continue
            try:
                count = int(row["nClicks"])
                label = row["CodaType"].strip().casefold()
                gaps = tuple(Decimal(row[f"ICI{k}"]) for k in range(1, count)) if 2 <= count <= 10 else ()
                if not label or label == "noise" or not gaps or any(not v.is_finite() or v <= 0 for v in gaps):
                    raise ValueError
            except (ValueError, InvalidOperation):
                report["coda_bad_type_click_count_or_gaps"] += 1
                continue
            raw_id = row["IDN"].strip()
            physical = (day, group, raw_id, count, gaps)
            if physical in seen:
                report["coda_duplicate"] += 1
                continue
            seen.add(physical)
            ident = positive(raw_id)
            if ident is not None:
                label_days[ident][group].add(day)
            names = by_cell[day, group]
            names[ident if mapping.get(ident) == group else None] += 1
            report["coda_kept"] += 1
    return by_cell, label_days


def earlier_unit(ident, group, anchor, labels):
    return {
        label for label, days in labels.get(ident, {}).items()
        if any(day < anchor for day in days)
    } == {group}


def candidates(photos, mapping, codas, labels, strict):
    photo_days = sorted(photos)
    rosters = []
    excluded = []
    cases = {}
    counts = Counter()
    photo_history = defaultdict(list)
    for day in photo_days:
        for ident in photos[day]:
            photo_history[ident].append(day)
    members = defaultdict(list)
    for ident, group in mapping.items():
        members[group].append(ident)
    for anchor, group in sorted(codas):
        if anchor not in photos:
            counts["anchor_no_photos"] += 1
            rosters.append({"anchor": str(anchor), "unit": group, "reason": "anchor_no_photos"})
            continue
        counts["anchor_unit_dates"] += 1
        unit_members = [
            ident for ident in members[group]
            if not strict or earlier_unit(ident, group, anchor, labels)
        ]
        histories = {
            ident: [day for day in photo_history[ident] if anchor - PRIOR_WINDOW <= day < anchor]
            for ident in unit_members
        }
        prior = sorted(
            (ident for ident in unit_members if histories[ident]),
            key=lambda ident: (-len(histories[ident]), ident),
        )
        witnesses = prior[:2]
        roster = [ident for ident in unit_members if ident in photos[anchor] and ident not in witnesses]
        anchor_log = {"anchor": str(anchor), "unit": group, "witnesses": witnesses, "roster": sorted(roster)}
        rosters.append(anchor_log)
        if len(witnesses) != 2 or not roster:
            reason = "too_few_witnesses" if len(witnesses) != 2 else "empty_roster"
            counts[reason] += 1
            anchor_log["reason"] = reason
            continue
        left, right = witnesses
        anchor_encounters = {encounter for encounters in photos[anchor].values() for encounter in encounters}
        for end in photo_days:
            if end.year != anchor.year or not 7 <= (end - anchor).days <= 45:
                continue
            left_rows = photos[end].get(left, {})
            right_rows = photos[end].get(right, {})
            shared = set(left_rows) & set(right_rows)
            if shared & anchor_encounters:
                counts["shared_outing_dates_skipped"] += 1
                continue
            if shared:
                break
        else:
            counts["no_covered_photo_day"] += 1
            excluded.extend(
                {"anchor": str(anchor), "unit": group, "id": ident, "reason": "no_covered_photo_day"}
                for ident in roster
            )
            anchor_log["reason"] = "no_covered_photo_day"
            continue
        counts["anchored_unit_with_followup"] += 1
        anchor_log["end"] = str(end)
        acoustic = {
            day: names for (day, unit), names in codas.items()
            if unit == group and anchor - CODA_WINDOW <= day <= anchor
        }
        for ident in sorted(roster):
            location = (ident, end)
            if location in cases:
                counts["duplicate_id_target"] += 1
                excluded.append({"anchor": str(anchor), "end": str(end), "unit": group, "id": ident, "reason": "duplicate_id_target"})
                continue
            named_days = [day for day, names in acoustic.items() if names[ident]]
            cases[location] = {
                "id": ident, "anchor": anchor, "end": end, "unit": group,
                "seen": int(ident in photos[end]), "named": bool(named_days),
                "fraction": len(named_days) / len(acoustic),
            }
    return list(cases.values()), dict(counts), rosters, excluded


def coverage(cases):
    by_year = defaultdict(list)
    for case in cases:
        by_year[case["end"].year].append(case)
    scored = []
    prior = set()
    for year, rows in sorted(by_year.items()):
        if prior == {0, 1}:
            scored.extend(rows)
        prior.update(row["seen"] for row in rows)
    by_day = defaultdict(set)
    for row in scored:
        by_day[row["end"]].add(row["seen"])
    support = {
        "cases": len(cases), "positives": sum(row["seen"] for row in cases),
        "anchor_dates": len({row["anchor"] for row in cases}),
        "end_dates": len({row["end"] for row in cases}),
        "evaluable_cases": len(scored), "evaluable_positives": sum(row["seen"] for row in scored),
        "evaluable_dates": len(by_day), "mixed_dates": sum(len(values) == 2 for values in by_day.values()),
        "evaluable_units": len({row["unit"] for row in scored}),
        "by_year": {
            year: {"cases": len(rows), "positive": sum(row["seen"] for row in rows),
                   "dates": len({row["end"] for row in rows})}
            for year, rows in sorted(by_year.items())
        },
    }
    return support


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("codas", "photos", "units"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    for path, expected in zip((args.codas, args.photos, args.units), DIGESTS):
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected SHA-256 for {path.name}")
    counts = Counter()
    photos, mapping = photo_inputs(args.photos, args.units, counts)
    codas, labels = coda_inputs(args.codas, mapping, counts)
    report = {"inputs": dict(counts)}
    detail = {}
    for name, strict in (("registered", False), ("earlier_membership", True)):
        rows, flow, roster, excluded = candidates(photos, mapping, codas, labels, strict)
        report[name] = {"flow": flow}
        detail[name] = {"anchors": roster, "excluded": excluded}
        for panel, picked in (("primary", [case for case in rows if case["named"]]), ("wider", rows)):
            support = coverage(picked)
            if support["mixed_dates"] >= 20 and support["evaluable_units"] >= 2:
                raise RuntimeError("Coverage gate cleared. This replay only audits the registered gate.")
            comparison = {"verdict": "untested_at_coverage_gate"}
            report[name][panel] = {"coverage": support, "comparison": comparison}
            detail[name][panel] = picked
    print(json.dumps(report, indent=2, sort_keys=True))
    if args.cases:
        args.cases.write_text(json.dumps(detail, indent=2, default=str) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
