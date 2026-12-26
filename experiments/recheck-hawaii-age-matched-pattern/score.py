"""Replay the frozen age-matched coda-pattern comparison from Git blobs."""

import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
from statistics import mean
import subprocess
import sys


FILES = {
    "hawaii-codas.csv": "04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0",
    "hawaii-codas-encounters.csv": "5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66",
    "who-clicks/codas-voices.csv": "879389406673e17bd6e079bd2721025f433a3f36cd6bd66ad8345a7f4e9d59dc",
}
DOMINANT = "1706-58"


@dataclass(frozen=True)
class Run:
    index: int
    encounter: str
    field: str
    start: int
    end: int
    delay: int
    spacing: int
    flagged: bool
    clicks: int
    gaps: str


def read(revision, name):
    data = subprocess.check_output(["git", "show", f"{revision}:experiments/{name}"])
    if sha256(data).hexdigest() != FILES[name]:
        raise ValueError(f"Wrong input digest: {name}")
    return list(csv.DictReader(data.decode("utf-8").splitlines()))


def rounded(text, scale):
    return round(Decimal(text) * scale)


def retained_runs(revision):
    catalogue = read(revision, "hawaii-codas.csv")
    fields = {row["encounter"]: row["field_encounter"]
              for row in read(revision, "hawaii-codas-encounters.csv")}
    flags_cut = {"double", "endfire", "echo"}
    runs, removed = [], Counter()
    for pulse in read(revision, "who-clicks/codas-voices.csv"):
        index = int(pulse["row"])
        row = catalogue[index]
        flags = set(row["flags"].split())
        if Decimal(row["likely"]) < Decimal(".5"):
            removed["low score"] += 1
        elif flags & flags_cut:
            removed["flags"] += 1
        elif (Decimal(pulse["quality"]) < Decimal("1.2")
              or abs(rounded(pulse["front_ms"], 1000)
                     - rounded(pulse["rear_ms"], 1000)) > 100):
            removed["pulse"] += 1
        else:
            encounter = row["encounter"]
            runs.append(Run(index, encounter, fields[encounter],
                            rounded(row["start"], 10000), rounded(row["end"], 10000),
                            rounded(row["delay_ms"], 1000), rounded(pulse["spacing_ms"], 1000),
                            bool(flags & {"turning", "loose"}), int(row["clicks"]),
                            row["gaps_ms"]))
    print("Screen:", dict(removed), "retained", len(runs))
    return runs


def select(runs):
    by_encounter = defaultdict(list)
    for run in runs:
        by_encounter[run.encounter].append(run)
    for encounter in sorted(by_encounter):
        group = by_encounter[encounter]
        for query in sorted(group, key=lambda row: (row.start, row.index)):
            past = [ref for ref in group
                    if ref.end < query.start and query.start - ref.start <= 600000]
            near = [ref for ref in past if abs(ref.delay - query.delay) <= 300]
            far = [ref for ref in past if abs(ref.delay - query.delay) >= 1000]
            options = ((a, b) for a in near for b in far if abs(a.start - b.start) <= 50000)
            pair = min(options, default=None, key=lambda p: (
                abs(p[0].start - p[1].start), -(p[0].start + p[1].start),
                p[0].index, p[1].index))
            if pair is not None:
                yield query, *pair


def curve(run):
    values = [Decimal(token) for token in run.gaps.split()]
    if len(values) < 1 or len(values) != run.clicks - 1:
        raise ValueError(f"row {run.index}: gap count")
    if any(not value.is_finite() or value <= 0 for value in values):
        raise ValueError(f"row {run.index}: nonpositive or nonfinite gap")
    knots = list(accumulate(map(Fraction, values), initial=Fraction(0)))
    result = []
    for j in range(1, 32):
        left, offset = divmod(j * len(values), 32)
        interpolated = knots[left] + Fraction(offset, 32) * (knots[left + 1] - knots[left])
        result.append(interpolated / knots[-1])
    return result


def distance(query, ref, query_curve, ref_curve):
    return abs(query.clicks - ref.clicks), mean(
        abs(a - b) for a, b in zip(query_curve, ref_curve))


def credit(near, far):
    """Twice the credit, in the order miss, tie, hit."""
    return int(near <= far) + int(near < far)


def score(triple, pulse):
    q, a, b = triple
    q_curve, a_curve, b_curve = map(curve, triple)
    shapes = distance(q, a, q_curve, a_curve), distance(q, b, q_curve, b_curve)
    votes = credit(*pulse), credit(*shapes), credit(-a.start, -b.start)
    return shapes, votes


