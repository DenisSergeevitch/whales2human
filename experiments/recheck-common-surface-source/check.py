"""Independent Decimal recount using sorted timestamp slices and cross products."""
from bisect import bisect_right
from collections import Counter
from decimal import Decimal as D
from hashlib import sha256
from itertools import groupby, permutations
import subprocess

BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
FILES = (
    ("clicks", "3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119"),
    ("buoys", "e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457"),
    ("zero-clicks", "3a1b2df43c5f2f114fba742eca14a5a0e1799d1d61278271ad363f2974c4567b"),
    ("zero-buoys", "e3bd0020a869ead181b955e63267806770b7065d613dc63f7ef9c7f1af516711"),
)
C = D("1.4691")
STATIONS = "ABCD"
EPS = D("0.000000001")


def read():
    tables = {}
    for name, digest in FILES:
        blob = subprocess.check_output(
            ["git", "show", f"{BASE}:experiments/s09-3of4-pace-{name}.tsv"]
        )
        if sha256(blob).hexdigest() != digest:
            raise ValueError(name)
        fields, *lines = blob.decode().splitlines()
        tables[name] = [dict(zip(fields.split("\t"), line.split("\t"))) for line in lines]
    return tables


def segment(row):
    return row["date"], row["file"], row["seg_start"], row["ref"], row["wave"]


def windows(clicks, geometries):
    tally = Counter(marks=len(clicks), geometry=len(geometries))
    xyz_by_group = {}
    for row in geometries:
        coords = [tuple(D(row[f"{b}_{axis}"]) for axis in "xyz") for b in STATIONS]
        xyz_by_group.setdefault(segment(row), []).append((D(row["t0_rel"]), coords))
    records = []
    for line, row in enumerate(clicks, 2):
        lag = [row[f"tau_{b}_ms"] for b in STATIONS]
        if row["is_3of4"] != "0" or "" in lag:
            tally["incomplete"] += 1
            continue
        time_ms = D(row["t_rel_s"]) * 1000
        bins = [int((time_ms + D(delay)).quantize(D(".001")) * 1000) for delay in lag]
        key = segment(row)
        ref = STATIONS.index(key[3])
        records.append((key, bins[ref], line, bins))
    records.sort()
    cases = []
    for key, grouped in groupby(records, key=lambda row: row[0]):
        data = list(grouped)
        stamps = [row[1] for row in data]
        for index, (_, anchor, line, bins) in enumerate(data):
            start = bisect_right(stamps, anchor)
            tally["ties"] += start - index - 1
            stop = bisect_right(stamps, anchor + 40000)
            if key not in xyz_by_group:
                tally["no_geometry"] += stop - start
                continue
            time = D(anchor) / 10**6
            _, coords = min(xyz_by_group[key], key=lambda geom: abs(geom[0] - time))
            for _, _, other, later in data[start:stop]:
                gaps = tuple(D(after - before) / 1000 for before, after in zip(bins, later))
                cases.append((key[0], key[3], (line, other), gaps, coords))
    return cases, +tally


def classify(gaps, points, ref_letter, error, radius, planted=False):
    ref = STATIONS.index(ref_letter)
    near_depth = [max(0, abs(p[2]) - radius) for p in points]
    far_depth = [abs(p[2]) + radius for p in points]
    ref_ok = False
    air = EPS if planted else 0
    results = []
    for sign in (1, -1):
        minimum = tuple(max(0, (sign * g - 2 * error) * C - air) for g in gaps)
        maximum = tuple(min(2 * h, (sign * g + 2 * error) * C + air)
                        for g, h in zip(gaps, far_depth))
        ref_ok |= minimum[ref] <= maximum[ref]
        if any(a > b for a, b in zip(minimum, maximum)):
            results.append((False, None, False))
            continue
        separation = max(minimum)
        worst = None
        for i, j in permutations(range(4), 2):
            upper_i = maximum[i]
            lower_j = minimum[j]
            if not upper_i or not lower_j:
                continue
            if not maximum[j]:
                continue
            delta = near_depth[i] * lower_j - far_depth[j] * upper_i
            if delta <= 0:
                continue
            distance = sum((a - b) ** 2 for a, b in zip(points[i], points[j])).sqrt()
            denominator = upper_i * lower_j
            numerator = separation * delta - (distance + 2 * radius) * denominator
            margin = numerator / denominator
            match = (margin, "".join(sorted(STATIONS[i] + STATIONS[j])))
            worst = max(worst, match) if worst else match
        results.append((True, worst, 0 in maximum))
    return ref_ok, results


