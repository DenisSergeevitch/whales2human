"""Audit the S01 first-click decisions separately from #62's retrospective scoring."""

import argparse
import runpy
from collections import Counter
from pathlib import Path

# Load the published selector locally, even under python -I.
model = runpy.run_path(str(Path(__file__).with_name("paired_opening.py")))
Call = model["Call"]
FAST, SEC, EPS = (model[k] for k in ("FAST", "SEC", "EPS"))


def issue(prefix):
    """Provisional roles and click lists are available only through the B anchor."""
    a, b = prefix[-2:]
    if b.role != 1 or a.role != 0 or not FAST <= b.t - a.t <= 1.5 * SEC:
        return None

    def conflict(call, t):
        return any(
            other.row != call.row and any(abs(x - t) <= EPS for x in other.times)
            for other in prefix
        )

    quick = 0 < a.gap <= FAST
    if conflict(a, a.t) or conflict(b, b.t) or (quick and conflict(a, a.times[1])):
        return None
    # Keep raw history available to a forecast. A late A2 may still be unobserved.
    history = tuple(
        (p.role, p.t - a.t, tuple(t - p.t for t in p.times if t <= a.t))
        for p in prefix[:-2]
        if 0 < a.t - p.t <= 16 * SEC
    )
    return (a.row, b.row, b.t - a.t, quick, history)


def decision(calls, i):
    end = calls[i].t
    prefix = [
        Call(c.row, c.role, [t for t in c.times if t <= end]) for c in calls[: i + 1]
    ]
    return issue(prefix)


def validate(calls, i):
    a, b = calls[i - 1 : i + 1]
    if b.disputed:
        return "disputed"
    if min(a.gap, b.gap) <= 0:
        return "unknown"
    if any(
        other.row != c.row and abs(x - t) <= EPS
        for c in (a, b)
        for t in c.times[:2]
        for other in calls
        for x in other.times
    ):
        return "competing"
    return "scored"


def audit(recs, details=False):
    totals = Counter()
    kept = set()
    for (day, rec), calls in sorted(recs.items()):
        calls.sort(key=lambda c: (c.t, c.row))
        for i in range(1, len(calls)):
            proposal = decision(calls, i)
            if proposal is None:
                continue
            a, b, lag, quick, history = proposal
            outcome = validate(calls, i)
            totals[quick, outcome] += 1
            if outcome == "scored":
                kept.add((rec, a, b))
            if details:
                print("issue", day, rec, a, b, lag, int(quick), history)
                print("validation", rec, a, b, outcome)
    frozen = model["select"](recs, False)
    expected = {(p.rec, p.a.row, p.b.row) for p in frozen}
    if (
        kept != expected
        or len(frozen) != totals[True, "scored"] + totals[False, "scored"]
    ):
        raise ValueError(f"Different retained pairs {kept ^ expected}")
    for quick in (True, False):
        counts = {
            key: totals[quick, key]
            for key in ("scored", "unknown", "competing", "disputed")
        }
        print("quick mark", quick, "issued", sum(counts.values()), counts)


def self_test():
    # A2 is on the deadline. Tails, earlier dispute flags and future rows
    # can change validation. They must leave the entire decision identical.
    prior = Call(1, 1, [0, 100_000_000])
    a = Call(2, 0, [SEC, SEC + FAST])
    b = Call(3, 1, [2 * SEC])
    calls = [prior, a, b]
    before = decision(calls, 2)
    if before is None or not before[3] or validate(calls, 2) != "unknown":
        raise ValueError("Missing follow-up")
    b.times.append(b.t + FAST)
    changes = ["scored", "competing", "disputed"]
    for expected in changes:
        if expected == "competing":
            calls.append(Call(4, 0, [b.times[1] + 1]))
        if expected == "disputed":
            prior.disputed = b.disputed = True
            prior.times.append(3 * SEC)
        if decision(calls, 2) != before or validate(calls, 2) != expected:
            raise ValueError(expected)
    if decision([a, Call(5, 1, [a.t + FAST])], 1) is not None:
        raise ValueError("Competing arrival should veto issue")
    print("Prefix invariance and validation checks passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    self_test()
    if args.root:
        audit(model["recordings"](args.root, False, s01_only=True), args.details)
