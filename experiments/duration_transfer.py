"""T-123 transfer to the three simultaneous tags on 18 July 2005."""
import runpy
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

base = runpy.run_path(str(Path(__file__).with_name("duration.py")))
START = dict(zip(("199a", "199b", "199c"),
                 map(base["seconds"], ("13:05:47", "14:43:15", "16:57:12"))))
STOP = START["199b"] + 13*3600 + 30*60


def groups(tags, backfill):
    cells = defaultdict(list)
    for key, own in tags.items():
        others = [r for k, rows in tags.items() if k != key for r in rows]
        counts = Counter(history=2)
        for x, y, t in zip(own, own[1:], own[2:]):
            if not (0 < y.start-x.end <= 600 and 0 < t.start-y.end <= 600):
                counts["history"] += 1
                continue
            pool = [a for a in others if a.end <= t.start-30
                    and (not backfill or a.start > y.end)]
            if not pool:
                counts["timing"] += 1
                continue
            a = max(pool, key=lambda r: r.end)
            if sum(r.end == a.end for r in pool) > 1:
                counts["tie"] += 1
                continue
            # As in the two-tag plan, do not backfill an overlapping latest cue.
            if a.start <= y.end:
                counts["overlap"] += 1
                continue
            if x.start < max(START.values()) or t.end > STOP:
                counts["coverage"] += 1
                continue
            layer = "far" if abs(a.depth-y.depth) > 100 else "near"
            counts[layer] += 1
            cells[layer, key, a.name.split("_")[1]].append((x, y, a, t))
        print(key, len(own), dict(counts))
    return cells


def report(label, rows):
    if not rows:
        print(label, "empty")
        return
    h, c, s, m = map(mean, zip(*(r[3:] for r in rows)))
    print(label, len(rows), "MAE", *(round(v, 5) for v in (h, c, s, m)),
          "gains", *(round(v-c, 5) for v in (h, s, m)),
          "wins", sum(r[3] > r[4] for r in rows))


def main(path, backfill):
    cells = groups(base["read"](path, START, "sw05_"), backfill)
    for layer in ("far", "near"):
        rows = []
        for (kind, key, donor), cell in sorted(cells.items()):
            if layer != kind:
                continue
            print(layer, key, donor, len(cell))
            for x, y, a, t in cell:
                controls = [b.duration for _, _, b, u in cell if u != t]
                if not controls:
                    print("singleton", a.name, t.name)
                    continue
                history = (x.duration+y.duration)/2

                def loss(d):
                    return abs(.75*history + .25*d - t.duration)

                guard = (y.duration-x.duration)*(a.duration-y.duration) <= 0
                errors = (abs(history-t.duration), loss(a.duration),
                          mean(map(loss, controls)), loss(mean(controls)))
                print("case", layer, x.name, y.name, a.name, t.name, guard, *errors)
                rows.append((key, a.name, guard, *errors))
        report(layer, rows)
        report("guard", [r for r in rows if r[2]])
        for key in START:
            report("omit "+key, [r for r in rows if r[0] != key])
        donors = {r[1] for r in rows}
        if len(donors) > 1:
            for i in (3, 5):
                gains = [mean(r[i]-r[4] for r in rows if r[1] != d) for d in donors]
                print(len(donors), "drop cue gain", min(gains), max(gains))


if __name__ == "__main__":
    if sys.argv[2:] not in ([], ["--backfill"]):
        sys.exit("Expected ZIP [--backfill]")
    main(Path(sys.argv[1]), bool(sys.argv[2:]))
