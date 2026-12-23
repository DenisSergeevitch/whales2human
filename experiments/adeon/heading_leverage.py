"""Replay the shared-course bearing contrast and audit its station-day leverage."""
import csv
import hashlib
import math
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
SHA256 = {
    "windows": "e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f",
    "pairs": "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
    "days": "abfdd243e9df3f15e8176a8f93c2600da47f91be0f16a64d1ffc6683d03f0333",
}
HEAVY = {"ble20200626", "ble20200706"}
METRICS = ("common", "same", "across", "opposite")


def rows(name):
    path = HERE / f"heading-{name}.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256[name]:
        raise ValueError(f"{path.name}: input digest differs")
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def pair_windows():
    metadata = {}
    tracks = defaultdict(dict)
    for row in rows("windows"):
        rec, day = row["recording"], row["station_day"]
        whale, window, length = (int(row[col]) for col in ("whale", "window", "windows"))
        track = tracks[rec, whale]
        if whale < 0 or not 0 <= window < length or window in track:
            raise ValueError(f"{rec}: invalid or duplicate track window")
        if metadata.setdefault(rec, (day, length)) != (day, length):
            raise ValueError(f"{rec}: inconsistent recording metadata")
        track[window] = tuple(float(row[col]) for col in ("speed", "error", "bearing"))

    seen = set()
    for row in rows("pairs"):
        rec = row["recording"]
        a, b = sorted((int(row["whale_a"]), int(row["whale_b"])))
        key = rec, a, b
        if a < 0 or a == b or key in seen:
            raise ValueError(f"{rec}: invalid or duplicate pair {a}, {b}")
        seen.add(key)
        first, second = tracks[rec, a], tracks[rec, b]
        for index in sorted(first.keys() & second.keys()):
            va, ea, ba = first[index]
            vb, eb, bb = second[index]
            if not (math.isfinite(va) and math.isfinite(vb)):
                continue
            if not all(map(math.isfinite, (ea, eb, ba, bb))):
                raise ValueError(f"{rec}: non-finite error or bearing in joined pair")
            c = math.cos(ba - bb)
            product = va * vb
            w = 1 / ((ea ** 2 + 0.7 ** 2) * (eb ** 2 + 0.7 ** 2))
            yield metadata[rec][0], c, product, w


def totals(windows):
    bins = {name: defaultdict(list) for name in METRICS}
    for day, c, product, w in windows:
        bins["common"][day].append((w * c * product, w * c ** 2))
        name = "same" if c > 0.5 else "opposite" if c < -0.5 else "across"
        bins[name][day].append((w * product, w))
    return {
        name: {
            day: (len(items), math.fsum(num for num, _ in items), math.fsum(den for _, den in items))
            for day, items in sorted(by_day.items())
        }
        for name, by_day in bins.items()
    }


def ratio(parts):
    return math.fsum(num for _, num, _ in parts) / math.fsum(den for _, _, den in parts)


def count(parts):
    return sum(n for n, _, _ in parts)


