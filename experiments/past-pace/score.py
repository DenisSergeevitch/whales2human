"""Replay the pre-overlap duration forecasts and exact placement control."""
from collections import defaultdict
from fractions import Fraction as F
from math import log, sqrt
from pathlib import Path
from statistics import fmean, median
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import MS2, bounds, placement
from panel import forecasts, read


def ratio(pair):
    return pair[0].duration / pair[1].duration


def errors(current, past):
    y, x = log(ratio(current)), log(ratio(past))
    return (*(abs(log(c.duration / s.duration)) for c, s in zip(current, past)),
            abs(y-x), abs(y-x/2), abs(y), abs(y+x))


def saving(current, past):
    _, _, full, half, *_ = errors(current, past)
    return full - half


def means(rows):
    return tuple(map(fmean, zip(*rows)))


def values(xs):
    return " ".join(f"{x:.6f}" for x in xs)


def report(title, groups):
    if not groups:
        print(title, "empty")
        return (), ()
    by_day = {k: means(v) for k, v in sorted(groups.items())}
    average = means(by_day.values())
    print(title, f"n={sum(map(len, groups.values()))} groups={len(groups)}")
    for day, scores in by_day.items():
        print(day, len(groups[day]), values(scores))
    print("equal", values(average))
    if len(by_day) < 2:
        return average, ()
    omitted = [means(v for d, v in by_day.items() if d != remove) for remove in by_day]
    low, high = [tuple(map(fn, zip(*omitted))) for fn in (min, max)]
    print("omit.min", values(low))
    print("omit.max", values(high))
    return average, low


def forecast_scores(panel):
    daily = defaultdict(list)
    for case in panel:
        daily[case.day].append(errors(case.current, case.past))
    report("absolute log errors A B own half equal swapped", daily)


def matched(panel):
    repeat = defaultdict(list)
    for case in panel:
        if case.previous:
            a = saving(case.current, case.past)
            b = saving(case.past, case.previous)
            repeat[case.past].append((a, b, a-b))
    print("matched overlaps", sum(map(len, repeat.values())))
    daily = defaultdict(list)
    for past, contrasts in repeat.items():
        daily[past[0].day].append(means(contrasts))
    avg, low = report("halfway saving overlap solos difference", daily)
    if len(repeat) < 20 or len(daily) < 3:
        print("halfway inconclusive")
    else:
        passed = avg[0] > 0 and avg[2] >= log(1.01) and low[0] > 0 and low[2] > 0
        print("halfway", "passed" if passed else "failed")


def fit(case, q=F(103, 100), delta=MS2, K=2):
    A, B = (c.times for c in case.current)
    r = ratio(case.past)
    def needed(shared):
        L, U = bounds(A, B, delta, K, shared)
        return max(F(1), L/r, r/U)
    both, separate = needed(True), needed(False)
    assert both >= separate
    f = placement(A, B, r, q, delta, K)
    return int(separate > q*q), int(both > q*q), f, both


def evaluate(panel, details=False, **settings):
    by_day = defaultdict(list)
    for case in panel:
        by_day[case.day].append((case, fit(case, **settings)))
    sensitive, all_offsets = defaultdict(list), defaultdict(list)
    all_fits = []
    for day, cases in sorted(by_day.items()):
        fits = []
        for case, row in cases:
            separate, fail, f, _ = row
            fits.append(row)
            if f is not None:
                scores = float(f), fail, float(f-fail)
                all_offsets[day].append(scores)
                if 0 < f < 1:
                    sensitive[day].append(scores)
        if details:
            print(day, "n separate shared", len(fits), sum(x[0] for x in fits),
                  sum(x[1] for x in fits))
        all_fits.extend(fits)
    if not all_fits:
        print("no forecasts")
        return
    n0, n1, fs, qsq = zip(*all_fits)
    print("n separate shared extra no-offset", len(all_fits), sum(n0), sum(n1),
          sum(n1)-sum(n0), fs.count(None))
    print("f=0 f=1 failures among sensitive", fs.count(0), fs.count(1),
          sum(z for z, f in zip(n1, fs) if f is not None and 0 < f < 1))
    print("q_min median max", values([median(map(sqrt, qsq)), sqrt(max(qsq))]))
    if details:
        report("all expected actual advantage", all_offsets)
        avg, low = report("sensitive expected actual advantage", sensitive)
        if sum(map(len, sensitive.values())) < 20 or len(sensitive) < 3:
            print("placement inconclusive")
        else:
            print("placement", "passed" if avg[2] >= .1 and low[2] > 0 else "failed")
        for kind in ("separate", "shared only", "fits"):
            target = dict(separate=(1, 1), fits=(0, 0)).get(kind, (0, 1))
            subset = [(case, row) for group in by_day.values()
                      for case, row in group if row[:2] == target]
            if subset:
                case, (_, _, f, minimum) = max(subset, key=lambda item: item[1][-1])
                print("example", kind, "current then past lines",
                      *(c.line for c in case.current + case.past),
                      "q_min f", values([sqrt(minimum), float(f) if f is not None else -1]))
                print("date_group", case.day, "pA/pB lower upper", values(
                    [ratio(case.past), *bounds(*(c.times for c in case.current))]))
    else:
        for name, table in (("all", all_offsets), ("sensitive", sensitive)):
            print(name, sum(map(len, table.values())), len(table),
                  values(means(means(rows) for rows in table.values())))


def main(path):
    blocks = read(path, "guy_coda_type")
    for mode, matching, total in (("past", False, 283), ("given_form", True, 187),
                                  ("given_alt_form", True, 185)):
        if mode == "given_alt_form":
            blocks = read(path, "decision_tree_coda_type")
        panel, counts = forecasts(blocks, matching)
        if matching:
            print()
        print(mode, " ".join(f"{k}={v}" for k, v in sorted(counts.items())))
        assert (counts["kept"], counts["blocks_kept"], len(panel)) == (454, 74, total)
        print("usable pairs current_rows past_rows blocks dates", len(panel),
              len({c.line for case in panel for c in case.current}),
              len({c.line for case in panel for c in case.past}),
              len({case.current[0].block for case in panel}), len({c.day for c in panel}))
        forecast_scores(panel)
        if not matching:
            matched(panel)
        evaluate(panel, details=not matching)
        if not matching:
            for name, change in [("exact", {"q": F(1)}), ("zero_ms", {"delta": F(0)}),
                                 ("five_ms", {"delta": F(5, 1000)}), ("K1.5", {"K": F(3, 2)})]:
                print(name)
                evaluate(panel, **change)
            print("isolated")
            evaluate([case for case in panel if case.isolated])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
