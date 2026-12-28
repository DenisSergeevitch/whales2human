"""Audit the support for a higher peak at A. See plan.md. No raw rows printed."""

import csv
import gzip
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby, product
from math import inf, isfinite
from pathlib import Path
from typing import NamedTuple

import rdata

FILE = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
EVENTS = "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"
AUDIT = (
    Path(__file__).resolve().parents[1] / "dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
)
PAIRS = (("sw19_241a", "sw19_241b"), ("sw19_244a", "sw19_245a"))
M = 600  # deciseconds


class Minute(NamedTuple):
    level: float
    depth: float
    mark: float
    listed: bool
    delayed: bool


def inputs(path):
    if (
        sha256(path.read_bytes()).hexdigest() != FILE
        or sha256(AUDIT.read_bytes()).hexdigest() != EVENTS
    ):
        raise ValueError("Check input versions")
    constructors = dict(rdata.conversion.DEFAULT_CLASS_MAP, POSIXct=lambda x, attrs: x)
    table = rdata.read_rda(path, constructor_dict=constructors)["mtab"]
    rows = {tag: {} for pair in PAIRS for tag in pair}
    starts = defaultdict(set)
    with gzip.open(AUDIT, "rt") as source:
        for event in csv.DictReader(source):
            tag = event["ind"]
            if tag in rows and event["label"] == "BUZZ" and event["GMTtime"] not in ("", "NA"):
                time = float(event["GMTtime"])
                if isfinite(time):
                    starts[tag].add(round(time * 1000))
    for tag, data in rows.items():
        subset = table[table.ind == tag].sort_values("datetime")
        for r in subset.itertuples():
            tick, ms = round(10 * r.datetime), round(1000 * r.datetime)
            if tick in data:
                raise ValueError("Duplicate time")
            data[tick] = Minute(
                r.SEL_max_incr,
                r.depth_first,
                r.BUZZ_pres,
                any(ms <= s < ms + 60000 for s in starts[tag]),
                any(ms - 60000 <= s < ms for s in starts[tag]),
            )
        if len({t % M for t in data}) != 1:
            raise ValueError("Broken grid")
    return rows


def runs(rows):
    active = [t for t, r in rows.items() if r.level > 0]
    for _, block in groupby(enumerate(active), key=lambda x: x[1] - M * x[0]):
        times = [t for _, t in block]
        if 35 <= len(times) <= 45:
            yield times[0], times[-1] + M


def bounds(rows, run, ticks):
    low = high = -inf
    for t in ticks:
        if not run[0] <= t < run[1]:
            return None
        value = rows[t].level
        if t == run[0] or value > rows[t - M].level:
            low = max(low, value)
        high = max(high, value)
    return low, high


def order(a, b):
    if b is None:
        return "-"
    if a[0] > b[1]:
        return "C"
    return "N" if a[1] <= b[0] else "?"


class Case(NamedTuple):
    cue: int
    mark: int
    listed: int
    delayed: int
    conflict: bool
    naive: str
    status: str


def decisions(a, b, arun, brun, delta):
    # Work in B's native clock, with A shifted by the relative offset.
    first = max(arun[0], brun[0])
    first += (brun[0] - first) % M
    left = max(arun[0] + delta, brun[0])
    right = min(arun[1] + delta, brun[1])
    for t in range(first, min(arun[1], brun[1]) - M + 1, 3 * M):
        if not left <= t <= right - M:
            yield t, "target_outside"
            continue
        latest = t - delta - (t - delta - arun[0]) % M
        ac, bc = latest - 2 * M, t - 2 * M
        if min(ac + delta, bc) < left:
            yield t, "cue_outside"
            continue
        # Both depth and flag histories end at or before issue.
        if any(s - i * M not in rows for rows, s in ((a, latest), (b, t)) for i in range(5)):
            yield t, "history_gap"
            continue
        flags = [rows[c - i * M] for rows, c in ((a, ac), (b, bc)) for i in range(3)]
        if any(r.mark not in (0, 1) for r in flags) or any(
            not isfinite(rows[s - i * M].depth)
            for rows, s in ((a, latest), (b, t))
            for i in range(3)
        ):
            yield t, "history_missing"
            continue
        if not all(isfinite(x) and x > 0 for x in (a[ac].level, b[bc].level)):
            yield t, "level_missing"
            continue
        if t + M not in b or not isfinite(b[t + M].depth):
            yield t, "followup_missing"
            continue
        overlap = [u for u in (bc - M, bc) if u < ac + delta + M and u + M > ac + delta]
        assert overlap and max(overlap) + M <= t
        x = bounds(a, arun, [ac])
        windows = [overlap, [t], overlap + [t]]
        y = [bounds(b, brun, w) for w in windows]
        naive = "".join("-" if v is None else str(int(x[1] > v[1])) for v in y)
        assert not overlap or overlap[-1] == bc  # same ceiling as the parent's B cue
        r = a[ac]
        yield (
            t,
            Case(
                ac,
                int(r.mark),
                int(r.listed),
                int(r.delayed),
                any(f.mark != f.listed for f in flags),
                naive,
                "".join(order(x, v) for v in y),
            ),
        )


