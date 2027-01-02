"""Independent T-138 replay with absolute float windows and integer clock events."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import permutations
from pathlib import Path
from statistics import median


def alarm(clicks, wait, through):
    """First expiry by through, with a click at expiry taking priority."""
    deadline = None
    for click in clicks:
        if click > through or (deadline is not None and click > deadline):
            break
        deadline = click + wait
    if deadline is not None and deadline <= through:
        return deadline
    return None


def ticks(value):
    scaled = Decimal(value) * 10**9
    assert scaled == int(scaled)
    return int(scaled)


def check_swaps(kept, trains, events):
    partners = defaultdict(list)
    path = Path("tools/coda-pairs.csv")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    with path.open(newline="") as stream:
        for table, _, i, _, j, *rest in csv.reader(stream):
            if table == "dialogues":
                partners[int(i)].append((int(j), rest[-3]))
                partners[int(j)].append((int(i), rest[-3]))
    durations = {i: trains[i][-1] - trains[i][0] for rows in kept for i, *_ in rows}
    m = median(durations.values())
    old = {(i, j): kind for i, j, kind in events}
    swaps, changed = [], []
    for rows in kept:
        for i, role, *_ in rows:
            if len(partners[i]) != 1:
                continue
            k, part = partners[i][0]
            x, y = trains[i], trains[k]
            if part != "0" or min(len(x), len(y)) < 3:
                continue
            if any(b-a < 15000000 for seq in (x, y) for a, b in zip(seq, seq[1:])):
                continue
            if max(abs(x[n]-x[0]-y[n]+y[0]) for n in (1, 2)) > 5000000:
                continue
            swaps.append(i)
            d = y[-1] - y[0]
            for j, other, *_ in rows:
                if role == other:
                    continue
                t = trains[j][0] - x[0]
                result = "-"
                if t - d > 250000000:
                    if t - d <= 2000000000:
                        if t - m <= 250000000:
                            result = "early"
                        elif t - m > 2000000000:
                            result = "late"
                    elif 250000000 < t - m <= 2000000000:
                        result = "S"
                if old.get((i, j), "-") != result:
                    changed.append((i, k, j, result))
    print("swaps, changes", len(swaps), changed)


def recount(path, five=False):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == (
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    records = defaultdict(list)
    trains = {}
    with open(path, newline="") as stream:
        reader = csv.reader(stream)
        next(reader)
        for i, row in enumerate(reader, 2):
            rec, count, _, *fields, role, start = row
            gaps = [v for v in fields[:int(count)-1] if v and v != "NaN"]
            if i == 3514 and five:
                assert ticks(gaps.pop()) == 6950000000
            while gaps and float(gaps[-1]) == 0:
                gaps.pop()
            if gaps:
                first = float(start)
                if rec[2:6] in ("061b", "078a", "085a", "090b", "091b", "097a", "100b",
                                "106a", "114b", "115b", "119b", "133b", "134a"):
                    records[rec].append((i, int(role), first, first + sum(map(float, gaps))))
                train = [ticks(start)]
                for gap in gaps:
                    train.append(train[-1] + ticks(gap))
                trains[i] = train
    kept = [rows for rows in records.values() if len(set(r[1] for r in rows)) > 1
            and max(r[3] for r in rows) - min(r[2] for r in rows) >= 28]
    ref = median(e - s for rows in kept for i, role, s, e in rows)
    events = []
    for rows in kept:
        for (i, a, s, e), (j, b, t, _) in permutations(rows, 2):
            if a == b or t <= e + .25:
                continue
            in_end = t <= e + 2
            in_start = s + ref + .25 < t <= s + ref + 2
            if in_end != in_start:
                kind = "S" if in_start else "early" if t <= s + ref + .25 else "late"
                events.append((i, j, kind))
    if five:
        timers("five", events, trains)
        return
    for event in sorted(events):
        print(*event)
    timers("original", events, trains)
    excluded = {r[0] for rec, rs in records.items() if rec.startswith("sw119b") for r in rs}
    timers("omit-119b", [ev for ev in events if ev[0] not in excluded], trains)
    check_swaps(kept, trains, events)


def timers(label, events, trains):
    sources = {i for i, j, kind in events}
    # Search integer nanoseconds for the first wait that never cuts a source.
    low, high = -1, max(trains[i][-1] - trains[i][0] for i in sources)
    while high - low > 1:
        w = (low + high) // 2
        if any(alarm(trains[i], w, trains[i][-1]) is not None for i in sources):
            low = w
        else:
            high = w
    slack = [trains[j][0] - trains[i][-1] for i, j, kind in events]
    late = Counter()
    impossible = 0
    for i, j, kind in events:
        deadline = trains[j][0] - 1
        late[kind] += alarm(trains[i], high, deadline) is None
        # The longest wait strictly before B is best at suppressing early closures.
        impossible += alarm(trains[i], deadline - trains[i][-1], deadline) != deadline
    early = sum(alarm(trains[i], 250000000, trains[i][-1]) is not None for i in sources)
    print(label, "n G_ns H_ns premature late impossible",
          len(events), high, min(slack), early, sum(late.values()), impossible)
    print("total", dict(Counter(kind for _, _, kind in events)), "late", dict(late))


if __name__ == "__main__":
    assert alarm([0, 5], 5, 5) is None
    assert alarm([0, 5, 11], 5, 10) == alarm([0, 5], 5, 10) == 10
    assert alarm([0, 5, 10], 5, 10) is None
    recount(sys.argv[1])
    recount(sys.argv[1], five=True)
