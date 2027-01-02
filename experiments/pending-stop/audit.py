"""Recount T-2506 check 4 and ask what remains by a fixed prediction time."""

import csv
import hashlib
import itertools
import math
import statistics
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = [
    "sw106a",
    "sw114b",
    "sw119a",
    "sw061b",
    "sw078a",
    "sw085a",
    "sw090a",
    "sw091b",
    "sw097a",
    "sw100b",
    "sw103a",
    "sw115b",
    "sw133b",
    "sw134a",
]


@dataclass
class Call:
    line: int
    times: list
    role: str
    whole: bool

    @property
    def start(self):
        return self.times[0]


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("unexpected S19A version")
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            t = [float(row["TsTo"])]
            for j in range(1, 41):
                gap = float(row[f"ICI{j}"] or "nan")
                if not math.isfinite(gap) or gap <= 0:
                    break
                t.append(t[-1] + gap)
            groups[row["Tag"]].append(Call(i, t, row["Whale"], len(t) == float(row["nClicks"])))
    return groups


def twin(a, b):
    # The parent's review program uses inclusive bounds and allows mark reuse.
    if any(x - 0.001 <= y <= x + 0.001 for x in a for y in b):
        return True
    short, long = sorted((a, b), key=len)
    for x in short[:2]:
        for y in long:
            dt = y - x
            hits = sum(any(z + dt - 0.003 <= w <= z + dt + 0.003 for w in long) for z in short)
            if hits >= max(3, len(short) - 1):
                return True
    return False


def screen(rows):
    kept = []
    for c in sorted(rows, key=lambda a: a.times):
        if len(c.times) > 1 and not any(
            c.start - b.start <= 2 and twin(c.times, b.times) for b in kept[-60:]
        ):
            kept.append(c)
    return kept


@dataclass
class Prefix:
    call: Call
    rel: list
    log: list
    entry: float
    sender: Call | None


def openings(rows, online):
    calls = sorted(rows, key=lambda c: c.start) if online else screen(rows)
    starts = [c.start for c in calls]
    for i, c in enumerate(calls):
        if online:
            # At any eligible click k the next start has to be strictly later.
            if i and starts[i - 1] >= c.start - 0.15:
                continue
        else:
            if not c.whole or len(c.times) < 3:
                continue
            left = bisect_left(starts, c.start - 15)
            right = bisect_right(starts, c.start + 0.15)
            if any(j != i and calls[j].times[-1] >= c.start - 0.15 for j in range(left, right)):
                continue
        a = calls[i + 1] if i + 1 < len(calls) and starts[i + 1] <= c.start + 15 else None
        entry = a.start - c.start if a else math.inf
        rel = [t - c.start for t in c.times if not online or t < c.start + 15]
        yield Prefix(c, rel, [math.log(y - x) for x, y in itertools.pairwise(rel)], entry, a)


def steps(calls, online):
    for c in calls:
        for k in range(3, len(c.rel) + 1):
            t = c.rel[k - 1]
            if t >= c.entry:
                break
            if not online or 0.15 < t < 15:
                yield c, k


def matched(b, k, pool, past):
    # Pool contains only calls with the same eligible prefix length.
    near = []
    for c in pool:
        if c is b or (past and c.call.start > b.call.start - 15):
            continue
        if all(abs(x - y) <= 0.15 for x, y in zip(b.log[: k - 1], c.log)):
            near.append(c)
    return sorted(near, key=lambda c: abs(c.call.start - b.call.start))[:5]


def warning(marks, k, entry, delay):
    """Use only the first entry and B observations through the landmark."""
    limit = marks[k - 1] + delay - 0.15
    if not marks[k - 1] < limit < 15 or len(marks) > k and marks[k] <= limit:
        return None
    return entry <= limit, entry <= limit - 0.15


