"""Frozen T-2734 detector ranking with optional off-tree case trace."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import asdict, dataclass
from datetime import date
from fractions import Fraction
import gzip
import hashlib
from itertools import accumulate
import json
import math
from pathlib import Path
import random
import re
import subprocess


BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
BLOBS = {
    2023: "4f63a5dec992ea7c2f935dccd087e0b3b2488445",
    2024: "e149be2535b68ded33e743c538744c7b638a8c45",
    2025: "86e4ffbd4538086ebdf60f7aa8df22c9e74c29b4",
}


@dataclass(frozen=True)
class Day:
    whale: str
    laid: str
    noise: tuple


@dataclass(frozen=True)
class Candidate:
    day: date
    cutoff: int
    age: int
    count: int
    anchor_noise: int
    gap_noise: int
    plants: int
    residual: float
    arm: str

    @property
    def block(self):
        return self.day.year, (self.day.timetuple().tm_yday - 1) // 28


def read_days(year):
    path = f"experiments/killer-whales-monterey/minutes/{year}.csv.gz"
    raw = subprocess.check_output(["git", "show", f"{BASE}:{path}"])
    header = f"blob {len(raw)}\0".encode("ascii")
    if hashlib.sha1(header + raw).hexdigest() != BLOBS[year]:
        raise ValueError(f"unverified input {path}")
    days = {}
    for row in csv.DictReader(gzip.decompress(raw).decode("utf-8").splitlines()):
        day = date.fromisoformat(row["day"])
        noise = tuple(accumulate(map(int, row["noise"].split())))
        if (
            day.isoformat() != row["day"] or day.year != year or day in days
            or len(noise) != 1440
            or any(re.fullmatch(r"[0-9a-fA-F]{360}", row[key]) is None for key in ("whale", "laid"))
        ):
            raise ValueError(f"malformed or duplicate day {row['day']}")
        days[day] = Day(row["whale"], row["laid"], noise)
    return dict(sorted(days.items()))


def bits(hex_field, start, stop):
    """Read only requested bit indices (the surrounding nibble may be read)."""
    return [
        (int(hex_field[index // 4], 16) >> (3 - index % 4)) & 1
        for index in range(start, stop)
    ]


def covered(noise):
    previous = None
    repeated = 0
    for value in noise:
        repeated = repeated + 1 if value == previous else 1
        if value <= -2399 or repeated == 15:
            return False
        previous = value
    return True


def calibration(days):
    total, found = Counter(), Counter()
    for row in days.values():
        for start in range(0, 1440, 15):
            noise = row.noise[start:start + 15]
            if covered(noise):
                for value, hit in zip(noise, bits(row.laid, start, start + 15)):
                    total[value // 30] += 1
                    found[value // 30] += hit
    return {key: Fraction(found[key] + 1, count + 2)
            for key, count in total.items() if count >= 100}


def classify(day, row, cutoff, curve):
    start = cutoff - 30
    split = cutoff - 15
    if not covered(row.noise[start:cutoff]):
        return "prefix_coverage", None
    anchor = bits(row.whale, start, split)
    if not any(anchor):
        return "no_anchor", None
    if any(bits(row.whale, split, cutoff)):
        return "gap_has_mark", None
    gap_noise = row.noise[split:cutoff]
    keys = [value // 30 for value in gap_noise]
    if any(key not in curve for key in keys):
        return "uncalibrated", None
    plants = sum(bits(row.laid, split, cutoff))
    residual = plants - sum(curve[key] for key in keys)
    if residual <= Fraction(-3, 2):
        arm = "low"
    elif residual >= Fraction(3, 2):
        arm = "high"
    else:
        arm = "middle"
    return arm, Candidate(
        day, cutoff, 16 + anchor[::-1].index(1), sum(anchor),
        sorted(row.noise[start:split])[7], sorted(gap_noise)[7],
        plants, float(residual), arm,
    )


def distance(new, old):
    days = (new.day - old.day).days
    if not (0 < days <= 14 and old.arm != new.arm and old.cutoff // 360 == new.cutoff // 360):
        return None
    age = abs(new.age - old.age)
    count = abs(new.count - old.count)
    anchor = abs(new.anchor_noise - old.anchor_noise)
    gap = abs(new.gap_noise - old.gap_noise)
    if age <= 3 and count <= 2 and anchor <= 20 and gap <= 20:
        return age, count, anchor + gap, days, abs(new.cutoff - old.cutoff), old.day, old.cutoff
    return None


def match(days, curve):
    stats, candidates, pairs = Counter(days=len(days)), [], []
    pool = []
    block = None
    for day, row in days.items():
        for cutoff in range(30, 1426, 45):
            stats["opportunities"] += 1
            status, candidate = classify(day, row, cutoff, curve)
            stats[status] += 1
            if candidate is None or status == "middle":
                continue
            candidates.append(candidate)
            if candidate.block != block:
                block = candidate.block
                pool.clear()
            pool = [old for old in pool if (day - old.day).days <= 14]
            peers = [(distance(candidate, old), index) for index, old in enumerate(pool)]
            eligible = [(rank, index) for rank, index in peers if rank is not None]
            if not eligible:
                pool.append(candidate)
                continue
            _, index = min(eligible)
            old = pool.pop(index)
            pairs.append((candidate, old) if candidate.arm == "low" else (old, candidate))
    return stats, candidates, pairs


def target_covered(candidate, days):
    row = days[candidate.day]
    start = candidate.cutoff
    return covered(row.noise[start:start + 15])


def target(candidate, days):
    row = days[candidate.day]
    start = candidate.cutoff
    return int(any(bits(row.whale, start, start + 15))), sum(bits(row.laid, start, start + 15))


def quantile(values, probability):
    sorted_values = sorted(values)
    position = probability * (len(sorted_values) - 1)
    left, right = math.floor(position), math.ceil(position)
    return sorted_values[left] + (position - left) * (sorted_values[right] - sorted_values[left])


def rates(counts):
    both, neither, low, high, low_plants, high_plants = counts
    pairs = both + neither + low + high
    return (
        (both + low) / pairs, (both + high) / pairs, (low - high) / pairs,
        low / (low + high) if low + high else None,
        low_plants / (15 * pairs), high_plants / (15 * pairs),
        (low_plants - high_plants) / (15 * pairs),
    )


def add_counts(block_counts):
    return tuple(map(sum, zip(*block_counts)))


def intervals(block_counts):
    rng = random.Random(2734)
    samples = [[] for _ in range(7)]
    years = [[block_counts[key] for key in sorted(block_counts) if key[0] == year]
             for year in (2024, 2025)]
    for _ in range(10_000):
        selected = [group[rng.randrange(len(group))] for group in years for _ in group]
        for index, value in enumerate(rates(add_counts(selected))):
            if value is not None:
                samples[index].append(value)
    return [(quantile(values, 0.025), quantile(values, 0.975)) if values else None
            for values in samples], 10_000 - len(samples[3])


def write_trace(trace, destination):
    if destination is not None:
        path = Path(destination)
        path.write_text("".join(json.dumps(row, default=str) + "\n" for row in trace), encoding="utf-8")


def report(trace_path=None):
    curve = calibration(read_days(2023))
    print(f"Calibration 2023: {len(curve)} supported noise bins")
    block_pairs, trace = defaultdict(list), []
    complete_days = {}
    for year in (2024, 2025):
        days = read_days(year)
        complete_days.update(days)
        counts, candidates, pairs = match(days, curve)
        observed_arms = {case for pair in pairs for case in pair}
        for case in candidates:
            if case not in observed_arms:
                trace.append({"status": "unmatched", **asdict(case)})
        kept = 0
        for low, high in pairs:
            check = [target_covered(case, days) for case in (low, high)]
            if all(check):
                block_pairs[low.block].append((low, high))
                kept += 1
            else:
                trace.append({"status": "target_coverage", "low": asdict(low),
                              "high": asdict(high), "target_covered": check})
        print(f"Coverage {year}: " + ", ".join(f"{key}={counts[key]}" for key in (
            "days", "opportunities", "prefix_coverage", "no_anchor", "gap_has_mark",
            "uncalibrated", "middle", "low", "high",
        )) + f", matched={len(pairs)}, covered={kept}")
    per_year = {year: sum(len(pairs) for block, pairs in block_pairs.items() if block[0] == year)
                for year in (2024, 2025)}
    total = sum(per_year.values())
    print(f"Coverage gate: {total} pairs, {len(block_pairs)} blocks; " +
          ", ".join(f"{year}={count}" for year, count in per_year.items()))
    if total < 40 or len(block_pairs) < 8 or min(per_year.values()) < 10:
        for pairs in block_pairs.values():
            for low, high in pairs:
                trace.append({"status": "unscored_pair", "low": asdict(low), "high": asdict(high)})
        write_trace(trace, trace_path)
        print("Verdict: coverage only")
        return
    blocks = {}
    years = defaultdict(Counter)
    days_used = set()
    for block, pairs in sorted(block_pairs.items()):
        tally = [0] * 6
        for low, high in pairs:
            low_mark, low_plants = target(low, complete_days)
            high_mark, high_plants = target(high, complete_days)
            joint = {(1, 1): 0, (0, 0): 1, (1, 0): 2, (0, 1): 3}
            tally[joint[low_mark, high_mark]] += 1
            tally[4] += low_plants
            tally[5] += high_plants
            days_used.update((low.day, high.day))
            trace.append({"status": "scored", "block": block, "weight": 1,
                          "low": asdict(low), "high": asdict(high),
                          "low_mark": low_mark, "high_mark": high_mark,
                          "low_target_plants": low_plants, "high_target_plants": high_plants})
        blocks[block] = tally
        years[block[0]].update({index: count for index, count in enumerate(tally)})
    joint = add_counts(blocks.values())
    values = rates(joint)
    limits, empty_rounds = intervals(blocks)
    print(f"Joint: both={joint[0]} neither={joint[1]} low_only={joint[2]} high_only={joint[3]}")
    print(f"Independent grouping: {len(blocks)} blocks, {len(days_used)} distinct UTC days")
    for label, value, interval in zip(
        ("Low recovery arm", "High recovery arm", "Low minus high", "Discordant rank",
         "Low target plant recovery", "High target plant recovery", "Target plant difference"),
        values, limits,
    ):
        if value is None:
            print(f"{label}: unavailable")
        else:
            print(f"{label}: {100 * value:.3f}% (95% {100 * interval[0]:.3f} to {100 * interval[1]:.3f})")
    print(f"Tied baseline discordant rank: 50.000%; zero-discordance draws={empty_rounds}")
    largest = min(blocks, key=lambda key: (-len(block_pairs[key]), key))
    without = rates(add_counts(value for key, value in blocks.items() if key != largest))[2]
    year_tallies = {year: tuple(counts[index] for index in range(6)) for year, counts in years.items()}
    directions = []
    for year, counts in sorted(year_tallies.items()):
        delta = rates(counts)[2]
        directions.append(delta)
        print(f"Year {year}: joint={counts[:4]}; low minus high={100 * delta:.3f} pp")
    print(f"Omit largest block {largest}: {100 * without:.3f} pp")
    if joint[2] + joint[3] < 10 or any(counts[2] + counts[3] == 0 for counts in year_tallies.values()):
        verdict = "inconclusive, sparse discordances"
    elif values[2] < 0:
        verdict = "directional forecast failed"
    elif (values[2] >= 0.05 and limits[2][0] > 0 and min(directions) > 0
          and without > 0 and abs(values[6]) <= 0.05):
        verdict = "ranking held on reused data"
    else:
        verdict = "did not meet the fixed forecast"
    print(f"Verdict: {verdict}")
    print("Five-point effect: " + ("excluded at this support" if limits[2][1] < 0.05 else "unresolved"))
    write_trace(trace, trace_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", help="optional private JSONL trace")
    report(parser.parse_args().trace)
