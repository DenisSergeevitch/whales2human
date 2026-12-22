"""Refit T-1268 after sliding whole label sequences inside each run."""
import argparse
import math
import random
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from itertools import pairwise
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pause_floor as floor
import shared_pause as parent


def space(run, fixed):
    gaps = [floor.Gap(y.line, x.role, y.role, y.start - x.start - x.duration, y.start - x.start)
            for x, y in pairwise(run)]
    roles, d = floor.limits(gaps)
    first, last = run[0].role, run[-1].role
    if fixed:
        d[first, last] = d[last, first] = 0
        d = floor.close(roles, d)
    box = {r: (float(-d[r, first]), float(d[first, r])) for r in roles}
    ranges = {g.line: (g.pause - d[g.b, g.a], g.pause + d[g.a, g.b]) for g in gaps[2:]}
    return gaps, box, ranges


def sample(gaps, box, rng):
    """Reject whole vectors so the accepted density stays flat in shift coordinates."""
    for _ in range(100000):
        s = {r: rng.uniform(lo, hi) if lo < hi else lo for r, (lo, hi) in box.items()}
        pauses = []
        for g in gaps:
            delta = s[g.b] - s[g.a]
            pause = float(g.pause) + delta
            if pause < 0 or float(g.step) + delta > 10:
                break
            pauses.append(pause)
        else:
            return pauses
    raise ArithmeticError(f"no accepted shift for run with second mark {gaps[0].line}")


def shifted(targets, blocks, seed):
    rng = random.Random(seed)
    times = {}
    for gaps, box in blocks:
        p = sample(gaps, box, rng)
        for i in range(2, len(gaps)):
            times[gaps[i].line] = (p[i], math.log1p(p[i - 1]))
    rows = []
    for t in targets:
        pause, previous = times[t["line"]]
        rows.append(dict(t, p=pause, x=t["x"][:-1] + [previous]))
    return rows


def score(rows, details=None):
    folds = parent.folds(rows, .10, True)
    result = parent.lodo(folds)
    gains = {}
    for date, _, test, _ in folds:
        n, changes, b0, b1, _, models, _ = result[date]
        if models is not None:
            gains[date] = b0 - b1
        if details:
            print("date", details, date, n, changes, b0, b1, gains.get(date))
            if models is not None:
                for t in test:
                    print("prediction", details, date, t["tag"], t["line"], t["y"], t["p"],
                          parent.predict(models[0], t, False), parent.predict(models[1], t, True))
    short = sum(t["p"] < 2.5 for t in rows if t["y"])
    return gains, short


def draw(targets, fixed, free, tags, i):
    seed = 20261222 + i
    pinned = shifted(targets, fixed, seed)
    return (score(pinned), score([t for t in pinned if t["tag"] in tags]),
            score(shifted(targets, free, seed)))


def average(gains, drop=None):
    values = [gain for day, gain in gains.items() if day != drop]
    return sum(values) / len(values) if values else None


def interval(values):
    return [parent.quantile(values, q) for q in (.025, .5, .975)]


def consistent(gains):
    wins = sum(g > 0 for g in gains.values())
    return 3 * wins >= 2 * len(gains) and all(average(gains, d) > 0 for d in gains)


def report(label, observed, draws, details):
    gains, short = observed
    if len(gains) < 6:
        print(label, "inconclusive", len(gains), "scored dates")
        return
    actual = average(gains)
    good = [g for g, _ in draws if len(g) >= 6]
    missing = len(draws) - len(good)
    means = [average(g) for g in good]
    hits = sum(v >= actual for v in means)
    tail = (1 + hits + missing) / (len(draws) + 1)
    print(label, "observed", actual, "dates", len(gains), "short", short)
    if good:
        print("gain p025 median p975", *interval(means))
    print("hits", hits, "insufficient", missing, "tail", tail)
    if label == "fixed":
        verdict = "supported" if tail <= .05 else "failed"
        if missing > .05 * len(draws):
            verdict = "inconclusive"
        print("primary prediction", verdict)
        same = [g for g in good if g.keys() == gains.keys()]
        print("same dates", len(same), "hits", sum(average(g) >= actual for g in same))
        print("hits passing both date checks",
              sum(average(g) >= actual and consistent(g) for g in good))
    print("short p025 median p975", *interval([s for _, s in draws]))
    dates = sorted(set(gains).union(*(g for g, _ in draws)))
    for date in dates:
        valid = [g[date] for g, _ in draws if date in g]
        dropped = [average(g, date) for g in good]
        print("day", date, gains.get(date), len(valid), median(valid) if valid else None,
              "omit", average(gains, date), median(dropped) if dropped else None)
    if details:
        print("draw", label, "index short mean", *dates)
        for i, (g, count) in enumerate(draws):
            print("draw", label, i, count, average(g), *(g.get(d) for d in dates))


def prepare(runs, targets, fixed):
    blocks = []
    bounds = {}
    by_line = {t["line"]: t for t in targets}
    for run in runs:
        gaps, box, ranges = space(run, fixed)
        blocks.append((gaps, box))
        bounds.update(ranges)
        for prev, g in pairwise(gaps[1:]):
            t = by_line[g.line]
            if (t["y"] != (g.a != g.b) or abs(t["p"] - float(g.pause)) > 1e-9
                    or abs(t["x"][-1] - math.log1p(float(prev.pause))) > 1e-9):
                raise ValueError(f"parent mismatch at line {g.line}")
    if bounds.keys() != by_line.keys():
        raise ValueError("target mismatch")
    held = {t["line"] for _, _, test, _ in parent.folds(targets, .10, True)
            if parent.scorable(test) for t in test}
    for label, lines in (("all", bounds), ("scored", held)):
        spans = [bounds[i] for i in lines if by_line[i]["y"]]
        print("fixed" if fixed else "free", label, len(spans), "switches",
              "movable", sum(lo < hi for lo, hi in spans),
              "cross", sum(lo < floor.CUT <= hi for lo, hi in spans))
    return blocks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    if root.is_relative_to(HERE.parent):
        parser.error("keep inputs outside the repository")
    groups = floor.read_marks(root)
    targets, tally = parent.load(root)
    print("parent", tally)
    counts = defaultdict(Counter)
    for t in targets:
        counts[t["date"]][t["tag"]] += 1
    tags = {max(c, key=lambda tag: (c[tag], tag)) for c in counts.values()}
    print("single tags", *sorted(tags))
    runs = [r for _, marks in sorted(groups.items()) for r in floor.runs(marks, False)]
    if len(runs) != 291 or len(targets) != 1049 or sum(t["y"] for t in targets) != 415:
        raise ValueError("unexpected T-1268 sample")

    fixed = prepare(runs, targets, True)
    free = prepare(runs, targets, False)
    observed = score(targets, "all" if args.details else None)
    single = score([t for t in targets if t["tag"] in tags], "single" if args.details else None)
    if (len(observed[0]) != 11 or abs(average(observed[0]) - .006827) > .0000005
            or observed[1] != 259):
        raise ValueError("parent score mismatch")
    job = partial(draw, targets, fixed, free, tags)
    with ProcessPoolExecutor(max_workers=4) as pool:
        pinned, one_tag, unlocked = zip(*pool.map(job, range(999), chunksize=4))
    report("fixed", observed, pinned, args.details)
    report("single", single, one_tag, args.details)
    report("free", observed, unlocked, args.details)


if __name__ == "__main__":
    main()
