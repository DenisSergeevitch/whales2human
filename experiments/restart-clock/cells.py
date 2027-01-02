"""Recount X contrasts exactly within units from independent B origins."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import sources, inputs, origins, outcome


def show(label, cases):
    for d in (None, False, True):
        # Columns: known, onset-clock hits, end-clock hits.
        units = defaultdict(lambda: [[0, 0, 0], [0, 0, 0]])
        raw = [[0, 0, 0], [0, 0, 0]]
        for unit, after, x, y, shifted in cases:
            if y < 0 or (d is not None and after != d):
                continue
            for table in (raw, units[unit]):
                table[x][0] += 1
                table[x][1] += y-shifted
                table[x][2] += y
        total, k1, k2, count = 0, 0, 0, 0
        for a, b in units.values():
            if min(a[0], b[0]) == 0:
                continue
            count += 1
            den = a[0]+b[0]
            total += Fraction(a[0]*b[0], den)
            k1 += Fraction(b[1]*a[0]-a[1]*b[0], den)
            k2 += Fraction(b[2]*a[0]-a[2]*b[0], den)
        print(label, "*" if d is None else int(d), *raw[0], *raw[1], count,
              *(f"{float(k/total):+.8f}" if total else "-" for k in (k1, k2)))


def run(directory):
    print("panel D known/b/E for X=0 then X=1, units with both, within b/E")
    for may in (False, True):
        days = defaultdict(list)
        for day, rows, u in sources(directory, may):
            for w, prefix in origins(rows, u):
                v = inputs(w, prefix, u)
                y, shifted, _ = outcome(w, prefix, rows, u)
                days[day].append((w.unit, v[-3], v[-2], y, shifted))
        show("May" if may else "early", sum(days.values(), []))
        if may:
            for day in sorted(days):
                show(day, days[day])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