def check_plants(tables):
    count = Counter()
    for name in ("buoys", "zero-buoys"):
        for row in tables[name]:
            points = [tuple(D(row[f"{b}_{k}"]) for k in "xyz") for b in STATIONS]
            ref = STATIONS.index(row["ref"])
            position = points[ref]
            centroid = [sum(p[k] for p in points) / 4 for k in (0, 1)]
            sources = {
                "centroid": (*centroid, D(500)),
                "under_ref": (*position[:2], max(D(500), abs(position[2]) + 1)),
            }
            for label, (x, y, depth) in sources.items():
                excesses = []
                for px, py, pz in points:
                    horizontal = (x - px) ** 2 + (y - py) ** 2
                    h = abs(pz)
                    mean = ((horizontal + (h + depth) ** 2).sqrt() +
                            (horizontal + (h - depth) ** 2).sqrt()) / 2
                    excesses.append((2 * h * depth / mean) / C)
                count[label + "_total"] += 1
                count[label + "_reference_window"] += 0 < excesses[ref] <= 40
                if not 25 <= excesses[ref] <= 40:
                    continue
                count[label + "_selected"] += 1
                _, result = classify(excesses, points, row["ref"], 1, 0, planted=True)
                if not any(local and (margin is None or margin[0] <= EPS)
                           for local, margin, _ in result):
                    raise ValueError(f"Lost independent plant: {label}")
                splice = [excesses[ref] if i == ref else D(0) for i in range(4)]
                _, result = classify(splice, points, row["ref"], 1, 0, planted=True)
                if not any(item[0] for item in result):
                    raise ValueError("Independent splice failed local validity")
                count[label + "_splice_veto"] += all(
                    not local or (margin and margin[0] > EPS) for local, margin, _ in result
                )
    if not sum(count[k] for k in ("centroid_selected", "under_ref_selected")):
        raise ValueError("No selected independent plants")
    print("controls", dict(sorted(count.items())))


def main():
    tables = read()
    labeled = []
    for pre in ("", "zero-"):
        cases, inventory = windows(tables[pre + "clicks"], tables[pre + "buoys"])
        print(pre + "inventory", dict(sorted(inventory.items())))
        labeled.extend((pre, *case) for case in cases)
    check_plants(tables)
    for e in (0, 1, 3):
        for r in (0, 1, 5):
            primary = (e, r) == (1, 0)
            counts = Counter()
            primary_dates = {}
            for label, day, ref, lines, gaps, points in labeled:
                ref_ok, results = classify(gaps, points, ref, e, r)
                local = any(found for found, _, _ in results)
                linked = any(found and (margin is None or margin[0] <= EPS)
                             for found, margin, _ in results)
                counts.update(n=1, ref=ref_ok, local=local, linked=linked,
                              incomplete=any(flag for _, _, flag in results))
                if primary:
                    day_counts = primary_dates.setdefault(day, Counter())
                    day_counts.update(n=1, ref=ref_ok, local=local, linked=linked)
                if primary and local:
                    margins = [(round(margin[0], 6), margin[1]) if margin else None
                               for _, margin, _ in results]
                    print("witness", label + "clicks", day, lines, "margins", margins)
            if primary and (counts["n"], counts["ref"], counts["local"]) != (336, 108, 3):
                raise ValueError(f"Independent baseline disagrees: {counts}")
            print("timing", e, "geometry", r, dict(counts))
            for day, tally in sorted(primary_dates.items()):
                print(day, dict(tally))


if __name__ == "__main__":
    main()
