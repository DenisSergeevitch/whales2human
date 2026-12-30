"""Score the frozen T-4386 constant-depth audit using public tables."""
import csv
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from math import floor, log
from random import Random
from statistics import mean
from subprocess import check_output

REVISION = "8e0bf6ecb325671a5c2a99b9efc2ce16ecfa004b"
PATHS = {
    "encounters": ("group-turns/new/encounters", "2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58"),
    "moments": ("group-turns/new/moments", "7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0"),
    "pieces": ("group-turns/new/pieces", "58ae787b6736edf40048f7d3f011691d8a642bb85c3b864dbf6bc635530810fa"),
    "depths": ("gulf-fast-start/deployments", "3546563e0e06c66ff98c9a58d9aa6fba84fdd5a55991693ec6ebc30bc90cbedb"),
}
MOMENTS = (0, *range(-2880, -899, 180), *range(900, 3241, 180))
NAMES = ("raw", "parent steep", "level screen 3 ms", "level screen exact fit")
MAX_TRAVEL = 120 / (1 - 2 / 1450)


def demand(condition, message):
    if not condition:
        raise ValueError(message)


def read_tables():
    tables = {}
    for name, (path, digest) in PATHS.items():
        data = check_output(["git", "show", f"{REVISION}:experiments/{path}.csv"])
        demand(sha256(data).hexdigest() == digest, f"Unexpected digest: {name}")
        tables[name] = list(csv.DictReader(data.decode("utf-8").splitlines()))
    return tables


def sign(way):
    return int(way >= 0.3) - int(way <= -0.3)


def level_screen(delay, way, depth, error):
    half_change = 30 * abs(way)
    low, high = delay - half_change, delay + half_change
    if low - error <= 0 or high + error >= 2000 * depth / 1450:
        return None
    distance = 2 * depth * log((high - error) / (low + error))
    return sign(way) if distance > MAX_TRAVEL else 0


def classify(delay, way, depth):
    direction = sign(way)
    steep = direction if abs(way) >= max(0.3, 0.002 * delay) - 1e-6 else 0
    if not direction:
        return (0, 0, 0, 0)
    return (direction, steep, level_screen(delay, way, depth, 3), level_screen(delay, way, depth, 0))


def load_encounters(tables):
    bottom = {r["deployment"]: int(r["depth_m"]) for r in tables["depths"]}
    bottom["dep01_s6"] = 685
    encounters = {}
    for row in tables["encounters"]:
        key, deployment = int(row["encounter"]), row["deployment"]
        clock = float(row["clock"])
        days = range(floor((clock - 4080) / 86400), floor((clock + 4320) / 86400) + 1)
        cutoff = (date(2020, 4, 2) - date(1970, 1, 1)).days
        demand(not row["holes"].strip() and key not in encounters, "Hole or duplicate encounter")
        demand("s9" not in deployment.lower() or days[-1] < cutoff, "S9 window reaches known fault")
        encounters[key] = (deployment, bottom[deployment] - 10, days)
    demand(len(encounters) == 73, "Expected 73 encounters")
    return encounters


def score(tables, encounters):
    pieces = defaultdict(list)
    for row in tables["pieces"]:
        key = int(row["encounter"])
        values = classify(float(row["ms"]), float(row["way"]), encounters[key][1])
        pieces[key].append((int(row["at"]), values))
    published = {(int(r["encounter"]), int(r["moment"])): r for r in tables["moments"]}
    demand(len(published) == len(tables["moments"]) == len(encounters) * len(MOMENTS), "Moment count mismatch")

    counts = {}
    for key in encounters:
        for moment in MOMENTS:
            row = published[key, moment]
            demand(row["whole"] == "1", "Incomplete comparison window")
            window = [v for at, v in pieces[key] if moment + 360 < at <= moment + 1080]
            tally = tuple(Counter(column) for column in zip(*window)) if window else tuple(Counter() for _ in NAMES)
            rising, level, sinking = (tally[0][k] for k in (-1, 0, 1))
            demand((rising, level, sinking) == tuple(int(row[k]) for k in ("rising", "level", "sinking")),
                   f"Parent count mismatch at encounter {key}, moment {moment}")
            denominator = len(window) + 3
            for i, name in enumerate(("net", "steep")):
                value = (tally[i][1] - tally[i][-1]) / denominator
                demand(abs(value - float(row[name])) <= 0.000050001,
                       f"Parent {name} mismatch at encounter {key}, moment {moment}")
            counts[key, moment] = tally
    return counts


