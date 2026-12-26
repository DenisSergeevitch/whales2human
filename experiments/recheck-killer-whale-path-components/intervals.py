"""Post-score interval sensitivity for the fixed T-2592 trial panels."""
import json
import math
from pathlib import Path
import random
import statistics
import subprocess
import sys

T_CRITICAL_DF5 = 2.570581835636314
DRAW_COUNT = 20_000


def redraw(values):
    rng = random.Random(259243)
    return sorted(statistics.mean(rng.choices(values, k=len(values)))
                  for _ in range(DRAW_COUNT))


def bounds(draws, tail):
    result = []
    for q in (tail, 1 - tail):
        i = q * (len(draws) - 1)
        low, high = math.floor(i), math.ceil(i)
        result.append(draws[low] + (i - low) * (draws[high] - draws[low]))
    return result


def show(label, pair):
    print(f"{label}: {pair[0]:+.6f} to {pair[1]:+.6f} m/s")


def main(folder):
    score = Path(__file__).with_name("score.py")
    output = subprocess.check_output([sys.executable, "-I", str(score), folder])
    panels = json.loads(output)["panels"]
    pilot = [-day["geometry_minus_speed"] for day in panels["pilot"]["date_means"]]
    adjusted = [-day["geometry_minus_speed"]
                for day in panels["pilot_minus_placebo"]["date_means"]]
    if (len(pilot), len(adjusted)) != (6, 5):
        raise ValueError("Expected the reviewed six- and five-date panels")

    draws = redraw(pilot)
    expanded_tail = statistics.NormalDist().cdf(
        -math.sqrt(len(pilot) / (len(pilot) - 1)) * T_CRITICAL_DF5
    )
    center = statistics.mean(pilot)
    margin = T_CRITICAL_DF5 * statistics.stdev(pilot) / math.sqrt(len(pilot))
    show("Pilot ordinary percentile", bounds(draws, 0.025))
    show("Pilot expanded percentile", bounds(draws, expanded_tail))
    show("Pilot Student t", (center - margin, center + margin))
    show("Pilot minus pre-cue ordinary percentile", bounds(redraw(adjusted), 0.025))
    noise = panels["noise"]
    print(f"Noise: {noise['trials']} trials, speed {noise['speed']:+.6f}, "
          f"straightness {noise['geometry']:+.6f} m/s")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: intervals.py DIR")
    main(sys.argv[1])
