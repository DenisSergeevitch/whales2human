"""Does another voice's first click change a caller's next gap?

Usage: python -I entry.py {supply,score} RETAG_CSV BIRTH_XLSX [PANEL ...]
supply  counts cases and estimates power from quiet calls only
score   runs the comparison of plan.md
"""

import csv
import hashlib
import random
import re
import sys
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise
from math import log
from pathlib import Path
from statistics import mean, median, stdev
from xml.etree import ElementTree

SHA = {
    "retag": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "birth": "b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625",
}
MONTHS = {
    "מרץ": "03",
    "אפר": "04",
    "מאי": "05",
}  # the table names some months in Hebrew
SAME = 0.003  # marks of two voices this close may be one click entered twice
EDGE = 0.020  # the first foreign click keeps this distance from B's marks
NEAR = 8  # matched quiet calls per case
MISFIT = 0.15  # mean absolute log difference allowed for a match
CAP = 0.4  # a gap off by more than this (x1.5) is a missed or extra mark
DRAWS = 9999


@dataclass(frozen=True)
class Call:
    group: str  # recording in which times share one clock
    day: str  # independent unit
    row: int
    who: str
    marks: tuple
    focal: bool

    @property
    def gaps(self):
        return tuple(b - a for a, b in pairwise(self.marks))


def read(path, name):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA[name]:
        raise SystemExit(f"wrong version of {name}")
    return data


def marks(start, gaps):
    out = [start]
    for g in gaps:
        out.append(out[-1] + g)
    return tuple(out)


def date(text):
    d, m, y = text.replace("/", "-").split("-")
    m = MONTHS.get(m, m)
    if not (d + m + y).isdigit():
        raise ValueError(text)
    return f"{y}-{int(m):02d}-{int(d):02d}"


def tags(path):
    text = read(path, "retag").decode("utf-8-sig").splitlines()
    out = []
    for i, r in enumerate(csv.DictReader(text)):
        n = int(float(r["nClicks"]))
        g = [float(r[f"ICI{j}"] or 0) for j in range(1, min(n, 41))]
        if n < 2 or n > 41 or min(g) <= 0.001:
            continue
        focal = r["Focal"] not in ("", "0", "0.0")
        out.append(
            Call(
                r["Tag"],
                date(r["Date"]),
                i,
                r["Whale"],
                marks(float(r["TsTo"]), g),
                focal,
            )
        )
    return out


def birth(path):
    read(path, "birth")
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    out = []
    with zipfile.ZipFile(path) as z:
        shared = [
            "".join(t.text or "" for t in s.iter(ns + "t"))
            for s in ElementTree.fromstring(z.read("xl/sharedStrings.xml"))
        ]
        sheet = ElementTree.fromstring(z.read("xl/worksheets/sheet1.xml"))
    head = None
    for i, row in enumerate(sheet.iter(ns + "row")):
        cell = {}
        for c in row:
            v = c.find(ns + "v")
            if v is not None:
                key = re.sub(r"\d", "", c.get("r"))
                cell[key] = shared[int(v.text)] if c.get("t") == "s" else v.text
        if head is None:
            if "Recording" in cell.values():
                head = {v: k for k, v in cell.items()}
            continue
        if head["Recording"] not in cell:
            continue
        g = []
        for j in range(1, 40):
            x = float(cell.get(head.get(f"ICI{j}"), 0) or 0)
            if x <= 0:
                break
            g.append(x)
        if g and min(g) > 0.001:
            rec = cell[head["Recording"]]
            # Lanes of overlapping calls, not callers. Every call may be B.
            out.append(
                Call(
                    rec,
                    rec,
                    i,
                    cell[head["SegmentWhale"]],
                    marks(float(cell[head["TfS"]]), g),
                    True,
                )
            )
    return out


def split(calls, leave=False):
    """Cases (B, k, foreign call) and quiet calls that B's can be matched to.

    With leave=True the case is the last foreign click inside B, not the first.
    """
    by = defaultdict(list)
    for c in calls:
        by[c.group].append(c)
    cases, quiet, why = [], [], Counter()
    for v in by.values():
        v.sort(key=lambda c: (c.marks[0], c.row))
        for b in v:
            if not b.focal or len(b.marks) < 5:
                continue
            near = [
                a
                for a in v
                if a is not b
                and a.marks[0] <= b.marks[-1] + 0.25
                and a.marks[-1] >= b.marks[0] - 0.25
            ]
            if not near:
                quiet.append(b)
                continue
            why["with another voice"] += 1
            if any(a.who == b.who for a in near):
                why["same label overlaps"] += 1
                continue
            if leave:
                first = max(near, key=lambda a: a.marks[-1])
                t = first.marks[-1]
            else:
                first = min(near, key=lambda a: a.marks[0])
                t = first.marks[0]
            if t <= b.marks[0] or t >= b.marks[-1]:
                why["other voice first or after"] += 1
                continue
            if any(abs(x - y) < SAME for a in near for x in a.marks for y in b.marks):
                why["shared mark"] += 1
                continue
            k = sum(x < t for x in b.marks) - 1  # gap k holds the first foreign click
            if not 1 <= k <= len(b.gaps) - 2:
                why["no gap on one side"] += 1
                continue
            if min(t - b.marks[k], b.marks[k + 1] - t) < EDGE:
                why["within 20 ms of own mark"] += 1
                continue
            cases.append((b, k, first))
    return cases, quiet, why


