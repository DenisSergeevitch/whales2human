"""Independent T-805 calculation using common mass and successive probability ratios."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from math import fsum
from pathlib import Path
from statistics import mean


def overlap(population, marked, drawn, h, r):
    """Expected share common to the two sides for this label, summed over its counts."""
    start = max(0, drawn + marked - population)
    weights = [1.0]
    for x in range(start, min(drawn, marked)):
        weights.append(weights[-1] * (marked-x)*(drawn-x) /
                       ((x+1)*(population-marked-drawn+x+1)))
    return fsum(w*min(x/h, (marked-x)/r) for x, w in enumerate(weights, start))/fsum(weights)


def load(path):
    if sha256(path.read_bytes()).hexdigest() != (
            "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"):
        raise ValueError("Check S782M")
    files = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            n = int(row["nclicks"])
            if min(Decimal(row[f"ICI{k}"]) for k in range(1, n)) > 0:
                files[row["file"]].append((line, row))
    return files


def key(row, spatial):
    k = (row["date"], row["loc"], row["grpvar"])
    return k + ((Decimal(row["lat"]), Decimal(row["long"])) if spatial else ())


def check(files, expected, spatial):
    lookup, groups = {}, defaultdict(list)
    for name, entries in files.items():
        locations = {key(r, spatial) for i, r in entries}
        if len(locations) != 1:
            raise ValueError("Mixed keys in file")
        lookup[name] = locations.pop()
        groups[lookup[name]].append(name)
    checked, visits, errors = 0, defaultdict(list), []
    for name, part in files.items():
        rest = [p for file in groups[lookup[name]] if file != name for p in files[file]]
        h, r = len(part), len(rest)
        if h < 3 or r < 5:
            continue
        first, row = part[0]
        ref = expected.pop((spatial, first))
        assert (int(ref["held"]), int(ref["rest"])) == (h, r)
        assert ref["area"] == row["loc"] and ref["group"] == row["grpvar"]
        day = f"{row['year']}-{int(row['month']):02d}-{int(row['day']):02d}"
        assert day == ref["date"]
        a, b = [Counter((c["nclicks"], c["codatype"]) for i, c in seq) for seq in (part, rest)]
        counts = a+b
        assert len({k[1] for k in counts}) == len(counts)
        tv = fixed = loose = 1.0
        variable = False
        for k, v in counts.items():
            drawn = sum(z for label, z in a.items() if label[0] == k[0])
            pop = sum(z for label, z in counts.items() if label[0] == k[0])
            variable |= (0 < drawn < pop and v < pop)
            tv -= min(a[k]/h, b[k]/r)
            loose -= overlap(h+r, v, h, h, r)
            fixed -= overlap(pop, v, drawn, h, r)
        assert variable == bool(int(ref["informative"]))
        errors.extend(abs(z-float(ref[k])) for z, k in zip((tv, loose, fixed), ("TV", "free", "fixed")))
        if variable:
            visits[day, row["loc"]].append((tv, fixed))
        checked += 1
    assert max(errors) < 1e-11
    annual = defaultdict(list)
    for (day, area), pairs in visits.items():
        annual[day[:4]].append(list(map(mean, zip(*pairs))))
    obs, fixed = map(mean, zip(*(list(map(mean, zip(*g))) for g in annual.values())))
    print("same position" if spatial else "main", "checked", checked, "max error", max(errors))
    print("informative", sum(map(len, visits.values())), "years", len(annual),
          "observed fixed excess", obs, fixed, obs-fixed)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("details", type=Path)
    args = p.parse_args()
    files = load(args.csv)
    with args.details.open(newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    reference = {(int(v["spatial"]), int(v["row"])): v for v in rows}
    assert len(reference) == len(rows)
    for s in (0, 1):
        check(files, reference, s)
    assert not reference


if __name__ == "__main__":
    main()
