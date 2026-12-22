"""Reconstruct matched comparisons using Decimal moments and Fraction credits."""
from collections import defaultdict
import csv
from datetime import date
from decimal import Decimal as D
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from sys import argv


def mean(values):
    values = tuple(values)
    return sum(values) / len(values)


def load(path):
    if sha256(path.read_bytes()).hexdigest() != (
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
    ):
        raise ValueError("Unexpected historical input")
    seen = set()
    vectors = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        lines = csv.reader(stream)
        header = next(lines)
        for line, cells in enumerate(lines, 2):
            fields = dict(zip(header, cells))
            key = int(fields["codaNUM2018"])
            if key not in range(1, 4931) or fields["nClicks"] != "5":
                continue
            day, month, year = map(int, fields["Date"].replace("-", "/").split("/"))
            if year not in range(2005, 2013):
                continue
            recording = date(year, month, day).isoformat()
            gaps = tuple(D(fields["ICI" + str(k)]) for k in (1, 2, 3, 4))
            if any(not value.is_finite() or value <= 0 for value in gaps):
                continue
            event = (recording, gaps)
            if event in seen:
                continue
            seen.add(event)
            person = fields["IDN"].strip()
            unit = fields["Unit"].strip()
            rhythm = fields["CodaType"].strip()
            if (len(unit) == 1 and unit.isalpha() and rhythm in ("5R1", "1+1+3")
                    and len(person) == 4 and set(person) <= set("0123456789")
                    and 0 < int(person) < 9999):
                vectors[unit, rhythm, recording, person][line] = tuple(x.ln() for x in gaps)
    return vectors


def moments(rows):
    n = len(rows)
    centers, spread = [], D(0)
    for column in zip(*rows):
        sum_x = sum(column)
        centers.append(sum_x / n)
        spread += sum(x*x for x in column) - sum_x*sum_x / n
    return centers, spread / (4 * (n - 1))


def vote(losses, pair):
    difference = losses[0] - losses[1]
    if abs(difference) <= D("1e-10"):
        return pair
    return (pair[difference > 0],)


def run(vectors, omit=None):
    contexts = defaultdict(dict)
    references = defaultdict(dict)
    for (unit, rhythm, day, person), calls in vectors.items():
        if day == omit:
            continue
        contexts[unit, rhythm, day][person] = calls
        if len(calls) >= 2:
            references[unit, rhythm, person][day] = moments(calls.values())
    cells = defaultdict(list)
    decisions = {}
    for (unit, rhythm, day), groups in contexts.items():
        for pair in combinations(sorted(groups), 2):
            profiles = [[m for other, m in references[unit, rhythm, person].items()
                         if other != day] for person in pair]
            if any(not profile for profile in profiles):
                continue
            centers = [tuple(map(mean, zip(*(center for center, _ in profile))))
                       for profile in profiles]
            sample_scale = [mean(spread for _, spread in profile) for profile in profiles]
            pooled = mean(sample_scale)
            scales = [(pooled, (len(profile) * own + 3 * pooled) / (len(profile) + 3))
                      for profile, own in zip(profiles, sample_scale)]
            shares = []
            for person in pair:
                hits = []
                for line, values in groups[person].items():
                    errors = [sum((a-b)**2 for a, b in zip(values, center))
                              for center in centers]
                    losses = [tuple(e / max(spread, D("1e-8")) + 4 * max(spread, D("1e-8")).ln()
                                    for e, spread in zip(errors, spread_per_person))
                              for spread_per_person in zip(*scales)]
                    picks = tuple(vote(loss, pair) for loss in losses)
                    credits = tuple(Fraction(person in pick, len(pick)) for pick in picks)
                    decisions[day, unit, rhythm, pair, line, person] = picks, credits
                    hits.append(credits)
                shares.append(tuple(map(mean, zip(*hits))))
            cells[day, rhythm].append(tuple(map(mean, zip(*shares))))
    types = {key: tuple(map(mean, zip(*rows))) for key, rows in cells.items()}
    dates = {day: tuple(map(mean, zip(*(result for (target, _), result in types.items()
                                       if day == target))))
             for day in sorted({day for day, _ in types})}
    return dates, types, decisions


def numeric_summary(dates):
    return list(map(float, map(mean, zip(*dates.values())))) if dates else None


def assert_close(left, right):
    if left is None or right is None:
        assert left is right
    else:
        assert len(left) == len(right)
        assert all(abs(float(a) - float(b)) < 1e-12 for a, b in zip(left, right))


def main():
    if len(argv) not in (2, 3):
        raise SystemExit("usage: check.py DominicaCodas.csv [score.py audit output]")
    vectors = load(Path(argv[1]))
    dates, types, decisions = run(vectors)
    summary = numeric_summary(dates)
    deletions = {day: numeric_summary(run(vectors, omit=day)[0]) for day in dates}
    counts = {kind: sum(row[2] == kind for row in decisions) for kind in ("1+1+3", "5R1")}
    type_scores = {kind: numeric_summary({d: v for (d, k), v in types.items() if k == kind})
                   for kind in counts}
    if len(argv) == 3:
        audit = json.loads(Path(argv[2]).read_text(encoding="utf-8"))
        assert len(decisions) == audit["trials"] == len(audit["decisions"])
        for day, unit, kind, pair, line, person, base, full, credits in audit["decisions"]:
            match, independent_credits = decisions[day, unit, kind, tuple(pair), line, person]
            assert match == (tuple(base), tuple(full)), (line, pair, match, base, full)
            assert_close(independent_credits, credits)
        assert_close(summary, audit["scores"])
        for independent, original in ((dates, audit["dates"]), (deletions, audit["deletions"]),
                                      (type_scores, audit["types"])):
            assert independent.keys() == original.keys()
            for key in independent:
                assert_close(independent[key], original[key])
        print(f"Verified all {len(decisions)} trace rows, fold scores and date deletions.")
    print(json.dumps({"trials_by_type": counts, "scores": summary, "types": type_scores,
                      "dates": {day: list(map(float, value)) for day, value in dates.items()},
                      "deletions": deletions}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
