"""Try to break the shorter gap after the other voice's last click.

Post hoc. Usage: python -I leave.py RETAG_CSV BIRTH_XLSX
"""

import random
import runpy
import sys
from collections import defaultdict
from math import log
from pathlib import Path
from statistics import mean, median

e = runpy.run_path(str(Path(__file__).with_name("entry.py")))
split, total, tail = e["split"], e["total"], e["tail"]


def near(b, k, pool, n=8, fit=0.15, skip=(-1, 1), own=False, least=3):
    x = [log(g) for g in b.gaps]
    keep = [j for j in range(len(x)) if j - k not in skip]
    out = []
    for q in pool:
        if (
            q is b
            or q.day != b.day
            or len(q.gaps) != len(x)
            or (own and q.group != b.group)
        ):
            continue
        y = [log(g) for g in q.gaps]
        out.append((mean(abs(x[j] - y[j]) for j in keep), q.row, y))
    out = [y for d, _, y in sorted(out)[:n] if d <= fit]
    return out if len(out) >= least else None


def rows(cases, pool, cap=0.4, **kw):
    out = []
    for b, k, a in cases:
        m = near(b, k, pool, **kw)
        if not m:
            continue
        up = log(b.gaps[k + 1]) - median(y[k + 1] for y in m)
        down = log(b.gaps[k - 1]) - median(y[k - 1] for y in m)
        if max(abs(up), abs(down)) <= cap:
            out.append((b, k, a, up, down))
    return out


def show(label, got):
    if len(got) < 5:
        print(f"  {label}: {len(got)} cases, too few")
        return
    d = [(b.day, u - v) for b, _, _, u, v in got]
    print(
        f"  {label}: {len(got)} cases, next {100 * total([(b.day, u) for b, _, _, u, _ in got]):+.1f}%,",
        f"before {100 * total([(b.day, v) for b, _, _, _, v in got]):+.1f}%,",
        f"difference {100 * total(d):+.1f}%, p {tail(d, random.Random(3), 1999):.4f},",
        f"shorter {sum(x < 0 for _, x in d)}",
    )


def main(retag, xlsx):
    for name, calls in e["panels"](retag, xlsx).items():
        print(name)
        cases, quiet, _ = split(calls, leave=True)
        base = rows(cases, quiet)
        show("as first seen", base)
        by = defaultdict(list)
        for r in base:
            by[len(r[0].marks), r[1] + 1].append(r)
        for (n, k), v in sorted(by.items(), key=lambda x: -len(x[1]))[:6]:
            show(f"{n} clicks, gap {k} of {n - 1}", v)
        show("own tag only", rows(cases, quiet, own=True))
        show("stricter fit .08", rows(cases, quiet, fit=0.08))
        show("no trimming", rows(cases, quiet, cap=9))
        show("matched on the gap before as well", rows(cases, quiet, skip=(1,)))
        # Same kind of company, but the other voice had gone or was still there.
        entries, _, _ = split(calls)
        used = {b.row for b, _, _ in cases}
        by_group = defaultdict(list)
        for c in calls:
            by_group[c.group].append(c)
        company = []
        for b in calls:
            if not b.focal or len(b.marks) < 5 or b.row in used:
                continue
            for a in by_group[b.group]:
                if a.who != b.who and a.marks[0] < b.marks[0] <= a.marks[-1]:
                    company.append(b)
                    break
        show(
            "against calls begun inside another call, other ending",
            rows(cases, company),
        )
        # The same place in B, but the last foreign click came before B's first gap ended.
        gone = []
        for b in quiet:
            for a in by_group[b.group]:
                if a.who != b.who and 0.25 <= b.marks[0] - a.marks[-1] <= 2:
                    gone.append(b)
                    break
        print(f"    calls begun 0.25 to 2 s after another call: {len(gone)}")
        fake = [(b, k, None) for b in gone for k in range(1, len(b.gaps) - 1)]
        show("placebo: other voice gone 0.25 to 2 s before B", rows(fake, quiet))
        late = defaultdict(list)
        for r in base:
            b, k, a = r[:3]
            late[
                "matched count" if len(a.marks) == len(b.marks) else "other count"
            ].append(r)
            late[
                "began before B" if a.marks[0] < b.marks[0] else "began inside B"
            ].append(r)
        for k, v in late.items():
            show(k, v)


if __name__ == "__main__":
    main(*sys.argv[1:])
