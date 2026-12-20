"""T-123. Absolute mean vertical velocity during the next marked buzz."""
import math
import runpy
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

transfer = runpy.run_path(str(Path(__file__).with_name("duration_transfer.py")))
base = transfer["base"]


def selections(path, attachment, strict):
    tags = base["read"](path, attachment=attachment)
    for date in base["CLOCK"]:
        cells = defaultdict(list)
        for b, a in ("ab", "ba"):
            for x, y, cue, t, near, _ in base["select"](date+b, tags[date+b], tags[date+a], strict):
                cells[near, b, a].append((x, y, cue, t))
        yield date, cells
    trio = base["read"](path, transfer["START"], "sw05_")
    yield "199", transfer["groups"](trio, False)


def score(cells):
    for key, group in cells.items():
        valid = [(x, y, a, t) for x, y, a, t in group
                 if all(math.isfinite(b.speed) for b in (x, y, t))]
        print("cell", key, len(group), len(valid))
        if len(valid) < 2:
            continue
        for x, y, a, t in valid:
            history = (x.speed + y.speed)/2
            reference = (x.duration + y.duration)/2

            def step(cue):
                return .1*((reference > cue.duration)-(reference < cue.duration))

            def error(cue):
                return abs(t.speed - max(0, history + step(cue)))

            change = step(a)
            guard = change != 0 and change*(y.speed-x.speed) <= 0
            losses = (abs(t.speed-history), error(a),
                      mean(error(c) for _, _, c, u in valid if u != t))
            print("motion", x.name, y.name, a.name, t.name, change, guard, *losses)
            yield t.name.split("_")[1], guard, change, *losses


def report(label, rows):
    if not rows:
        print(label, "empty")
        return
    h, c, s = map(mean, zip(*(r[3:] for r in rows)))
    print(label, len(rows), "long", sum(r[2] < 0 for r in rows),
          "wins", sum(r[4] < r[3] for r in rows),
          "MAE and gains", *(round(v, 6) for v in (h, c, s, h-c, s-c)))


if __name__ == "__main__":
    if sys.argv[2:] not in ([], ["--attachment"], ["--strict"]):
        sys.exit("Expected ZIP [--attachment | --strict]")
    for date, cells in selections(Path(sys.argv[1]), "--attachment" in sys.argv, "--strict" in sys.argv):
        rows = list(score(cells))
        report(date, rows)
        report("long only", [r for r in rows if r[2] < 0])
        report("short only", [r for r in rows if r[2] > 0])
        report("guard", [r for r in rows if r[1]])
        for tag in sorted({r[0] for r in rows}):
            report("omit "+tag, [r for r in rows if r[0] != tag])
