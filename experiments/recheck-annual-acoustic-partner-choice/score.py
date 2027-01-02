"""Coverage and forecast replay for T-3232."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime, time, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import hashlib
from itertools import combinations
import json
from pathlib import Path
from random import Random
import re
from statistics import mean

from openpyxl import load_workbook

PINS = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29",
    "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f",
)
ALIASES = dict(zip("4D 7D1 6i 7i 8i 9i 10i 6R 1+32".split(),
                   "1+3D 7D 61 7I 8I 9I 10I 62 1+31".split()))
UNITS = {"F", "J", "U"}
YEARS = range(2007, 2011)
EPOCH = date(1899, 12, 30)


def verify(paths):
    for path, checksum in zip(paths, PINS, strict=True):
        if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
            raise ValueError(f"Wrong input digest: {path.name}")


def sheet(path, name):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        if book.epoch.date() != EPOCH:
            raise ValueError("Expected 1900-style Excel dates")
        rows = book[name].values
        header = next(rows)
        yield from (dict(zip(header, row)) for row in rows)
    finally:
        book.close()


def number(value):
    try:
        n = Decimal(str(value))
    except InvalidOperation:
        return None
    return n if n.is_finite() else None


def positive_int(value):
    n = number(value)
    return int(n) if n is not None and n > 0 and n == int(n) else None


def excel_day(value, whole=False):
    if isinstance(value, datetime):
        return value.date() if not whole or value.time() == time() else None
    if isinstance(value, date):
        return value
    serial = number(value)
    if serial is None or (whole and serial != int(serial)):
        return None
    return EPOCH + timedelta(days=int(serial))


def second(value):
    if isinstance(value, time):
        return value.hour * 3600 + value.minute * 60 + value.second + (value.microsecond >= 500000)
    fraction = number(value)
    if fraction is None or not 0 <= fraction < 1:
        return None
    count = int((fraction * 86400).to_integral_value(rounding=ROUND_HALF_UP))
    return count if count < 86400 else None


def acoustic(catalogue, workbook):
    with catalogue.open(encoding="utf-8-sig", newline="") as source:
        historical = [row for row in csv.DictReader(source)
                      if 1 <= int(row["codaNUM2018"]) <= 4930]
    parent_counts = Counter()
    duplicates = Counter()
    for row in historical:
        row["day"] = datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y").date()
        row["n"] = positive_int(row["nClicks"])
        row["id"] = int(row["IDN"]) if re.fullmatch(r"[0-9]{4}", row["IDN"]) else None
        row["cell"] = row["Unit"], row["id"], row["day"]
        row["gaps"] = ()
        n = row["n"]
        if n and 2 <= n <= 10:
            gaps = tuple(number(row[f"ICI{i}"]) for i in range(1, n))
            if all(gap is not None and gap > 0 for gap in gaps):
                row["gaps"] = gaps
                duplicates[row["day"], gaps] += 1
        if row["Clan"] == "EC1" and "NOISE" not in row["CodaType"].upper() and row["id"] not in {None, 0, 9999}:
            parent_counts[row["cell"]] += 1
    by_year = defaultdict(set)
    for (unit, ident, day), count in parent_counts.items():
        if unit in UNITS and count >= 3:
            by_year[unit, day.year].add(ident)
    used = set()
    for unit, ident, day in parent_counts:
        cell = unit, ident, day
        if unit not in UNITS or parent_counts[cell] < 3:
            continue
        ids = by_year[unit, day.year]
        for (other_unit, year), others in by_year.items():
            if unit != other_unit:
                continue
            if ((year - day.year >= 2 and len(ids) >= 2 and ids & others)
                    or (day.year - year >= 2 and len(others) >= 2 and ident in others)):
                used.add(cell)
                break
    joined = defaultdict(list)
    for row in sheet(workbook, "allcodas"):
        key = positive_int(row["codaNUM2018"])
        if key and key <= 4930:
            joined[key].append(row)
    catalogue_keys = Counter(int(row["codaNUM2018"]) for row in historical)
    daily = defaultdict(Counter)
    tapes = defaultdict(Counter)
    misses = []
    for row in historical:
        label = row["CodaType"].strip()
        if row["cell"] not in used or row["Clan"] != "EC1" or row["n"] != 5 or not label or "NOISE" in label.upper():
            continue
        key = int(row["codaNUM2018"])
        if not row["gaps"] or duplicates[row["day"], row["gaps"]] != 1:
            misses.append((key, "invalid_or_repeated_gaps"))
            continue
        daily[row["cell"]][label] += 1
        if catalogue_keys[key] != 1 or len(joined[key]) != 1:
            misses.append((key, "key"))
            continue
        match = joined[key][0]
        rec = str(match["REC"] or "").strip()
        if (excel_day(match["Date"]) != row["day"] or positive_int(match["IDN"]) != row["id"]
                or positive_int(match["nClicks"]) != 5 or str(match["Unit"]).strip() != row["Unit"]):
            misses.append((key, "metadata"))
            continue
        vgaps = tuple(number(match[f"ICI{i}"]) for i in range(1, 5))
        if not all(observed is not None and observed > 0 and
                   observed.quantize(Decimal(1).scaleb(want.as_tuple().exponent)) == want
                   for want, observed in zip(row["gaps"], vgaps)):
            misses.append((key, "workbook_gaps"))
            continue
        tokens = str(match["ELKI2name"] or "").split()
        if not tokens or tokens[-1] not in {label, ALIASES.get(label)}:
            misses.append((key, "type"))
            continue
        if rec.upper() in {"", "0", "NA", "N/A", "NAN", "NULL", "NONE", "UNKNOWN"}:
            misses.append((key, "rec"))
            continue
        tapes[(*row["cell"], rec)][label] += 1
    return used, daily, tapes, misses


def photo(rows):
    org = defaultdict(set)
    dal = defaultdict(list)
    rosters = defaultdict(set)
    for row in rows:
        ident = positive_int(row["IDN"])
        enc = positive_int(row["Encounter"])
        roster_day = excel_day(row["DateTime"])
        if roster_day and 2005 <= roster_day.year <= 2016 and ident and enc and number(row["Males"]) == 0:
            rosters[roster_day, enc].add(ident)
        day = excel_day(row["Date"], whole=True)
        if day and 2005 <= day.year <= 2012:
            organization = str(row["Organization"] or "").strip()
            if organization:
                org[day].add(organization)
            dal[day].append((ident, enc, second(row["TrueTime"]),
                             str(row["Cluster"] or "").strip(), str(row["Class"] or "").strip().upper()[:1]))
    tally = defaultdict(Counter)
    adults, visits = {}, defaultdict(list)
    for day, records in sorted(dal.items()):
        if org[day] != {"DAL"}:
            continue
        for ident, _, _, _, kind in records:
            if ident:
                tally[day.year, ident][kind] += 1
        adults[day] = {ident for ident, *_ in records if ident and
                       2 * max(tally[day.year, ident]["C"], tally[day.year, ident]["M"])
                       <= tally[day.year, ident].total()}
        for ident, enc, at, cluster, _ in records:
            if enc and at is not None and 0 <= at < 86400 and cluster:
                visits[day, enc].append((at, ident, cluster))
    return adults, visits, dict(sorted(rosters.items()))


def prior_unit(used, ident, day):
    labels = {unit for unit, member, when in used if member == ident and when < day}
    return next(iter(labels)) if len(labels) == 1 else None


def first_windows(visits, names, sizes):
    windows = defaultdict(list)
    for (day, enc), marks in sorted(visits.items()):
        timed = defaultdict(set)
        for at, name, _ in marks:
            if name in names:
                timed[name].add(at)
        for size in sizes:
            for group in combinations(sorted(timed), size):
                first = next((start for start in sorted(set.union(*(timed[i] for i in group)))
                              if all(any(start <= at <= start + 3600 for at in timed[i]) for i in group)), None)
                if first is not None:
                    windows[group].append((day, enc, first))
    return windows


def main_gate(used, tapes, adults, visits):
    names = {ident for _, ident, _ in used}
    windows = first_windows(visits, names, (2, 3))
    colocated = {(day, group) for group, records in windows.items() if len(group) == 2
                 for day, _, _ in records}
    by_day_tape = defaultdict(set)
    for (unit, person, day, rec), profile in tapes.items():
        if profile.total() >= 3:
            by_day_tape[unit, day, rec].add(person)
    pair_tapes = defaultdict(list)
    for (unit, day, rec), persons in by_day_tape.items():
        for pair in combinations(sorted(persons), 2):
            if (day, pair) in colocated:
                pair_tapes[unit, pair].append((day, rec))
    records = []
    for trio, events in sorted(windows.items()):
        if len(trio) != 3:
            continue
        for year in range(2005, 2011):
            possible = []
            for day, enc, start in events:
                if day.year != year or not set(trio) <= adults[day]:
                    continue
                units = {prior_unit(used, ident, day) for ident in trio}
                if len(units) == 1 and None not in units:
                    possible.append((day, enc, start, next(iter(units))))
            if not possible:
                continue
            day, enc, start, unit = max(possible, key=lambda item: (item[0], item[2], -item[1]))
            old_days = {t for t, _, _ in events if t <= day and set(trio) <= adults[t]}
            later = min((r for r in events if r[0].year == year + 1),
                        key=lambda r: (r[0], r[2], r[1]), default=None)
            for focal in trio:
                candidates = tuple(p for p in trio if p != focal)
                sides = [[(t, rec) for t, rec in pair_tapes[unit, tuple(sorted((focal, other)))]
                          if t.year == year and t < day] for other in candidates]
                f_counts = [sum(tapes[unit, focal, t, rec].total() for t, rec in side) for side in sides]
                c_counts = [sum(tapes[unit, other, t, rec].total() for t, rec in side)
                            for other, side in zip(candidates, sides)]
                reason = "eligible"
                if len(old_days) < 3:
                    reason = "prior_photo"
                elif not all(sides):
                    reason = "shared_recording"
                elif (len({t for t, _ in sides[0]}) != len({t for t, _ in sides[1]})
                      or abs(len(sides[0]) - len(sides[1])) > 1
                      or max(f_counts) > 2 * min(f_counts) or max(c_counts) > 2 * min(c_counts)):
                    reason = "effort_balance"
                elif later is None:
                    reason = "no_return"
                records.append({"key": [year, *trio, focal], "index": day.isoformat(),
                                "unit": unit, "returned": later is not None, "why": reason,
                                "history_days": len(old_days), "side_recs": list(map(len, sides))})
    kept = [entry for entry in records if entry["why"] == "eligible"]
    summary = {"statuses": dict(Counter(entry["why"] for entry in records)),
               "photo_return_any": sum(entry["returned"] for entry in records),
               "return_upper_bound": len(kept),
               "index_years": dict(Counter(entry["key"][0] for entry in kept)),
               "index_dates": len({entry["index"] for entry in kept}),
               "units": len({entry["unit"] for entry in kept}),
               "pair_tapes": sum(map(len, pair_tapes.values()))}
    return summary, records


def reference(rosters):
    """The first 128 post-burn-in draws per seed from #2427."""
    months = defaultdict(list)
    annual = defaultdict(Counter)
    for (day, _), roster in rosters.items():
        months[day.year, day.month].append(roster)
        annual[day.year].update(roster)
    attendance = {}
    active = defaultdict(set)
    for y in range(2005, 2016):
        ids = sorted(i for i, n in annual[y].items() if n >= 3 and annual[y + 1][i] >= 3)
        attendance[y] = list(combinations(ids, 2))
        for v in (y, y + 1):
            active[v].update(attendance[y])
    sample = defaultdict(list)
    chains = {}
    for seed in (660001, 660002):
        rng = Random(seed)
        states = {month: list(roster) for month, roster in months.items()}
        original = {m: ([len(r) for r in rows], Counter(i for r in rows for i in r))
                    for m, rows in states.items()}
        for sweep in range(1, 64 + 4 * 128 + 1):
            for rows in states.values():
                if len(rows) < 2:
                    continue
                for _ in range(len(rows)):
                    i, j = rng.sample(range(len(rows)), 2)
                    common = rows[i] & rows[j]
                    different = sorted(rows[i] ^ rows[j])
                    rng.shuffle(different)
                    take = len(rows[i]) - len(common)
                    rows[i], rows[j] = common.union(different[:take]), common.union(different[take:])
            if sweep <= 64 or (sweep - 64) % 4:
                continue
            found = Counter()
            for (y, month), rows in states.items():
                if ([len(r) for r in rows], Counter(i for r in rows for i in r)) != original[y, month]:
                    raise ValueError("Changed observation margins")
                for roster in rows:
                    for pair in combinations(sorted(roster), 2):
                        if pair in active[y]:
                            found[y, *pair] += 1
            for y, pairs in active.items():
                for pair in pairs:
                    sample[y, *pair].append(found[y, *pair])
    means = {}
    for (y, a, b), values in sample.items():
        if len(values) - max(Counter(values).values()) >= 8:
            factor = 2 / (annual[y][a] + annual[y][b])
            means[y, a, b] = mean(values) * factor
            chains[y, a, b] = abs(mean(values[:128]) - mean(values[128:])) * factor
    links = {}
    for y, pairs in attendance.items():
        mobile = [p for p in pairs if (y, *p) in means and (y + 1, *p) in means]
        if len(mobile) >= 10 and len(set().union(*mobile)) >= 8:
            links[y] = mobile
    keys = {(t, *pair) for y, pairs in links.items() for pair in pairs for t in (y, y + 1)}
    agreement = mean(chains[k] for k in keys)
    if len(links) < 4 or agreement > 0.035:
        raise ValueError("Original photo reference did not pass")
    return links, means, annual, agreement