def published_check(metrics):
    common = metrics["common"]
    saved = {
        row["station_day"]: (int(row["pair_windows"]), float(row["weight"]) * float(row["common_velocity_m2_s2"]),
                             float(row["weight"]))
        for row in rows("days") if int(row["pair_windows"]) > 0
    }
    if {day: part[0] for day, part in common.items()} != {day: part[0] for day, part in saved.items()}:
        raise ValueError("Station-day pair-window counts differ from heading-days.csv")

    def close(label, got, expected, tolerance=0.001):
        if abs(got - expected) > tolerance:
            raise ValueError(f"{label}: got {got}, expected {expected}")

    for subset, keys, target_n, target_days, target_score in (
        ("all days", common.keys(), 2830, 31, 0.173),
        ("without two days", common.keys() - HEAVY, 1261, 29, 0.088),
    ):
        parts = [common[key] for key in sorted(keys)]
        saved_parts = [saved[key] for key in sorted(keys)]
        if (count(parts), len(keys)) != (target_n, target_days):
            raise ValueError(f"{subset}: published totals differ")
        close(subset, ratio(parts), target_score)
        close(f"{subset}, saved day totals", ratio(parts), ratio(saved_parts))
        print(f"Replay {subset}: {count(parts)} rows, {len(keys)} days, {ratio(parts):+.4f}"
              f" (saved day totals {ratio(saved_parts):+.4f})")

    for name, target in (("same", 0.124), ("opposite", -0.259)):
        close(name, ratio(list(metrics[name].values())), target)
    for label, by_day in (("joined", common), ("saved", saved)):
        share = sum(by_day[d][2] for d in HEAVY) / sum(part[2] for part in by_day.values())
        close(f"{label}, published two-day denominator share", share, 0.53, 0.005)
        if label == "joined":
            joined_share = share
        else:
            close("joined versus saved denominator share", joined_share, share, 0.005)


def percentile(sorted_draws, probability):
    index = probability * (len(sorted_draws) - 1)
    lower = int(index)
    fraction = index - lower
    return sorted_draws[lower] + fraction * (sorted_draws[lower + 1] - sorted_draws[lower])


def intervals(parts):
    if len(parts) < 3:
        return "no interval (fewer than 3 days)"
    rng = random.Random(1254)
    draws = ([], [])
    day_means = [num / den for _, num, den in parts]
    for _ in range(10_000):
        selected = rng.choices(range(len(parts)), k=len(parts))
        draws[0].append(ratio([parts[i] for i in selected]))
        draws[1].append(statistics.mean(day_means[i] for i in selected))
    bounds = []
    for values in draws:
        values.sort()
        bounds.append((percentile(values, 0.025), percentile(values, 0.975)))
    return " ".join(f"[{low:+.4f}, {high:+.4f}]" for low, high in bounds)


def report(metrics):
    for name, by_day in metrics.items():
        parts = list(by_day.values())
        total_den = sum(den for _, _, den in parts)
        heavy = [by_day[day] for day in sorted(HEAVY & by_day.keys())]
        top = min(by_day, key=lambda day: (-by_day[day][2], day))
        print(f"\n{name}: {count(parts)} rows, {len(parts)} days, denominator {total_den:.4f}; "
              f"two days {count(heavy) / count(parts):.1%} rows / "
              f"{sum(den for _, _, den in heavy) / total_den:.1%} weight; "
              f"largest {top} ({by_day[top][2] / total_den:.1%})")
        sites = defaultdict(Counter)
        for day, (n, num, den) in by_day.items():
            sites[day[:3]].update(rows=n, days=1, denominator=den)
            estimate = f"{num / den:+.4f}" if den > 0 else "abstain"
            print(f"  {day} n={n} weight={den:.4f} mean={estimate}")
        for site, summary in sorted(sites.items()):
            print(f"  {site} {summary['rows']} rows, {summary['days']} days, "
                  f"{summary['denominator'] / total_den:.1%} weight")
        if name in ("same", "opposite"):
            exceptions = [day for day, (_, num, den) in by_day.items()
                          if den > 0 and (num <= 0 if name == "same" else num >= 0)]
            print("  sign exceptions:", ", ".join(exceptions) or "none")
        for label, removed in (("all", set()), ("drop two", HEAVY)):
            group = [part for day, part in by_day.items() if day not in removed and part[2] > 0]
            omitted = len(metrics["common"].keys() - removed) - len(group)
            if not group:
                print(f"  {label}: no eligible days, {omitted} abstentions")
                continue
            equal = statistics.mean(num / den for _, num, den in group)
            print(f"  {label}: {count(group)} rows, {len(group)} days, {omitted} abstentions, "
                  f"pooled {ratio(group):+.4f} / equal {equal:+.4f} {intervals(group)}")


if __name__ == "__main__":
    results = totals(pair_windows())
    published_check(results)
    report(results)
