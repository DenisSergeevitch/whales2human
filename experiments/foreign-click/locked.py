"""Is the shorter gap tied to the moment at which the other voice stops?

Post hoc. Usage: python -I locked.py RETAG_CSV BIRTH_XLSX
Only calls of B with one count that began while another call was running. Each
has the gap in which the other's last click fell, or 'after' if it outlasted B.
"""

import random
import runpy
import sys
from collections import defaultdict
from math import exp, log
from pathlib import Path
from statistics import mean, median

e = runpy.run_path(str(Path(__file__).with_name("entry.py")))
total = e["total"]


def company(calls, n):
    by = defaultdict(list)
    for c in calls:
        by[c.group].append(c)
    out = []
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
            if not near or any(a.who == b.who for a in near):
                continue
            if any(
                abs(x - y) < e["SAME"] for a in near for x in a.marks for y in b.marks
            ):
                continue
            if not any(a.marks[0] < b.marks[0] < a.marks[-1] for a in near):
                continue
            end = max(a.marks[-1] for a in near)
            k = sum(x < end for x in b.marks) - 1
            if k < n - 1 and min(end - b.marks[k], b.marks[k + 1] - end) < e["EDGE"]:
                continue
            out.append((b, k))
    return out


def contrast(rows, n):
    """Gap after the stop minus gap before it, each against its usual size."""
    got = [(d, x[k + 1] - x[k - 1]) for d, x, k in rows if 1 <= k <= n - 3]
    return total(got), len(got)


def main(retag, xlsx):
    n = 5
    for name, calls in e["panels"](retag, xlsx).items():
        v = company(calls, n)
        quiet = [q for q in e["split"](calls)[1] if len(q.marks) == n]
        print(
            f"{name}: {len(v)} five-click calls begun inside another call, {len(quiet)} quiet"
        )
        for who, pool in [("quiet", quiet), ("company", [b for b, _ in v])]:
            m = [1000 * median(b.gaps[j] for b in pool) for j in range(n - 1)]
            thirds = [b.gaps[2] / b.gaps[1] for b in pool]
            print(
                f"  {who}: median gaps {' '.join(f'{x:.0f}' for x in m)} ms,",
                f"third gap under 0.8 of the second in {100 * mean(x < 0.8 for x in thirds):.0f}%",
            )
        # Residuals against B's of the same day in company, whatever the stop.
        rows = []
        for b, k in v:
            same = [q for q, _ in v if q.day == b.day and q is not b]
            x = [log(g) for g in b.gaps]
            near = sorted(
                (abs(log(q.gaps[0]) - x[0]), q.row, [log(g) for g in q.gaps])
                for q in same
            )[:12]
            if len(near) < 5:
                continue
            r = [x[j] - median(y[j] for _, _, y in near) for j in range(n - 1)]
            if max(map(abs, r)) <= 0.4:
                rows.append((b.day, r, k))
        for k in range(n):
            w = [r for _, r, j in rows if j == k]
            if len(w) >= 5:
                where = f"in gap {k + 1}" if k < n - 1 else "after B"
                print(
                    f"  other stops {where}: {len(w)} calls, gaps against company "
                    + " ".join(
                        f"{100 * (exp(mean(r[j] for r in w)) - 1):+.1f}%"
                        for j in range(n - 1)
                    )
                )
        real, cases = contrast(rows, n)
        rng = random.Random(5)
        days = defaultdict(list)
        for i, (d, _, _) in enumerate(rows):
            days[d].append(i)
        sims = []
        for _ in range(4999):
            ks = [k for _, _, k in rows]
            for idx in days.values():
                pick = [ks[i] for i in idx]
                rng.shuffle(pick)
                for i, k in zip(idx, pick, strict=True):
                    ks[i] = k
            sims.append(
                contrast([(d, r, k) for (d, r, _), k in zip(rows, ks, strict=True)], n)[
                    0
                ]
            )
        c = mean(sims)
        p = (1 + sum(abs(x - c) >= abs(real - c) - 1e-12 for x in sims)) / 5000
        print(
            f"  after less before the stop {100 * real:+.1f}%, {cases} cases;",
            f"with stops dealt out anew {100 * c:+.1f}%; excess {100 * (real - c):+.1f}%, p {p:.4f}",
        )


if __name__ == "__main__":
    main(*sys.argv[1:])
