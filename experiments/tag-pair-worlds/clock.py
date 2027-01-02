"""One clock error inside each pair, read from the printed positions.

By the supervisor, after a review. The plan's clock readings move the caller's buzzes by
-300 s or by +300 s in both directions of a pair. Those two directions are then opposite
errors of one tag's clock against the other's, and where both directions enter the mean it
is not what any single error would give. (In `sw17_182a` only one direction enters, so its
planned means are already single-error values.) This file reads pairs.txt and recombines what is already printed. "First tag
early" takes `a -> b` from the -300 s reading and `b -> a` from the +300 s reading, where `a`
is the tag the census names first. "First tag late" takes the other two. The encounter mean,
the median, the leave-one-out medians and the reading follow the plan's rules. A direction
enters a mean as in the plan: not one whale tagged twice, not too short, at least 20 kept
buzzes in that reading, and a defined position.

Each pair is read alone. In an encounter of three or four tags the pairwise errors are not
one set of clocks, so this is a reading of sensitivity and not a corrected clock.

Before anything else it rebuilds the program's own encounter means for the three printed
readings from the same lines, and stops if one differs.

    python3 -I -B experiments/tag-pair-worlds/clock.py | diff experiments/tag-pair-worlds/clock.txt -
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
lines = (HERE / "pairs.txt").read_text().split("\n")

pairs, out_pairs = [], set()
for line in lines:
    m = re.match(r"pair (\S+) (\S+) encounter=(\S+) .* marks=(\S*)", line)
    if m and (m.group(1), m.group(2)) not in [(a, b) for a, b, _ in pairs]:
        pairs.append((m.group(1), m.group(2), m.group(3)))
        if "one-whale" in m.group(4) or "too-short" in m.group(4):
            out_pairs.add((m.group(1), m.group(2)))

cuts = {name: lines.index(name) for name in ("clock=-300", "clock=+300", "sonar")}
parts = {
    "main": lines[:cuts["clock=-300"]],
    "-300": lines[cuts["clock=-300"]:cuts["clock=+300"]],
    "+300": lines[cuts["clock=+300"]:cuts["sonar"]],
}
position, printed = {}, {}
for name, part in parts.items():
    kept = {}
    for line in part:
        m = re.match(r"ordered (\S+) -> (\S+) kept=(\d+) ", line)
        if m:
            kept[(m.group(1), m.group(2))] = int(m.group(3))
        m = re.match(r"position (\S+) -> (\S+) (\S+)", line)
        if m:
            ok = m.group(3) != "undefined" and kept[(m.group(1), m.group(2))] >= 20
            position[(name, m.group(1), m.group(2))] = float(m.group(3)) if ok else None
        m = re.match(r"encounter (\S+) mean=(\S+)", line)
        if m:
            printed[(name, m.group(1))] = float(m.group(2))


def median(values):
    values = sorted(values)
    half = len(values) // 2
    return values[half] if len(values) % 2 else (values[half - 1] + values[half]) / 2


def means(take):
    """take(a, b) gives the two (reading, caller, listener) keys of a pair."""
    by = {}
    for a, b, enc in pairs:
        if (a, b) in out_pairs:
            continue
        for key in take(a, b):
            if position[key] is not None:
                by.setdefault(enc, []).append(position[key])
    return {enc: sum(v) / len(v) for enc, v in by.items()}


def reading(by):
    mid = median(by.values())
    leave = [median([v for e, v in by.items() if e != out]) for out in by]
    if mid < 0.5 and all(v < 0.5 for v in leave):
        word = "Nearer the clock world"
    elif mid > 0.5 and all(v > 0.5 for v in leave):
        word = "Nearer hunts locked by number"
    else:
        word = "Between, not settled by these encounters"
    return mid, min(leave), max(leave), word


for name in parts:
    mine = means(lambda a, b, name=name: ((name, a, b), (name, b, a)))
    if set(mine) != {enc for part, enc in printed if part == name}:
        raise SystemExit(f"the encounters of reading {name} are not the program's")
    for enc, value in mine.items():
        if abs(value - printed[(name, enc)]) > 2e-6:
            raise SystemExit(f"the program's mean of {enc} in reading {name} is not rebuilt")
print("the program's encounter means in its three readings are rebuilt from these lines: yes")
for title, take in (
    ("first tag early by 300 s", lambda a, b: (("-300", a, b), ("+300", b, a))),
    ("first tag late by 300 s", lambda a, b: (("+300", a, b), ("-300", b, a))),
):
    by = means(take)
    mid, low, high, word = reading(by)
    print(title)
    for enc in sorted(by):
        print(f"  encounter {enc} mean={by[enc]:.6f} {'over' if by[enc] > 0.5 else 'under'} 0.5")
    print(f"  over 0.5: {sum(1 for v in by.values() if v > 0.5)} of {len(by)}")
    print(f"  median={mid:.6f} leave-one-out medians from {low:.6f} to {high:.6f}")
    print(f"  reading={word}")
