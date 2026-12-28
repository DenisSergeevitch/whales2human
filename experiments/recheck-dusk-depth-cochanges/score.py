"""Score the fixed T-2900 common-date comparison from the repository root."""

import argparse
import csv
import hashlib
import io
import itertools
import json
import math
import random
import subprocess
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

SOURCE = "81602e3ff7b26fbbbe691744db5477ea72607e67"
TREE = "0b8765843da66e5639f326e570711478559d7687"
MANIFEST = Path(__file__).with_name("inputs.sha256")
SHALLOW = {
    "dep01_s6", "dep02_s6", "dep03_s6", "dep04_s6",
    "dep01_s3", "dep02_s3", "dep02_s9_2",
}
DEEP = {
    "dep01_s1", "dep02_s1", "dep03_s1", "dep03_s3",
    "dep04_s3", "dep03_s9", "dep04_s9",
}
OFFSETS = (0, 0.15, 0.30, 0.45, 1.45, 2.05)
DRAWS = 9999
# One unit of change is 1/4 per recorder. 420 is divisible by counts 1 to 7.
UNIT = 100 / (4 * 420)


def recorder_changes():
    tree = subprocess.check_output(
        ["git", "rev-parse", f"{SOURCE}:experiments/dusk/pieces"], text=True
    ).strip()
    if tree != TREE:
        raise ValueError("input tree differs from the frozen plan")
    by_day = defaultdict(dict)
    coverage = {}
    for line in MANIFEST.read_text(encoding="ascii").splitlines():
        checksum, path = line.split()
        data = subprocess.check_output(["git", "show", f"{SOURCE}:{path}"])
        if hashlib.sha256(data).hexdigest() != checksum:
            raise ValueError(f"SHA-256 mismatch: {path}")
        deployment = Path(path).stem
        if deployment in coverage:
            raise ValueError(f"duplicate deployment pin: {deployment}")
        days = defaultdict(lambda: defaultdict(list))
        cutoff = set()
        for row in csv.DictReader(io.StringIO(data.decode("utf-8"))):
            day = date.fromisoformat(row["date"])
            if deployment == "dep04_s9" and day >= date(2020, 4, 1):
                cutoff.add(day)
                continue
            delay = float(row["offset_h"])
            slots = days[day]
            if delay not in OFFSETS:
                continue
            try:
                duration, count = float(row["sec"]), float(row["sperm"])
                valid = math.isfinite(duration) and duration > 0 and count.is_integer() and count >= 0
            except (TypeError, ValueError):
                valid = False
            slots[delay].append(int(count >= 3) if valid else None)
        rejected = Counter()
        complete = 0
        for day, slots in days.items():
            if set(slots) != set(OFFSETS):
                rejected["missing"] += 1
                continue
            if any(len(values) != 1 for values in slots.values()):
                rejected["duplicate"] += 1
                continue
            flags = [slots[offset][0] for offset in OFFSETS]
            if None in flags:
                rejected["invalid"] += 1
                continue
            by_day[day][deployment] = 2 * sum(flags[4:]) - sum(flags[:4])
            complete += 1
        coverage[deployment] = {
            "represented": len(days) + len(cutoff),
            "complete": complete,
            "cutoff": len(cutoff),
            **{key: rejected[key] for key in ("missing", "duplicate", "invalid")},
        }
    if coverage.keys() != SHALLOW | DEEP:
        raise ValueError("manifest deployment set differs from the frozen plan")
    return by_day, coverage


