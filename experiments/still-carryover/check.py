"""Independent replay from verify.txt, coda ages and the parent's error columns."""
import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "still-bouts"


def read(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(path)
    return raw.decode("utf-8-sig").splitlines()


def excluded():
    bad = set()
    for name, digest in (
        ("experiments/s19a-rows/rows.csv", "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494"),
        ("tools/shared-clicks.csv", "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2"),
        ("tools/coda-pairs.csv", "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"),
    ):
        for row in csv.DictReader(read(HERE.parents[1] / name, digest)):
            if row.get("table", "S19A") == "S19A":
                for key in ("line", "other_line"):
                    if key in row:
                        bad.add(int(row[key]))
    return bad


def coefficients(ages):
    # A ramp evaluated at three instants, rather than interval intersections.
    def ramp(x):
        return min(1, max(0, x / 30))

    c = 1 + sum(ramp(a+30) - 2*ramp(a) + ramp(a-30) for a in ages)
    cuts = sorted({0, 30} | {x for a in ages for x in (a, a-30) if 0 < x < 30})
    free = sum(y-x for x, y in zip(cuts, cuts[1:])
               if not any(a-30 < (x+y)/2 < a for a in ages))
    return c, free/30


def audit(events, bad):
    targets = defaultdict(list)
    verified = read(PARENT / "verify.txt", "f86042077e1176f6d6f08aca2f085807fe15383f03e7522d475930763ee5cf32")
    for text in verified:
        tag, role, *lines = text.split()
        if tag.startswith("sw") and role == "0":
            targets[tag] = [int(i) for i in lines if int(i) not in bad]
    errors = {}
    for text in read(PARENT / "result.txt", "ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa"):
        if text.startswith("case sw"):
            baseline, shifted = map(float, text.split()[-2:])
            # |r|^2 - |r-2|^2 = 4r - 4
            errors[int(text.split()[2])] = (baseline**2 - shifted**2 + 4)/4

    original, filtered = (HERE / "result.txt").read_text().split("filtered tag")
    published = {int(s.split()[1]): s.split() for s in (filtered if bad else original).splitlines()
                 if s.startswith("sw")}
    groups = defaultdict(list)
    for tag, indices in targets.items():
        for i in indices:
            view, target, role = events[i]
            assert view == "sw" + tag[5:] and role == 0
            ages = [target-end for j, (v, end, f) in events.items()
                    if v == view and f == 0 and j not in bad and 0 < target-end < 60]
            wearer = [target-end for j, (v, end, f) in events.items()
                      if v == view and f == 1 and j not in bad and 0 < target-end < 60]
            decoy, _ = coefficients(wearer)
            c, cap = coefficients(ages)
            r = errors[i]
            assert abs(r) > 1e-6
            row = published.pop(i)
            assert (int(row[2]), int(row[3])) == (len(ages), len(wearer))
            for col, value in [(4, r), (5, c), (6, decoy), (7, cap), (8, abs(r)),
                               (9, abs(r-2)), (10, abs(r-2*c)), (11, abs(r-2*decoy)),
                               (12, abs(r-2*cap))]:
                assert abs(float(row[col])-value) < 0.000001, (i, col, value)
            groups[tag].append((r, c, cap))
    assert not published
    dates = {tag[:-1] for tag in groups}
    for omit in [None] + sorted(dates):
        tags = [t for t in groups if t[:-1] != omit]

        def avg(fn):
            return mean(mean(mean(fn(*case) for case in groups[t])
                             for t in tags if t[:-1] == d) for d in sorted({t[:-1] for t in tags}))

        print(omit or "full", sum(len(groups[t]) for t in tags), f"{avg(lambda r,c,s: abs(r)):.6f}", end="")
        for k in range(3):
            def factor(c, s):
                return (1, c, s)[k]

            slope = avg(lambda r, c, s: (-1 if r > 0 else 1)*factor(c, s))
            loss = avg(lambda r, c, s: abs(r-2*factor(c, s)))
            print(f" {loss:.6f} {slope:.6f}", end="")
        print()


if __name__ == "__main__":
    data = read(Path(sys.argv[1]), "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    events = {i: (row[0], float(row[1])+float(row[2]), float(row[4]))
              for i, row in enumerate(csv.reader(data[1:]), 2) if row[4] and float(row[15]) >= 3}
    for name, mask in (("original", set()), ("filtered", excluded())):
        print(name, "omitted n trend_MAE fixed(MAE slope) additive(MAE slope) capped(MAE slope)")
        audit(events, mask)
