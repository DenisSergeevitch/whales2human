"""Forecast the availability of the next S429C width from original histories."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path

for setting in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[setting] = "1"
import numpy as np


DIGEST = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
PAIRS = (
    ("140429", "sw14_119", "ab", 1870.17),
    ("150302", "sw15_061", "bc", 3833.84),
    ("150319", "sw15_078", "ab", 1224.22),
    ("150319", "sw15_078", "ac", 2466.84),
    ("150319", "sw15_078", "cd", 586.55),
    ("150331+150401", "sw15_090", "ab", 1449.72),
    ("150331+150401", "sw15_091", "ab", 2011.47),
    ("180520", "sw18_140", "ab", 2093.46),
    ("190829", "sw19_241", "ab", 4230.11),
    ("210803", "sw21_215", "ab", 13570.05),
)
REASONS = ("available", "few_marks", "nonfinite_depth", "few_gaps")


def source(path):
    with path.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != DIGEST:
            raise ValueError("Expected the pinned S429C file")
    records = {(prefix + role).encode(): {} for _, prefix, pair, _ in PAIRS for role in pair}
    with path.open("rb") as file:
        next(file)
        for line in file:
            _, stamp, name, depth = line.split()
            tag = name.strip(b'"')
            if tag in records:
                records[tag].setdefault(float(stamp), np.nan if depth == b"NA" else float(depth))
    return {tag.decode(): np.array(sorted(points.items())) for tag, points in records.items()}


def has_space(times, other):
    index = other.searchsorted(times)
    padded = np.r_[-np.inf, other, np.inf]
    return (times - padded[index] > 0.15) & (padded[index + 1] - times > 0.15)


def segment(track, start, stop):
    left, right = track[:, 0].searchsorted([start, stop])
    return track[left:right]


def qualified(dt):
    return (dt >= 0.25) & (dt <= 2.50)


def flags(points):
    return (len(points) < 8, not np.isfinite(points[:, 1]).all(),
            qualified(np.diff(points[:, 0])).sum() < 6)


def reason(points):
    for i, failure in enumerate(flags(points), 1):
        if failure:
            return i
    return 0


def history(track, start, stop):
    points = segment(track, start, stop)
    if reason(points):
        return None
    times, depths = points.T
    gaps = np.diff(times)
    okay = qualified(gaps)
    low, mid, high = np.percentile(np.log(gaps[okay]), (25, 50, 75))
    base = [high - low, mid, np.median(depths), (depths[-1] - depths[0]) /
            (times[-1] - times[0]), len(points), okay.sum(), stop - times[-1]]
    return base, [okay.mean(), (gaps < .25).sum(), (gaps > 2.50).sum(),
                  times[0] - start, (times >= stop - 10).sum()]


def past(track, origin, k):
    start, stop = origin + 30 * k, origin + 30 * (k + 1)
    current = history(track, start, stop)
    if current is None:
        return None
    previous_start = origin + 30 * (k - 1)
    previous_points = segment(track, previous_start, start)
    previous = history(track, previous_start, start)
    basic, continuity = current
    return basic, [*continuity, *flags(previous_points)], np.nan if previous is None else previous[0][0]


def pair_rows(left, right, group, name):
    tracks = (left, right)
    clocks = (left[:, 0], right[:, 0])
    first = [clock[has_space(clock, other)][0] for clock, other in
             (clocks, clocks[::-1])]
    origin = max(first)
    k_max = int((min(clock[-1] for clock in clocks) - origin) // 30)
    for k in range(k_max + 1):
        histories = [past(track, origin, k) for track in tracks]
        if any(item is None for item in histories):
            continue
        t = origin + 30 * (k + 1)
        release = t + .15
        stop = origin + 30 * (k + 2)
        for i, clock in enumerate(clocks):
            other = clocks[1 - i]
            prefix = other[:other.searchsorted(release)]
            start_mark = np.array([first[i]])
            local_prefix = clock[:clock.searchsorted(release)]
            candidates = local_prefix[:local_prefix.searchsorted(first[i], side="right")]
            if not len(candidates) or candidates[-1] != first[i]:
                raise AssertionError("Grid origin requires unreleased marks")
            for observed in (prefix, np.r_[prefix, release]):
                if not np.array_equal(candidates[has_space(candidates, observed)], start_mark):
                    raise AssertionError("Grid origin changed at release")
        for b in (0, 1):
            a = 1 - b
            a_current, a_controls, a_older = histories[a]
            b_current, b_controls, _ = histories[b]
            target = segment(tracks[b], release, stop)
            kind = reason(target)
            original = b_current + a_current[1:]
            continuity = b_controls + a_controls
            key = f"{name[:-2]}{name[-2+a]}>{name[:-2]}{name[-2+b]} k={k}"
            yield (group, key, kind, not len(target), clocks[b][-1] < stop,
                   original, continuity, a_current[0], a_older)


def build(records):
    rows = []
    for group, prefix, pair, shift in PAIRS:
        left, right = [records[prefix + role] for role in pair]
        if prefix == "sw15_078" and pair == "ac":
            right = right[right[:, 0] < 16346.25]
        if prefix == "sw15_078" and pair == "cd":
            left = left[left[:, 0] > 16346.25]
        rows.extend(pair_rows(left, right + [shift, 0], group, prefix + pair))
    return rows


def probabilities(x, y, train, test):
    fit_y = y[train]
    if fit_y.min() == fit_y.max():
        return np.full(test.sum(), fit_y[0]), 0.
    center = x[train].mean(0)
    scale = x[train].std(0)
    x = (x - center) / np.where(scale > 1e-12, scale, 1.)
    design = np.column_stack((np.ones(train.sum()), x[train]))
    cost = np.ones(design.shape[1])
    cost[0] = 0
    beta = np.zeros(design.shape[1])
    mean = fit_y.mean()
    beta[0] = np.log(mean / (1 - mean))

    def loss(coef):
        eta = design @ coef
        return np.logaddexp(0, (1 - 2 * fit_y) * eta).sum() + .5 * (cost * coef**2).sum()

    for _ in range(80):
        eta = design @ beta
        p = np.exp(-np.logaddexp(0, -eta))
        gradient = design.T @ (p - fit_y) + cost * beta
        if np.max(np.abs(gradient)) < 1e-8:
            break
        hessian = design.T @ ((p * (1 - p))[:, None] * design) + np.diag(cost)
        move = np.linalg.solve(hessian, gradient)
        old_loss = loss(beta)
        for power in range(45):
            candidate = beta - (2. ** -power) * move
            if loss(candidate) <= old_loss:
                beta = candidate
                break
        else:
            raise ArithmeticError("Logistic line search failed")
    else:
        raise ArithmeticError("Logistic fit did not converge")
    return np.exp(-np.logaddexp(0, -(beta[0] + x[test] @ beta[1:]))), float(beta[-1])


def held_predictions(design, target, groups, selected, omitted=None):
    scores = np.full((len(target), len(design)), np.nan)
    coefficients = {}
    for group in sorted(set(groups[selected])):
        if group == omitted:
            continue
        test = selected & (groups == group)
        train = selected & (groups != group) & (groups != omitted)
        coefficients[group] = []
        for i, x in enumerate(design):
            scores[test, i], weight = probabilities(x, target, train, test)
            coefficients[group].append(weight)
    return scores, coefficients


def compare(design, y, groups, selected, omitted=None):
    pred, weights = held_predictions(design, y, groups, selected, omitted)
    by_group = {}
    for group in weights:
        keep = selected & (groups == group)
        loss = ((y[keep, None] - pred[keep]) ** 2).mean(axis=0)
        by_group[group] = {"brier": loss.tolist(), "gain_pct": (100 * (1 - loss[1:] / loss[0])).tolist(),
                           "missing": int(y[keep].sum()), "available": int((1 - y[keep]).sum()),
                           "width_slope": weights[group][1:]}
    mean = np.mean([entry["brier"] for entry in by_group.values()], axis=0)
    return pred, {"brier": mean.tolist(), "gain_pct": (100 * (1 - mean[1:] / mean[0])).tolist(),
                  "groups": by_group}


def reasons(rows, groups, kind, y, scores):
    differences = (y - scores[:, 0]) ** 2 - (y - scores[:, 1]) ** 2
    out = {}
    for i, label in enumerate(REASONS):
        condition = kind == i
        group_summary = {}
        for group in sorted(set(groups)):
            member = groups == group
            selected = condition & member
            count = int(selected.sum())
            group_summary[group] = {"count": count, "contribution": differences[selected].sum() / member.sum(),
                                    "mean_risk": scores[selected].mean(0).tolist() if count else None,
                                    "zero_marks": int(sum(row[3] for row, include in zip(rows, selected) if include)),
                                    "ends": int(sum(row[4] for row, include in zip(rows, selected) if include))}
        out[label] = {"count": int(condition.sum()),
                      "contribution": float(np.mean([entry["contribution"] for entry in group_summary.values()])),
                      "mean_risk": scores[condition].mean(0).tolist() if condition.any() else None,
                      "zero_marks": sum(entry["zero_marks"] for entry in group_summary.values()),
                      "ends": sum(entry["ends"] for entry in group_summary.values()),
                      "groups": group_summary}
    return out


def self_test():
    track = np.array([(i * .5, 100.) for i in range(125)])
    original = past(track, 0., 1)
    removed = track[track[:, 0] < 60.15]
    altered = np.vstack((removed, [[60.15, 100.], [60.25, 100.]]))
    if past(removed, 0., 1) != original or past(altered, 0., 1) != original:
        raise AssertionError("Future edits changed a release history")
    if reason(segment(track, 60.15, 90.)) != 1:
        raise AssertionError("Expected fewer than eight marks")
    synthetic_target = np.array([(61. + i * .5, 100.) for i in range(8)])
    if reason(synthetic_target) != 0:
        raise AssertionError("Expected an available synthetic target")
    synthetic_target[-1, 1] = np.nan
    if reason(synthetic_target) != 2:
        raise AssertionError("Expected missing depth at fixed release")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--local-releases", type=Path)
    args = parser.parse_args()
    self_test()
    rows = build(source(args.source))
    groups = np.array([row[0] for row in rows])
    kind = np.array([row[2] for row in rows])
    y = (kind != 0).astype(float)
    if len(rows) != 7990 or (kind == 0).sum() != 7802:
        raise ValueError(f"Published release reconciliation failed: {len(rows)} / {(kind == 0).sum()}")
    base = np.array([row[5] for row in rows])
    strong = np.column_stack((base, [row[6] for row in rows]))
    latest, older = np.array([[row[7], row[8]] for row in rows]).T
    chosen = np.ones(len(rows), dtype=bool)
    models = (strong, np.column_stack((strong, latest)))
    pred, result = compare(models, y, groups, chosen)
    result["benchmark"] = compare((base, np.column_stack((base, latest))), y, groups, chosen)[1]
    result["issued"] = len(rows)
    result["missing"] = int(y.sum())
    result["reasons"] = reasons(rows, groups, kind, y, pred)
    result["omissions_pct"] = {group: compare(models, y, groups, chosen, group)[1]["gain_pct"][0]
                               for group in result["groups"]}
    losses = (y[:, None] - pred) ** 2
    difference = losses[:, 0] - losses[:, 1]
    result["wins_ties_losses"] = [int((difference > 0).sum()), int((difference == 0).sum()),
                                 int((difference < 0).sum())]
    result["support"] = all(info["missing"] >= 5 and info["available"] >= 10
                            for info in result["groups"].values())
    result["passes"] = bool(result["support"] and result["gain_pct"][0] >= .5
                            and sum(info["width_slope"][0] > 0 for info in result["groups"].values()) >= 5
                            and sum(info["gain_pct"][0] > 0 for info in result["groups"].values()) >= 5
                            and min(result["omissions_pct"].values()) > 0)
    same = np.isfinite(older)
    timing_models = (strong, np.column_stack((strong, older)), models[1],
                     np.column_stack((strong, older, latest)))
    _, result["timing"] = compare(timing_models, y, groups, same)
    timing_brier = result["timing"]["brier"]
    result["timing"]["latest_beyond_older_pct"] = 100 * (1 - timing_brier[3] / timing_brier[1])
    result["timing"]["support"] = all(info["missing"] >= 5 for info in result["timing"]["groups"].values())
    if args.local_releases:
        with args.local_releases.open("x", encoding="utf-8", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(("group", "release", "outcome", "zero_marks", "ends", "baseline_risk",
                             "augmented_risk", "brier_saved"))
            for row, probabilities_, delta in zip(rows, pred, difference):
                writer.writerow((*row[:2], REASONS[row[2]], *row[3:5], *probabilities_, delta))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
