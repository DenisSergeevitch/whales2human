"""Numerical witness search from the first plan. Recheck finalists exactly."""
from collections import defaultdict
from pathlib import Path
from statistics import fmean
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive import SCALE, links, read
from enclose import enclose


def gain(rows):
    """Direct numerical refit on each date. Only for choosing candidate subsets."""
    data = [(r.date, r.cell, r.x/SCALE, r.y/SCALE) for r in rows]
    gains = []
    for day in sorted({r[0] for r in data}):
        test = []
        cells = defaultdict(lambda: [0, 0., 0., 0., 0.])
        for date, cell, x, y in data:
            if date == day:
                test.append((cell, x, y))
                continue
            v = cells[cell]
            v[0] += 1
            v[1] += x
            v[2] += y
            v[3] += x*x
            v[4] += x*y
        sxx = sxy = 0.
        for n, x, y, xx, xy in cells.values():
            if n >= 2:
                sxx += xx - x*x/n
                sxy += xy - x*y/n
        b = sxy/sxx if sxx > 1e-12 else 0.
        part = []
        for cell, x, y in test:
            n, sx, sy, *_ = cells[cell]
            if n >= 2:
                a = y-sy/n
                part.append(abs(a)-abs(a-b*(x-sx/n)))
        if part:
            gains.append(fmean(part))
    return fmean(gains) if gains else float("-inf")


def main(path):
    # Only the extended gain bound for S19A remained undecided in the original run.
    rows = read(path, "S19A")
    _, optional, drop, opposite, *_ = links(rows, "S19A")

    def evaluate(label, removed):
        chosen = [r for r in rows if r.line not in removed]
        _, exact, _ = enclose(chosen, set())
        assert exact and exact[0] == exact[1]
        assert abs(float(exact[0])-gain(chosen)) < 1e-10
        print(label, "kept optional", len(optional)-len(removed),
              "gain", f"{float(exact[0]):.9f}")
        return float(exact[0])

    for name, mask in [("reference", drop), ("opposite", opposite)]:
        evaluate(name, mask)
    for name, mask in [("fixed", optional.copy()), ("all", set())]:
        best = evaluate(name, mask)
        for line in sorted(optional, reverse=name == "all"):
            candidate = mask ^ {line}
            result = gain([r for r in rows if r.line not in candidate])
            if result < best:
                best, mask = result, candidate
        if evaluate("after " + name, mask) <= 0:
            print("omit", *sorted(mask))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
