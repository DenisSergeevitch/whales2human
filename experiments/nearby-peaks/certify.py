"""T-3921 follow-up. Verify eight concrete trials and enclose all choices."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import components
from compare import change, envelope, opposite, point, total
from enclosure import enclose
from sample import HERE, files, rows

NAMES = [family + sign for family in ("isolated", "six", "either", "broad")
         for sign in ("-", "+")]


def check(f, groups, name, operations):
    """Strict time-ordered row numbers. A pair is written removed>retained."""
    used = set()
    keep = f.all.copy()
    for token in operations.split():
        if name.startswith("broad"):
            j = int(token)
            assert 0 <= j < len(keep) and keep[j]
            keep[j] = False
        else:
            j, k = map(int, token.split(">"))
            assert 0 <= j < len(keep) and 0 <= k < len(keep)
            assert j != k and not used.intersection((j, k))
            used.update((j, k))
            assert abs(f.tick[j]-f.tick[k]) < 400
            assert np.dot(f.h[j], f.h[k]) > np.cos(np.deg2rad(8))
            if not name.startswith("either"):
                u, v = sorted((j, k))
                assert k == (u if f.level[u] >= f.level[v]-60 else v)
            if name.startswith("isolated"):
                assert sorted((j, k)) in groups
            keep[j] = False
    assert all(keep[g].any() for g in groups)
    return keep


def main(folder):
    schedules = defaultdict(dict)
    for r in rows(HERE / "trials.csv"):
        for name in r["runs"].split():
            assert name in NAMES and name not in schedules[r["utc"]]
            schedules[r["utc"]][name] = r["drop_and_keep"]
    records = {k: [] for k in NAMES}
    boxes, week, aligned_flips = [], [], []
    counts = Counter()
    for f in files(folder, Counter()):
        week.append(f.week)
        edges = ((i, j) for i, neighbours in f.graph for j, _ in neighbours)
        groups = components(range(len(f.t)), edges)
        ids = {j: k for k, group in enumerate(groups) for j in group}
        box = enclose(f, ids, list(map(len, groups)), counts)
        boxes.append(box)
        m, M, low, high, left, right = box
        actions = schedules.pop(f.stamp, {})
        old = f.score(f.all)
        base = f.score(f.all, old, True)
        fixed = f.score(f.merge(), old, True)
        after = f.score(f.merge(), None, True)
        for c, j in opposite(base, fixed):
            rerun = int(change(after[c])[j]) if c in after else "lost"
            aligned_flips.append((f.stamp, int(f.starts[j]), c, int(change(base[c])[j]),
                                  int(change(fixed[c])[j]), rerun))
        for name in NAMES:
            keep = check(f, groups, name, actions.get(name, ""))
            scores = f.score(keep) if name in actions else old
            n, b, a = total(scores)
            _, x, y = total(f.score(keep, scores, True))
            assert m <= n <= M and low <= a-b <= high and left <= y-x <= right
            records[name].append((n, b, a, int((~keep).sum())))
    assert not schedules and len(boxes) == 470
    week = np.array(week)
    print("Trial, files edited, deletions, pairs, D, weeks, pp, low, high, inside")
    for name, values in records.items():
        data = np.array(values)
        n, b, a, k, avg, lo, hi, small = point(week, data[:, :3])
        print(name, int((data[:, 3] > 0).sum()), int(data[:, 3].sum()), n, a-b, k,
              *(f"{v:+.6f}" for v in (avg, lo, hi)), small)
    print(dict(sorted(counts.items())))
    print("Reselection enclosure. N, D, weeks, pp, outer interval")
    m, M, low, high, left, right = np.array(boxes).T
    print("grid", *envelope(week, m, M, low, high))
    print("aligned", *envelope(week, m, M, left, right))
    print("Merging on the aligned grid. UTC, begin centiseconds, centre,"
          " D before, frozen, reselected")
    for row in aligned_flips:
        print(*row)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
