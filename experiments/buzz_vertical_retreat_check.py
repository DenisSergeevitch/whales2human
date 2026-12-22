"""Recount T-1010 from caller minutes, then refit by gradient descent."""

import argparse
import csv
import itertools
import math
import runpy
from bisect import bisect_left
from collections import Counter
from pathlib import Path

import numpy as np


def windows(tags, groups):
    """Join explicitly by clock slots, starting at each caller minute."""
    for group, tags_in_group in groups.items():
        for caller, recipient in itertools.permutations(tags_in_group, 2):
            clocks = [minute.tick for minute in tags[recipient]]
            a = {minute.tick: minute for minute in tags[caller]}
            b = {minute.tick: minute for minute in tags[recipient]}
            for start, cue in a.items():
                t = bisect_left(clocks, start + 900)
                for decision in clocks[t:bisect_left(clocks, start + 1500)]:
                    try:
                        aa = [a[start + offset] for offset in (-1800, -1200, -600, 0, 600)]
                        bb = [b[decision + offset] for offset in (-1800, -1200, -600, 0, 600)]
                    except KeyError:
                        continue
                    if not all(row.baseline for row in aa[:4] + bb[:4]):
                        continue
                    am, bm = [m.mark for m in aa[:4]], [m.mark for m in bb[:3]]
                    az, bz = [m.depth for m in aa], [m.depth for m in bb]
                    if not all(map(math.isfinite, am + bm + az + bz)):
                        continue
                    gap = bz[3] - az[4]
                    if abs(gap) < 20 or abs(gap) > 200 or min(az[4], bz[3]) < 20:
                        continue
                    sign = int(math.copysign(1, gap))
                    approach = sign * (az[4] - az[3])
                    prior = sign * (bz[3] - bz[2])
                    if approach < 10 or prior > 5 or sign * (bz[3] - bz[1]) > 10:
                        continue
                    lag = (decision - start - 600) / 10
                    retreat = sign * (bz[4] - bz[3])
                    features = [bz[3], az[4], sign, abs(gap), lag]
                    for z, marks in ((bz[:4], bm), (az[1:], am[:3])):
                        features.extend((sign * (z[3] - z[2]), sign * (z[3] - z[0]),
                                         math.fsum(abs(z[i+1] - z[i]) for i in range(3)),
                                         marks[2], math.fsum(marks)))
                    key = (group, caller, recipient, cue.row, bb[3].row)
                    yield key, features, (int(cue.mark), int(retreat >= 10)), (
                        bb[4].row, decision, lag, sign, abs(gap), approach, prior, retreat)


def probabilities(train, weight, outcomes, test):
    mean = np.average(train, weights=weight, axis=0)
    std = np.sqrt(np.average((train - mean) ** 2, weights=weight, axis=0))
    std[np.min(train, axis=0) == np.max(train, axis=0)] = 1
    design = np.c_[np.ones(len(train)), (train - mean) / std]
    query = np.c_[np.ones(len(test)), (test - mean) / std]
    weight = weight / weight.sum()
    curvature = np.linalg.norm(design * np.sqrt(weight[:, None]), ord=2) ** 2 / 4 + .02
    coef = np.zeros((design.shape[1], 2))
    penalty = np.full((design.shape[1], 1), .02)
    penalty[0] = 0
    for _ in range(20000):
        prediction = 1 / (1 + np.exp(-design @ coef))
        gradient = design.T @ ((prediction - outcomes) * weight[:, None]) + penalty * coef
        if np.max(np.abs(gradient)) < 1e-11:
            return 1 / (1 + np.exp(-query @ coef))
        coef -= gradient / curvature
    raise ValueError("Reference gradient descent did not converge")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    source = runpy.run_path(str(Path(__file__).with_name("buzz_vertical_retreat.py")))
    train = list(windows(source["load_tags"](args.inputs, False), source["EARLY"]))
    test = list(windows(source["load_tags"](args.inputs, True), source["LATE"]))
    with args.cases.open(newline="") as file:
        rows = list(csv.DictReader(file))
    lookup = {(r["group"], r["caller"], r["recipient"], int(r["cue_row"]),
               int(r["decision_row"])): r for r in rows}
    if len(lookup) != len(rows) or len(lookup) != len(test):
        raise ValueError("The case count or uniqueness differs")
    group_sizes = Counter(key[0] for key, *_ in train)
    weight = np.asarray([1 / group_sizes[key[0]] for key, *_ in train])
    predictions = probabilities(np.asarray([x for _, x, _, _ in train]), weight,
                                 np.asarray([y for _, _, y, _ in train]),
                                 np.asarray([x for _, x, _, _ in test]))
    losses, max_diff = {}, 0.0
    for (key, _, (mark, outcome), locators), (q, p) in zip(test, predictions):
        r = lookup.pop(key)
        if (mark, outcome) != (int(r["mark"]), int(r["retreat"])):
            raise ValueError(f"Cue or outcome differs at {key}")
        fields = ("followup_row", "tick", "lag_s", "side", "gap_m", "a_approach_m",
                  "b_prior_m", "b_retreat_m")
        if max(abs(x - float(r[f])) for x, f in zip(locators, fields)) > 1e-8:
            raise ValueError(f"Depth or time differs at {key}")
        odds = p / (1 - p) * 1.5 ** (mark - q)
        updated = odds / (1 + odds)
        max_diff = max(max_diff, abs(q - float(r["q"])), abs(p - float(r["p"])),
                       abs(updated - float(r["updated_p"])))
        before = -math.log(p if outcome else 1 - p)
        after = -math.log(updated if outcome else 1 - updated)
        losses.setdefault(key[0], []).append((before, after))
    if lookup or max_diff > 1e-8:
        raise ValueError(f"Case or probability mismatch: max delta {max_diff:g}")
    baseline, updated = np.mean([np.mean(group, axis=0) for group in losses.values()], axis=0)
    print(f"Verified {len(train)} training and {len(test)} test windows, "
          f"max probability difference {max_diff:.3g}")
    print(f"Equal-deployment log loss {baseline:.9f} -> {updated:.9f}")


if __name__ == "__main__":
    main()