def panels(rows, shift):
    kept, misses = {}, defaultdict(Counter)
    for (x, y), expected in zip(PAIRS, [3, 2]):
        matches = [
            (p, q)
            for p, q in product(runs(rows[x]), runs(rows[y]))
            if max(abs(i - j) for i, j in zip(p, q)) <= 2 * M
        ]
        assert len(matches) == expected
        for number, (p, q) in enumerate(matches, 1):
            name = x[5:8] + "/" + str(number)
            for tag, (start, end) in ((x, p), (y, q)):
                levels = [rows[tag][t].level for t in range(start, end, M)]
                assert all(map(isfinite, levels)) and levels == sorted(levels)
            for u, v, ar, br, delta in [(x, y, p, q, shift), (y, x, q, p, -shift)]:
                for slot, (_, result) in enumerate(decisions(rows[u], rows[v], ar, br, delta), 1):
                    if isinstance(result, Case):
                        kept[name, u[-4:], slot] = result
                    else:
                        misses[name][result] += 1
    return kept, misses


def summary(label, cases):
    for mark in [0, 1]:
        group = [c for c in cases if c.mark == mark]
        cells = []
        for i in range(3):
            values = Counter(c.status[i] for c in group)
            naive = sum(c.naive[i] == "1" for c in group)
            cells.append(f"{naive}:{values['C']}/{values['?']}/{values['N']}/{values['-']}")
        print(
            label,
            mark,
            len(group),
            *cells,
            sum(c.listed != mark for c in group),
            sum(c.delayed != mark for c in group),
            sum(c.conflict for c in group),
        )


def main(path):
    rows = inputs(path)
    lost = sum(m.mark == 0 and m.listed for m in rows["sw19_244a"].values())
    print("244a whole-record comparison (including tested minutes)", lost)
    assert lost == 140
    base, excluded = panels(rows, 0)
    print(
        "sample mark n cue outcome union [naive:certain/ambiguous/impossible/uncovered]",
        "event_mismatch shifted_mismatch any_history_conflict",
    )
    for group, n, marks in [("241", 77, 27), ("244", 49, 6)]:
        cases = [v for k, v in base.items() if k[0].startswith(group)]
        assert (len(cases), sum(c.mark for c in cases)) == (n, marks)
        summary(group, cases)
        for name in sorted(p for p in excluded if p.startswith(group)):
            print("excluded", name, dict(excluded[name]))
            summary(name, [v for k, v in base.items() if k[0] == name])
    summary("total", base.values())
    for mark in [0, 1]:
        print(
            "cue classes, mark",
            mark,
            sorted(
                Counter(
                    (v.status[0], int(v.listed != mark), int(v.delayed != mark))
                    for v in base.values()
                    if v.mark == mark
                ).items()
            ),
        )
    if any(v.conflict for v in base.values()):
        summary("clean", [v for v in base.values() if not v.conflict])
    for shift in [-200, 200]:
        alt, out = panels(rows, shift)
        same = {k for k in base.keys() & alt.keys() if base[k].cue == alt[k].cue}
        print(
            "shift(s)",
            shift // 10,
            "kept",
            len(alt),
            "same B",
            len(base.keys() & alt.keys()),
            "same A too",
            len(same),
            "changed status",
            sum(base[k].status != alt[k].status for k in same),
            "excluded",
            dict(sum(out.values(), Counter())),
        )
        summary("shifted", alt.values())
        summary("same", [alt[k] for k in same])
    print(
        "first ambiguous higher-A zero",
        next(
            (k for k, v in base.items() if not v.mark and v.naive[0] == "1" and v.status[0] == "?"),
            None,
        ),
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
