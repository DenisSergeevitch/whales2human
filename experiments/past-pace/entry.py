"""Follow-up in entry-plan.md. Exact expectation over within-group rank swaps."""
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import MS2, placement
from panel import forecasts, read
from score import errors, fit, ratio, report


def rank(case):
    """Percentile in the allowed lag set, built from endpoints in leader order."""
    first, second = sorted(case.current, key=lambda c: c.times[0])
    lag = second.times[0]-first.times[0]
    distances = [x-first.times[0]-y+second.times[0] for x in first.times for y in second.times]
    cuts = {F(0), first.duration}
    cuts.update(a for d in distances for a in (d+MS2, d-MS2) if 0 < a < first.duration)
    cuts = sorted(cuts)
    spans = [(x, y) for x, y in zip(cuts, cuts[1:])
             if min(abs((x+y)/2-d) for d in distances) > MS2]
    assert any(x < lag < y for x, y in spans)
    u = sum(max(0, min(y, lag)-x) for x, y in spans) / sum(y-x for x, y in spans)
    _, fail, f, _ = fit(case)
    assert (u < f) == fail
    # Check invariance at the middle of every permitted component.
    r = ratio(case.past)
    for lo, hi in spans:
        altered = tuple(t-lag+(lo+hi)/2 for t in second.times)
        times = (first.times, altered) if first.role[0] else (altered, first.times)
        assert f == placement(*times, r, F(103, 100), MS2, 2)
    return case.day, first.role[0], u, f, fail


def reassign(rows, subset, donors):
    daily = defaultdict(list)
    skipped = ties = comparisons = variable = 0
    active_dates = set()
    for i, (day, lead, u, f, fail) in enumerate(rows):
        if subset and not 0 < f < 1:
            continue
        pool = [v for j, (d, l, v, g, _) in enumerate(rows)
                if d == day and l == lead and (donors != "sensitive" or 0 < g < 1)
                and (donors != "others" or j != i)]
        if not pool:
            skipped += 1
            continue
        expected = F(sum(v < f for v in pool), len(pool))
        if 0 < expected < 1:
            variable += 1
            active_dates.add(day)
        change = F(pool.count(f), len(pool))
        ties += pool.count(f)
        comparisons += len(pool)
        daily[day].append((u, expected, fail, expected-fail, change))
    print("\ntarget", "sensitive" if subset else "all", "donors", donors,
          "skipped", skipped, "ties", ties, "of", comparisons,
          "can-vary", variable, "dates", len(active_dates))
    report("rank expected actual advantage tie_change", daily)


def key(calls):
    return tuple(c.line for c in calls)


def same_rows(panel, path, field):
    data = read(path, field)
    unrestricted = {key(c.current): c for c in forecasts(data, False)[0]}
    matched = forecasts(data, True)[0]
    daily = defaultdict(list)
    disjoint = disagreement = changed = 0
    rejects = [0]*4
    for restricted in matched:
        k = key(restricted.current)
        if k not in panel or k not in unrestricted:
            disjoint += 1
            continue
        baseline = panel[k]
        if key(baseline.past) != key(unrestricted[k].past):
            disagreement += 1
            continue
        changed += key(baseline.past) != key(restricted.past)
        old, new = [errors(c.current, c.past)[2] for c in (baseline, restricted)]
        daily[baseline.day].append((old, new, old-new))
        for i, value in enumerate(fit(baseline)[:2] + fit(restricted)[:2]):
            rejects[i] += value
    print("\n", field, "unmatched histories_disagree histories_changed",
          disjoint, disagreement, changed)
    print("separate shared by predictor", *rejects)
    report("ratio errors original given_form saving", daily)


def main(path):
    panel, _ = forecasts(read(path, "guy_coda_type"), False)
    rows = list(map(rank, panel))
    print("eligibility invariant, exact rank test", len(rows))
    reassign(rows, False, "all")
    for donors in ("all", "sensitive", "others"):
        reassign(rows, True, donors)
    keyed = {key(c.current): c for c in panel}
    for field in ("guy_coda_type", "decision_tree_coda_type"):
        same_rows(keyed, path, field)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
