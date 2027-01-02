"""Independent one-pass pressure replay and geometric check of T-3068."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from hashlib import file_digest
from io import TextIOWrapper
import json
from math import atan2, cos, fsum, hypot, isclose, isfinite, radians, sin
from pathlib import Path
from statistics import median
from zipfile import ZipFile

IDS = set("""4400837 4405841 4405843 4405963 4400829 4405883
4405910 4405922 4700837 4810843""".split())
SETTINGS = [
    ("primary", 600_000, 500, 0),
    ("young_fix", 300_000, 500, 0),
    ("large_margin", 600_000, 1000, 0),
    ("clock", 600_000, 500, 2000),
]


def utc(value):
    dt = datetime.fromisoformat(value).replace(tzinfo=timezone.utc)
    return int(dt.timestamp()) * 1000 + dt.microsecond // 1000


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def mean(values):
    values = list(values)
    return fsum(values) / len(values)


def pressure_prefixes(folder):
    """Save the issue at the actual crossing, before reading the rest of that run."""
    states = {}
    devices = defaultdict(set)
    counts = Counter()
    events = []

    def close(tag, state, complete):
        case = state["case"]
        if case is None:
            return
        history = state["history"]
        depths = state["depths"]
        result = ("incomplete" if not complete else
                  "deep" if max(depths) >= 200 else "shallow")
        y = None
        if result == "deep":
            cutoff = max(depths) * .8
            y = median(z for z in depths if z >= cutoff)
        counts[("issued_" if case[4] else "cold_") + result] += 1
        if case[4]:
            events.append((tag, *case[:3], case[3], result, *case[4], y))
        if result == "deep":
            history.append((case[1], case[2], y))
        state["case"] = None

    with ZipFile(folder / "accessory.csv.zip") as archive:
        members = [m for m in archive.namelist()
                   if m.endswith("-accessory.csv") and "__MACOSX" not in m.split("/")]
        member, = members
        with archive.open(member) as byte_stream:
            stream = TextIOWrapper(byte_stream, encoding="utf-8-sig")
            reader = csv.DictReader(stream)
            for raw in reader:
                tag = raw["individual-local-identifier"]
                devices[tag].add(raw["tag-local-identifier"])
                t = utc(raw["timestamp"])
                z = -float(raw["bar:barometric-depth"] or "nan")
                state = states.get(tag)
                if state is not None and (t != state["last"] + 1000 or not isfinite(z)):
                    close(tag, state, False)
                    states.pop(tag)
                    state = None
                if not isfinite(z):
                    continue
                if state is None:
                    states[tag] = dict(first=t, last=t, z=z, shallow=t if z < 10 else None,
                                       history=[], depths=[], case=None)
                    continue

                if z < 10 <= state["z"]:
                    close(tag, state, True)
                    state["shallow"] = t
                elif z >= 10 > state["z"] and t - state["first"] > 60_000:
                    past = state["history"]
                    old = [(h[0], h[1]) for h in past[-1:-3:-1]]
                    issue = (mean(h[2] for h in past), past[-1][2], past[-2][2]) if len(past) >= 2 else ()
                    state["case"] = (state["first"], t, state["shallow"], old, issue)
                    state["depths"] = []
                if state["case"] is not None:
                    state["depths"].append(z)
                state["last"], state["z"] = t, z
    for tag, state in states.items():
        close(tag, state, False)
    if set(devices) != IDS:
        raise ValueError("unexpected tag set")
    return events, counts, {tag: next(iter(ds)) for tag, ds in devices.items() if len(ds) == 1 and "" not in ds}


def position_index(path, devices):
    out = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for record in csv.DictReader(stream):
            animal = record["individual-local-identifier"]
            if animal not in devices or record["tag-local-identifier"] != devices[animal]:
                continue
            if record["visible"].casefold() != "true" or record["manually-marked-outlier"].casefold() == "true":
                continue
            sv, lat, lon = (float(record[s] or "nan") for s in
                            ("gps:satellite-count", "location-lat", "location-long"))
            if isfinite(sv) and sv >= 5 and abs(lat) <= 90 and abs(lon) <= 180:
                out[animal][utc(record["timestamp"])].append((lat, lon))
    return {tag: [(t, p[0]) for t, p in sorted(out[tag].items()) if len(set(p)) == 1]
            for tag in IDS}


def dot_arc(p, q):
    def vector(a):
        lat, lon = map(radians, a)
        return cos(lat) * cos(lon), cos(lat) * sin(lon), sin(lat)

    a, b, c = vector(p)
    x, y, z = vector(q)
    return 6_371_008.8 * atan2(hypot(b*z-c*y, c*x-a*z, a*y-b*x), a*x+b*y+c*z)


def locate(series, starts, identified, max_age, margin, clock_test):
    selected = []
    for begin, surface in starts:
        # Truncate the location stream at the forecast time before applying any other screen.
        available = (row for row in series if row[0] < begin)
        valid = [(begin - fix, p) for fix, p in available
                 if all(surface <= fix + delta < begin and begin - fix - delta <= max_age
                        for delta in (-clock_test, clock_test))]
        selected.append(valid[-1] if valid else (None, None))
    ages, points = zip(*selected)
    result = [list(ages), None, None]
    if not identified:
        status = "identity"
    elif starts[0][0] - starts[2][0] > 21_600_000:
        status = "old"
    elif None in points:
        status = "missing"
    else:
        recent, earlier = (dot_arc(points[0], point) for point in points[1:])
        result[1:] = recent, earlier
        status = "older" if recent - earlier >= margin else "recent" if earlier - recent >= margin else "unresolved"
    return [status, *result]


def checked_rows(folder):
    if digest(folder / "accessory.csv.zip") != "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c":
        raise ValueError("wrong pressure release")
    if digest(folder / "gps.csv") != "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599":
        raise ValueError("wrong GPS release")
    events, counts, devices = pressure_prefixes(folder)
    positions = position_index(folder / "gps.csv", devices)
    if (sum(counts.values()), len(events), counts["issued_deep"]) != (7852, 7754, 2089):
        raise ValueError(f"pressure benchmark disagrees: {counts}")
    rows = []
    for tag, piece, start, surface, history, reason, m, l1, l2, y in events:
        views = {name: locate(positions[tag], [(start, surface), *history], tag in devices,
                              age, margin, jitter)
                 for name, age, margin, jitter in SETTINGS}
        w = .482629378693640
        p1, p2 = [(1 - w) * m + w * previous for previous in (l1, l2)]
        loss = [(y - p1)**2, (y - p2)**2] if y is not None else None
        rows.append([tag, piece, start, reason, m, l1, l2, y, views, [p1, p2], loss])
    return rows


def compare(actual, expected, field="ledger"):
    if isinstance(expected, dict):
        if actual.keys() != expected.keys():
            raise ValueError(f"different keys at {field}")
        for key, item in expected.items():
            compare(actual[key], item, f"{field}.{key}")
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            raise ValueError(f"different lengths at {field}")
        for i, item in enumerate(expected):
            compare(actual[i], item, f"{field}.{i}")
    elif isinstance(expected, float):
        if not isclose(actual, expected, abs_tol=1e-6, rel_tol=1e-10):
            raise ValueError(f"numeric disagreement at {field}")
    elif actual != expected:
        raise ValueError(f"disagreement at {field}")


def summarize(rows, panel, side):
    issued = Counter(row[8][panel][0] for row in rows)
    scored = Counter(row[8][panel][0] for row in rows if row[7] is not None)
    samples = defaultdict(list)
    for tag, _, _, _, _, _, _, outcome, views, forecasts, _ in rows:
        if outcome is not None and views[panel][0] == side:
            recent, older = forecasts
            samples[tag].append((abs(outcome - recent), abs(outcome - older)))

    metrics = ("mse_recent", "mse_older", "mae_recent", "mae_older")
    by_tag = {}
    for tag, pairs in sorted(samples.items()):
        values = (mean(a**2 for a, _ in pairs), mean(b**2 for _, b in pairs),
                  mean(a for a, _ in pairs), mean(b for _, b in pairs))
        by_tag[tag] = {
            "n": len(pairs), **dict(zip(metrics, values)),
            "wins_losses_ties": [sum(a > b for a, b in pairs), sum(a < b for a, b in pairs),
                                 sum(a == b for a, b in pairs)],
        }
    groups = defaultdict(list)
    for tag, values in by_tag.items():
        groups["2007" if tag.startswith("44") else tag].append(values)
    group_means = [{key: mean(row[key] for row in group) for key in metrics}
                   for group in groups.values()]
    pooled = {key: mean(group[key] for group in group_means) for key in metrics} if groups else None
    return {"check": panel, "side": side, "issued": dict(issued), "scored": dict(scored),
            "by_tag": by_tag, "all_pooled_descriptive": pooled,
            "cases_all": sum(row["n"] for row in by_tag.values()),
            "cases_supported": sum(row["n"] for row in by_tag.values() if row["n"] >= 10)}


def compare_reports(reports, path):
    with path.open(encoding="utf-8") as stream:
        production = [json.loads(line) for line in stream]
    by_panel = {row["accuracy"]: row for row in production if "accuracy" in row}
    mirror, = [row for row in production if "mirror" in row]
    for report in reports:
        if report["side"] == "older":
            target = by_panel[report["check"]]
            for tag, values in report["by_tag"].items():
                compare(values, {key: target["by_tag"][tag][key] for key in values})
            pool = target["all_pooled_descriptive"]
        else:
            for key in ("cases_all", "cases_supported"):
                compare(report[key], mirror[key])
            pool = mirror["all_groups_and_pool_descriptive"][1]
        observed = report["all_pooled_descriptive"]
        compare(observed, {key: pool[key] for key in observed} if observed is not None else None)
    print("independent descriptive summaries agree, including mirror support")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--against", type=Path, help="compare to the production private ledger")
    parser.add_argument("--against-report", type=Path, help="compare to scorer JSONL stdout")
    args = parser.parse_args()
    rows = checked_rows(args.folder)
    if args.against:
        production = json.loads(args.against.read_text(encoding="utf-8"))
        compare(sorted(rows, key=lambda row: row[:3]), sorted(production, key=lambda row: row[:3]))
        print(f"prefix and independent row check agrees on {len(rows)} issues")
    reports = [summarize(rows, name, "older") for name, *_ in SETTINGS]
    reports.append(summarize(rows, "primary", "recent"))
    for report in reports:
        print(json.dumps(report))
    if args.against_report:
        compare_reports(reports, args.against_report)


if __name__ == "__main__":
    main()
