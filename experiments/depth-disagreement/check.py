"""Recount T-1692 from CSV positions and decimal arithmetic without the scorer."""
import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def check(path, digest, columns):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong version of {path.name}")
    days, full = defaultdict(list), defaultdict(list)
    opposite = []
    with path.open(newline="") as stream:
        table = csv.reader(stream)
        next(table)
        for line, row in enumerate(table, 2):
            if any(not row[j] for j in columns):
                continue
            v, u, b, earlier, future, group = [D(row[j]) for j in columns]
            # Expand the frozen history polynomial directly in metres.
            base = (D(290) + 332*v + 189*u - b/4 - 29*min(b, D(300))/100
                    - 66*b*b/250000) / 1000
            # On every complete row, compare the neighbour side with
            # always going away from O. They coincide on disagreements.
            day = row[1][3:]
            disagree = group < b < earlier or earlier < b < group
            offset = (earlier-b)*D("0.000256")
            full[day].append(D(0) if disagree else 4*offset*(future-base))
            if not disagree:
                continue
            inc = min(abs(group-b), abs(earlier-b))*D("0.000256")
            if abs(base) < inc:
                opposite.append((line, future*(group-b) > 0))
            residual = future - base if group > b else base - future
            days[row[1][3:]].append((inc*residual, inc**2, residual**2, line, int(future != 0 and
                                      (future > 0) == (group > b))))
    if not days:
        raise ValueError("No conflicting cues")
    a, q, own = [mean(mean(x[j] for x in part) for part in days.values()) for j in range(3)]
    rows = [r for part in days.values() for r in part]
    print(path.name, "dates, n, wins, misses, toward", len(days), len(rows),
          sum(r[0] > 0 for r in rows), sum(r[0] < 0 for r in rows), sum(r[4] for r in rows))
    print("own, current, older", *(round(z, 9) for z in (own, own+q-2*a, own+q+2*a)))
    print("gains, ceiling", *(round(z, 12) for z in (4*a, 2*a-q, max(D(0), a)**2/q)))
    print("largest miss and win lines", min(rows)[3], max(rows)[3])
    print("opposite movement lines, current correct", opposite)
    print("all rows, away minus current", round(mean(mean(d) for d in full.values()), 12))


if __name__ == "__main__":
    check(HERE.parent / "adeon/vertical-forecasts.csv",
          "2d6aa0483b8fa67cb589ca22d5749c257625aab62b6c707c395ddd7530caa003", (4, 5, 6, 7, 8, 10))
    check(Path(sys.argv[1]) / "season-dives.csv",
          "eb491f956eee8dcbdaaa1a94429d2b60926bd0796557384926c95cad6ae99df8", (2, 3, 4, 5, 6, 7))
