"""Recount T-396 predictions from the independent parent prefix reconstruction."""

from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from math import fsum
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def recount():
    prefix = score.parent_module(
        "check.py", "f4178016f1f735803c1c116832fe911bfb71115d0e131c76b92c26701c8ae235"
    )
    prefix.records = score.records
    events, minutes = prefix.tables()
    b_intervals = {}
    starts = {}
    for pair in prefix.PAIRS:
        for tag in pair.split():
            for start, end, row in prefix.prefix(events[tag, "RC"], float("inf")):
                b_intervals[row] = end
            starts[tag] = [s for s, _, _ in prefix.prefix(events[tag, "BUZZ"], float("inf"))]

    rows = []
    for location, locators, features, flags in prefix.independent(events, minutes):
        group, b_tag, issue = location
        short, previous, ended = flags
        end = b_intervals[locators[2]]
        marked = ended and any(end - 1000 <= s <= end + 1000 for s in starts[b_tag])
        label = 0 if not ended else 1 if marked else 2
        rows.append((location, locators, features, short, previous, label))
    return sorted(rows)


def evaluate(rows, published):
    count = 0
    group_losses = defaultdict(list)
    for case in rows:
        (group, b_tag, issue), locators, x, short, earlier, label = case
        options = sorted(
            (fsum(abs(a - b) for a, b in zip(x, q[2])), q[0], q)
            for q in rows if q[0][0] != group
        )[:25]
        if len(options) != 25:
            continue
        neighbors = [q for _, _, q in options]
        base = [(sum(q[5] == k for q in neighbors) + 1) / 28 for k in range(3)]
        models = [base]
        for cue, column, klass in ((short, 3, 1), (short, 3, 2), (earlier, 4, 1)):
            offered = (float(cue) - sum(q[column] for q in neighbors) / 25) / 10
            target = min(base[0] + base[klass], max(0.0, base[klass] + offered))
            estimates = base.copy()
            estimates[klass] = target
            estimates[0] = 1 - (target + base[3 - klass])
            models.append(estimates)

        source_case, estimates = published.pop(locators)
        if (group, b_tag, issue) != (source_case.group, source_case.b, source_case.time):
            raise AssertionError(("location", locators))
        if (short, earlier, label) != (source_case.short, source_case.stale, score.target(source_case)):
            raise AssertionError(("label", locators))
        if max(abs(a - b) for a, b in zip(x, source_case.features)) > 1e-12:
            raise AssertionError(("history", locators))
        for estimate, reference in zip(models, estimates):
            if max(abs(a - b) for a, b in zip(estimate, reference)) > 1e-12:
                raise AssertionError(("probability", locators))
            if not all(-1e-12 <= p <= 1 + 1e-12 for p in estimate) or abs(fsum(estimate) - 1) > 1e-12:
                raise AssertionError(("simplex", locators))
        count += 1
        group_losses[group].append(
            [1 + fsum(prob * prob for prob in p) - 2 * p[label] for p in models]
        )
    if published:
        raise AssertionError(("missing opportunities", len(published)))
    equal = [
        fsum(fsum(v) / len(v) for v in (list(zip(*part))[i] for part in group_losses.values()))
        / len(group_losses)
        for i in range(4)
    ]
    return count, equal


def main():
    if not __debug__:
        raise RuntimeError("enable assertions for the parent prefix tests")
    parent, data, _ = score.read_data()
    with redirect_stdout(StringIO()):
        reference = score.predictions(parent.issues(data, 0))
    rows = recount()
    if len(rows) != 398 or len(reference) != 398:
        raise AssertionError(("unexpected support", len(rows), len(reference)))

    published = {case.rows: (case, predicted) for case, predicted in reference.items()}
    if len(published) != len(reference):
        raise AssertionError("duplicate locators")
    count, values = evaluate(rows, published)
    comparison, _ = score.combine(reference)
    if max(abs(a - b) for a, b in zip(values, comparison)) > 1e-12:
        raise AssertionError("aggregate losses disagree")
    print("CHECK PASS", count, "prefix cases, class labels and four forecasts")
    print("independent Brier", *(f"{p:.8f}" for p in values))


if __name__ == "__main__":
    main()
