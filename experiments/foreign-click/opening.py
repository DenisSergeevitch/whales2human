"""Does a caller that starts into another call stretch its opening?

Post hoc. Usage: python -I opening.py RETAG_CSV BIRTH_XLSX
second  B began while another call was running, which it could have heard
first   the other call began only after B's second click, too late for gap 1
Both are in company. Each is set against quiet calls of the same day.
"""

import random
import runpy
import sys
from collections import Counter, defaultdict
from math import log
from pathlib import Path
from statistics import mean

e = runpy.run_path(str(Path(__file__).with_name("entry.py")))
total, tail = e["total"], e["tail"]


def sort_calls(calls, n):
    by = defaultdict(list)
    for c in calls:
        by[c.group].append(c)
    out = defaultdict(list)
    for v in by.values():
        for b in v:
            if not b.focal or len(b.marks) != n:
                continue
            near = [
                a
                for a in v
                if a is not b
                and a.marks[0] <= b.marks[-1] + 0.25
                and a.marks[-1] >= b.marks[0] - 0.25
            ]
            if not near:
                out["quiet"].append(b)
                continue
            if any(a.who == b.who for a in near) or any(
                abs(x - y) < e["SAME"] for a in near for x in a.marks for y in b.marks
            ):
                continue
            begun = [a.marks[0] for a in near]
            if any(a.marks[0] < b.marks[0] < a.marks[-1] for a in near):
                out["second"].append(b)
            elif min(begun) > b.marks[1]:
                out["first"].append(b)
    return out


def against(cases, quiet, j, slow_type):
    """Log gap j of each case less the mean of quiet calls of its day."""
    ref = defaultdict(list)
    for q in quiet:
        if not slow_type or q.gaps[2] < 0.8 * q.gaps[1]:
            ref[q.day].append(log(q.gaps[j]))
    return [
        (b.day, log(b.gaps[j]) - mean(ref[b.day]))
        for b in cases
        if len(ref[b.day]) >= 5 and (not slow_type or b.gaps[2] < 0.8 * b.gaps[1])
    ]


def main(retag, xlsx):
    for name, calls in e["panels"](retag, xlsx).items():
        v = sort_calls(calls, 5)
        print(name, {k: len(x) for k, x in v.items()})
        for slow_type in (False, True):
            print(
                "  two long gaps then shorter ones only"
                if slow_type
                else "  all five-click calls"
            )
            for kind in ("second", "first"):
                line = []
                for j in range(4):
                    r = against(v[kind], v["quiet"], j, slow_type)
                    p = tail(r, random.Random(j), 1999)
                    line.append(f"{100 * total(r):+.1f}% (p {p:.3f})")
                print(
                    f"    {kind}, {len(r)} calls on {len({d for d, _ in r})} units:",
                    " ".join(line),
                )
            # Difference between the two kinds inside a day, labels dealt out anew.
            a = against(v["second"], v["quiet"], 0, slow_type)
            b = against(v["first"], v["quiet"], 0, slow_type)
            both = {d for d, _ in a} & {d for d, _ in b}

            def gap(pairs, both=both):
                days = defaultdict(lambda: ([], []))
                for d, x, s in pairs:
                    days[d][s].append(x)
                w = {
                    d: (len(p) * len(q) / (len(p) + len(q)))
                    for d, (p, q) in days.items()
                    if d in both
                }
                return sum(
                    w[d] * (mean(days[d][1]) - mean(days[d][0])) for d in w
                ) / sum(w.values())

            pairs = [(d, x, 1) for d, x in a if d in both] + [
                (d, x, 0) for d, x in b if d in both
            ]
            real = gap(pairs)
            rng = random.Random(9)
            days = defaultdict(list)
            for i, (d, _, _) in enumerate(pairs):
                days[d].append(i)
            hits = 0
            for _ in range(4999):
                s = [x[2] for x in pairs]
                for idx in days.values():
                    pick = [s[i] for i in idx]
                    rng.shuffle(pick)
                    for i, k in zip(idx, pick, strict=True):
                        s[i] = k
                hits += (
                    abs(gap([(d, x, k) for (d, x, _), k in zip(pairs, s, strict=True)]))
                    >= abs(real) - 1e-12
                )
            print(
                f"    gap 1, second less first inside {len(both)} units: {100 * real:+.1f}%, p {(1 + hits) / 5000:.4f}"
            )
        if name.startswith("tags"):
            print(
                "  days",
                dict(Counter(b.day for b in v["second"])),
                dict(Counter(b.day for b in v["first"])),
            )


if __name__ == "__main__":
    main(*sys.argv[1:])