def component_groups(encounters):
    groups = []
    latest = None
    for key, (_, _, days) in sorted(encounters.items(), key=lambda item: (item[1][2][0], item[0])):
        if latest is None or days[0] > latest:
            groups.append([])
            latest = days[-1]
        groups[-1].append(key)
        latest = max(latest, days[-1])
    return groups


def percentile(values, fraction):
    position = (len(values) - 1) * fraction
    lower = int(position)
    return values[lower] + (position - lower) * (values[lower + 1] - values[lower])


def bootstrap(contrasts, groups):
    totals = [(sum(contrasts[key] for key in group), len(group)) for group in groups]
    rng = Random(4386)
    draws = []
    for _ in range(20_000):
        sample = rng.choices(totals, k=len(totals))
        draws.append(sum(total for total, _ in sample) / sum(n for _, n in sample))
    draws.sort()
    return percentile(draws, 0.025), percentile(draws, 0.975)


def summarize(encounters, counts):
    components = component_groups(encounters)
    deployments = defaultdict(list)
    for key, (deployment, _, _) in encounters.items():
        deployments[deployment].append(key)
    print(f"{len(encounters)} encounters, {len(counts)} whole moments, "
          f"{len(components)} date groups (largest {max(map(len, components))}), "
          f"{len(deployments)} deployments (largest {max(map(len, deployments.values()))})")

    for index, name in enumerate(NAMES):
        values = {}
        totals = [Counter(), Counter()]
        for (key, moment), tally in counts.items():
            column = tally[index]
            values[key, moment] = (column[1] - column[-1]) / (sum(tally[0].values()) + 3)
            totals[moment != 0].update(column)

        calls = {key: values[key, 0] for key in encounters}
        controls = {key: mean(values[key, moment] for moment in MOMENTS[1:]) for key in encounters}
        contrasts = {key: calls[key] - controls[key] for key in encounters}
        effect = mean(contrasts.values())
        print(f"{name}: {mean(calls.values()):+.6f} vs {mean(controls.values()):+.6f}, difference {effect:+.6f}")
        for label, total in zip(("call", "control"), totals):
            print(f"  {label} piece appearances: {total[1]} positive, {total[-1]} negative, "
                  f"{total[0]} zero, {total[None]} abstentions, {sum(total.values())} total")
        if index == 2:
            limits = bootstrap(contrasts, components)
            deletion = [
                [mean(value for key, value in contrasts.items() if key not in group) for group in groups]
                for groups in (components, deployments.values())
            ]
            print(f"  95% date interval [{limits[0]:+.6f}, {limits[1]:+.6f}]")
            for label, values in zip(("date group", "deployment"), deletion):
                print(f"  delete one {label}: [{min(values):+.6f}, {max(values):+.6f}]")
            signs = Counter((value > 0) - (value < 0) for value in contrasts.values())
            print(f"  encounters: {signs[1]} positive, {signs[0]} tied, {signs[-1]} negative")
            verdict = "inconclusive"
            if effect <= 0:
                verdict = "direction failed"
            elif min(limits[0], *deletion[0], *deletion[1]) > 0:
                verdict = "positive and robust"
            print(f"  screen verdict: {verdict}")


if __name__ == "__main__":
    inputs = read_tables()
    rows = load_encounters(inputs)
    summarize(rows, score(inputs, rows))
