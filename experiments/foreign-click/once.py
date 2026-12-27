"""Repeat the scores under two broad paired-row exclusions.

Post hoc. Usage: python -I once.py RETAG_CSV BIRTH_XLSX PAIRS_CSV
PAIRS_CSV is tools/coda-pairs.csv of T-3074. Among the 1,412 focal rows
passing the S19A input filters, 322 have a partner: 102 in 51 pairs with
both wearers credited, plus 220 singly credited rows. Neither exclusion
isolates conflicting credits; see README.md for that separate comparison.

one row   exclude the T-3074 discard set (121 focal rows)
no pair   exclude every paired row (322 focal rows, 69 scored cases)
Exclusions apply to B and quiet comparisons, not to sounds on the timeline.
"""

import csv
import random
import runpy
import sys
from collections import defaultdict
from dataclasses import replace
from math import log
from pathlib import Path
from statistics import mean

h = Path(__file__).parent
e = runpy.run_path(str(h / "entry.py"))
o = runpy.run_path(str(h / "opening.py"))
total, tail = e["total"], e["tail"]


def doubled(path):
    """Return the T-3074 discard set and all paired S19A lines, regardless of credit."""
    late, both = set(), set()
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["table"] == "S19A":
                a, b = int(r["line"]), int(r["other_line"])
                both |= {a, b}
                late.add(int(r["click_twice"] or b))
    return late, both


def unfocal(calls, lines):
    return [replace(c, focal=False) if c.row + 2 in lines else c for c in calls]


def role(calls, label):
    """First gap of calls begun inside another call, days and minutes."""
    v = o["sort_calls"](calls, 5)
    second = o["against"](v["second"], v["quiet"], 0, False)
    first = o["against"](v["first"], v["quiet"], 0, False)
    a, b = defaultdict(list), defaultdict(list)
    for d, x in second:
        a[d].append(x)
    for d, x in first:
        b[d].append(x)

    def gap(pairs):
        w = {d: len(x) * len(y) / (len(x) + len(y)) for d, (x, y) in pairs.items()}
        return sum(w[d] * (mean(x) - mean(y)) for d, (x, y) in pairs.items()) / sum(
            w.values()
        )

    for name, skip in (("all days", ""), ("without 2 March 2015", "2015-03-02")):
        pairs = {d: (a[d], b[d]) for d in sorted(set(a) & set(b)) if d != skip}
        real, rng, hits = gap(pairs), random.Random(9), 0
        for _ in range(4999):
            deal = {}
            for d, (x, y) in pairs.items():
                z = x + y
                rng.shuffle(z)
                deal[d] = z[: len(x)], z[len(x) :]
            hits += abs(gap(deal)) >= abs(real) - 1e-12
        print(
            f"  {label}, opening, {name}: second less first {100 * real:+.1f}%,",
            f"p {(1 + hits) / 5000:.4f}, {sum(len(x) for x, _ in pairs.values())} and",
            f"{sum(len(y) for _, y in pairs.values())} calls on {len(pairs)} days",
        )
    for size in (120, 600):
        cell = defaultdict(lambda: defaultdict(list))
        for kind, calls_ in v.items():
            for c in calls_:
                cell[c.group, c.day, int(c.marks[0] // size)][kind].append(
                    log(c.gaps[0])
                )
        for rival in ("first", "quiet"):
            r = [
                (k[1], mean(x["second"]) - mean(x[rival]))
                for k, x in cell.items()
                if x["second"] and x[rival]
            ]
            print(
                f"  {label}, opening, same tag and {size // 60} minutes, against {rival}:",
                f"{100 * total(r):+.1f}%, p {tail(r, random.Random(2), 1999):.4f}, {len(r)} cells",
            )


def main(retag, xlsx, pairs):
    calls = e["panels"](retag, xlsx)["tags 2014-16"]
    late, both = doubled(pairs)
    own = {c.row + 2 for c in calls if c.focal}
    print(
        f"own calls {len(own)}, second rows among them {len(own & late)}, rows of any pair {len(own & both)}"
    )
    for label, lines in (("as planned", set()), ("one row", late), ("no pair", both)):
        v = unfocal(calls, lines)
        e["score"](label, v)
        e["score"](label + ", other voice leaves", v, leave=True)
        role(v, label)


if __name__ == "__main__":
    main(*sys.argv[1:])
