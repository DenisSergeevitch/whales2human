"""Review of #4053. Run with the S19A CSV path, see continuation-plan.md."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from random import Random
from statistics import mean, quantiles
from typing import NamedTuple
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pause


class Case(NamedTuple):
    day: str
    age: D
    wait: D
    hit: bool
    continuing: bool
    spaced: bool
    errors: tuple


def build(path):
    rows, bounds = pause.load(path)
    groups, _, other = pause.candidates(rows, bounds)
    result = []
    tied = disagree = 0
    for day, key, _, spaced, (hit, wait), forecasts, _, line in pause.evaluate(groups, rows, other):
        if not all(forecasts):
            continue
        t = D(rows[line]["TsTo"])
        seq = [c for c in groups[key] if c.start < t and c.wearer == "1"]
        past = [u for u in pause.times(seq, rows) if u < t]
        last = past[-1]
        age = t - last
        residual = max(D(0), forecasts[1][1] - age)
        latest = list(pause.examples(key, past, t, D(0)))[-1][-1]
        guesses = [v for p, v in forecasts[:4]] + [residual, latest]
        # Only after all predictions are fixed, inspect subsequent marks in the row.
        tracks = [pause.clicks(rows[c.line]) for c in seq]
        origins = [track for track in tracks if last in track]
        assert origins
        tied += len(origins) > 1
        ongoing = any(track[-1] > t for track in origins)
        same_next = bool(hit) and any(t + wait in track for track in origins)
        disagree += ongoing != same_next
        result.append(Case(day, age, wait, bool(hit), ongoing, spaced,
                           tuple(abs(v - wait) for v in guesses)))
    print("Multiple origin rows, ongoing vs same next mismatch", tied, disagree)
    assert len(result) == 266
    return result


def daily(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r.day].append(r.errors)
    return {day: pause.average(group) for day, group in sorted(groups.items())}


def report(label, rows, total):
    if not rows:
        print(label, "empty")
        return
    groups = daily(rows)
    delta = [r.errors[0] - r.errors[1] for r in rows]
    contribution = sum(v / total[r.day] for r, v in zip(rows, delta)) / len(total)
    counts = (len(rows), len(groups), sum(r.continuing for r in rows),
              sum(r.wait < D("0.5") for r in rows), sum(not r.hit for r in rows))
    print(label, *counts, pause.fmt(pause.average(groups.values())[:2]),
          pause.fmt(pause.average(r.errors for r in rows)[:2]),
          pause.fmt((sum(delta), contribution)))


def bootstrap(rows):
    errors = list(daily(rows).values())
    rng = Random(4053)
    paired = [(float(v[0] - v[1]), float(v[2] - v[3])) for v in errors]
    draws = [[], []]
    for _ in range(50000):
        sample = rng.choices(paired, k=len(paired))
        for target, values in zip(draws, zip(*sample)):
            target.append(sum(values) / len(values))
    for name, dist in zip(("current", "earlier"), draws):
        q = quantiles(dist, n=200, method="inclusive")
        print("Date bootstrap", name, pause.fmt((q[4], q[194])))


def main(path):
    rows = build(path)
    dates = Counter(r.day for r in rows)
    largest = [d for d, _ in dates.most_common(2)]
    assert set(largest) == {"2015-03-02", "2015-03-26"}
    print("Errors: current pause, current zero, earlier pause, earlier zero, subtract age, latest zero")
    print("Equal dates", pause.fmt(pause.average(daily(rows).values())))
    print("Equal cues ", pause.fmt(pause.average(r.errors for r in rows)))
    bootstrap(rows)
    print("Group, cues, dates, ongoing, waits under 0.5, no click by 4, date MAEs, pooled MAEs,")
    print("sum of differences (seconds), contribution to full equal-date difference (seconds).")
    print("MAE pairs are current pause then current zero. Differences are pause minus zero.")
    report("All", rows, dates)
    for d in sorted(dates):
        report(d, [r for r in rows if r.day == d], dates)
    shared = {r.day for r in rows if r.continuing} & {r.day for r in rows if not r.continuing}
    groups = {
        "full": rows,
        "under 0.5": [r for r in rows if r.age < D("0.5")],
        "0.5 to under 1.5": [r for r in rows if D("0.5") <= r.age < D("1.5")],
        "1.5 or more": [r for r in rows if r.age >= D("1.5")],
        "two largest": [r for r in rows if r.day in largest],
        "remaining dates": [r for r in rows if r.day not in largest],
        "both types on date": [r for r in rows if r.day in shared],
        "11 s spacing": [r for r in rows if r.spaced],
    }
    # Post hoc after seeing the short-age decomposition. These groups use later labels.
    short_other = [r for r in rows if r.age < D("0.5") and not r.continuing]
    groups.update({
        "exclude short noncontinuations": [r for r in rows if r.age >= D("0.5") or r.continuing],
        "short noncontinuations, hit": [r for r in short_other if r.hit],
        "short noncontinuations, no hit": [r for r in short_other if not r.hit],
        "short noncontinuations, spaced": [r for r in short_other if r.spaced],
        "short noncontinuations, two largest": [r for r in short_other if r.day in largest],
    })
    assert sum(r.continuing for r in rows) == 127 and len(short_other) == 27
    for label, group in groups.items():
        print("Group", label)
        report("total", group, dates)
        for flag, name in [(True, "ongoing"), (False, "other")]:
            report(name, [r for r in group if r.continuing == flag], dates)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
