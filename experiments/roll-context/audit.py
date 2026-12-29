"""T-2251. How many within-bout comparisons isolate one annotated coda?"""
from collections import Counter, defaultdict
import csv
from hashlib import file_digest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "recheck-belly-projection"))
import score as parent
import numpy as np

TAGS = ("sw106a", "sw061b", "sw078a", "sw085a", "sw090b", "sw100b")


def verify(table, sensors):
    lines = (ROOT / "same-call/inputs.sha256").read_text(encoding="utf-8-sig").splitlines()
    expected = {Path(p).name: h for h, p in map(str.split, lines)}
    paths = [(table, "dswp-2014-2016-retagged-maor-2025.csv")]
    for tag in TAGS:
        name = parent.TAGS[tag][1]
        paths.append((sensors / name, name))
    for path, name in paths:
        with path.open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != expected[name]:
                raise ValueError(name)


def collect(table, sensors):
    verify(table, sensors)
    with table.open(encoding="utf-8-sig", newline="") as stream:
        own = {i for i, x in enumerate(csv.DictReader(stream), 2)
               if parent.number(x["Focal"]) == 1}
    with (ROOT / "behaviour-labels/deployments.csv").open(encoding="utf-8-sig") as stream:
        bounds = {x["tag"]: (float(x["on_whale_s"]), float(x["off_whale_s"]))
                  for x in csv.DictReader(stream)}
    marks, skipped = parent.read_marks(table)
    groups = defaultdict(list)
    counts = Counter()
    for tag in TAGS:
        date, name = parent.TAGS[tag]
        fs, angles = parent.record(sensors, name)
        counts["clock"] += sum(skipped[tag, target] for target in (True, False))
        for m in marks[tag]:
            reason = m.eligibility
            if reason == "eligible":
                others = [x for x in marks[tag] if x.line != m.line]
                if any(x.start <= m.end+.01 and x.end >= m.start-.01 for x in others):
                    reason = "overlap"
                else:
                    reason, value = parent.movement(angles, fs, m.start, m.end,
                                                    bounds[name.split("prh")[0]])
            counts[reason] += 1
            if reason != "eligible":
                continue
            a, _, r, n = parent.window_indices(fs, m.start, m.end)
            near = [x for x in others if x.start < (r+n)/fs and x.end >= a/fs]
            flags = {"full": [], "prior": [x.line for x in near if x.end <= m.start],
                     "later": [x.line for x in near if x.start >= m.end],
                     "own": [x.line for x in near if x.line in own],
                     "all": [x.line for x in near]}
            left = min((m.start-x.end for x in others if x.end < m.start),
                       default=np.inf)
            right = min((x.start-m.end for x in others if x.start > m.end),
                        default=np.inf)
            groups[date, *m.group].append((m.line, m.target, value[:, 2], flags, left, min(left, right)))
    print("initial", sum(counts.values()), counts)
    return {k: rows for k, rows in groups.items() if len({x[1] for x in rows}) == 2}


def panel(groups, mode):
    dates = defaultdict(list)
    bouts = set()
    lost, kept, removed = Counter(), Counter(), Counter()
    for (date, bout, role), rows in sorted(groups.items()):
        arms = [[], []]
        for line, target, v, flags, *_ in rows:
            if flags[mode]:
                removed[int(target)] += 1
            else:
                arms[target].append(v)
        weight = min(map(len, arms))
        for line, target, v, flags, *_ in rows:
            status = "neighbor" if flags[mode] else ("kept" if weight else "unpaired")
            print("mark", mode, date, bout, role, line, int(target), status, *v, *flags[mode])
            if status != "neighbor":
                (kept if weight else lost)[int(target)] += 1
        if weight:
            bouts.add((date, bout))
            dates[date].append((weight, np.mean(arms[1], 0)-np.mean(arms[0], 0)))
    effects = []
    for date, cells in dates.items():
        weights, values = zip(*cells)
        effects.append(np.average(values, axis=0, weights=weights))
        print("date", mode, date, len(cells), sum(weights), *effects[-1])
    print("counts", mode, len(dates), len(bouts), sum(map(len, dates.values())),
          "kept", kept, "neighbor", removed, "unpaired", lost)
    if effects:
        result = np.mean(effects, 0)
        print("mean", mode, *result)
        if mode == "full":
            assert (len(dates), len(bouts), kept[1], kept[0]) == (6, 17, 84, 34)
            np.testing.assert_allclose(result, [.1157, .1168, -.0011], atol=.0001)
        if len(effects) > 1:
            for i, date in enumerate(dates):
                print("omit", mode, date, *np.delete(effects, i, axis=0).mean(0))
    elif mode == "full":
        raise ValueError("no parent support")


def clearance(groups):
    for index, kind in [(4, "prior"), (5, "both")]:
        maximum = defaultdict(float)
        for (date, _, _), rows in groups.items():
            limit = min(max(x[index] for x in rows if x[1] == arm) for arm in (0, 1))
            maximum[date] = max(maximum[date], limit)
        for date, seconds in sorted(maximum.items()):
            print("clearance", kind, date, seconds)
        print("fourth", kind, sorted(maximum.values(), reverse=True)[3])


if __name__ == "__main__":
    data = collect(*map(Path, sys.argv[1:]))
    for rule in ("full", "all", "prior", "later", "own"):
        panel(data, rule)
    clearance(data)
