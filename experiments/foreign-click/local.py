"""Is the slow opening tied to the call, or to the minutes around it?

Post hoc. Usage: python -I local.py RETAG_CSV BIRTH_XLSX
Compares each wearer call begun inside another call with the wearer's own
neighbouring five-click calls, and shows which days and minutes carry it.
"""

import random
import runpy
import sys
from collections import defaultdict
from math import log
from pathlib import Path
from statistics import mean, median

h = Path(__file__).parent
e = runpy.run_path(str(h / "entry.py"))
o = runpy.run_path(str(h / "opening.py"))
total, tail = e["total"], e["tail"]


def main(retag, xlsx):
    calls = e["panels"](retag, xlsx)["tags 2014-16"]
    kinds = o["sort_calls"](calls, 5)
    kind = {b.row: k for k, v in kinds.items() for b in v}
    own = defaultdict(list)
    for c in calls:
        if c.focal and len(c.marks) == 5:
            own[c.group].append(c)
    for v in own.values():
        v.sort(key=lambda c: c.marks[0])
    print("own five-click calls within the window on both sides, gap by gap")
    for window in (15, 30, 60, 120):
        for k in ("second", "first", "quiet"):
            line, n = [], 0
            for j in range(4):
                r = []
                for v in own.values():
                    for i, b in enumerate(v):
                        if kind.get(b.row) != k or not 0 < i < len(v) - 1:
                            continue
                        p, q = v[i - 1], v[i + 1]
                        if (
                            b.marks[0] - p.marks[0] <= window
                            and q.marks[0] - b.marks[0] <= window
                        ):
                            r.append(
                                (
                                    b.day,
                                    log(b.gaps[j])
                                    - (log(p.gaps[j]) + log(q.gaps[j])) / 2,
                                )
                            )
                n = len(r)
                line.append(
                    f"{100 * total(r):+.1f}% (p {tail(r, random.Random(j), 999):.3f})"
                    if n > 4
                    else "-"
                )
            print(f"  {window} s, {k}, {n} calls:", " ".join(line))
    print("first gap of each kind by tag, ms, and minutes in which the kinds lie")
    for g, v in sorted(own.items()):
        part = defaultdict(list)
        for b in v:
            if b.row in kind:
                part[kind[b.row]].append(b)
        if len(part["second"]) < 4:
            continue
        print(
            f"  {g}:",
            ", ".join(
                f"{k} {len(x)} calls {1000 * median(b.gaps[0] for b in x):.0f} ms"
                for k, x in sorted(part.items())
                if x
            ),
        )
    print("same tag, same ten minutes: second against the other two kinds, gap 1")
    for size in (120, 300, 600):
        cell = defaultdict(lambda: defaultdict(list))
        for v in own.values():
            for b in v:
                if b.row in kind:
                    cell[b.group, b.day, int(b.marks[0] // size)][kind[b.row]].append(
                        log(b.gaps[0])
                    )
        for rival in ("first", "quiet"):
            r = [
                (key[1], mean(x["second"]) - mean(x[rival]))
                for key, x in cell.items()
                if x["second"] and x[rival]
            ]
            if len(r) > 4:
                print(
                    f"  {size} s cells, against {rival}: {len(r)} cells {100 * total(r):+.1f}%,",
                    f"p {tail(r, random.Random(2), 1999):.4f}",
                )


if __name__ == "__main__":
    main(*sys.argv[1:])
