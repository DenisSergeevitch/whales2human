"""Independent direct recount of opportunities, stops and exact exposure."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

from scipy.io import loadmat

EXPECTED = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
F = Fraction
SPEC = (
    ("14", "106a", 9925, 30598, ("106b",)),
    ("14", "114b", 0, 23339, ("114a",)),
    ("14", "119b", 0, 31572, ("119a",)),
    ("15", "061b", 0, 26738, ("061a", "061c")),
    ("15", "078a", 0, 35538, ("078b", "078c")),
    ("15", "085a", 0, 34153, ()),
    ("15", "090b", 0, 32423, ("090a", "090c", "091a", "091b")),
)


def fraction(value, default=None):
    try:
        return F(value)
    except (ValueError, TypeError):
        return default


def read(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == EXPECTED
    all_tags = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as file:
        for index, entry in enumerate(csv.DictReader(file), 2):
            start = fraction(entry["TsTo"])
            if start is None:
                continue
            total = int(fraction(entry["nClicks"], 0))
            points = [start]
            for column in range(1, min(total, 41)):
                distance = fraction(entry["ICI" + str(column)])
                if distance is None or distance <= 0:
                    break
                points.append(points[-1] + distance)
            ident, focal, whale = (fraction(entry[key]) for key in ("IDN", "Focal", "Whale"))
            role = ("B" if ident not in (None, 0) and (focal, whale) == (1, 1)
                    else "A" if ident == focal == 0 and whale is not None and whale >= 2
                    else "?")
            all_tags[entry["Tag"]].append(dict(i=index, bout=entry["Bout"], points=points,
                                               n=total, role=role))
    return all_tags


def complete(row):
    return len(row["points"]) == row["n"] and 2 <= row["n"] <= 41


def matching_credit(row, backups):
    if not complete(row):
        return False
    coords = row["points"]
    for peer in backups:
        if peer["n"] != row["n"]:
            continue
        offsets = [x-y for x, y in zip(coords, peer["points"])]
        if all(abs(x-y) <= F(1, 500) for x, y in zip(offsets, offsets[1:])):
            return True
    return False


def count_tag(rows, backups, p, on, off):
    groups = defaultdict(list)
    proposals = []
    counts = Counter()
    exposure = [F(0)] * 3
    windows = [0, 0, 0]
    clean = [0, 0]
    observed = 0
    trials = []
    for row in rows:
        groups[row["bout"]].append(row)
        if row["role"] != "A":
            continue
        counts["A rows"] += 1
        points = row["points"]
        for index in range(2, min(len(points), 8)):
            f, g = points[index-1]-points[index-2], points[index]-points[index-1]
            if min(f, g) >= F(3, 100) and max(f, g) <= min(F(3, 10), F(6, 5)*min(f, g)):
                proposals.append((points[index], row["i"], row, index, (f+g)/2))
                break
        else:
            counts["no regular prefix"] += 1
    covered = None
    for t, key, a, index, period in sorted(proposals):
        bout = groups[a["bout"]]
        h = t + F(7, 4)*period
        if covered is not None and t < covered:
            counts["lockout"] += 1
            continue
        owns = sorted((r["points"][0], r["i"], r) for r in bout if r["role"] == "B")
        past = [r for x, _, r in owns if t-60 <= x < t]
        if (len(past) < 2 or not all(map(complete, past[-2:]))
                or past[-2]["points"][-1] >= past[-1]["points"][0]
                or past[-1]["points"][-1] > t-F(1, 2)):
            counts["B history"] += 1
            continue
        next_b = next((r for x, _, r in owns if x >= t), None)
        if next_b is not None and t == next_b["points"][0]:
            counts["B tie at anchor"] += 1
            continue
        if any(t-2*period <= x <= t for r in bout if r["i"] != key for x in r["points"]):
            counts["other mark in prefix"] += 1
            continue
        if not (on+30 <= t <= h <= off-30 and 0 <= int(10*t) <= int(10*h) < len(p)):
            counts["attachment"] += 1
            continue
        if not all(1 <= p[j] <= 1300 for j in range(int(10*t), int(10*h)+1)):
            counts["depth"] += 1
            continue
        if not any(h <= r["points"][0] <= h+10 for r in bout):
            counts["follow-up listing"] += 1
            continue
        covered = h
        counts["accepted"] += 1
        next_a = a["points"][index+1] if index+1 < len(a["points"]) else None
        if next_a is None:
            counts["no marked A continuation"] += 1
        proposals_stop = [(h, "horizon")]
        if next_a is not None:
            proposals_stop.append((next_a, "A click"))
        if next_b is not None:
            proposals_stop.append((next_b["points"][0], "B onset"))
        competitor = [x for r in bout if r is not a and r is not next_b for x in r["points"]
                      if t < x <= h]
        if competitor:
            proposals_stop.append((min(competitor), "other mark"))
        stop, reason = min(proposals_stop)
        if sum(x == stop for x, _ in proposals_stop) > 1:
            reason = "stop tie"
        counts[reason] += 1
        b_key = next_b["i"] if reason == "B onset" else None
        seen = b_key is not None and next_a is not None and next_a <= h
        observed += seen
        qualified = [False, False]
        for j, margin in enumerate((F(1, 500), F(1, 100))):
            if not seen or next_a-stop < margin or len(next_b["points"]) < 3 or next_b["points"][1] > h:
                continue
            focal_marks = [x for r in (a, next_b) for x in r["points"] if x <= h]
            close_ab = any(abs(x-y) <= margin for x in a["points"] if x <= h
                           for y in next_b["points"] if y <= h)
            close_third = any(abs(x-y) <= margin for r in rows if r is not a and r is not next_b
                              for y in r["points"] if a["points"][0]-margin <= y <= h+margin
                              for x in focal_marks)
            qualified[j] = not (close_ab or close_third or matching_credit(next_b, backups))
        for j in range(3):
            left = t + F(4+j, 4)*period
            right = left + period/4
            exposure[j] += max(0, min(stop, right)-left)
            if reason == "B onset" and left <= stop < right:
                windows[j] += 1
                if j == 1:
                    clean = [x+y for x, y in zip(clean, qualified)]
        trials.append((key, index+1, b_key, t, period, stop, reason, qualified, seen))
    return dict(counts={**counts, "no marked A continuation": counts["no marked A continuation"]},
                exposures=list(map(float, exposure)), events=windows, witnessed=observed, clean=clean), trials


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    all_tags = read(args.data / "retag.csv")
    pins = json.loads(Path(__file__).with_name("pins.json").read_text())
    reference = json.loads(args.cases.read_text()) if args.cases else None
    totals = Counter()
    for year, tag, on, off, peers in SPEC:
        name = f"sw{year}_{tag}prh10.mat"
        path = args.data / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == pins[name]
        pressure = loadmat(path, variable_names=["p"])["p"].ravel()
        key = "sw" + tag
        peers_rows = [r for peer in peers for r in all_tags["sw"+peer]
                      if r["role"] == "B" and complete(r)]
        summary, trials = count_tag(all_tags[key], peers_rows, pressure, on, off)
        if reference:
            expected = reference["groups"][key]
            for metric in ("counts", "events", "witnessed", "clean"):
                assert summary[metric] == expected[metric], (tag, metric, summary[metric], expected[metric])
            assert all(abs(x-y) < 1e-10 for x, y in zip(summary["exposures"], expected["exposures"]))
            exact = sorted((r["a"], r["k"], r["b"], F(r["t"]), F(r["p"]), F(r["stop"]),
                            r["reason"], r["witness"], r["observed"])
                           for r in reference["trials"] if r["tag"] == key)
            assert sorted(trials) == exact, tag
        totals.update(summary["counts"])
        print(key, summary)
    print("Total", totals)
    if reference:
        print("Every trial, witness, stop class and window exposure agrees.")


if __name__ == "__main__":
    main()
