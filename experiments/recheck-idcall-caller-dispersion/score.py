"""Replay the frozen IDcall dispersion comparison and both assay controls."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from itertools import combinations
import json
from math import exp, log
from pathlib import Path
from random import Random
from statistics import mean, median

PINS = (
    "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4",
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "beaf90d9239c1c24b07c1cb49a92c0bd1f97c2541835a85dadd5f1ea93ab9037",
)
DAYS = {
    "CAR": frozenset("""
        1981-11-12 1981-11-20 1981-11-23 1983-11-11 1984-03-20 1984-03-21
        1987-05-02 1990-04-02 1990-10-14 1990-10-15 1990-10-19 1994-05-05
        1995-04-27 1995-05-01
    """.split()),
    "BAL": frozenset("""
        2004-07-31 2004-08-01 2004-08-02 2005-07-19 2005-07-20 2005-07-22
        2006-07-23 2013-07-15 2013-08-01 2014-07-27 2014-08-05 2017-08-04
        2018-07-24
    """.split()),
}
GRID = Decimal("0.001")
TRIALS = 200


def csv_records(path):
    with path.open(newline="", encoding="utf-8-sig") as file:
        return dict(enumerate(csv.DictReader(file), 2))


def iso(raw, month_first):
    a, b, year = map(int, raw.strip().replace("-", "/").split("/"))
    return date(year, a, b).isoformat() if month_first else date(year, b, a).isoformat()


def read_gaps(row, nclicks):
    try:
        return tuple(Decimal(row[f"ICI{i}"]) for i in range(1, nclicks))
    except InvalidOperation:
        return ()


def positive(gaps):
    return bool(gaps) and all(x.is_finite() and x > 0 for x in gaps)


def probability(gaps):
    total = sum(gaps)
    return tuple(float(x / total) for x in gaps)


def peak(gaps):
    return gaps.index(max(gaps))


def read_linked(native, historical, inspections):
    panels = defaultdict(list)
    marks = {}
    seen_old, seen_new = set(), set()
    excluded = []
    available_groups = {}
    forms = defaultdict(set)
    for inspection in sorted(inspections, key=lambda row: row["day"]):
        day, unit = inspection["day"], inspection["unit"]
        codes = sorted(inspection["codes"])
        groups = set(inspection["groups"])
        if day in marks or len(codes) != 2 or codes[0] == codes[1] or len(groups) != 1:
            raise ValueError("Unexpected roster")
        marks[day] = [[], []]
        available_groups[day] = groups
        panels[unit].append(day)
        linked = []
        for old_raw, new in inspection["links"].items():
            old = int(old_raw)
            if old in seen_old or new in seen_new:
                raise ValueError("Reused source locator")
            seen_old.add(old)
            seen_new.add(new)
            source, label = native[new], historical[old]
            if (source["recloc"].strip() != "CAR" or iso(source["date"], True) != day
                    or iso(label["Date"], False) != day or label["Unit"].strip() != unit
                    or label["IDN"].strip() not in codes or source["grpvar"].strip() not in groups
                    or source["nclicks"].strip() != "5" or label["nClicks"].strip() != "5"):
                raise ValueError("Linked row metadata mismatch")
            forms[unit].add(label["CodaType"].strip())
            gaps = read_gaps(source, 5)
            if positive(gaps):
                linked.append((new, codes.index(label["IDN"].strip()), gaps))
            else:
                excluded.append({"day": day, "idcall": new, "reason": "invalid gap"})
        counts = Counter(gaps for _, _, gaps in linked)
        for new, side, gaps in linked:
            if counts[gaps] > 1:
                excluded.append({"day": day, "idcall": new, "reason": "exact within-day duplicate"})
            else:
                marks[day][side].append((new, gaps))
    if sorted(map(len, panels.values())) != [3, 3, 5] or len(seen_new) != 211:
        raise ValueError("Parent coverage changed")
    if Counter(tuple(v) for v in forms.values()) != {("1+1+3",): 2, ("5R1",): 1}:
        raise ValueError("Named form is inconsistent")
    return panels, marks, available_groups, excluded


def spread(vectors):
    return median(sum(abs(x - y) for x, y in zip(a, b)) for a, b in combinations(vectors, 2))


def grid(gaps):
    ticks = [value % GRID == 0 for row in gaps for value in row]
    return mean(ticks)


def compare(features):
    a, b, c, d = features
    difference = abs(a - c) + abs(b - d) - abs(a - d) - abs(b - c)
    if abs(difference) <= 1e-12:
        return 0.5
    return float(difference < 0)


def profile(vectors, planted=False):
    if not planted:
        return vectors
    logs = [tuple(log(p) for p in row) for row in vectors]
    clrs = [tuple(x - mean(row) for x in row) for row in logs]
    center = tuple(map(mean, zip(*clrs)))
    return [probability(tuple(exp(c + 1.5 * (x - c)) for c, x in zip(center, row))) for row in clrs]


def panel_mean(rows, field, omit_day=None, omit_panel=None):
    groups = defaultdict(list)
    for row in rows:
        if row[field] is not None and row["panel"] != omit_panel and omit_day not in row["days"]:
            groups[row["panel"]].append(row[field])
    return mean(map(mean, groups.values())) if groups else None


def inspect_pairs(panels, marks):
    rows = []
    norm = {day: [[probability(gaps) for _, gaps in cell] for cell in pair]
            for day, pair in marks.items()}
    for panel, days in sorted(panels.items()):
        for early, later in combinations(days, 2):
            cells = marks[early] + marks[later]
            sizes = list(map(len, cells))
            raw = [[gaps for _, gaps in cell] for cell in cells]
            points = norm[early] + norm[later]
            result = {"panel": panel, "days": [early, later], "sizes": sizes,
                      "locators": [[line for line, _ in cell] for cell in cells],
                      "two": None, "six": None, "technical": None, "position": None,
                      "position_support": []}
            if min(sizes) >= 2:
                result["two"] = compare([spread(cell) for cell in points])
                result["technical"] = compare([grid(cell) for cell in raw])
                if min(sizes) >= 6:
                    result["six"] = result["two"]
                votes = []
                for position in range(4):
                    subsets = [[point for point, gaps in zip(ps, gs) if peak(gaps) == position]
                               for ps, gs in zip(points, raw)]
                    if min(map(len, subsets)) >= 2:
                        votes.append(compare([spread(cell) for cell in subsets]))
                        result["position_support"].append(position + 1)
                result["position"] = mean(votes) if votes else None
            rows.append(result)
    return rows


def summarize_pairs(rows, field, comparator="technical"):
    valid = [row for row in rows if row[field] is not None]
    days = Counter(day for row in valid for day in row["days"])
    panels = sorted({row["panel"] for row in valid})
    case_counts = Counter(row[field] for row in valid)
    return {
        "pairs": len(valid), "dates": len(days), "panels": len(panels),
        "wins_ties_losses": [case_counts[i] for i in (1, 0.5, 0)],
        "score": panel_mean(valid, field), "technical": panel_mean(valid, comparator),
        "by_panel": sorted([sum(row["panel"] == panel for row in valid),
                            panel_mean([row for row in valid if row["panel"] == panel], field)]
                           for panel in panels),
        "omit_date_range": score_range(panel_mean(valid, field, omit_day=day) for day in days),
        "omit_panel_range": score_range(panel_mean(valid, field, omit_panel=panel) for panel in panels),
        "omit_top_day": panel_mean(valid, field, omit_day=min(days, key=lambda day: (-days[day], day))) if days else None,
    }


def score_range(values):
    valid = [x for x in values if x is not None]
    return [min(valid), max(valid)] if valid else None


def tally_controls(null, planted, changes, total, margin=0.6):
    return {"scored_draws": len(null), "null_draw_mean": mean(null) if null else None,
            "planted_draw_mean": mean(planted) if planted else None,
            "null_draws_at_60pct": sum(x >= margin for x in null),
            "planted_draws_at_60pct": sum(x >= margin for x in planted),
            "plant_peak_changes": changes, "planted_calls": total}


def exact_controls(marks, rows):
    rng = Random(1926)
    counts = {day: len(pair[0]) for day, pair in marks.items()}
    draws = {key: ([], [], Counter(), Counter()) for key in ("six", "two")}
    changes = total = 0
    private_draws = []
    for trial in range(TRIALS):
        features = {}
        for day in sorted(marks):
            cells = marks[day]
            pool = [probability(gaps) for _, gaps in sorted(cells[0] + cells[1])]
            rng.shuffle(pool)
            first, second = pool[:counts[day]], pool[counts[day]:]
            if min(len(first), len(second)) < 2:
                continue
            enlarged = profile(second, planted=True)
            changes += sum(peak(a) != peak(b) for a, b in zip(second, enlarged))
            total += len(second)
            features[day] = [spread(first), spread(second), spread(enlarged)]
        for field, (null, plant, null_votes, plant_votes) in draws.items():
            trials = []
            for row in rows:
                if row[field] is None:
                    continue
                first, second = (features[day] for day in row["days"])
                trials.append({**row, "null": compare(first[:2] + second[:2]),
                               "planted": compare(first[::2] + second[::2])})
            if trials:
                null.append(panel_mean(trials, "null"))
                plant.append(panel_mean(trials, "planted"))
                null_votes.update(row["null"] for row in trials)
                plant_votes.update(row["planted"] for row in trials)
                private_draws.extend({"trial": trial + 1, "minimum": field, "days": row["days"],
                                      "null": row["null"], "planted": row["planted"]} for row in trials)
    report = {}
    for key, (null, plant, counts_null, counts_plant) in draws.items():
        report[key] = {**tally_controls(null, plant, changes, total),
                       "null_votes": [counts_null[k] for k in (1, 0.5, 0)],
                       "planted_votes": [counts_plant[k] for k in (1, 0.5, 0)],
                       "omitted_draws": TRIALS - len(null)}
    return report, private_draws


def archive_cells(records):
    cells, seen_keys = defaultdict(list), {}
    seen_vectors = set()
    coverage = defaultdict(Counter)
    for line, row in records.items():
        region = row["recloc"].strip()
        if region not in DAYS:
            continue
        day = iso(row["date"], True)
        if day not in DAYS[region]:
            continue
        group, code = row["grpvar"].strip(), row["codanum"].strip()
        if not group or not code:
            raise ValueError("Missing archived identifier")
        coverage[region]["input"] += 1
        n = int(row["nclicks"])
        if not 3 <= n <= 31:
            coverage[region]["click_count"] += 1
            continue
        gaps = read_gaps(row, n)
        if not positive(gaps):
            coverage[region]["invalid_gaps"] += 1
            continue
        key = (region, day, group, code)
        old = seen_keys.setdefault(key, gaps)
        if old != gaps:
            raise ValueError("Conflicting duplicate archive key")
        vector = (region, day, group, gaps)
        if vector in seen_vectors:
            coverage[region]["duplicates"] += 1
            continue
        seen_vectors.add(vector)
        cells[region, day, group, n, peak(gaps)].append((line, probability(gaps)))
    return cells, coverage


def wide_controls(records):
    cells, coverage = archive_cells(records)
    selected = {key: [vector for _, vector in sorted(value)]
                for key, value in cells.items() if len(value) >= 8}
    rng = Random(1926)
    output = {}
    for region in sorted(DAYS):
        active = {key: vectors for key, vectors in sorted(selected.items()) if key[0] == region}
        output[region] = {"eligible_cells": len(active), "dates": len({key[1] for key in active}),
                          "eligible_calls": sum(map(len, active.values())), "exclusions": coverage[region],
                          "discarded_remainders_per_draw": sum(len(v) % 4 for v in active.values()),
                          "small_cells": sum(key[0] == region and len(v) < 8 for key, v in cells.items()),
                          "null": [], "plant": [], "null_votes": Counter(), "plant_votes": Counter(),
                          "changes": 0, "planted_calls": 0}
    for _ in range(TRIALS):
        day_votes = defaultdict(list)
        for (region, day, *_), source in sorted(selected.items()):
            vectors = source.copy()
            rng.shuffle(vectors)
            size = len(vectors) // 4
            arms = [vectors[i * size:(i + 1) * size] for i in range(4)]
            extended = [profile(arm, planted=bool(i % 2)) for i, arm in enumerate(arms)]
            entry = output[region]
            for i in (1, 3):
                entry["changes"] += sum(peak(a) != peak(b) for a, b in zip(arms[i], extended[i]))
                entry["planted_calls"] += size
            null, plant = (compare([spread(arm) for arm in groups]) for groups in (arms, extended))
            entry["null_votes"][null] += 1
            entry["plant_votes"][plant] += 1
            day_votes[region, day].append((null, plant))
        for region, entry in output.items():
            days = [list(map(mean, zip(*v))) for (r, _), v in day_votes.items() if r == region]
            if days:
                null, plant = map(mean, zip(*days))
                entry["null"].append(null)
                entry["plant"].append(plant)
    for entry in output.values():
        entry.update(tally_controls(entry.pop("null"), entry.pop("plant"),
                                    entry.pop("changes"), entry.pop("planted_calls")))
        for k in ("null_votes", "plant_votes"):
            entry[k] = [entry[k][i] for i in (1, 0.5, 0)]
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("idcall", type=Path)
    parser.add_argument("s01", type=Path)
    parser.add_argument("links", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    for filename, digest in zip((args.idcall, args.s01, args.links), PINS):
        raw = filename.read_bytes()
        if filename == args.links:
            raw = raw.replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"Unexpected input digest: {filename.name}")
    records = csv_records(args.idcall)
    panels, marks, groups, exclusions = read_linked(records, csv_records(args.s01),
                                                  json.loads(args.links.read_text(encoding="utf-8")))
    rows = inspect_pairs(panels, marks)
    calibration, calibration_cases = exact_controls(marks, rows)
    summary = {"possible_pairs": len(rows), "linked_calls": sum(sum(map(len, cells)) for cells in marks.values()),
               "exclusions": dict(Counter(row["reason"] for row in exclusions)),
               "repertoire_pairs": sum(len(groups[a] & groups[b]) >= 2 for a, b in
                                       (row["days"] for row in rows)),
               "two": summarize_pairs(rows, "two"), "six": summarize_pairs(rows, "six"),
               "position": summarize_pairs(rows, "position"),
               "matched_calibration": calibration, "assay_calibration": wide_controls(records)}
    print(json.dumps(summary, indent=2, sort_keys=True))
    if args.cases:
        args.cases.write_text(json.dumps({"observed": rows, "excluded": exclusions,
                                          "calibration": calibration_cases,
                                          "summary": summary}, indent=2, sort_keys=True) + "\n",
                              encoding="utf-8")


if __name__ == "__main__":
    main()
