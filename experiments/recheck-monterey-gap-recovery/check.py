"""Independent scalar coverage recount and synthetic cutoff checks for T-2734."""
from collections import Counter
import csv
from datetime import date
from fractions import Fraction
import gzip
from io import StringIO
import json
from pathlib import Path
import runpy
import statistics
import subprocess
import sys


TREE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
DIRECTORY = "experiments/killer-whales-monterey/minutes"


def table(year):
    raw = subprocess.check_output(["git", "show", f"{TREE}:{DIRECTORY}/{year}.csv.gz"])
    for row in csv.DictReader(StringIO(gzip.decompress(raw).decode("utf-8"))):
        running = 0
        samples = []
        for delta in row["noise"].split():
            running += int(delta)
            samples.append(running)
        yield date.fromisoformat(row["day"]), row["whale"], row["laid"], samples


def observed(values):
    if min(values) <= -2399:
        return False
    return all(len(set(values[index:index + 15])) > 1 for index in range(len(values) - 14))


def mark(hexadecimal, minute):
    binary = f"{int(hexadecimal[minute >> 2], 16):04b}"
    return int(binary[minute & 3])


def recovery_baseline():
    hit, size = Counter(), Counter()
    for _, _, planted, noise in table(2023):
        for group in range(96):
            start = group * 15
            if not observed(noise[start:start + 15]):
                continue
            for index in range(start, start + 15):
                cell = noise[index] // 30
                hit[cell] += mark(planted, index)
                size[cell] += 1
    return {cell: Fraction(hit[cell] + 1, n + 2) for cell, n in size.items() if n >= 100}


def collect(year, baseline):
    by_day = {}
    population = []
    counters = Counter()
    for day, natural, planted, noise in table(year):
        by_day[day] = noise
        for i in range(32):
            start = 45 * i
            end = start + 30
            counters["opportunities"] += 1
            if not observed(noise[start:end]):
                counters["prefix_coverage"] += 1
                continue
            marked = [minute for minute in range(start, end - 15) if mark(natural, minute)]
            if not marked:
                counters["no_anchor"] += 1
                continue
            if any(mark(natural, minute) for minute in range(end - 15, end)):
                counters["gap_has_mark"] += 1
                continue
            quiet = range(end - 15, end)
            try:
                expected = sum(baseline[noise[minute] // 30] for minute in quiet)
            except KeyError:
                counters["uncalibrated"] += 1
                continue
            score = sum(mark(planted, minute) for minute in quiet) - expected
            arm = 1 if score >= Fraction(3, 2) else -1 if score <= Fraction(-3, 2) else 0
            counters[{-1: "low", 0: "middle", 1: "high"}[arm]] += 1
            if arm:
                population.append((
                    day.toordinal(), end, arm, end - marked[-1], len(marked),
                    statistics.median(noise[start:end - 15]),
                    statistics.median(noise[end - 15:end]),
                ))
    used, complete = set(), set()
    for current_index, current in enumerate(population):
        if current_index in used:
            continue
        day, moment, arm, age, number, old_noise, near_noise = current
        year_start = date(year, 1, 1).toordinal()
        first_day = day - (day - year_start) % 28
        choices = []
        for index in range(current_index):
            if index in used:
                continue
            earlier, clock, side, earlier_age, earlier_count, far, near = population[index]
            if earlier < first_day or not 0 < day - earlier <= 14:
                continue
            if side == arm or clock // 360 != moment // 360:
                continue
            difference = abs(age - earlier_age), abs(number - earlier_count), abs(old_noise - far), abs(near_noise - near)
            if any(value > limit for value, limit in zip(difference, (3, 2, 20, 20))):
                continue
            choices.append((*difference[:2], sum(difference[2:]), day - earlier,
                            abs(clock - moment), earlier, clock, index))
        if not choices:
            continue
        peer = min(choices)
        earlier, clock, index = peer[-3:]
        used.update((index, current_index))
        counters["matched"] += 1
        if observed(by_day[date.fromordinal(day)][moment:moment + 15]) and observed(
            by_day[date.fromordinal(earlier)][clock:clock + 15]
        ):
            late = (date.fromordinal(day).isoformat(), moment)
            early = (date.fromordinal(earlier).isoformat(), clock)
            complete.add((late, early) if arm == -1 else (early, late))
    return len(by_day), counters, complete


def synthetic():
    scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))
    day = scorer["Day"]
    rows = {
        date(2024, 1, 1): day("0002" + "0" * 356, "0" * 360, tuple([-1100, -1101] * 720)),
        date(2024, 1, 2): day("0002" + "0" * 356, "f" * 360, tuple([-1100, -1101] * 720)),
    }
    curve = {-37: Fraction(1, 2)}
    _, _, contrasts = scorer["match"](rows, curve)
    assert len(contrasts) == 1
    low, high = contrasts[0]
    assert (low.arm, high.arm, low.age, high.age, low.cutoff, high.cutoff) == (
        "low", "high", 16, 16, 30, 30,
    )
    modified = {}
    for day_key, row in rows.items():
        flip = sum(1 << (1439 - minute) for minute in range(30, 45))
        natural = f"{int(row.whale, 16) ^ flip:0360x}"
        planted = f"{int(row.laid, 16) ^ flip:0360x}"
        modified[day_key] = day(natural, planted, row.noise)
    assert scorer["match"](modified, curve)[2] == contrasts
    modified[high.day] = day(rows[high.day].whale, rows[high.day].laid,
                            tuple([-1100] * 30) + rows[high.day].noise[30:])
    assert scorer["match"](modified, curve)[2] == []
    print("Synthetic: opposite ranks versus tie; target mutations invariant; flat prefix yields shared abstention")


def main():
    curve = recovery_baseline()
    all_pairs = set()
    all_blocks = set()
    per_year = []
    for year in (2024, 2025):
        days, stats, pairs = collect(year, curve)
        all_pairs.update(pairs)
        per_year.append(len(pairs))
        for low, _ in pairs:
            day = date.fromisoformat(low[0])
            all_blocks.add((year, (day.timetuple().tm_yday - 1) // 28))
        print(f"Independent {year}: days={days}, " + ", ".join(f"{key}={stats[key]}" for key in (
            "opportunities", "prefix_coverage", "no_anchor", "gap_has_mark",
            "uncalibrated", "middle", "low", "high", "matched",
        )) + f", covered={len(pairs)}")
    print(f"Independent coverage: {len(all_pairs)} pairs in {len(all_blocks)} blocks")
    print("Independent verdict: coverage only" if len(all_pairs) < 40 or len(all_blocks) < 8
          or min(per_year) < 10 else "Independent verdict: coverage gate passed")
    if len(sys.argv) == 2:
        trace = [json.loads(row) for row in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()]
        primary = {((row["low"]["day"], row["low"]["cutoff"]),
                    (row["high"]["day"], row["high"]["cutoff"]))
                   for row in trace if row["status"] == "unscored_pair"}
        assert all_pairs == primary
        print("All covered pair locators agree with primary trace")
    synthetic()


if __name__ == "__main__":
    main()
