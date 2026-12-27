"""Post hoc shared grid sweep. No phase can move just one row at will."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from runpy import run_path

base = run_path(str(Path(__file__).with_name("score.py")))
US = base["US"]
STEP = 10000 * US


def observed(times, phase, h):
    first = (times[0] + phase) // h
    return tuple((t + phase)//h - first for t in times[1:])


def events_at(times, h):
    updates = defaultdict(set)
    for i, vector in times.items():
        for t in vector:
            updates[-t % h].add(i)
    updates[0] = set(times)
    return sorted(updates.items())


def sweep(times, labels, events, keep, h):
    # Track the majority-vote error over every observed prefix.
    counts = defaultdict(lambda: [0, 0])
    current = {}
    errors = 0
    for phase, change in events:
        for i in change:
            if i not in keep:
                continue
            side = labels[i]
            new = observed(times[i], phase, h)
            if i in current:
                old = counts[current[i]]
                errors -= old[side] <= old[1-side]
                old[side] -= 1
            bucket = counts[new]
            errors += bucket[side] < bucket[1-side]
            bucket[side] += 1
            current[i] = new
        yield phase, errors


def direct(times, labels, keep, phase, h):
    # Rebuild histograms from successive bin differences, not cumulative keys.
    hist = [Counter(), Counter()]
    for i in keep:
        bins = [(t + phase)//h for t in times[i]]
        key = tuple(y-x for x, y in zip(bins, bins[1:]))
        hist[labels[i]][key] += 1
    return sum((hist[0] & hist[1]).values())


def summary(times, labels, events, keep, h):
    k = sum(labels[i] for i in keep)
    constant = min(k, len(keep)-k)
    if not constant:
        raise ValueError("one class empty")
    scores = list(sweep(times, labels, events, keep, h))
    low = min(scores, key=lambda x: x[1])
    high = max(scores, key=lambda x: x[1])
    area = good = covered = 0
    for (p, errors), (end, _) in zip(scores, scores[1:] + [(h, None)]):
        width = end-p
        area += errors * width
        good += (10 * errors >= constant) * width
        covered += width
    assert covered == h and scores[0][0] == 0
    for phase in {0, low[0], high[0], h//2}:
        score = max((p, n) for p, n in scores if p <= phase)[1]
        if direct(times, labels, keep, phase, h) != score:
            raise ValueError("direct recount differs")
    return low, high, scores[0][1], Fraction(area,h), Fraction(good,h), constant


def test():
    # Both labels, simultaneous changes, tied bins and otherwise empty phases.
    t = {1:(0,1,5,8,17), 2:(1,2,6,9,18), 3:(0,2,6,8,17),
         4:(1,9,17,26,35), 5:(2,10,18,27,36), 6:(6,14,22,31,40)}
    for h in (4, 6, 8, 10):
        events = events_at(t, h)
        for mask in range(1, 63):
            label = {i: (mask >> (i-1)) & 1 for i in t}
            scores = [direct(t,label,t,p,h) for p in range(h)]
            low, high, zero, mean, good, constant = summary(t,label,events,t,h)
            assert (min(scores),max(scores),scores[0]) == (low[1],high[1],zero)
            assert low[0] == scores.index(min(scores))
            assert high[0] == scores.index(max(scores))
            assert mean*h == sum(scores)
            assert good*h == sum(10*x >= constant for x in scores)
    print("248 synthetic sweeps agree with counting every phase")


def audit(name, rows, days, links):
    omit, _ = base["exclusions"](links)
    ends, longer, _, _ = base["roster"](rows, omit)
    labels = {i: int(i in longer) for i in ends | longer}
    omissions = [None] + (sorted(set(days.values())) if name == "R" else [])
    for origin in ("TsTo", "onset"):
        times = {}
        for i, prefix in (ends | longer).items():
            start = base["ticks"](rows[i]["TsTo"]) if origin == "TsTo" else 0
            times[i] = tuple(t+start for t in prefix)
        events = events_at(times, STEP)
        print(name, origin, "intervals", len(events))
        passed = True
        for day in omissions:
            keep = {i for i in times if days[i] != day}
            lo, hi, zero, mean, good, const = summary(times, labels, events, keep, STEP)
            passed &= (good == 1)
            print("all" if day is None else "omit " + day,
                  "rows", len(keep), "constant", const, "zero", zero,
                  "min", lo[1], "at_us", Decimal(lo[0])/US,
                  "max", hi[1], "at_us", Decimal(hi[0])/US,
                  "mean", mean, "phase_fraction_passing", good)
        print("every phase meets criterion", passed)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("R", type=Path)
    p.add_argument("D", type=Path)
    args = p.parse_args()
    test()
    r = base["read"](args.R, base["R"])
    d = base["read"](args.D, base["D"])
    pairs = base["read"](Path("tools/coda-pairs.csv"), base["P"])
    groups = base["encounter_dates"](r,d)
    for name, table, rows, days in zip("RD", ["S19A", "dialogues"], [r,d], groups):
        audit(name, rows, days, [p for p in pairs.values() if p["table"] == table])
