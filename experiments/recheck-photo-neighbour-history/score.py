"""Score the frozen photo-ID disagreement test. See plan.md."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile


PHOTO_HASH = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
FAMILY_HASH = "8311bd2328b095054605a8bc30f3512b4fb5318d2ebbfd34bb4b7859f1908fd1"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
EPOCH = date(1899, 12, 30)


def worksheet(path, expected, columns):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected:
        raise ValueError("Unexpected workbook SHA-256")
    with ZipFile(path) as archive:
        strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            strings = ["".join(node.text or "" for node in item.iter(NS + "t")) for item in root]
        with archive.open("xl/worksheets/sheet1.xml") as source:
            indexes = None
            for _, row in ET.iterparse(source):
                if row.tag != NS + "row":
                    continue
                cells = {}
                for cell in row.findall(NS + "c"):
                    index = re.match(r"[A-Z]+", cell.attrib["r"]).group()
                    if indexes is not None and index not in indexes:
                        continue
                    raw = cell.findtext(NS + "v", "")
                    kind = cell.get("t")
                    if kind == "s":
                        raw = strings[int(raw)]
                    elif kind == "inlineStr":
                        raw = "".join(node.text or "" for node in cell.iter(NS + "t"))
                    cells[index] = raw.strip()
                if indexes is None:
                    indexes = {index: name for index, name in cells.items() if name in columns}
                    if set(indexes.values()) != set(columns):
                        raise ValueError("Missing required workbook columns")
                else:
                    yield {name: cells.get(index, "") for index, name in indexes.items()}
                row.clear()


def identity(text):
    return int(text) or None if re.fullmatch(r"[0-9]+", text) else None


def families(path):
    assignments = defaultdict(set)
    for row in worksheet(path, FAMILY_HASH, ("ID#", "Social Unit")):
        label, unit = row["ID#"], row["Social Unit"]
        if not unit:
            continue
        ids = re.findall(r"[0-9]+", label)
        if identity(label):
            assignments[int(label)].add(unit)
        elif "_" in label and len(ids) == 2 and all(4 <= len(i) <= 5 for i in ids):
            for i in ids:
                if identity(i):
                    assignments[int(i)].add(unit)
    return {i: next(iter(units)) for i, units in assignments.items() if len(units) == 1}


def campaign(day, organizations):
    if 2005 <= day.year <= 2012 and organizations == {"DAL"}:
        return "DAL"
    if 2014 <= day.year <= 2016 and organizations == {"AU"}:
        return "AU"
    return None


def second(text):
    if not text:
        return None
    offset = Decimal(text)
    if not 0 <= offset < 1:
        return None
    rounded = int((offset * 86400).to_integral_value(rounding=ROUND_HALF_UP))
    return rounded if rounded < 86400 else None


def photo_days(path, unit_of):
    raw_days = defaultdict(list)
    fields = ("Date", "TrueTime", "Cluster", "Organization", "Class", "IDN")
    for row in worksheet(path, PHOTO_HASH, fields):
        if not row["Date"]:
            continue
        serial = Decimal(row["Date"])
        if serial != serial.to_integral_value():
            continue
        day = EPOCH + timedelta(days=int(serial))
        raw_days[day].append(row)

    class_tally = defaultdict(Counter)
    data = {}
    for day, rows in sorted(raw_days.items()):
        team = campaign(day, {r["Organization"] for r in rows if r["Organization"]})
        if not team:
            continue
        timed_clusters = defaultdict(list)
        times = defaultdict(list)
        for row in rows:
            name = identity(row["IDN"])
            if name is not None:
                class_tally[day.year, name][row["Class"].upper()[:1]] += 1
            if not row["Cluster"]:
                continue
            when = second(row["TrueTime"])
            if when is None:
                continue
            timed_clusters[row["Cluster"]].append((when, name))
            if name in unit_of:
                times[name].append(when)
        pairs = set()
        for cluster in timed_clusters.values():
            last = None
            names = set()
            for when, name in sorted(cluster, key=lambda row: row[0]):
                if last is not None and when - last > 7200:
                    pairs.update(combinations(sorted(names), 2))
                    names = set()
                if name in unit_of:
                    names.add(name)
                last = when
            pairs.update(combinations(sorted(names), 2))
        rosters = defaultdict(set)
        qualified = defaultdict(set)
        for name in times:
            unit = unit_of[name]
            rosters[unit].add(name)
            tally = class_tally[day.year, name]
            if 2 * max(tally["C"], tally["M"]) <= sum(tally.values()):
                qualified[unit].add(name)
        data[day] = (team, rosters, qualified, pairs, times)
    return data


def link(pairs, a, b):
    return tuple(sorted((a, b))) in pairs


def same_hour(times, trio):
    merged = sorted((when, whale) for whale in trio for when in times[whale])
    left = 0
    present = Counter()
    for when, whale in merged:
        present[whale] += 1
        while when - merged[left][0] > 3600:
            other = merged[left][1]
            present[other] -= 1
            if not present[other]:
                del present[other]
            left += 1
        if len(present) == 3:
            return True
    return False


def forecast(days):
    listed, adults = defaultdict(list), defaultdict(list)
    for day, (team, rosters, qualified, _, _) in days.items():
        for unit, roster in rosters.items():
            for trio in combinations(sorted(roster), 3):
                listed[team, unit, trio].append(day)
            for trio in combinations(sorted(qualified[unit]), 3):
                adults[team, unit, trio].append(day)

    counts = Counter()
    cases = []
    for (team, unit, trio), prior_days in adults.items():
        history = Counter()
        dates = listed[team, unit, trio]
        for idx, day in enumerate(prior_days):
            _, roster, _, current, times = days[day]
            for focal in trio:
                c1, c2 = (i for i in trio if i != focal)
                k1, k2 = link(current, focal, c1), link(current, focal, c2)
                counts["qualified_trio_focals"] += 1
                if k1 == k2:
                    counts["latest_choice_unavailable"] += 1
                    continue
                counts["latest_choice_available"] += 1
                latest, earlier = (c1, c2) if k1 else (c2, c1)
                if idx < 3:
                    counts["fewer_than_three_history_dates"] += 1
                    continue
                h_latest = history[tuple(sorted((focal, latest)))]
                h_earlier = history[tuple(sorted((focal, earlier)))]
                if h_latest == h_earlier:
                    counts["history_tie"] += 1
                    continue
                if h_latest > h_earlier:
                    counts["rules_agree"] += 1
                    continue
                counts["rules_disagree"] += 1
                position = bisect_right(dates, day)
                if position == len(dates) or (dates[position] - day).days > 14:
                    counts["no_return_within_fourteen_days"] += 1
                    continue
                followup = dates[position]
                _, later_roster, _, later, later_times = days[followup]
                cases.append((
                    day, followup, unit, focal, earlier, latest, idx, h_earlier, h_latest,
                    int(link(later, focal, earlier)), int(link(later, focal, latest)),
                    roster[unit] == later_roster[unit],
                    same_hour(times, trio) and same_hour(later_times, trio),
                ))
            history.update(pair for pair in combinations(trio, 2) if pair in current)
    return counts, sorted(cases)


def rates(cases):
    per_date = Counter(row[0] for row in cases)
    earlier, latest = (sum(row[i] / per_date[row[0]] for row in cases) / len(per_date)
                       for i in (9, 10)) if cases else (None, None)
    outcomes = Counter((r[9], r[10]) for r in cases)
    return {
        "cases": len(cases),
        "index_dates": len(per_date),
        "return_dates": len({r[1] for r in cases}),
        "units": len({r[2] for r in cases}),
        "seasons": len({r[0].year for r in cases}),
        "earlier_only": outcomes[1, 0],
        "latest_only": outcomes[0, 1],
        "both": outcomes[1, 1],
        "neither": outcomes[0, 0],
        "earlier_hit_share": earlier,
        "latest_hit_share": latest,
        "difference": None if earlier is None else earlier - latest,
    }


def percentile(ordered, fraction):
    position = fraction * (len(ordered) - 1)
    left = int(position)
    return ordered[left] + (position - left) * (ordered[left + 1] - ordered[left])


def uncertainty(cases, group_key):
    per_date = Counter(row[0] for row in cases)
    totals = defaultdict(float)
    weights = defaultdict(float)
    for row in cases:
        group = group_key(row)
        weight = 1 / per_date[row[0]]
        totals[group] += (row[9] - row[10]) * weight
        weights[group] += weight
    groups = sorted(weights)
    if not groups:
        return {"interval": None, "leave_one_out": {}}
    rng = random.Random(26)
    draws = []
    for _ in range(10000):
        sample = rng.choices(groups, k=len(groups))
        draws.append(sum(totals[g] for g in sample) / sum(weights[g] for g in sample))
    draws.sort()
    biggest = max(groups, key=weights.get)
    return {
        "interval": [percentile(draws, p) for p in (.025, .975)],
        "largest_group": biggest,
        "leave_one_out": {g: rates([r for r in cases if group_key(r) != g])["difference"]
                          for g in groups},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photos")
    parser.add_argument("families")
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    days = photo_days(args.photos, families(args.families))
    counts, cases = forecast(days)
    total = rates(cases)
    unit = uncertainty(cases, lambda r: r[2])
    season = uncertainty(cases, lambda r: r[0].year)
    interval = None
    reading = "unresolved"
    if cases:
        interval = [min(unit["interval"][0], season["interval"][0]),
                    max(unit["interval"][1], season["interval"][1])]
        if total["index_dates"] >= 12 and total["units"] >= 4 and total["seasons"] >= 4:
            if interval[0] > 0:
                reading = "earlier history"
            elif interval[1] < 0:
                reading = "latest neighbour"
    print(json.dumps({
        "eligible_source_dates": Counter(d[0] for d in days.values()),
        "coverage": counts,
        "main": total,
        "same_unit_roster": rates([r for r in cases if r[11]]),
        "common_hour": rates([r for r in cases if r[12]]),
        "unit": unit, "season": season, "interval": interval, "reading": reading,
    }, indent=2))
    if args.private_cases is not None:
        with args.private_cases.open("w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            writer.writerow(("index", "return", "unit", "focal", "earlier", "latest",
                             "history_dates", "earlier_history_hits", "latest_history_hits",
                             "earlier_hit", "latest_hit", "same_roster", "common_hour"))
            writer.writerows(cases)


if __name__ == "__main__":
    main()
