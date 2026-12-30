"""Score the frozen T-4531 within-unit catalogue forecast."""
import csv
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from pathlib import Path

SOURCE_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
LINK_BLOB = "e53c56648399f475e24362a5442157bb6596e90f"
EXCLUSIONS = ("key", "linked", "date", "id", "labels", "count", "gaps", "retained")
CASE_FLOW = ("history", "stability", "target_agreement", "roster", "overlap", "equal", "scored")


def table(path):
    links = Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv"
    data = links.read_bytes().replace(b"\r\n", b"\n")
    header = f"blob {len(data)}\0".encode()
    if hashlib.sha1(header + data).hexdigest() != LINK_BLOB:
        raise ValueError("Repeated-view metadata differs from the plan")
    blocked = {
        int(row[field])
        for row in csv.DictReader(data.decode("utf-8").splitlines())
        if row["table"] == "DominicaCodas"
        for field in ("line", "other_line")
    }
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError("Catalogue differs from the plan")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        _ = reader.fieldnames
        line = reader.line_num + 1
        rows = []
        for row in reader:
            rows.append((line, row))
            line = reader.line_num + 1
    return blocked, rows


def integer(value):
    try:
        return int(value)
    except (ValueError, TypeError):
        return None


def valid_gaps(row, n):
    try:
        gaps = [float(row[f"ICI{i}"]) for i in range(1, n)]
    except (TypeError, ValueError):
        return False
    return all(math.isfinite(gap) and gap >= 0.015 for gap in gaps)


def filtered(blocked, rows):
    keys = Counter(integer(row["codaNUM2018"]) for _, row in rows)
    flow = dict.fromkeys(EXCLUSIONS, 0)
    histories = defaultdict(lambda: defaultdict(set))
    reject = {"", "unknown", "na", "nan", "0"}
    for line, row in rows:
        key = integer(row["codaNUM2018"])
        if key is None or not 1 <= key <= 4930 or keys[key] != 1:
            flow["key"] += 1
            continue
        if line in blocked:
            flow["linked"] += 1
            continue
        try:
            value = row["Date"].strip().replace("-", "/")
            if not re.fullmatch(r"[0-9]{1,2}/[0-9]{1,2}/[0-9]{4}", value):
                raise ValueError
            date = datetime.strptime(value, "%d/%m/%Y").date()
            if not 2005 <= date.year <= 2012:
                raise ValueError
        except ValueError:
            flow["date"] += 1
            continue
        name = row["IDN"].strip()
        if not re.fullmatch(r"[0-9]{4}", name) or name in {"0000", "9999"}:
            flow["id"] += 1
            continue
        clan, unit, label = (row[k].strip() for k in ("Clan", "Unit", "CodaType"))
        if reject.intersection(x.lower() for x in (clan, unit, label)) or "NOISE" in label.upper():
            flow["labels"] += 1
            continue
        n = integer(row["nClicks"])
        if n is None or not 3 <= n <= 10:
            flow["count"] += 1
            continue
        if not valid_gaps(row, n):
            flow["gaps"] += 1
            continue
        flow["retained"] += 1
        histories[name][date].add((clan, unit, label))
    return histories, flow


def group_set(days):
    return {(clan, unit) for entries in days.values() for clan, unit, _ in entries}


def loss(distribution, outcomes):
    return math.fsum(-math.log(distribution[label]) for label in outcomes) / len(outcomes)


def forecasts(focal_types, peer_types, weights, target):
    categories = sorted(set(focal_types).union(*peer_types)) + [None]

    def prior(counts):
        total = len(categories) + sum(counts.values())
        return {label: (1 + counts[label]) / total for label in categories}

    focal = prior(focal_types)
    peers = [prior(types) for types in peer_types]
    outcomes = [label if label in focal else None for label in sorted(target)]

    def mixed_loss(shares):
        total = sum(shares)
        mix = {
            label: 0.5 * focal[label] + 0.5 * math.fsum(
                float(w / total) * peer[label] for w, peer in zip(shares, peers)
            )
            for label in categories
        }
        return loss(mix, outcomes)

    m = len(peers)
    rotated = [mixed_loss(weights[k:] + weights[:k]) for k in range(1, m)]
    return [
        loss(focal, outcomes),
        mixed_loss([Fraction(1)] * m),
        mixed_loss(weights),
        math.fsum(rotated) / len(rotated),
    ], outcomes.count(None)


