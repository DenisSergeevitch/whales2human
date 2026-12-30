"""Pair the published depth signs with distance to a fixed middle point."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
import gzip
from hashlib import sha256
from itertools import combinations
import math
import subprocess

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
RELEASE = "88082edaae8bec698a3e16959898439d24224b44"
MANIFEST = "24c71f393fcaa7dbcb194f0b253cedf865a3e3c4a6e760820c4eb2c32dfc9d3e"
DEPLOYMENTS = ("BLE2017-501", "BLE2018-508", "BLE2018-384", "BLE2019-705")
TABLES = ("whales", "recordings", "minutes")
EPSILON = 1e-9
PUBLIC_COVERAGE = {"earlier": (56, 43, 11), "later": (38, 31, 6)}


def git_blob(revision, path):
    return subprocess.check_output(["git", "cat-file", "blob", f"{revision}:{path}"])


def index(rows, key):
    lookup = {}
    for row in rows:
        item = key(row)
        if item in lookup:
            raise ValueError(f"Non-unique key in {key.__name__}")
        lookup[item] = row
    return lookup


def load():
    expected = git_blob(BASE, "experiments/outer-depth/inputs.txt").decode().splitlines()
    paths = ["days.csv"] + [
        f"{table}/{device}.csv.gz" for table in TABLES for device in DEPLOYMENTS
    ]
    manifest = []
    data = {}
    for path in paths:
        blob = git_blob(RELEASE, "experiments/whale-minutes/" + path)
        if path == "days.csv":
            blob = blob.replace(b"\r\n", b"\n")
        manifest.append(f"{sha256(blob).hexdigest()}  {path}\n")
        if path.endswith(".gz"):
            blob = gzip.decompress(blob)
        data[path] = list(csv.DictReader(blob.decode("utf-8-sig").splitlines()))
    assert Counter(line.split()[0] for line in manifest) == Counter(expected)
    assert sha256("".join(manifest).encode()).hexdigest() == MANIFEST
    return data


def day_runs(days):
    first_later = min(day for device, day in days if device == DEPLOYMENTS[-1])
    last_earlier = max(day for device, day in days if device != DEPLOYMENTS[-1])
    groups = []
    previous = None
    for day in sorted({day for _, day in days}):
        date = datetime.strptime(day, "%Y%m%d").date()
        if previous is None or (date - previous).days > 1:
            groups.append([])
        groups[-1].append(day)
        previous = date
    labels = {}
    for ordinal, group in enumerate(groups, 1):
        period = "out"
        if group[-1] < first_later:
            period = "earlier"
        elif group[0] > last_earlier:
            period = "later"
        for day in group:
            labels[day] = (period, ordinal)
    return labels


def value(row, field):
    return float(row[field]) if row.get(field) else math.nan


def track_ok(row):
    return (
        value(row, "steady") >= 60
        and 0.5 <= value(row, "uneven") < 10
        and not (value(row, "interval") >= 1.4 and value(row, "low") >= 0.9)
    )


def minutes_by_track(rows):
    result = defaultdict(dict)
    for row in rows:
        if (math.isfinite(value(row, "depth")) and math.isfinite(value(row, "bearing"))
                and value(row, "interval") > 0):
            result[int(row["minute"])][int(row["whale"])] = row
    return result


def bearing_gap(left, right):
    difference = abs(Decimal(left["bearing"]) - Decimal(right["bearing"]))
    return min(difference, 360 - difference)


def pick_trio(rows, full_minutes):
    by_minute = minutes_by_track(rows)
    for minute in range(1, full_minutes - 1):
        prior, current = by_minute[minute - 1], by_minute[minute]
        ranked = []
        for triple in combinations(sorted(prior.keys() & current.keys()), 3):
            if len({value(current[track], "depth") for track in triple}) != 3:
                continue
            gap = min(
                bearing_gap(at[left], at[right])
                for at in (prior, current) for left, right in combinations(triple, 2)
            )
            if gap >= 20:
                ranked.append((-gap, triple))
        if ranked:
            triple = min(ranked)[1]
            roles = tuple(sorted(triple, key=lambda track: value(current[track], "depth")))
            return minute, roles
    return None


@dataclass(frozen=True)
class Episode:
    period: str
    run: int
    device: str
    start: str
    ordinal: int
    kind: str
    minute: int
    roles: tuple
    current: tuple
    later: tuple
    speedup: bool


def episodes(data, selector):
    days = index((row for row in data["days.csv"] if row["recorder"] in DEPLOYMENTS),
                 lambda row: (row["recorder"], row["day"]))
    labels = day_runs(days)
    issued = []
    for device in DEPLOYMENTS:
        files, tracks, minutes = (data[f"{table}/{device}.csv.gz"] for table in
                                  ("recordings", "whales", "minutes"))
        files = index(files, lambda row: row["recording"])
        tracks = index(tracks, lambda row: (row["recording"], int(row["whale"])))
        minutes = index(minutes, lambda row: (row["recording"], int(row["whale"]),
                                             int(row["minute"])))
        qualified = defaultdict(list)
        for (start, _), row in tracks.items():
            assert start in files and (device, start[:8]) in days
        for key, row in minutes.items():
            assert key[:2] in tracks
            if track_ok(tracks[key[:2]]):
                qualified[key[0]].append(row)
        for start, file in files.items():
            if int(file["whales"] or "0") < 3:
                continue
            period, run = labels[start[:8]]
            kind = days[device, start[:8]]["kind"]
            if period == "out" or kind == "other" or not value(file, "fit") >= 70:
                continue
            assert (period == "later") == (device == DEPLOYMENTS[-1])
            picked = selector(qualified[start], int(Decimal(file["seconds"]) // 60))
            if picked is None:
                continue
            minute, roles = picked
            u, m, v = roles
            current = tuple(minutes[start, track, minute] for track in roles)
            later = tuple(minutes.get((start, track, minute + 1), {}) for track in (u, v))
            prior_interval = minutes[start, m, minute - 1]["interval"]
            speedup = Decimal(prior_interval) >= Decimal(current[1]["interval"]) * Decimal("1.20")
            issued.append((period, run, device, start, kind, minute, roles, current, later, speedup))

    ordinals = Counter()
    for period, run, device, start, kind, minute, roles, current, later, speedup in sorted(
        issued, key=lambda fields: (fields[0], fields[3], fields[2])
    ):
        ordinals[period] += 1
        yield Episode(period, run, device, start, ordinals[period], kind, minute, roles,
                      current, later, speedup)


def coordinates(row):
    return tuple(value(row, field) for field in ("range", "bearing", "depth"))


def valid_point(point):
    radius, bearing, depth = point
    return math.isfinite(radius) and radius >= 0 and -180 <= bearing <= 180 and 0 <= depth <= 1500


def components(point, center):
    x, y, z = cartesian(point)
    cx, cy, cz = cartesian(center)
    return (x - cx) ** 2 + (y - cy) ** 2, (z - cz) ** 2


def cartesian(point):
    radius, bearing, depth = point
    radians = math.radians(bearing)
    return radius * math.cos(radians), radius * math.sin(radians), depth


def bound(point):
    radius = point[0]
    return math.hypot(0.05 * radius + 2 * radius * math.sin(math.radians(0.5)), 5)


@dataclass(frozen=True)
class Finding:
    episode: Episode
    inward: tuple = ()
    approach: tuple = ()
    decomposition: tuple = ()
    errors: tuple = ()

    @property
    def vertical_positive(self):
        return bool(self.inward) and min(self.inward) > 0

    @property
    def spatial_positive(self):
        return bool(self.approach) and min(self.approach) > EPSILON

    @property
    def strict_counterexample(self):
        return self.vertical_positive and bool(self.approach) and min(self.approach) < -EPSILON

    @property
    def both_nearer_in_depth(self):
        return bool(self.decomposition) and all(dz < 0 for _, dz in self.decomposition)

    @property
    def robust(self):
        return (
            self.strict_counterexample and min(self.inward) > 10
            and any(-movement > error + EPSILON for movement, error in zip(self.approach, self.errors))
        )


def measure(case, squared_components=components):
    shallow, middle, deep = map(coordinates, case.current)
    later_shallow, later_deep = map(coordinates, case.later)
    if not all(math.isfinite(point[2]) for point in (later_shallow, later_deep)):
        return Finding(case)
    inward = (later_shallow[2] - shallow[2], deep[2] - later_deep[2])
    if not all(map(valid_point, (shallow, middle, deep, later_shallow, later_deep))):
        return Finding(case, inward)
    approach, decomposition, errors = [], [], []
    for current, later in ((shallow, later_shallow), (deep, later_deep)):
        h0, z0 = squared_components(current, middle)
        h1, z1 = squared_components(later, middle)
        approach.append(math.sqrt(h0 + z0) - math.sqrt(h1 + z1))
        decomposition.append((h1 - h0, z1 - z0))
        errors.append(bound(current) + bound(later) + 2 * bound(middle))
    return Finding(case, inward, tuple(approach), tuple(decomposition), tuple(errors))


def coverage(rows):
    measured = [row for row in rows if row.inward]
    return len(rows), len(measured), len({row.episode.run for row in measured})


def summarize(rows):
    complete = [row for row in rows if row.approach]
    cells = Counter((row.vertical_positive, row.spatial_positive) for row in complete)
    vertical = [row for row in complete if row.vertical_positive]
    strict = [row for row in vertical if row.strict_counterexample]
    speedups = [row for row in vertical if row.episode.speedup]
    return {
        "issued": len(rows),
        "depth": sum(bool(row.inward) for row in rows),
        "geometry": len(complete),
        "vertical depth-only-or-complete": sum(row.vertical_positive for row in rows),
        "both": cells[True, True],
        "vertical only": cells[True, False],
        "spatial only": cells[False, True],
        "neither": cells[False, False],
        "strict": len(strict),
        "strict without vertical overshoot": sum(row.both_nearer_in_depth for row in strict),
        "robust": sum(row.robust for row in strict),
        "fast vertical": len(speedups),
        "fast missed": sum(not row.spatial_positive for row in speedups),
        "fast strict": sum(row.strict_counterexample for row in speedups),
    }


def report(findings):
    for period in PUBLIC_COVERAGE:
        rows = [row for row in findings if row.episode.period == period]
        assert coverage(rows) == PUBLIC_COVERAGE[period], (period, coverage(rows))
        counts = summarize(rows)
        print(period, " | ".join(f"{field}={count}" for field, count in counts.items()))
        baseline = counts["both"] + counts["spatial only"]
        vertical = counts["both"] + counts["vertical only"]
        print(f"  both spatial given vertical: {counts['both']}/{vertical}; "
              f"unconditioned: {baseline}/{counts['geometry']}")
        print(f"  missing depth={counts['issued'] - counts['depth']}; "
              f"additional missing geometry={counts['depth'] - counts['geometry']}")
        deletion = []
        undefined = 0
        for run in sorted({row.episode.run for row in rows}):
            remaining = summarize([row for row in rows if row.episode.run != run])
            denominator = remaining["both"] + remaining["vertical only"]
            if denominator:
                deletion.append(remaining["strict"] / denominator)
            else:
                undefined += 1
        span = f"{min(deletion):.4f} to {max(deletion):.4f}" if deletion else "undefined"
        print(f"  delete one run strict fraction: {span}; undefined={undefined}")
        for label, subset in (
            ("without BLE2018-384", [row for row in rows if row.episode.device != "BLE2018-384"]),
            ("with sperm day kind", [row for row in rows if row.episode.kind == "sperm"]),
        ):
            result = summarize(subset)
            print(f"  {label}: strict={result['strict']}/{result['both'] + result['vertical only']}, "
                  f"robust={result['robust']}, geometry={result['geometry']}/{result['issued']}")
        print("  strict counterexamples: issue, run, U/V inward and approach (m), U/V horizontal and vertical change (m^2)")
        for row in rows:
            if row.strict_counterexample:
                magnitudes = row.inward + row.approach + sum(row.decomposition, ())
                formatted = " ".join(f"{value:+.3f}" for value in magnitudes)
                print(f"    {row.episode.ordinal:2} {row.episode.run:3} {formatted}")


if __name__ == "__main__":
    report([measure(case) for case in episodes(load(), pick_trio)])
