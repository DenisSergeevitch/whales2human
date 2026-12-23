"""Check T-50 whole-date refits via Decimal selection and augmented least squares."""
import argparse
import csv
import sys
from itertools import combinations, islice
from pathlib import Path
from statistics import median

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import TAGS, enumerate_pairs, predict, read


def refits(csv_path):
    calls = list(read(csv_path))
    examples = sorted(enumerate_pairs(calls), key=lambda r: r[0].index)
    pool = [(c.gaps[0], c.index, c.tag, sum(c.gaps)) for c in calls
            if c.tag in TAGS and not c.focal and c.gaps and 15 <= c.gaps[0] <= 600]
    # Sorting once and then deleting excluded donors preserves row-number ties.
    ranks = {a.index: sorted((abs(gap-a.gaps[0]), i, tag, duration)
                             for gap, i, tag, duration in pool)
             for _, a, _, _ in examples}
    for size in range(4, len(TAGS)+1):
        for tags in combinations(TAGS, size):
            rows = [r for r in examples if r[0].tag in tags]
            if len(rows) < 40:
                continue
            x = np.array([r[2] for r in rows], dtype=float)
            y = np.array([r[3] for r in rows])
            daily = []
            for test_day in tags:
                train = set(tags) - {test_day}
                projected = []
                for _, a, _, _ in rows:
                    eligible = (v for _, _, d, v in ranks[a.index] if d in train and d != a.tag)
                    donors = list(islice(eligible, 15))
                    if len(donors) != 15:
                        raise ValueError((tags, test_day, a.tag, len(donors)))
                    projected.append(float(median(donors)))
                test = np.array([b.tag == test_day for b, *_ in rows])
                b = predict(x, y, test)
                a = predict(np.column_stack((x, projected)), y, test)
                gain = abs(y[test]-b) - abs(y[test]-a)
                bound = abs(a-b)
                assert np.all(abs(gain) <= bound + 1e-10)
                daily.append((gain.mean(), bound.mean()))
            yield "+".join(tags), len(rows), *np.mean(daily, axis=0)


def main(source, output, reference=None):
    rows = list(refits(source))
    assert len(rows) == 61
    with output.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["tags", "n", "refit_gain", "refit_bound"])
        w.writerows(rows)
    for j, name in [(2, "gain"), (3, "bound")]:
        print(name, ">=5:", sum(r[j] >= 5 for r in rows), "maximum:", max(rows, key=lambda r: r[j]))
    if reference:
        with reference.open(newline="") as f:
            ref = [(r["tags"], int(r["n"]), float(r["refit_gain"]), float(r["refit_bound"]))
                   for r in csv.DictReader(f) if int(r["n"]) >= 40]
        rows.sort()
        ref.sort()
        assert [r[:2] for r in rows] == [r[:2] for r in ref]
        err = np.max([np.abs(np.subtract(r[2:], q[2:])) for r, q in zip(rows, ref)], axis=0)
        print("Max discrepancy in gain and bound (ms):", err)
        assert np.all(err < 1e-8)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("s01_csv", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--compare", type=Path)
    args = p.parse_args()
    main(args.s01_csv, args.out, args.compare)
