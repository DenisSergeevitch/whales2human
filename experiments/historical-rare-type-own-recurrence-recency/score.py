"""Offline replay of the frozen T-2736 historical catalogue comparison."""

import csv
import hashlib
import io
import json
import math
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean


CATALOGUE_SHA256 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
PAIR_BLOB = "e53c56648399f475e24362a5442157bb6596e90f"
UNITS = {("EC1", unit) for unit in "FJU"}


def read_catalogue(path):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != CATALOGUE_SHA256:
        raise ValueError("Catalogue SHA-256 differs from the frozen input")
    pair_data = subprocess.check_output(["git", "cat-file", "blob", PAIR_BLOB])
    dropped_lines = {
        int(pair[column])
        for pair in csv.DictReader(io.StringIO(pair_data.decode("utf-8")))
        if pair["table"] == "DominicaCodas"
        for column in ("line", "other_line")
    }
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    keys = Counter(row["codaNUM2018"].strip() for row in rows)
    eligible = []
    dropped_pairs = 0
    for line, row in enumerate(rows, 2):
        key = row["codaNUM2018"].strip()
        caller = row["IDN"].strip()
        unit = row["Clan"].strip(), row["Unit"].strip()
        label = row["CodaType"].strip()
        if not key.isdecimal() or not 1 <= int(key) <= 4930 or keys[key] != 1:
            continue
        if not re.fullmatch(r"[0-9]{4}", caller) or caller in {"0000", "9999"}:
            continue
        if not all(unit) or not label or "NOISE" in label.upper():
            continue
        try:
            date = datetime.strptime(row["Date"].strip().replace("-", "/"), "%d/%m/%Y").date()
            count = int(row["nClicks"])
            if not 2005 <= date.year <= 2012 or not 3 <= count <= 10:
                continue
            gaps = tuple(float(row[f"ICI{i}"]) for i in range(1, count))
        except (TypeError, ValueError):
            continue
        if not all(math.isfinite(gap) and gap >= .015 for gap in gaps):
            continue
        if line in dropped_lines:
            dropped_pairs += 1
        else:
            eligible.append((date, caller, unit, count, label, gaps))
    return eligible, dropped_pairs


def without_exact_repeats(rows):
    counts = Counter((date, gaps) for date, _, _, _, _, gaps in rows)
    return [row for row in rows if counts[row[0], row[-1]] == 1]


def forecasts(rows):
    by_date = defaultdict(lambda: defaultdict(list))
    for date, caller, unit, count, label, _ in rows:
        by_date[date][caller].append((unit, count, label))
    affiliations = defaultdict(set)
    history = defaultdict(list)
    for date, targets in sorted(by_date.items()):
        day_profiles = {}
        for caller, records in targets.items():
            current_units = {unit for unit, _, _ in records}
            profiles = defaultdict(Counter)
            for _, count, label in records:
                profiles[count][label] += 1
            day_profiles[caller] = current_units, profiles
            stable_units = affiliations[caller] | current_units
            if len(stable_units) != 1 or not stable_units <= UNITS:
                continue
            unit = next(iter(stable_units))
            for count, target in profiles.items():
                focal = history[caller, count]
                if len(focal) < 2:
                    continue
                peers = [
                    history[peer, count] for peer, units in affiliations.items()
                    if peer != caller and units == {unit} and history[peer, count]
                ]
                pool = Counter()
                for peer in peers:
                    for profile, _ in peer:
                        pool.update(profile)
                if pool.total() < 10:
                    continue
                for label in sorted(set().union(*(profile for profile, _ in focal))):
                    if 10 * pool[label] > pool.total():
                        continue
                    own = mean(profile[label] / size for profile, size in focal)
                    last, last_size = focal[-1]
                    recent = last[label] / last_size
                    peer = mean(mean(profile[label] / size for profile, size in animal) for animal in peers)
                    baseline = (own + peer) / 2
                    update = ((own + recent) / 2 + peer) / 2
                    found, size = target[label], target.total()
                    q = found / size
                    losses = tuple((1 - q) * p**2 + q * (1 - p)**2 for p in (baseline, update))
                    yield (date, caller, unit, count, label), (found, size), losses
        for caller, (units, profiles) in day_profiles.items():
            affiliations[caller].update(units)
            for count, profile in profiles.items():
                history[caller, count].append((profile, profile.total()))


def date_scores(cases):
    grouped = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for (date, caller, _, count, _), _, losses in cases:
        grouped[date][caller][count].append(losses)
    result = {}
    for date, callers in sorted(grouped.items()):
        result[date] = tuple(
            mean(mean(mean(loss[model] for loss in matches) for matches in counts.values())
                 for counts in callers.values())
            for model in range(2)
        )
    return result


def summarize(cases):
    if not cases:
        return {"cases": 0, "dates": 0, "years": 0, "units": 0}
    keys = [key for key, _, _ in cases]
    scores = date_scores(cases)
    baseline, update = map(mean, zip(*scores.values()))
    gains = {date.isoformat(): old - new for date, (old, new) in scores.items()}
    return {
        "cases": len(cases),
        "positive_cases": sum(found > 0 for _, (found, _), _ in cases),
        "caller_count_dates": len({(date, caller, count) for date, caller, _, count, _ in keys}),
        "callers": len({caller for _, caller, _, _, _ in keys}),
        "dates": len(scores),
        "years": len({date.year for date in scores}),
        "units": len({unit for _, _, unit, _, _ in keys}),
        "baseline": baseline,
        "update": update,
        "gain": baseline - update,
        "date_gains": gains,
        "omit_date": {date: mean(value for other, value in gains.items() if other != date)
                      for date in gains if len(gains) > 1},
        "omit_unit": {
            unit[1]: mean(old - new for old, new in date_scores(
                [case for case in cases if case[0][2] != unit]
            ).values())
            for unit in sorted({unit for _, _, unit, _, _ in keys})
            if any(key[2] != unit for key in keys)
        },
    }


def verdict(primary, duplicates):
    if primary["dates"] < 8 or primary["years"] < 3 or primary["units"] < 2:
        return "under-supported"
    if (primary["gain"] >= .002 and duplicates.get("gain", 0) > 0
            and min(primary["omit_date"].values()) > 0 and min(primary["omit_unit"].values()) > 0):
        return "directional gain"
    return "benchmark missed"


def main(path):
    rows, pairs = read_catalogue(path)
    stricter = without_exact_repeats(rows)
    primary = summarize(list(forecasts(rows)))
    repeats = summarize(list(forecasts(stricter)))
    print(json.dumps({
        "eligible_rows": len(rows), "pair_rows_dropped": pairs,
        "exact_repeat_rows_dropped": len(rows) - len(stricter),
        "primary": primary, "repeat_check": repeats, "verdict": verdict(primary, repeats),
    }, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
