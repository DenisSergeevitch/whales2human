"""Replay T-2905 and apply a necessary common-source mirror constraint."""
import csv
import io
import itertools
import subprocess
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from math import dist, inf

BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
DIGESTS = {
    "clicks": "3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119",
    "buoys": "e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457",
    "zero-clicks": "3a1b2df43c5f2f114fba742eca14a5a0e1799d1d61278271ad363f2974c4567b",
    "zero-buoys": "e3bd0020a869ead181b955e63267806770b7065d613dc63f7ef9c7f1af516711",
}
STATIONS = "ABCD"
C = 1469.1
SLACK = 1e-9


def rows(suffix):
    path = f"experiments/s09-3of4-pace-{suffix}.tsv"
    raw = subprocess.check_output(["git", "show", f"{BASE}:{path}"])
    if sha256(raw).hexdigest() != DIGESTS[suffix]:
        raise ValueError(f"SHA-256 mismatch: {path}")
    for line, row in enumerate(csv.DictReader(io.StringIO(raw.decode()), delimiter="\t"), 2):
        group = tuple(row[k] for k in ("wave", "date", "file", "seg_start", "ref"))
        yield line, group, row


def opportunities(prefix):
    marks, geometry = defaultdict(list), defaultdict(list)
    inventory = Counter()
    for _, group, row in rows(prefix + "buoys"):
        xyz = tuple(tuple(float(row[f"{b}_{a}"]) for a in "xyz") for b in STATIONS)
        geometry[group].append((float(row["t0_rel"]), xyz))
        inventory["geometry"] += 1
    for line, group, row in rows(prefix + "clicks"):
        inventory["marks"] += 1
        delays = [row[f"tau_{b}_ms"] for b in STATIONS]
        if row["is_3of4"] != "0" or not all(delays):
            inventory["incomplete"] += 1
            continue
        reference = Decimal(row["t_rel_s"]) * 10**6
        times = tuple(round(reference + Decimal(delay) * 1000) for delay in delays)
        ref = STATIONS.index(group[-1])
        if times[ref] != round(reference):
            raise ValueError(f"Nonzero reference delay on line {line}")
        marks[group].append((times, row["tid"], line))
    pairs = []
    for group, clicks in marks.items():
        ref = STATIONS.index(group[-1])
        clicks.sort(key=lambda mark: mark[0][ref])
        for index, (a, track_a, line_a) in enumerate(clicks):
            for j in range(index + 1, len(clicks)):
                b, track_b, line_b = clicks[j]
                gap = b[ref] - a[ref]
                if gap > 40000:
                    break
                if not gap:
                    inventory["ties"] += 1
                    continue
                if not geometry[group]:
                    inventory["no_geometry"] += 1
                    continue
                time, xyz = min(geometry[group], key=lambda item: abs(item[0] - a[ref] / 10**6))
                age = abs(time - a[ref] / 10**6)
                gaps = tuple((later - earlier) / 1000 for earlier, later in zip(a, b))
                pairs.append((group, (track_a, track_b), (line_a, line_b), gaps, xyz, age))
    return pairs, geometry, inventory


def constraint(gaps, xyz, ref, error=1, radius=0, synthetic_slack=0):
    depths = [abs(p[2]) for p in xyz]
    outcomes = []
    reference = False
    for orientation in (1, -1):
        low = [max(0, (orientation * gap - 2 * error) * C / 1000 - synthetic_slack)
               for gap in gaps]
        high = [min(2 * (depth + radius),
                    (orientation * gap + 2 * error) * C / 1000 + synthetic_slack)
                for gap, depth in zip(gaps, depths)]
        reference |= low[ref] <= high[ref]
        if any(lo > hi for lo, hi in zip(low, high)):
            outcomes.append(("local-fail", None, False))
            continue
        ratios = [
            (max(0, depth - radius) / hi, (depth + radius) / lo if lo else inf)
            if hi else None for depth, lo, hi in zip(depths, low, high)
        ]
        margins = []
        for i, j in itertools.combinations(range(len(xyz)), 2):
            if ratios[i] is None or ratios[j] is None:
                continue
            a, b = ratios[i], ratios[j]
            gap = max(0, a[0] - b[1], b[0] - a[1])
            margin = max(low) * gap - dist(xyz[i], xyz[j]) - 2 * radius
            margins.append((margin, STATIONS[i] + STATIONS[j]))
        worst = max(margins, default=None)
        incomplete = any(ratio is None for ratio in ratios)
        state = "veto" if worst and worst[0] > SLACK else "retained"
        outcomes.append((state, worst, incomplete))
    return reference, tuple(outcomes)