def matched(b, k, quiet):
    """Quiet calls alike in every gap except the two that are compared."""
    x = [log(g) for g in b.gaps]
    keep = [j for j in range(len(x)) if j not in (k - 1, k + 1)]
    out = []
    for q in quiet:
        if q is b or q.day != b.day or len(q.gaps) != len(x):
            continue
        y = [log(g) for g in q.gaps]
        out.append((mean(abs(x[j] - y[j]) for j in keep), q.row, y))
    out = sorted(out)[:NEAR]
    return [y for d, _, y in out if d <= MISFIT]


def change(b, k, quiet):
    """Log change of the gap after and of the gap before, against the matches."""
    m = matched(b, k, quiet)
    if len(m) < 3:
        return None
    after = log(b.gaps[k + 1]) - median(y[k + 1] for y in m)
    before = log(b.gaps[k - 1]) - median(y[k - 1] for y in m)
    if max(abs(after), abs(before)) > CAP:
        return None
    return after, before


def total(rows):
    """Mean over days, each day weighted by the square root of its cases."""
    days = defaultdict(list)
    for day, x in rows:
        days[day].append(x)
    w = {d: len(v) ** 0.5 for d, v in days.items()}
    return sum(w[d] * mean(v) for d, v in days.items()) / sum(w.values())


def panels(retag, xlsx):
    return {"tags 2014-16": tags(retag), "birth 2023": birth(xlsx)}


def supply(name, calls):
    cases, quiet, why = split(calls)
    kept = [(b, k) for b, k, _ in cases if change(b, k, quiet)]
    print(
        f"{name}: calls {len(calls)}, quiet {len(quiet)}, cases {len(cases)}, matched {len(kept)}"
    )
    print("  left out", dict(why))
    print("  days", dict(Counter(b.day for b, _ in kept)))
    # Noise: the same measure at the same places in quiet calls, no case used.
    rng = random.Random(1)
    noise = defaultdict(list)
    for q in quiet:
        k = rng.randrange(1, max(2, len(q.gaps) - 1))
        if k <= len(q.gaps) - 2 and (c := change(q, k, quiet)):
            noise[q.day].append(c[0] - c[1])
    every = [x for v in noise.values() for x in v]
    shift = mean(every) if every else 0
    if len(every) < 20 or not kept:
        return
    print(
        f"  noise of one case {100 * stdev(every):.1f}% from {len(every)} quiet calls, mean {100 * mean(every):+.2f}%"
    )
    for effect in (0, 0.01, 0.02, 0.03, 0.05):
        hit = 0
        for _ in range(400):
            rows = [(b.day, rng.choice(every) - shift + effect) for b, _ in kept]
            hit += tail(rows, rng, 199) <= 0.05
        print(f"  a change of {100 * effect:.0f}% is seen in {hit / 4:.0f}%")


def tail(rows, rng, draws):
    """Two-sided chance when before and after are exchanged at random."""
    real = abs(total(rows))
    n = sum(
        abs(total([(d, x if rng.random() < 0.5 else -x) for d, x in rows]))
        >= real - 1e-12
        for _ in range(draws)
    )
    return (1 + n) / (1 + draws)


def score(name, calls, leave=False):
    cases, quiet, _ = split(calls, leave)
    got = [(b, k, a, c) for b, k, a in cases if (c := change(b, k, quiet))]
    if not got:
        print(name, "no case")
        return
    rows = [(b.day, c[0] - c[1]) for b, _, _, c in got]
    after = total([(b.day, c[0]) for b, _, _, c in got])
    before = total([(b.day, c[1]) for b, _, _, c in got])
    p = tail(rows, random.Random(7), DRAWS)
    days = defaultdict(list)
    for d, x in rows:
        days[d].append(x)
    rng = random.Random(8)
    boot = []
    for _ in range(DRAWS):
        pick = rng.choices(list(days), k=len(days))
        w = [len(days[d]) ** 0.5 for d in pick]
        boot.append(
            sum(a * mean(days[d]) for a, d in zip(w, pick, strict=True)) / sum(w)
        )
    boot.sort()
    print(
        f"{name}: {len(rows)} cases, {len(days)} units | next gap {100 * after:+.2f}%,",
        f"gap before {100 * before:+.2f}% | difference {100 * total(rows):+.2f}%",
        f"({100 * boot[int(0.025 * DRAWS)]:+.2f} to {100 * boot[int(0.975 * DRAWS)]:+.2f}) p {p:.4f}",
        f"| longer in {sum(x > 0 for _, x in rows)}",
    )
    print(
        "  "
        + ", ".join(
            f"{d} {len(v)} {100 * mean(v):+.1f}" for d, v in sorted(days.items())
        )
    )


def main(mode, retag, xlsx, *only):
    for name, calls in panels(retag, xlsx).items():
        if only and name not in only:
            continue
        if mode == "supply":
            supply(name, calls)
        else:
            score(name, calls)
            score(name + ", other voice leaves", calls, leave=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
