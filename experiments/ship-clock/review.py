"""Post-review diagnostics on the matched arrivals. No change to the planned score."""
import random
import sys
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from statistics import correlation, linear_regression, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run

DRAWS = 20_000
SEED = 4391
BANDS = ((37, 53), (54, 86), (88, 98), (99, 109), (110, 121))


def constant_limits(z):
    """Largest closed 200 ms window and smallest hindsight median error."""
    z = sorted(z)
    hits = max(bisect_right(z, v + 2*run.LIMIT) - i for i, v in enumerate(z))
    # Absolute errors change slope at observations and order at pair midpoints.
    centers = {(x + y) / 2 for i, x in enumerate(z) for y in z[i:]}
    best = min(median(abs(x - c) for x in z) for c in centers)
    return hits, best


def line_limit(rows):
    """Lower a fitted line to touch a lower edge, then sweep closed slope intervals."""
    best = 0
    for anchor in rows:
        events = []
        for p in rows:
            if p is anchor:
                continue
            dt = p.time - anchor.time
            dz = p.z - anchor.z
            lo, hi = sorted((dz / dt, (dz + 2*run.LIMIT) / dt))
            events.extend(((lo, -1), (hi, 1)))  # process starts before ends on ties
        active = 1
        best = max(best, active)
        for _, event in sorted(events):
            active -= event
            best = max(best, active)
    return best


def residuals(pairs, sessions):
    first, _, test = sessions
    km = [(float(r["range_a_m"]) - float(r["range_b_m"])) / 1000
          for r, _, _ in pairs if r["signal"] == "HPC"]
    y = [float(p.z) for p in first]
    print("HPC correlation, slope s/km", correlation(km, y), linear_regression(km, y).slope)
    z = {p.slot: p.z for p in test}
    for start, stop in BANDS:
        band = [v for i, v in z.items() if start <= i <= stop]
        print("HP6 slots, n, min/median/max ms", start, stop, len(band),
              *map(run.ms, (min(band), median(band), max(band))))
    print("slots 53 and 54 ms", run.ms(z[53]), run.ms(z[54]))
    hits, best = constant_limits(z.values())
    print("maximum hits constant/line", hits, line_limit(test))
    print("best constant median error ms", run.ms(best))
    ordered = sorted(z.values())
    width = min(b-a for a, b in zip(ordered, ordered[40:]))
    print("minimum span for 41 hits ms", run.ms(width - 2*run.LIMIT))


def blocks(rows):
    # Match and rank once with the original exact arithmetic. Converting times
    # and residuals here only speeds up the repeated fits.
    return [[p._replace(time=float(p.time), z=float(p.z)) for p in rows if p.group == g]
            for g in run.groups(rows)]


def anchors(draw):
    """Repeated draws of a group contribute repeated representatives."""
    spread = [min(block, key=lambda p: (p.delay, p.slot)) for block in draw]
    pooled = run.select([p for block in draw for p in block], False)
    return [(median(p.time for p in chosen), median(p.z for p in chosen))
            for chosen in (spread, pooled)]


def forecasts(first, second):
    spread, pooled = anchors(first)
    s, p = anchors(second)
    models = (run.line(spread, s), lambda t: s[1], run.line(pooled, p), lambda t: p[1])
    return models, (s[1] < spread[1], p[1] < pooled[1])


def contrasts(models, test):
    line, hold, pooled, pooled_hold = [
        median(abs(p.z - model(p.time)) for p in test) for model in models]
    return hold-line, pooled-line, pooled_hold-hold


def bootstrap(sessions):
    rng = random.Random(SEED)
    groups = [blocks(rows) for rows in sessions]
    fixed, _ = forecasts(*groups[:2])
    frozen, refits = [], []
    negative = Counter()
    for _ in range(DRAWS):
        first, second, last = [rng.choices(g, k=len(g)) for g in groups]
        test = [p for block in last for p in block]
        models, signs = forecasts(first, second)
        negative.update(name for name, sign in zip(("spread", "pooled"), signs) if sign)
        frozen.append(contrasts(fixed, test))
        refits.append(contrasts(models, test))
    print("draws", DRAWS, "seed", SEED, "negative slopes", dict(negative))
    for label, draws in (("fixed", frozen), ("refit", refits)):
        print(label, "spread hold below spread line", sum(row[0] < 0 for row in draws))
        for name, values in zip(("spread hold - spread line", "pooled line - spread line",
                                 "pooled hold - spread hold"), zip(*draws), strict=True):
            ordered = sorted(values)
            print(label, name, "95% ms", run.ms(ordered[DRAWS//40 - 1]),
                  run.ms(ordered[39*DRAWS//40 - 1]))


if __name__ == "__main__":
    data = run.read(run.CSV)
    sessions = run.points(data, 1500)
    residuals(data, sessions)
    bootstrap(sessions)
