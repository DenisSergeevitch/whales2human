"""Recount pressure opportunities and acoustic outcomes by separate algorithms."""
from collections import Counter
from dataclasses import replace
from math import sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import MINUTE, load
from score import cohort, evaluate, features, support


def prior_run(minutes, time, is_shallow):
    run = []
    cursor = time
    while cursor in minutes and (minutes[cursor].least <= 10) == is_shallow:
        run.append(cursor)
        cursor -= MINUTE
    return run[::-1], cursor


def backward_scan(minutes):
    for start in sorted(minutes):
        if minutes[start].least <= 10:
            continue
        stay, cursor = prior_run(minutes, start - MINUTE, True)
        if not stay:
            continue
        deep, cursor = prior_run(minutes, cursor, False)
        complete = bool(deep and cursor in minutes and minutes[cursor].least <= 10)
        yield start, stay, deep, complete


def sweep(events, left, right):
    endpoints = Counter()
    for start, end in events:
        a, b = max(left, start), min(right, end)
        if a < b:
            endpoints[a] += 1
            endpoints[b] -= 1
    live, length, last = 0, 0, left
    for boundary in sorted(endpoints):
        if live:
            length += boundary - last
        last = boundary
        live += endpoints[boundary]
    return length


def labels(events, start, finish, issue, bad, conflict, covered, joined):
    if bad < issue:
        return "invalid preceding RC", None
    if any(a < issue and b > start for a, b in events):
        return "already restarted", None
    future = {a for a, _ in events if issue <= a < finish}
    gaps = set(range(issue, finish, MINUTE)).difference(covered)
    if finish not in joined:
        gaps.add(finish)
    gaps.update(point for point in (conflict, bad) if issue <= point < finish)
    if not gaps:
        return "complete", int(bool(future))
    if future and min(future) < min(gaps):
        return "incomplete, earlier mark", None
    return "incomplete, no earlier mark", None


def alternative_fit(training, column):
    """Eliminate the intercept by weighted centering, then solve by Cholesky."""
    counts = Counter(case.group for case in training)
    weights = [1 / (len(counts) * counts[case.group]) for case in training]
    raw = list(zip(*(features(case, column) for case in training)))
    centers, scales, standardized = [], [], []
    for values in raw:
        center = sum(value * weight for value, weight in zip(values, weights))
        scale = (sqrt(sum(weight * (value - center) ** 2 for value, weight in zip(values, weights)))
                 if min(values) != max(values) else 0)
        centers.append(center)
        scales.append(scale)
        standardized.append([(value - center) / scale if scale else 0 for value in values])
    average = sum(case.label * w for case, w in zip(training, weights))
    size = len(raw)
    lower = [[0.0] * size for _ in range(size)]
    rhs = [sum(weight * x * (case.label - average)
               for weight, x, case in zip(weights, values, training)) for values in standardized]
    for i in range(size):
        for j in range(i + 1):
            dot = sum(w * x * y for w, x, y in zip(weights, standardized[i], standardized[j]))
            residue = dot - sum(lower[i][k] * lower[j][k] for k in range(j))
            lower[i][j] = sqrt(residue + 0.05) if i == j else residue / lower[j][j]
    z, beta = [0.0] * size, [0.0] * size
    for i in range(size):
        z[i] = (rhs[i] - sum(lower[i][j] * z[j] for j in range(i))) / lower[i][i]
    for i in reversed(range(size)):
        beta[i] = (z[i] - sum(lower[j][i] * beta[j] for j in range(i + 1, size))) / lower[i][i]

    def predict(case):
        estimate = average + sum(coefficient * (value - center) / scale
                                 for coefficient, value, center, scale in
                                 zip(beta, features(case, column), centers, scales) if scale)
        return min(1.0, max(0.0, estimate))
    return predict, beta[-1]


def assess(data, groups, shift):
    first, counts = cohort(data, groups, shift)
    second, recount = cohort(data, groups, shift, backward_scan, sweep, labels)
    if counts != recount or first != second:
        raise AssertionError(f"Roster, acoustic cue or label differs at shift {shift} ms")
    return first, counts


def compare_scores(cases, analog=False):
    first = evaluate(cases, analog=analog)
    second = evaluate(cases, analog=analog, fit_model=alternative_fit)
    if first is None and second is None:
        return False
    assert first is not None and second is not None
    fields = ["baseline", "cue", "gain"] + (["analog"] if analog else [])
    differences = [abs(first[field] - second[field]) for field in fields]
    differences.extend(abs(x - y) for x, y in zip(first["bounds"], second["bounds"]))
    differences.extend(abs(first["groups"][key] - second["groups"][key]) for key in first["groups"])
    assert max(differences) <= 1e-10, f"Max independent score discrepancy: {max(differences):g}"
    return True


def cutoff(data, groups, cases):
    for case in cases:
        dep, t = data[case.tag], case.time
        prefix = replace(
            dep,
            minutes={time: minute for time, minute in dep.minutes.items() if time < t},
            joined={point for point in dep.joined if point < t},
            search=[(a, min(b, t)) for a, b in dep.search if a < t] + [(t, t + 1000)],
        )
        past, _ = cohort({case.tag: prefix}, groups)
        same = next((item for item in past if item.time == t), None)
        assert same is not None
        assert (same.features, same.cue, same.analog) == (case.features, case.cue, case.analog)


def main():
    data, groups, _, _ = load()
    nominal, counts = assess(data, groups, 0)
    fits = int(compare_scores(nominal))
    fits += int(compare_scores([case for case in nominal if case.analog is not None], analog=True))
    for shift in (-1000, 1000):
        fits += int(compare_scores(assess(data, groups, shift)[0]))
    groups_with_labels = Counter(case.group for case in nominal if case.label is not None)
    if groups_with_labels:
        dominant = min(groups_with_labels, key=lambda group: (-groups_with_labels[group], group))
        fits += int(compare_scores([case for case in nominal if case.group != dominant]))
    cutoff(data, groups, nominal)
    print(f"independent recount: {len(nominal)} issued, {support(nominal)[0]} complete, "
          f"{support(nominal)[1]} components")
    print(f"independent eligibility: {counts['pressure transitions']} pressure transitions, "
          f"{counts['already restarted']} already restarted "
          f"({counts['prior RC in shallow bins']} in shallow bins, "
          f"{counts['first RC in first submerged bin']} in the first submerged bin)")
    print(f"independent censored={sum(case.label is None for case in nominal)}; "
          f"analog complete={sum(case.label is not None and case.analog is not None for case in nominal)}")
    print(f"independent scores compared={fits}; cutoff replay unchanged={len(nominal)}")


if __name__ == "__main__":
    main()
