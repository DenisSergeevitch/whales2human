"""Audit T-2642 with the wearer's own coda history held fixed. See plan.md."""

import hashlib
import os
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

EXPERIMENTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS / "largest-hidden-effect"))
import limit as parent

WINDOW = 120
TAGS = [
    "14_106a",
    "14_106b",
    "14_114a",
    "14_114b",
    "14_119a",
    "14_119b",
    "15_061b",
    "15_078a",
    "15_078b",
    "15_078c",
    "15_085a",
    "15_090a",
    "15_090b",
    "15_091a",
    "15_091b",
    "15_097a",
    "15_100a",
    "15_100b",
    "16_103a",
    "16_115b",
    "16_133a",
    "16_134a",
]


def verify_inputs(root):
    os.environ["S06_REPAIR"] = "faults,end,compass"
    os.environ["S06_COMPASS"] = "acc"
    expected = ["S06/sw" + t + ("prh13.mat" if t == "16_134a" else "prh10.mat") for t in TAGS]
    pins = {
        line[66:]: line[:64]
        for line in (EXPERIMENTS / "inputs.sha256").read_text(encoding="utf-8").splitlines()
        if len(line) > 66
    }
    for name in ["retag.csv", *expected]:
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != pins[name]:
                raise ValueError("Input differs from the recorded version of " + name)
    files = list((root / "S06").glob("*prh1*.mat"))
    for t, name in zip(TAGS, expected):
        if [p for p in files if parent.s06.tag_of(p) == "sw" + t] != [root / name]:
            raise ValueError("Ambiguous tag files for " + t)


def load(root):
    verify_inputs(root)
    tags = parent.load(root / "retag.csv", [str(root / "S06")])
    if [t["tag"] for t in tags] != ["sw" + s for s in TAGS]:
        raise ValueError("Wrong tag selection")
    return tags


@dataclass(frozen=True)
class Cell:
    date: str
    tag: str
    kind: int
    own: int  # -1 pooled within parent cell, 0 no recent own coda, 1 recent
    e: int  # seconds after another's call
    u: int  # other eligible seconds
    a: int  # departures in e
    b: int  # departures in u

    @property
    def supported(self):
        return self.e > 0 and self.u > 0

    @property
    def expected(self):
        return (self.a + self.b) * self.e / (self.e + self.u)


def history(ends, n, lag=0):
    # Query only the latest completed call. An end at s itself is too late.
    ends = np.sort(np.floor(ends).astype(int) + 1)
    starts = np.r_[-WINDOW - lag, ends[(ends >= 0) & (ends < n)]]
    seconds = np.arange(n) - lag
    return seconds - starts[np.searchsorted(starts, seconds, side="right") - 1] < WINDOW


def repool(split):
    """Post-score check: keep only two-sided subgroups, then ignore own status."""
    groups = defaultdict(list)
    for r in split:
        if r.supported:
            groups[r.date, r.tag, r.kind].append(r)
    return [Cell(*key, -1, *totals(part)) for key, part in groups.items()]


def cells(tags, lag=0, mask=True):
    base, split = [], []
    counts = Counter()
    for t in tags:
        risk, event, kind = t["acts"]["goes down"]
        other = history(t["calls"], t["n"])
        own = history([a + d for a, d, mine, *_ in t["codas"] if mine], t["n"], lag)
        remove = risk & ~other & history(t["unlisted"], t["n"]) & mask
        use = risk & ~remove
        counts.update(
            risk=int(risk.sum()),
            events=int((risk & event).sum()),
            masked=int(remove.sum()),
            masked_events=int((remove & event).sum()),
        )
        for k in np.unique(kind[use]):
            group = use & (kind == k)
            for flag, which in [(-1, group), (0, group & ~own), (1, group & own)]:
                if not which.any():
                    continue
                e, u = which & other, which & ~other
                row = Cell(
                    t["date"],
                    t["tag"],
                    int(k),
                    flag,
                    int(e.sum()),
                    int(u.sum()),
                    int((event & e).sum()),
                    int((event & u).sum()),
                )
                if flag == -1:
                    base.append(row)
                    if not row.supported:
                        break  # splitting cannot restore the missing side
                else:
                    split.append(row)
    return base, split, counts