def broad_gate(used, daily, adults, links):
    profiles = defaultdict(dict)
    for (unit, ident, day), counts in daily.items():
        if counts.total() >= 3 and ident in adults.get(day, ()):
            profiles[day.year, unit, ident][day] = counts
    rows = []
    for y in YEARS:
        for a, b in links[y]:
            cutoff = date(y + 1, 1, 1)
            unit = prior_unit(used, a, cutoff)
            other = prior_unit(used, b, cutoff)
            left, right = profiles[y, unit, a], profiles[y, unit, b]
            compare = sum(x != z for x in left for z in right)
            reason = ("unit" if unit is None or unit != other else "audio_day" if not left or not right
                      else "separate_day" if not compare else "candidate")
            rows.append({"key": [y, a, b], "unit": unit, "dates": [len(left), len(right)],
                         "day_pairs": compare, "why": reason})
    strata = Counter((r["key"][0], r["unit"]) for r in rows if r["why"] == "candidate")
    for row in rows:
        if row["why"] == "candidate":
            row["why"] = "eligible" if strata[row["key"][0], row["unit"]] >= 3 else "centering"
    table = {}
    for y in YEARS:
        group = [r for r in rows if r["key"][0] == y]
        keep = [r for r in group if r["why"] == "eligible"]
        ids = {i for r in keep for i in r["key"][1:]}
        table[y] = {"statuses": dict(Counter(r["why"] for r in group)), "ids": len(ids),
                    "eligible": len(keep), "supported": len(keep) >= 5 and len(ids) >= 4}
    units = len({r["unit"] for r in rows if r["why"] == "eligible" and table[r["key"][0]]["supported"]})
    return {"by_year": table, "supported_years": sum(t["supported"] for t in table.values()),
            "supported_units": units}, rows


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("catalogue", "recordings", "photos"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--coverage", action="store_true")
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    paths = (args.catalogue, args.recordings, args.photos)
    verify(paths)
    used, daily, tapes, misses = acoustic(*paths[:2])
    adults, visits, rosters = photo(sheet(args.photos, "Pix"))
    main, trio_rows = main_gate(used, tapes, adults, visits)
    links, _, _, agreement = reference(rosters)
    broad, pair_rows = broad_gate(used, daily, adults, links)
    output = {"panel": {"cells": len(used), "dates": len({t for _, _, t in used}),
                        "five_calls": sum(c.total() for c in daily.values()),
                        "joined_five_calls": sum(c.total() for c in tapes.values()),
                        "join_exclusions": dict(Counter(reason for _, reason in misses))},
              "main": main, "broader": broad, "photo_reference": {"rosters": len(rosters),
                         "parent_links": {y: len(p) for y, p in links.items()}, "chain_difference": agreement}}
    print(json.dumps(output, sort_keys=True, indent=2))
    if args.cases:
        args.cases.write_text(json.dumps({"summary": output, "trios": trio_rows, "pairs": pair_rows,
                                          "join_misses": misses}, indent=2), encoding="utf-8")
    if not args.coverage and (main["return_upper_bound"] >= 20 and main["index_dates"] >= 12
                              and len(main["index_years"]) >= 3 and main["units"] >= 2
                              or broad["supported_years"] >= 3 and broad["supported_units"] >= 2):
        raise RuntimeError("Coverage passed; this run has only implemented the coverage stage")


if __name__ == "__main__":
    cli()