def forecast(b, k, peers, online):
    p = sum(len(c.rel) == k for c in peers) / len(peers)
    gap = statistics.median(c.rel[k] - c.rel[k - 1] for c in peers if len(c.rel) > k)
    limit = b.rel[k - 1] + gap - 0.15
    if not online:
        return p, b.entry <= limit, False
    signals = warning(b.rel, k, b.entry, gap)
    if signals is None:
        return None
    # Erase later observations, then insert a B click exactly at the boundary.
    entry = b.entry if b.entry <= limit else math.inf
    assert warning(b.rel[:k], k, entry, gap) == signals
    assert warning(b.rel[:k] + [limit], k, entry, gap) is None
    return p, *signals


def run(rows, tag, mode, cases):
    online = mode == "prefix"
    calls = list(openings(rows, online))
    pools = defaultdict(list)
    for b, k in steps(calls, online):
        pools[k].append(b)
    counts = Counter(rows=len(rows), clear=len(calls))
    scored = set()
    for k, pool in pools.items():
        for b in pool:
            counts["steps"] += 1
            peers = matched(b, k, pool, mode != "original")
            if len(peers) < 3 or 5 * sum(len(c.rel) == k for c in peers) > len(peers):
                counts["unsupported"] += 1
                continue
            decision = forecast(b, k, peers, online)
            if decision is None:
                counts["no_landmark"] += 1
                continue
            p, cue, late = decision
            arm = "cue" if cue else "other"
            if not b.call.whole:
                counts["missing_" + arm] += 1
                continue
            stop = int(len(b.rel) == k)
            counts[arm] += 1
            counts[arm + "_stops"] += stop
            counts[arm + "_expected"] += p
            counts["n"] += 1
            scored.add(b.call.line)
            for name, flag in (("history", False), ("entry", cue), ("delayed", late)):
                counts[name] += (stop - (p + 0.05 * flag)) ** 2
            if cue:
                counts["late"] += late
                counts["already"] += not stop and b.rel[k] <= b.entry
                counts["future"] += any(c.call.start > b.call.start for c in peers)
                cases.append(
                    (
                        mode,
                        tag,
                        b.call.line,
                        k,
                        b.sender.line,
                        stop,
                        b.call.role,
                        b.sender.role,
                        [c.call.line for c in peers],
                    )
                )
    counts["codas"] = len(scored)
    return counts


def report(groups):
    cases = []
    for mode in ("original", "past", "prefix"):
        print(
            mode,
            "rows openings steps unsupported no_landmark missing_cue missing_other",
            "cue stops E other stops E already future delayed scored_rows",
        )
        days = {t: run(groups[t], t, mode, cases) for t in TAGS}
        for tag, c in [*days.items(), ("total", sum(days.values(), Counter()))]:
            print(
                tag,
                *(
                    c[key]
                    for key in (
                        "rows",
                        "clear",
                        "steps",
                        "unsupported",
                        "no_landmark",
                        "missing_cue",
                        "missing_other",
                        "cue",
                        "cue_stops",
                    )
                ),
                f"{c['cue_expected']:.3f}",
                c["other"],
                c["other_stops"],
                f"{c['other_expected']:.3f}",
                c["already"],
                c["future"],
                c["late"],
                c["codas"],
            )
        if mode == "prefix":
            losses = {}
            for tag, c in days.items():
                if c["n"]:
                    losses[tag] = [c[m] / c["n"] for m in ("history", "entry", "delayed")]
            print("Brier: history entry delayed")
            for tag, scores in losses.items():
                print(tag, *(f"{v:.9f}" for v in scores))
            if losses:
                print("mean", *(f"{statistics.mean(v):.9f}" for v in zip(*losses.values())))
            if len(losses) > 1:
                for i in (0, 2):
                    gains = [
                        statistics.mean(v[i] - v[1] for t, v in losses.items() if t != drop)
                        for drop in losses
                    ]
                    print(
                        "drop-one gain vs",
                        ("history", "entry", "delayed")[i],
                        f"{min(gains):.9f} to {max(gains):.9f}",
                    )
    print("mode tag B-line k A-line stop B-role A-role peers")
    for row in cases:
        print(*row)


if __name__ == "__main__":
    report(read(Path(sys.argv[1])))