def totals(rows):
    return tuple(sum(getattr(r, key) for r in rows) for key in "euab")


def score(rows):
    active = [r for r in rows if r.supported and r.a + r.b]
    margins = [(r.e, r.u) for r in active for _ in range(r.a + r.b)]
    seen = sum(r.a for r in active)

    def tail(ratio):
        mass = np.array([1.0])
        for e, u in margins:
            p = ratio * e / (ratio * e + u)
            mass = np.convolve(mass, [1 - p, p])[: seen + 1]
        return mass.sum()

    upper = np.inf
    if seen < len(margins):
        high = 1.0
        while tail(high) > 0.025:
            high *= 2
        upper = brentq(lambda r: tail(r) - 0.025, 0.0, high)
    return (
        len({r.date for r in active}),
        seen,
        sum(r.expected for r in active),
        tail(1.0),
        tail(2.0),
        upper,
    )


def report(label, rows):
    supported = [r for r in rows if r.supported]
    d, seen, expected, p1, p2, upper = score(rows)
    e, u, a, b = totals(supported)
    print(
        f"{label:22} {e:6} {u:6} {a:2} {b:2} {d:2} {expected:8.4f} "
        f"{expected - seen:8.4f} {p1:8.5f} {p2:8.5f} {upper:8.4f}"
    )


def support(name, rows):
    print(name, "cells dates exposed_s control_s exposed_events control_events")
    groups = defaultdict(list)
    for r in rows:
        key = (
            "single side"
            if not r.supported
            else "no departures"
            if not r.a + r.b
            else "informative"
        )
        groups[key].append(r)
    for key in ("single side", "no departures", "informative"):
        part = groups[key]
        print(f"  {key:15}", len(part), len({r.date for r in part}), *totals(part))


def main(root):
    tags = load(root)
    base, split, counts = cells(tags)
    dates = sorted({t["date"] for t in tags})
    supported = [r for r in base if r.supported]
    _, a, expected, _, _, upper = score(base)
    if not (
        sum(totals(supported)[2:]) == 48
        and a == 1
        and round(expected, 1) == 6.0
        and round(upper, 2) == 0.72
        and totals(supported) == totals(split)
    ):
        raise ValueError("Reconcile with the parent before interpreting the split")
    print(
        len(tags),
        "tags,",
        len(dates),
        "dates,",
        sum(len(t["calls"]) for t in tags),
        "other codas,",
        dict(counts),
    )
    support("Parent", base)
    support("Split of two-sided parent groups", split)
    print("Exposed departures in two-sided parent cells, after splitting")
    for r in split:
        if r.a:
            print(r)
    print(
        "Supported seconds and events, informative dates, expected, deficit, lower tails, upper limit"
    )
    print(
        "comparison                  e      u  a  b  d expected  exp-obs     P(1)     P(2)    upper"
    )
    report("parent", base)
    report("same own history", split)
    report("no own coda", [r for r in split if not r.own])
    report("own coda", [r for r in split if r.own])
    report("post hoc repooled", repool(split))
    for label, sample, kw in [
        ("prior window", tags, {"lag": WINDOW}),
        ("no mask", tags, {"mask": False}),
        ("omit skips", [t for t in tags if t["date"] not in ("2015-03-19", "2015-04-01")], {}),
    ]:
        ref, test, _ = cells(sample, **kw)
        report(label + " parent", ref)
        report(label + " split", test)
    print("By date, then omitting that date")
    for day in dates:
        report(day + " parent", [r for r in base if r.date == day])
        report(day + " split", [r for r in split if r.date == day])
        report("omit " + day, [r for r in split if r.date != day])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