def summarize(geometries):
    controls = Counter()
    for geometry in geometries:
        for group, samples in geometry.items():
            ref = STATIONS.index(group[-1])
            for _, xyz in samples:
                x, y = (sum(p[k] for p in xyz) / 4 for k in (0, 1))
                ref_x, ref_y, ref_z = xyz[ref]
                sources = (
                    ("centroid", (x, y, 500)),
                    ("under_ref", (ref_x, ref_y, max(500, abs(ref_z) + 1))),
                )
                receiver = [(p[0], p[1], -abs(p[2])) for p in xyz]
                for label, (sx, sy, sz) in sources:
                    gaps = [(dist(p, (sx, sy, sz)) - dist(p, (sx, sy, -sz))) * 1000 / C
                            for p in receiver]
                    controls[label + "_total"] += 1
                    controls[label + "_reference_window"] += 0 < gaps[ref] <= 40
                    if not 25 <= gaps[ref] <= 40:
                        continue
                    controls[label + "_selected"] += 1
                    _, outcomes = constraint(gaps, xyz, ref, synthetic_slack=SLACK)
                    if not any(state == "retained" for state, _, _ in outcomes):
                        raise ValueError(f"Vetoed a planted {label} return")
                    splice = [gaps[ref] if i == ref else 0 for i in range(4)]
                    _, outcomes = constraint(splice, xyz, ref, synthetic_slack=SLACK)
                    if not any(state != "local-fail" for state, _, _ in outcomes):
                        raise ValueError("Splice did not pass local budgets")
                    controls[label + "_splice_veto"] += not any(
                        state == "retained" for state, _, _ in outcomes
                    )
    if not sum(controls[k] for k in ("centroid_selected", "under_ref_selected")):
        raise ValueError("No selected positive controls")
    print("controls", dict(sorted(controls.items())))


def main():
    panel = {prefix: opportunities(prefix) for prefix in ("", "zero-")}
    for prefix, (_, _, inventory) in panel.items():
        print(prefix + "inventory", dict(sorted(inventory.items())))
    summarize([geometry for _, geometry, _ in panel.values()])
    for error in (0, 1, 3):
        for radius in (0, 1, 5):
            primary = (error, radius) == (1, 0)
            counts = defaultdict(Counter)
            unique = defaultdict(set)
            for prefix, (cases, _, _) in panel.items():
                for group, tracks, lines, gaps, xyz, age in cases:
                    day, ref = group[1], STATIONS.index(group[-1])
                    ref_ok, outcomes = constraint(gaps, xyz, ref, error, radius)
                    local = any(state != "local-fail" for state, _, _ in outcomes)
                    linked = any(state == "retained" for state, _, _ in outcomes)
                    incomplete = any(item[2] for item in outcomes)
                    for label in ("total", day, prefix + "table",
                                  "same" if tracks[0] == tracks[1] else "different"):
                        counts[label].update(n=1, ref=ref_ok, local=local, linked=linked,
                                             incomplete=incomplete)
                        if ref_ok:
                            unique[label].add((prefix, group, tuple(sorted(tracks))))
                    if primary and local:
                        decisions = [(state, (round(worst[0], 6), worst[1]) if worst else None,
                                      incomplete) for state, worst, incomplete in outcomes]
                        print("witness", prefix + "clicks", day, lines, tracks,
                              "gaps_ABCD_ms", gaps, "geometry_age_s", round(age, 6), decisions)
            total = counts["total"]
            if primary and (total["n"], total["ref"], total["local"]) != (336, 108, 3):
                raise ValueError(f"Primary denominator or local counts disagree: {total}")
            print("timing", error, "geometry", radius, dict(total))
            if primary or radius == 0:
                for label, count in sorted(counts.items()):
                    if label == "total":
                        continue
                    omit = {}
                    if label.startswith("20"):
                        omit = {key: total[key] - count[key] for key in ("ref", "local", "linked")}
                    print(label, dict(count), "track_pairs", len(unique[label]), "omit", omit)
                print("total reference track_pairs", len(unique["total"]))


if __name__ == "__main__":
    main()