def cases(histories):
    flow = dict.fromkeys(CASE_FLOW, 0)
    observations = []
    for date in sorted({d for days in histories.values() for d in days}):
        prefixes = {
            name: {day: entries for day, entries in days.items() if day < date}
            for name, days in histories.items()
        }
        groups = {name: group_set(days) for name, days in prefixes.items()}
        for name in sorted(histories):
            target = histories[name].get(date)
            if not target:
                continue
            prefix = prefixes[name]
            if len(prefix) < 3:
                flow["history"] += 1
                continue
            if len(groups[name]) != 1:
                flow["stability"] += 1
                continue
            if group_set({date: target}) != groups[name]:
                flow["target_agreement"] += 1
                continue
            peers = [
                days for peer, days in sorted(prefixes.items())
                if peer != name and len(days) >= 3 and groups[peer] == groups[name]
            ]
            if len(peers) < 2:
                flow["roster"] += 1
                continue
            overlap = [len(prefix.keys() & peer.keys()) for peer in peers]
            if max(overlap) < 2:
                flow["overlap"] += 1
                continue
            weights = [Fraction(1 + c, 2 + len(peer)) for c, peer in zip(overlap, peers)]
            if len(set(weights)) == 1:
                flow["equal"] += 1
                continue

            def counts(days):
                return Counter(label for entries in days.values() for label in {e[2] for e in entries})

            target_types = {entry[2] for entry in target}
            losses, unseen = forecasts(counts(prefix), [counts(peer) for peer in peers], weights, target_types)
            observations.append((date, name, next(iter(groups[name])), len(target_types), unseen, losses))
            flow["scored"] += 1
    return observations, flow


def means(vectors):
    return [math.fsum(values) / len(values) for values in zip(*vectors)]


def gains(losses):
    return [losses[1] - losses[2], losses[3] - losses[2]]


def date_losses(cases):
    by_date = defaultdict(list)
    for date, _, _, _, _, losses in cases:
        by_date[date].append(losses)
    return {date: means(vectors) for date, vectors in sorted(by_date.items())}


def percentile(series, probability):
    position = (len(series) - 1) * probability
    index = int(position)
    return series[index] + (series[index + 1] - series[index]) * (position - index)


def intervals(by_date):
    by_year = defaultdict(list)
    for date, losses in by_date.items():
        by_year[date.year].append(losses)
    years = sorted(by_year)
    rng = random.Random(4531)
    trials = []
    for _ in range(10_000):
        sample = [years[rng.randrange(len(years))] for _ in years]
        trials.append(gains(means([loss for year in sample for loss in by_year[year]])))
    return [[percentile(sorted(series), p) for p in (0.025, 0.975)] for series in zip(*trials)]


def report(observations, row_flow, case_flow):
    dates = date_losses(observations)
    units = Counter(unit for _, _, unit, *_ in observations)
    years = Counter(date.year for date, *_ in observations)
    out = {
        "rows": row_flow,
        "cases": case_flow,
        "catalogue_focal_dates": sum(case_flow.values()),
        "scoring_dates": len(dates),
        "focal_ids": len({case[1] for case in observations}),
        "units": len(units),
        "years": len(years),
        "targets": sum(case[3] for case in observations),
        "unseen": sum(case[4] for case in observations),
        "loss_order": ["focal", "unit", "named", "decoy"],
        "gain_order": ["unit_minus_named", "decoy_minus_named"],
    }
    if not dates:
        return out | {"verdict": "UNDER_SUPPORTED", "dates": {}}
    losses = means(list(dates.values()))
    band = intervals(dates)
    effect = gains(losses)
    without_year = {}
    for year in sorted(years):
        remaining = [loss for date, loss in dates.items() if date.year != year]
        without_year[str(year)] = gains(means(remaining)) if remaining else None
    without_unit = {}
    for unit in sorted(units):
        remaining = date_losses([case for case in observations if case[2] != unit])
        without_unit[" / ".join(unit)] = gains(means(list(remaining.values()))) if remaining else None
    enough = len(dates) >= 12 and len(years) >= 4 and len(units) >= 3
    positive_omissions = all(
        pair is not None and min(pair) > 0
        for pair in (*without_year.values(), *without_unit.values())
    )
    passes = effect[0] >= 0.02 and effect[1] > 0 and all(ci[0] > 0 for ci in band) and positive_omissions
    breakdown = {}
    for date, loss_values in dates.items():
        date_cases = [case for case in observations if case[0] == date]
        individual_gains = [gains(case[5]) for case in date_cases]
        breakdown[date.isoformat()] = {
            "focal_dates": len(date_cases),
            "targets": sum(case[3] for case in date_cases),
            "unseen": sum(case[4] for case in date_cases),
            "gains": gains(loss_values),
            "adverse_or_tied_focal_dates": [sum(g <= 0 for g in group) for group in zip(*individual_gains)],
        }
    return out | {
        "verdict": "PASS" if enough and passes else "FAILS_BENCHMARK" if enough else "UNDER_SUPPORTED",
        "losses": losses,
        "gains": effect,
        "year_bootstrap": band,
        "without_year": without_year,
        "without_unit": without_unit,
        "largest_year": min(years, key=lambda group: (-years[group], group)),
        "largest_unit": " / ".join(min(units, key=lambda group: (-units[group], group))),
        "dates": breakdown,
    }


def run(path):
    blocked, rows = table(path)
    histories, row_flow = filtered(blocked, rows)
    observations, case_flow = cases(histories)
    return report(observations, row_flow, case_flow)


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), indent=2, sort_keys=True))
