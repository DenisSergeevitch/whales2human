"""Replay the four fixed slow-gap forecasts on the released series."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, timedelta
import gzip
from hashlib import sha256
import io
import json
from math import log
from pathlib import Path
from random import Random
from statistics import median
import subprocess


PIN = "17a427defdd6b1d084c02b253203027dbef7eb91"
DIGESTS = {
    2022: "b459c98370799867d469e9363ed50272d5def355b055f42f819ba137210bd2ce",
    2023: "e84af8395ad67c753463fc17863475c7da119f752bd1844973521724a5347f0c",
    2024: "9f0632a58603fa148914918e3f6c56a811c26bac0718bfbc718fa5afd4386128",
}
DRAWS = 999
SEED = 282741


@dataclass(frozen=True)
class Train:
    season: int
    recording: str
    times: tuple
    day: date
    week: date
    gaps: tuple
    possibly_filled: bool


def read_trains():
    chosen = {}
    rows = 0
    for season, digest in DIGESTS.items():
        path = f"experiments/slow-click-beat/trains-{season}.csv.gz"
        data = subprocess.check_output(["git", "show", f"{PIN}:{path}"])
        if sha256(data).hexdigest() != digest:
            raise ValueError(f"Digest mismatch for {path}")
        with gzip.open(io.BytesIO(data), "rt", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                rows += 1
                recording = row["recording"]
                times = tuple(int(mark.replace(".", "")) for mark in row["slow_clicks"].split())
                chosen.setdefault((recording, times), season)

    trains = []
    for (recording, times), season in chosen.items():
        gaps = tuple(b - a for a, b in zip(times, times[1:]))
        if len(times) < 6 or min(gaps) <= 0:
            continue
        ymd = recording.split(".")[1][:8]
        day = date(int(ymd[:4]), int(ymd[4:6]), int(ymd[6:]))
        week = day - timedelta(days=day.weekday())
        filled = any(abs(b - a) <= 2 for a, b in zip(gaps, gaps[1:]))
        trains.append(Train(season, recording, times, day, week,
                            tuple(log(gap / 10000) for gap in gaps), filled))
    trains.sort(key=lambda train: (train.season, train.recording, train.times))
    return trains, {"listener_rows": rows, "unique_trains": len(chosen)}


def errors(gaps):
    for k in range(4, len(gaps)):
        baseline = median(gaps[k - 4:k - 1])
        half = (gaps[k - 1] - baseline) / 2
        forecasts = (baseline - half, baseline + half, baseline, median(gaps[k - 4:k]))
        yield tuple(abs(gaps[k] - forecast) for forecast in forecasts)


def average_vectors(vectors):
    return tuple(sum(values) / len(values) for values in zip(*vectors))


def aggregate(trains, rng=None):
    recordings = defaultdict(list)
    for train in trains:
        gaps = list(train.gaps)
        if rng is not None:
            rng.shuffle(gaps)
        recordings[train.week, train.day, train.recording].append(average_vectors(errors(gaps)))
    days = defaultdict(list)
    for (week, day, _), vectors in recordings.items():
        days[week, day].append(average_vectors(vectors))
    weeks = defaultdict(list)
    for (week, _), vectors in days.items():
        weeks[week].append(average_vectors(vectors))
    return {week: average_vectors(vectors) for week, vectors in weeks.items()}


def gain(vector):
    return min(vector[1:]) - vector[0]


def counts(trains):
    return {"trains": len(trains), "opportunities": sum(len(t.gaps) - 4 for t in trains),
            "recordings": len({t.recording for t in trains}),
            "days": len({t.day for t in trains}), "weeks": len({t.week for t in trains})}


def score(trains):
    summary = counts(trains)
    if not trains:
        return summary
    weeks = aggregate(trains)
    observed = average_vectors(weeks.values())
    improvement = gain(observed)
    opportunities = Counter()
    for train in trains:
        opportunities[train.week] += len(train.gaps) - 4
    largest = min(opportunities, key=lambda week: (-opportunities[week], week))
    other_weeks = [value for week, value in weeks.items() if week != largest]
    without_largest = gain(average_vectors(other_weeks)) if other_weeks else None
    rng = Random(SEED)
    tails = sum(gain(average_vectors(aggregate(trains, rng).values())) >= improvement
                for _ in range(DRAWS))
    probability = (1 + tails) / (1 + DRAWS)
    seasons = {}
    for season in DIGESTS:
        subset = [train for train in trains if train.season == season]
        if subset:
            seasons[season] = counts(subset) | {"gain": gain(average_vectors(aggregate(subset).values()))}
    return summary | {
        "errors": observed, "gain": improvement, "shuffle_at_least_observed": tails,
        "shuffle_probability": probability, "largest_week": largest.isoformat(),
        "largest_week_opportunities": opportunities[largest], "gain_without_largest": without_largest,
        "seasons": seasons,
        "passes": len(weeks) >= 12 and improvement >= .01 and probability <= .05 and without_largest > 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--misses", type=Path, help="Optional private TSV of primary misses")
    args = parser.parse_args()
    trains, read_counts = read_trains()
    primary = [train for train in trains if not train.possibly_filled]
    if args.misses:
        with args.misses.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, delimiter="\t")
            writer.writerow(("recording", "issue_tick", "correction", "carryover", "pace", "updated_pace"))
            for train in primary:
                for k, vector in enumerate(errors(train.gaps), 4):
                    if gain(vector) < 0:
                        writer.writerow((train.recording, train.times[k], *vector))
    result = {
        "inputs": read_counts, "primary": score(primary), "with_possible_fill": score(trains),
        "primary_misses": sum(gain(vector) < 0 for train in primary for vector in errors(train.gaps)),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
