"""T-1054. Historical profiles versus 2019 FVUnit labels in S28V FULL."""

import csv
import hashlib
import itertools
import math
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

import numpy as np
import openpyxl
from scipy.spatial.distance import cdist

SHA = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
UNITS = "ADFJNRTUV"
JOINT = "F-U"
CONTROLS = "AJN"
EPS = 1e-10
PAIRS = list(itertools.combinations(UNITS, 2))


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S28V Acoustic data v1, file 35056751")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    groups = defaultdict(list)
    counts = Counter()
    for row in book["FULL"].iter_rows(min_row=2, max_col=18, values_only=True):
        unit, year, month, day = row[5:9]
        if row[12] != 5:
            counts["other length or blank"] += 1
            continue
        if year in range(2005, 2011) and unit in tuple(UNITS):
            key = unit
        elif year == 2019 and unit in (*CONTROLS, JOINT):
            key = (unit, date(year, month, day))
        else:
            counts["other year or label"] += 1
            continue
        gaps = row[14:18]
        if not all(isinstance(g, (float, int)) and math.isfinite(g) and g > 0 for g in gaps):
            counts["invalid intervals"] += 1
            continue
        groups[key].append((date(year, month, day), np.array(gaps) / sum(gaps)))
        counts["included"] += 1
    book.close()
    print("FULL rows", dict(counts))
    for key, rows in groups.items():
        label = key if isinstance(key, str) else f"{key[0]} {key[1]}"
        print(label, "calls", len(rows), "dates", len({d for d, _ in rows}))
    print("distinct training dates", len({day for u in UNITS for day, _ in groups[u]}))
    return groups


def distances(groups, keys, by_call):
    # One reference per old unit, one target per (2019 label, date).
    # Cache mean distances. All candidate mixtures then use just these means.
    profiles = []
    for key in keys:
        days, x = zip(*groups[key])
        n = Counter(days)
        w = np.array([1.0 if by_call else 1.0 / n[d] for d in days])
        profiles.append((np.array(x), w / w.sum()))
    matrix = np.empty((len(keys), len(keys)))
    for i, (x, a) in enumerate(profiles):
        for j, (y, b) in enumerate(profiles[:i + 1]):
            matrix[i, j] = matrix[j, i] = a @ cdist(x, y) @ b
    return matrix


def compare(title, truth, scores):
    value = scores[truth]
    other = min((v, k) for k, v in scores.items() if k != truth)
    rank = 1 + sum(v < value - EPS for v in scores.values())
    ties = sum(abs(v - value) <= EPS for v in scores.values())
    margin = other[0] - value
    print(f"{title} {truth} {value:.8f} rank {rank}/{len(scores)} tied {ties}"
          f" best rival {other[1]} {other[0]:.8f} margin {margin:+.8f}")
    return margin > EPS


def score(groups, by_call=False):
    keys = list(UNITS) + sorted(k for k in groups if isinstance(k, tuple))
    matrix = distances(groups, keys, by_call)
    basis = dict(zip(keys, np.eye(len(keys))))
    single = {u: basis[u] for u in UNITS}
    pool = np.mean(list(single.values()), axis=0)
    dates = {u: [k for k in keys[len(UNITS):] if k[0] == u] for u in (*CONTROLS, JOINT)}

    def losses(test, candidates):
        weights = [len(groups[k]) if by_call else 1 for k in test]
        target = np.average([basis[k] for k in test], axis=0, weights=weights)
        return {k: -(v - target) @ matrix @ (v - target) for k, v in candidates.items()}

    def pairs(w):
        return {a + b: w * basis[a] + (1 - w) * basis[b] for a, b in PAIRS}

    joint = dates[JOINT]
    candidates = {**pairs(0.5), **single, "pool": pool}
    result = losses(joint, candidates)
    if by_call:
        return compare("call-weighted", "FU", result)

    controls = sum(compare("control", u, losses(dates[u], single)) for u in CONTROLS)
    compare("balanced pairs", "FU", {a+b: result[a+b] for a, b in PAIRS})
    primary = compare("all dates", "FU", result)
    ordered = sorted(result.items(), key=lambda p: p[1])
    print("ordered candidates", " ".join(f"{k}={v:.8f}" for k, v in ordered))
    daily, omitted = [], []
    for k in joint:
        daily.append(compare(str(k[1]), "FU", losses([k], candidates)))
        rest = [i for i in joint if i != k]
        omitted.append(compare(f"omit {k[1]}", "FU", losses(rest, candidates)))
    for w in (0.25, 0.75):
        compare(f"first member {w}", "FU", losses(joint, pairs(w)))
    return controls, primary, sum(daily), all(omitted)


def main(path):
    groups = read(path)
    later = Counter(k[0] for k in groups if isinstance(k, tuple))
    if (min(len(groups[u]) for u in UNITS) < 20 or later[JOINT] != 4
            or any(not later[u] for u in CONTROLS)):
        print("Inconclusive coverage")
        return
    controls, primary, daily, omissions = score(groups)
    by_call = score(groups, by_call=True)
    if controls < 2:
        print("Inconclusive historical discrimination")
    elif not primary:
        print("Failed aggregate recovery")
    elif daily < 3 or not omissions or not by_call:
        print("Inconclusive robustness")
    else:
        print("Candidate historical pair recovery in one event")


def coverage(path):
    """Optional post-score feasibility audit of S01. Never read its intervals."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
    ):
        raise ValueError("Expected S01 DominicaCodas.csv")
    counts = defaultdict(Counter)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for x in csv.DictReader(stream):
            if x["nClicks"] != "5" or x["Unit"] not in ("F", "U") or x["IDN"] in ("0", ""):
                continue
            day = datetime.strptime(x["Date"].replace("-", "/"), "%d/%m/%Y").date()
            counts[x["Unit"], x["IDN"]][day] += 1
    for (unit, _), rows in counts.items():
        early = [d for d in rows if d.year <= 2010]
        late = [d for d in rows if d.year == 2015]
        if early and late:
            print("S01 recurring code", unit, "first year", min(early).year,
                  "early dates/calls", len(early), sum(rows[d] for d in early),
                  "2015 dates/calls", len(late), sum(rows[d] for d in late))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
    if len(sys.argv) > 2:
        coverage(Path(sys.argv[2]))