def metrics(rows):
    return tuple(mean(Fraction(row[5][k], 2) for row in rows) for k in range(3))


def equal_field(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row[0].field].append(row)
    per_field = [metrics(group) for group in groups.values()]
    return tuple(mean(values) for values in zip(*per_field))


def show(label, rows):
    if not rows:
        print(f"{label}: no scores")
        return
    pooled, balanced = metrics(rows), equal_field(rows)
    print(f"{label}: n={len(rows)} pairs={len({(r[1].index, r[2].index) for r in rows})}"
          f" fields={len({r[0].field for r in rows})}"
          f" hits(pulse,rhythm,recency)={tuple(str(x * len(rows)) for x in pooled)}"
          f" pooled={tuple(round(float(x), 6) for x in pooled)}"
          f" equal-field={tuple(round(float(x), 6) for x in balanced)}"
          f" gain={float(pooled[0] - pooled[2]):+.6f}/{float(balanced[0] - balanced[2]):+.6f}")


def main(revision):
    runs = retained_runs(revision)
    triples = list(select(runs))
    rows, audit = [], []
    hits = [0, 0]
    for q, a, b in triples:
        pulse = abs(q.spacing - a.spacing), abs(q.spacing - b.spacing)
        hits = [hits[k] + (pulse[k] <= 100) for k in range(2)]
        try:
            shapes, votes = score((q, a, b), pulse)
        except (ArithmeticError, ValueError) as error:
            print(f"Invalid rhythm for {q.index}/{a.index}/{b.index}: {error}")
            continue
        rows.append((q, a, b, pulse, shapes, votes))
        audit.append((q.index, a.index, b.index, q.field, q.encounter, q.start,
                      any(run.flagged for run in (q, a, b)),
                      q.clicks == a.clicks == b.clicks, *pulse, *votes))
    print("Parent opportunities:", len(triples), "unmatched:", len(runs) - len(triples),
          "absolute pulse matches (near/far):", *hits, "invalid rhythm:", len(triples) - len(rows))
    if (len(triples), *hits) != (72, 50, 1):
        raise ValueError("Frozen parent diagnostic differs from T-2934")

    primary = [row for row in rows if row[5][1] == 0]
    equal_count = [row for row in primary if row[0].clicks == row[1].clicks == row[2].clicks]
    for label, panel in (("All", rows), ("Primary", primary), ("Equal-count", equal_count)):
        show(label, panel)
        show(label + " unflagged", [r for r in panel if not any(x.flagged for x in r[:3])])
        first = {}
        for row in sorted(panel, key=lambda row: (row[0].start, row[0].index)):
            first.setdefault((row[0].encounter, row[1].index, row[2].index), row)
        show(label + " first per pair", list(first.values()))
    all_fields = sorted({run.field for run in runs})
    for field in all_fields:
        print("Coverage", field, "retained", sum(r.field == field for r in runs),
              "opportunities", sum(q.field == field for q, _, _ in triples))
        show("Primary " + field, [row for row in primary if row[0].field == field])
        show("Equal-count " + field, [row for row in equal_count if row[0].field == field])

    fields = sorted({row[0].field for row in primary})
    omissions = []
    for field in sorted({*fields, DOMINANT}):
        rest = [row for row in primary if row[0].field != field]
        show("Omit " + field, rest)
        omissions.append(equal_field(rest))
    balanced = equal_field(primary)
    if len(set(fields) - {DOMINANT}) < 2 or not all(omissions):
        verdict = "INSUFFICIENT FIELD COVERAGE"
    elif balanced[0] <= Fraction(1, 2) or balanced[0] <= balanced[2]:
        verdict = "FAILED"
    elif any(scores[0] <= Fraction(1, 2) or scores[0] <= scores[2] for scores in omissions):
        verdict = "LIMITED TO CONTRIBUTING CASES"
    else:
        verdict = "PASSES ON REUSED PANEL"
    print("Verdict:", verdict)

    print("query near far field | pulse errors us | rhythm error tuples | credits out of 2")
    for q, a, b, pulse, shapes, votes in rows:
        display_shapes = tuple((count, round(float(error), 8)) for count, error in shapes)
        print(q.index, a.index, b.index, q.field, "|", pulse, "|", display_shapes, "|", votes)
    print("Case audit SHA-256:", sha256(repr(sorted(audit)).encode()).hexdigest())


if __name__ == "__main__":
    main(sys.argv[1])
