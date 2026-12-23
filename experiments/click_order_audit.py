"""Second calculation from the seven worksheets and dialogue CSV. Use the full --details output."""

import csv
import argparse
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
import xlrd


def read(root):
    # Source-native units: S01 is 100 ns, S04 is a sample.
    data = defaultdict(dict)
    with (root / "S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig") as f:
        for n, r in enumerate(csv.reader(f), 1):
            if n > 1 and r[0][2:5] in "106 114 119 061 078 085 090".split():
                t = np.rint(np.array([r[-1]] + r[3 : int(r[1]) + 2], float) * 1e7).astype(np.int64)
                data[r[0][2:6]][r[0], n, int(r[-2])] = t.cumsum()
    for tag, clips in [("a", [2, 3, 15, 16]), ("b", [19, 21, 26])]:
        for i in clips:
            rec = f"sw140{tag}_Coda_{i}"
            sheet = xlrd.open_workbook(str(root / "S04" / (rec + ".xls"))).sheets()[0]
            for n in range(1, sheet.nrows):
                count, role, _, _, *row = sheet.row_values(n)
                t = np.array([round(60000 * x) for x in row if isinstance(x, float)], dtype=np.int64)
                if t.size == count and np.all(np.diff(t) > 0) and role in (0, 1):
                    data["140" + tag][rec, n + 1, int(role)] = t
    return data


def recount(data):
    rows, counts = {}, Counter()
    for first, second in combinations(sorted(data), 2):
        if first[:3] != second[:3]:
            continue
        may = first.startswith("140")
        units = 60 if may else 10000
        sides = data[first], data[second]

        def eligible(t):
            return (
                len(t) >= 4
                if may
                else len(t) >= 5 and np.all(np.diff(t[:5]) >= 150000) and t[4] - t[0] <= 20000000
            )

        def candidates(omit=-1, anchor=None):
            # For each length compare the entire matrix of tag offsets at successive positions.
            chosen = []
            for length in {len(t) for t in sides[0].values() if eligible(t)} if may else {5}:
                sets = [
                    [
                        key
                        for key, t in view.items()
                        if eligible(t) and len(t) >= length and (not may or len(t) == length)
                    ]
                    for view in sides
                ]
                if not all(sets):
                    continue
                keep = [k for k in range(length) if k != omit]
                x, y = (np.array([view[k][keep] for k in keys]) for keys, view in zip(sets, sides))
                offs = y[None, :, :] - x[:, None, :]
                ok = np.all(np.abs(np.diff(offs)) <= np.diff(keep) * units * (2 if may else 1), axis=2)
                bins = np.floor(offs[:, :, 0] / (units * 1000) + 0.5)
                if not may:
                    if anchor is None:
                        v, n = np.unique(bins[ok], return_counts=True)
                        if n.size == 0 or n.max() < 5 or (n == n.max()).sum() != 1:
                            continue
                        anchor = v[n.argmax()]
                    ok &= bins == anchor
                chosen.extend((sets[0][i], sets[1][j]) for i, j in zip(*np.where(ok)))
            hits = Counter(k for pair in chosen for k in pair)
            return {(a, b) for a, b in chosen if hits[a] == hits[b] == 1}, anchor

        base, anchor = candidates()
        if not base:
            continue
        omitted = [candidates(k, anchor)[0] for k in range(5)]
        groups = defaultdict(list)
        for a, b in base:
            groups[a[0], b[0]].append((a, b))
        for files, links in groups.items():
            if may:
                offsets = [sides[0][a][0] - sides[1][b][0] for a, b in links]
                links = [
                    link
                    for n, link in enumerate(links)
                    if len(links) >= 4 and abs(offsets[n] - np.median(np.delete(offsets, n))) <= 900
                ]
            counts[first, second] += len(links)
            for a, b in combinations(sorted(links, key=lambda p: (sides[0][p[0]][0], p[0][1])), 2):
                d = np.array(
                    [np.subtract.outer(view[y][:5], view[x][:5]).T for x, y, view in zip(a, b, sides)]
                )
                if np.max(abs(d[:, 0, 0])) > 1500 * units:
                    continue

                def guard(link, k):
                    nearest = min(
                        (
                            min(abs(t - view[key][k]))
                            for key, view in zip(link, sides)
                            for other, t in view.items()
                            if other[0] == key[0] and key != other and len(t)
                        ),
                        default=np.inf,
                    )
                    return str(int(nearest > 2 * units)) + str(int(link in omitted[k]))

                label = "/".join(f"{n}:{role}" for _, n, role in (a[0], b[0], a[1], b[1]))
                for i, j in np.ndindex(d.shape[1:]):
                    rows[(*files, label, i + 1, j + 1)] = (
                        *list(d[:, i, j] * (30000 // units)),
                        guard(a, i) + guard(b, j),
                    )
    print("links", counts)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("details", type=Path)
    args = parser.parse_args()
    rows = recount(read(args.root))
    expected = {}
    for line in args.details.read_text().splitlines():
        if line.startswith("test "):
            _, _, file1, file2, label, i, j, x, y, m, _ = line.split()
            key = file1, file2, label, int(i), int(j)
            if key in expected:
                raise ValueError("Duplicate test")
            expected[key] = (int(x), int(y), m)
    if rows != expected or not rows:
        raise ValueError("Independent reconstruction disagrees with --details")
    print("identical", len(rows), len({k[:3] for k in rows}), Counter(m for x, y, m in rows.values()))
    print("A index, pairs, late on both, late on both after guards")
    for k in range(1, 6):
        entries = [v for (*_, i, j), v in rows.items() if i == k and j == 1]
        print(
            k,
            len(entries),
            sum(max(x, y) < -60000 for x, y, m in entries),
            sum(max(x, y) < -60000 and m == "1111" for x, y, m in entries),
        )
    for error in (0.25, 1, 2, 5):
        bad = set()
        for k, (x, y, m) in rows.items():
            small, large = sorted((abs(x), abs(y)))
            # Test interval overlap directly at c=1400 and v=15 without solving for speed.
            if (
                (large - 60000 * error) * 999 * 1385**2 > (small + 60000 * error) * 1001 * 1415**2
                or x * y < 0
                and small > 60000 * error
            ):
                bad.add(k[:3])
        print("15 m/s excluded", error, len(bad))


if __name__ == "__main__":
    main()
