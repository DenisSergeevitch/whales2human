"""The real-pair shares, counted once more straight from the extract.

By the supervisor of the run. It imports neither pairs.py nor the bench. It reads the audit
table, rebuilds each tag's record, hunts and buzz starts from the plan's words, and counts for
every ordered pair of overlapping tags the buzz starts kept in the shared time and how many of
them fall inside a hunt of the other tag. It then reads pairs.txt and says, pair by pair,
whether the program printed the same two counts. It does not place strangers, so the two
made-up worlds and the positions are not recounted here.

Added after a review found that the program made only half of the plan's shifts: the shift
comparison is counted here too, on the plan's grid of whole seconds. A shift is a multiple of
600 s smaller than the circle, forward or backward, with the shorter way back to zero at least
1,800 s: less than one turn each way, which is what the program makes. The line says how many
shifts there are, how many leave at least as many buzzes inside a hunt as the real timing does,
and whether pairs.txt prints the same two numbers.

The plan's sentence can also be read without that limit: every multiple of 600 s, however many
turns, taken modulo the length of the circle. That set is every multiple of the greatest common
divisor of 600 and the length, which on most of these pairs is a step of a few seconds. The last
part of each line gives the count under that reading, "every turn", so that both are on record.
It is this file's count alone: the program does not make it.

One difference is known in advance. The program tests a buzz on a grid of whole seconds, and
this file tests the raw time against the raw ends of a hunt. A buzz within a second of an edge
can fall on different sides, so a difference of one or two buzzes is printed as "near".

    python3 -I -B experiments/tag-pair-worlds/recount.py | diff experiments/tag-pair-worlds/recount.txt -
"""
import csv
import gzip
import math
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent / "dc-blackfish-audit" / "extract" / "s2648r_audit_rc_buzz.csv.gz"
GAP, LONG, WINDOW = 480.0, 600.0, 120.0

rows = defaultdict(list)
with gzip.open(AUDIT, "rt", newline="") as handle:
    for row in csv.DictReader(handle):
        start = float(row["GMTtime"])
        rows[row["ind"]].append((start, start + float(row["duration"]), row["label"]))

tags = {}
for name, items in rows.items():
    items.sort()
    hunts, cur = [], None
    for start, end, _ in items:
        if cur is not None and start - cur[1] <= GAP:
            cur[1] = max(cur[1], end)
        else:
            if cur is not None:
                hunts.append(cur)
            cur = [start, end]
    hunts.append(cur)
    tags[name] = {
        "t0": min(s for s, _, _ in items),
        "t1": max(e for _, e, _ in items),
        "hunts": [(a, b) for a, b in hunts if b - a >= LONG],
        "buzz": [s for s, _, label in items if label == "BUZZ"],
    }

printed = {}
for line in (HERE / "pairs.txt").read_text().split("\n"):
    if line.startswith("clock=") or line.startswith("sonar"):
        break
    m = re.match(r"ordered (\S+) -> (\S+) kept=(\d+) in_hunt=(\S+) shifts=(\d+) .*shifts_at_or_above=(\S+)", line)
    if m:
        printed[(m.group(1), m.group(2))] = (int(m.group(3)), float(m.group(4)), m.group(5), m.group(6))


def isec(t):
    return int(math.floor(t + 0.5))


def shifts_of(a, b, left, right):
    """The plan's shift comparison on whole seconds: (number of shifts, at or above)."""
    g_left, g_right = isec(left), isec(right)
    n = g_right - g_left + 1
    spans = [(isec(lo), isec(hi)) for lo, hi in tags[b]["hunts"]]
    seconds = [
        isec(t) for t in tags[a]["buzz"]
        if left <= t <= right and isec(t) - WINDOW >= g_left and isec(t) + WINDOW <= g_right
    ]

    def inside(values):
        return sum(1 for c in values if any(lo <= c <= hi for lo, hi in spans))

    steps = set()
    k = 1
    while 600 * k < n:
        for s in ((600 * k) % n, (-600 * k) % n):
            if 1 <= s <= n - 1 and min(s, n - s) >= 1800:
                steps.add(s)
        k += 1
    real = inside(seconds)
    at_or_above = sum(1 for s in steps if inside([g_left + (c - g_left + s) % n for c in seconds]) >= real)
    # Every turn: all multiples of gcd(600, n). A table of the circle makes the count quick.
    on_hunt = bytearray(n)
    for lo, hi in spans:
        for c in range(max(lo, g_left), min(hi, g_right) + 1):
            on_hunt[c - g_left] = 1
    places = [c - g_left for c in seconds]
    step = math.gcd(600, n)
    every = [s for s in range(step, n, step) if min(s, n - s) >= 1800]
    every_above = sum(1 for s in every if sum(on_hunt[(i + s) % n] for i in places) >= real)
    return len(steps), at_or_above, len(every), every_above

names = sorted(tags)
same = near = far = 0
shift_same = shift_far = 0
for a in names:
    for b in names:
        if a == b or not (tags[a]["t0"] < tags[b]["t1"] and tags[b]["t0"] < tags[a]["t1"]):
            continue
        left = max(tags[a]["t0"], tags[b]["t0"])
        right = min(tags[a]["t1"], tags[b]["t1"])
        kept = [t for t in tags[a]["buzz"] if t - WINDOW >= left and t + WINDOW <= right]
        inside = sum(1 for t in kept if any(lo <= t <= hi for lo, hi in tags[b]["hunts"]))
        got = printed.get((a, b))
        if got is None:
            word = "not printed by the program"
            far += 1
        else:
            theirs = round(got[1] * got[0])
            gap = max(abs(got[0] - len(kept)), abs(theirs - inside))
            word = "same" if gap == 0 else ("near" if gap <= 2 else "DIFFERS")
            same, near, far = same + (gap == 0), near + (0 < gap <= 2), far + (gap > 2)
            word += f" (program {theirs}/{got[0]})"
        n_shifts, at_or_above, n_every, every_above = shifts_of(a, b, left, right)
        mine = (str(n_shifts), str(at_or_above) if n_shifts else "none")
        if got is not None and mine == (got[2], got[3]):
            shift_word = "same"
            shift_same += 1
        else:
            shift_word = "DIFFERS" if got is None else f"DIFFERS (program {got[3]} of {got[2]})"
            shift_far += 1
        print(
            f"{a} -> {b} shared {right - left:.0f} s, kept {len(kept)}, in a hunt {inside}, {word}; "
            f"shifts {n_shifts}, at or above {mine[1]}, {shift_word}; "
            f"every turn {every_above} of {n_every}"
            + (f", rank {(every_above + 1) / (n_every + 1):.6f}" if n_every else "")
        )
print(f"ordered pairs {same + near + far}: same {same}, near {near}, differs {far}")
print(f"shift comparison: same {shift_same}, differs {shift_far}")