def cells_for(changes, excluded=()):
    cells = defaultdict(list)
    for day, values in sorted(changes.items()):
        shallow = tuple(sorted(SHALLOW.intersection(values).difference(excluded)))
        deep = tuple(sorted(DEEP.intersection(values).difference(excluded)))
        if not shallow or not deep:
            continue
        week = day - timedelta(days=day.weekday())
        x = sum(values[name] for name in shallow) * (420 // len(shallow))
        y = sum(values[name] for name in deep) * (420 // len(deep))
        cells[week, shallow, deep].append((day, x, y))
    return cells


def week_totals(cells):
    totals = {}
    for (week, _, _), dates in cells.items():
        count = len(dates)
        if count < 2:
            continue
        x = sum(row[1] for row in dates)
        y = sum(row[2] for row in dates)
        alignment = sum(a * b for _, a, b in dates) - x * y / count
        week_row = totals.setdefault(week, [0, 0, 0, 0])
        for index, value in enumerate((count, x, y, alignment)):
            week_row[index] += value
    return totals


def moments(rows):
    n, x, y, alignment = map(sum, zip(*rows))
    return [x * UNIT / n, y * UNIT / n, (x - y) * UNIT / n, alignment * UNIT**2 / n]


def percentile(values, p):
    values = sorted(values)
    point = p * (len(values) - 1)
    left = math.floor(point)
    portion = point - left
    return values[left] + portion * (values[math.ceil(point)] - values[left])


def bootstrap(weeks):
    rng = random.Random(290068)
    rows = list(weeks.values())
    draws = [moments(rng.choices(rows, k=len(rows))) for _ in range(DRAWS)]
    return [[percentile(column, 0.025), percentile(column, 0.975)] for column in zip(*draws)]


def permutation(cells):
    rng = random.Random(290067)
    observed = sum(x * y for rows in cells.values() for _, x, y in rows)
    row_products = []
    for values in cells.values():
        x, y = zip(*((a, b) for _, a, b in values))
        row_products.append([(sum(a * b for a, b in zip(x, order))) for order in itertools.permutations(y)])
    # Subtracting the cell means contributes the same constant in each draw.
    equal_or_lower = sum(
        sum(rng.choice(products) for products in row_products) <= observed
        for _ in range(DRAWS)
    )
    return (equal_or_lower + 1) / (DRAWS + 1)


def mean_changes(cells):
    rows = [row for dates in cells.values() for row in dates]
    return [sum(row[i] for row in rows) * UNIT / len(rows) for i in (1, 2)] if rows else []


def coverage_summary(cells):
    result = defaultdict(lambda: [0, set()])
    for (week, shallow, deep), dates in cells.items():
        for name in shallow + deep:
            result[name][0] += len(dates)
            result[name][1].add(week)
    return {name: {"dates": counts, "weeks": len(weeks)} for name, (counts, weeks) in result.items()}


def descriptive(cells):
    weeks = week_totals(cells)
    return {
        "dates": sum(row[0] for row in weeks.values()),
        "weeks": len(weeks),
        "estimates": moments(weeks.values()) if weeks else [],
    }


def score(changes, excluded=()):
    all_cells = cells_for(changes, excluded)
    cells = {key: rows for key, rows in all_cells.items() if len(rows) >= 2}
    weeks = week_totals(cells)
    result = descriptive(cells)
    result.update(
        common_dates=sum(map(len, all_cells.values())),
        common_means=mean_changes(all_cells),
        singleton_cells=len(all_cells) - len(cells),
        kept_cells=len(cells),
        deployment_support=coverage_summary(cells),
    )
    counts = Counter(
        ("+" if x > 0 else "-" if x < 0 else "0") + ("+" if y > 0 else "-" if y < 0 else "0")
        for rows in cells.values() for _, x, y in rows
    )
    result["sign_counts"] = dict(sorted(counts.items()))
    if result["dates"] < 100 or result["weeks"] < 20:
        result["verdict"] = "insufficient coverage"
        return result
    intervals = bootstrap(weeks)
    p = permutation(cells)
    x, y, _, alignment = intervals
    contradicted = [
        name for name, opposite in (
            ("shallow rise", x[1] < 0), ("deep decline", y[0] > 0),
            ("negative alignment", alignment[0] > 0),
        ) if opposite
    ]
    supported = x[0] > 0 and y[1] < 0 and alignment[1] < 0 and p <= 0.025
    verdict = "contradicted" if contradicted else "directional support" if supported else "unresolved"
    result.update(intervals=intervals, lower_tail_p=p, contradicted=contradicted, verdict=verdict)
    drops = [moments(row for key, row in weeks.items() if key != dropped) for dropped in weeks]
    result["leave_one_week_ranges"] = [[min(metric), max(metric)] for metric in zip(*drops)]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, help="optional private output with every included date")
    args = parser.parse_args()
    changes, coverage = recorder_changes()
    all_sites = score(changes)
    s6 = {name for name in SHALLOW if name.endswith("_s6")}
    leave_one = {
        name: descriptive(cells_for(changes, {name}))
        for name in sorted(SHALLOW | DEEP)
    }
    deployment_ranges = [
        [min(metric), max(metric)]
        for metric in zip(*(row["estimates"] for row in leave_one.values() if row["estimates"]))
    ]
    print(json.dumps({
        "input_coverage": coverage,
        "all": all_sites,
        "without_s6": score(changes, s6),
        "leave_one_deployment": leave_one,
        "leave_one_deployment_ranges": deployment_ranges,
    }, indent=2))
    if args.cases:
        with args.cases.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["panel", "date", "shallow_pp", "deep_pp", "shallow_deployments", "deep_deployments"])
            for label, excluded in (("all", ()), ("without_s6", s6)):
                for (_, shallow, deep), rows in cells_for(changes, excluded).items():
                    if len(rows) >= 2:
                        for day, x, y in rows:
                            writer.writerow([label, day, x * UNIT, y * UNIT, " ".join(shallow), " ".join(deep)])


if __name__ == "__main__":
    main()
