"""Replay W03's three selected switches in tenths of a millisecond."""
import csv
from pathlib import Path
from fractions import Fraction

# Date, local tracks, B arrival, A second arrival relative to A onset
events = [
    ("2015-03-26", "1917/1918", 1390, 2545),
    ("2018-05-20", "A6/b6", 1946, 2716),
    ("2015-03-26", "1784/1785", 2358, 2845),
]
deadline = 6000 / (1 + 3 * Fraction(2, 3))
assert deadline == 2000


def margins(event):
    _, _, start, second = event
    return start, start - deadline, start - second


def score(group):
    # Allow equality, even though strict exclusion would need more time.
    return tuple(sum(x >= 0 for x in column)
                 for column in zip(*(margins(e) for e in group)))


print("B minus earliest possible arrival (ms): onset, overdue, click two")
for event in events:
    print(*event[:2], *(f"{float(x)/10:+.1f}" for x in margins(event)))
    assert min(map(abs, margins(event))) > 2  # even 0.2 ms perturbation
for label, group in [("all", events), ("planned omit 1784/1785", events[:2]),
        ("review omit 1917/1918", events[1:]),
        ("voice-separated only", events[2:])] + [
        (date, [e for e in events if e[0] == date])
        for date in sorted({e[0] for e in events})]:
    print(label, "n =", len(group), "compatible =", score(group))

# Independent feasibility check: construct a regular opening whose first
# gap exceeds B's lag, or show even the shortest legal tail exceeds 600.
for _, _, start, _ in events:
    witness = [1980, 1320, 1320, 1320]
    assert 3600 <= sum(witness) <= 6000 and 2*max(witness) <= 3*min(witness)
    assert (start < witness[0]) == (start < deadline)
    if start >= deadline:
        assert start + 3 * Fraction(2*start, 3) > 6000

# Check printed inputs against the full W03 ledger at its own precision.
with Path(__file__).with_name("paired-starts.csv").open(newline="") as source:
    rows = list(csv.DictReader(source))
assert len(rows) == 19 and len({r["recording"] for r in rows}) == 5
joint = [r for r in rows if r["both_split"] == "1"]
assert len(joint) == len(events)
for row in joint:
    lag = Fraction(row["lag_ms"])
    second = lag - Fraction(row["margin_ms"])
    key = row["earlier"] + "/" + row["later"]
    assert lag <= 250
    assert (row["date"], key, round(10*lag), round(10*second)) in events
    print(key, "unrounded deadline margin (ms)", float(lag - 200))
assert sum(Fraction(r["lag_ms"]) < 200 for r in joint) == 2
