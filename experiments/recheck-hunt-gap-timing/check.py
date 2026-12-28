"""Independent reader, case enumerator and refit for the frozen forecast."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
from statistics import median

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import numpy as np
import pandas as pd
from scipy.linalg import solve
from scipy.special import expit


SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
EXPECTED = {
    "Azores": (261, 22), "Delaware": (7, 2), "Dominica": (160, 17),
    "Gulf of Mexico": (95, 12), "Kaikoura": (13, 3),
    "Mediterranean": (35, 4), "Norway": (112, 9),
}


def location(tag):
    yy, doy = (int(value) for value in tag[2:8].split("_"))
    if tag[:2] == "pm":
        return {10: "Azores", 13: "Kaikoura"}[yy]
    if yy < 4:
        location_by_tag_day = {1: {265: "Mediterranean"}, 3: {247: "Mediterranean",
                               249: "Mediterranean", 253: "Mediterranean",
                               **dict.fromkeys(range(196, 210), "Delaware")}}
        return location_by_tag_day.get(yy, {}).get(doy, "Gulf of Mexico")
    if yy in (5, 9, 10) or tag[:-1] in {"sw19_253", "sw19_259"}:
        return "Norway"
    if yy == 16:
        return "Norway" if doy == 131 or tag == "sw16_134a" else "Dominica"
    if yy in (14, 15, 17) or yy == 18 and doy < 200:
        return "Dominica"
    return "Azores"


def windows(t, z, index, max_depth):
    when = t[index]
    edge = when - 660
    middle = when - 360
    cutoff = when - 60
    depth = z[index]
    depths = {}
    for back in (60, 120, 180, 360, 660):
        lookup = when - back
        m = bisect_right(t, lookup, hi=index + 1) - 1
        if m < 0 or lookup > t[m] + 120:
            return None
        depths[back] = z[m]
    if depths[120] - depth >= 50 or depth < .8 * max_depth:
        return None
    left = bisect_left(t, edge, hi=index + 1)
    if t[left] > edge:
        left -= 1
    right = bisect_left(t, cutoff, hi=index + 1)
    if left < 0 or right > index:
        return None
    early = late = count = 0
    typical = []
    for pair_index in range(left, right):
        a, b = t[pair_index], t[pair_index + 1]
        dt = b - a
        if dt > 120:
            return None
        if a < edge or b > cutoff:
            continue
        if 15 <= dt <= 120:
            count += 1
            if (a + b) / 2 < middle:
                early += dt
            else:
                late += dt
        if .25 <= dt <= 2.5:
            typical.append(dt)
    if not typical:
        return None
    covariates = [
        depth, max_depth, depth / max(50, max_depth),
        depths[60] - depth, depths[120] - depth, depths[180] - depth,
        depths[660] - depths[360], depths[360] - depths[60],
        early + late, count, median(typical),
    ]
    return covariates, late - early


def enumerate_tag(tag, timeline, depth):
    separators = [0]
    for j, (previous, current) in enumerate(zip(timeline, timeline[1:]), 1):
        if current - previous > 480:
            separators.append(j)
    separators.append(len(timeline))
    spells = [(a, b) for a, b in zip(separators, separators[1:]) if b >= a + 302]
    preceding = []
    for index in range(1, len(spells) - 1):
        left, right = spells[index]
        t, z = timeline[left:right], depth[left:right]
        next_tick = 11
        peak = z[0]
        for i, (when, current_depth) in enumerate(zip(t, z)):
            peak = max(peak, current_depth)
            while t[0] + 60 * next_tick + 5 < when:
                next_tick += 1
            if when < t[0] + 60 * next_tick:
                continue
            next_tick += 1
            if i < 301 or when + 1080 > timeline[-1]:
                continue
            parts = windows(t, z, i, peak)
            if parts is None:
                continue
            covariates, cue = parts
            age = (when - t[0]) / 60
            features = [
                age, *(max(0, age - knot) for knot in range(10, 61, 10)), *covariates,
                sum(preceding) / len(preceding) if preceding else 0, int(not preceding), cue,
            ]
            yield (tag, index, when, int(t[-1] <= when + 600), features)
        preceding.append((t[-1] - t[0]) / 60)


def reconstruct(path):
    digest = sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1048576), b""):
            digest.update(chunk)
    if digest.hexdigest() != SHA:
        raise ValueError("Input digest differs")
    raw = pd.read_csv(path, sep=" ", float_precision="round_trip").dropna()
    exclusion = set(Path(__file__).with_name("exposed.txt").read_text(encoding="ascii").split())
    raw = raw[~raw["tag"].isin(exclusion)].drop_duplicates(["tag", "sss"]).sort_values(["tag", "sss"])
    overlap = defaultdict(set)
    cohort = defaultdict(Counter)
    rows = []
    for tag, frame in raw.groupby("tag", sort=True):
        site = location(tag)
        overlap[tag[2:8]].add(site)
        timeline = frame["sss"].tolist()
        depth = frame["z"].tolist()
        boundaries = np.r_[0, np.where(np.diff(timeline) > 480)[0] + 1, len(timeline)]
        retained = [(a, b) for a, b in zip(boundaries[:-1], boundaries[1:]) if b - a >= 302]
        count = 0
        for start, end in retained[1:-1]:
            for minute in range(1, int((timeline[end - 1] - timeline[start]) // 60) + 1):
                when = timeline[start] + minute * 60
                k = bisect_right(timeline, when, start, end) - 1
                if when - timeline[k] <= 30:
                    count += 1
                    break
        if count:
            cohort[site][tag[:-1]] += count
            rows.extend(enumerate_tag(tag, timeline, depth))
    obtained = {site: (sum(counts.values()), len(counts)) for site, counts in cohort.items()}
    if obtained != EXPECTED:
        raise ValueError(f"Incorrect parent cohort: {obtained}")
    return [row for row in rows if len(overlap[row[0][2:8]]) == 1]


def logistic(train, targets, w, test):
    average = np.average(train, weights=w, axis=0)
    spread = np.sqrt(np.average(np.square(train - average), weights=w, axis=0))
    scale = np.maximum(spread, 1e-9)
    design = np.c_[np.ones(len(train)), (train - average) / scale]
    coef = np.zeros(design.shape[1])
    penalty = np.diag([0] + [1] * (len(coef) - 1))
    for _ in range(80):
        p = expit(design.dot(coef))
        grad = design.T.dot(w * (p - targets)) + penalty.dot(coef)
        if np.linalg.norm(grad, ord=np.inf) < 1e-11:
            break
        hess = design.T.dot(design * (w * p * (1 - p))[:, None]) + penalty
        coef -= solve(hess, grad, assume_a="pos")
    else:
        raise ValueError("Independent refit did not converge")
    return expit(coef[0] + ((test - average) / scale).dot(coef[1:]))


def compare(rows):
    sites, dates = zip(*[(location(row[0]), row[0][2:8]) for row in rows])
    sites, dates = np.array(sites), np.array(dates)
    targets = np.array([row[3] for row in rows])
    x = np.array([row[-1] for row in rows])
    swapped = x.copy()
    swapped[:, -1] = -x[:, -1]
    p = np.zeros((len(rows), 3))
    for site in sorted(set(sites)):
        is_test = sites == site
        is_train = ~is_test
        g = Counter(dates[is_train])
        wt = np.fromiter((1.0 / g[date] for date in dates[is_train]), float)
        p[is_test, 0] = logistic(x[is_train, :-1], targets[is_train], wt, x[is_test, :-1])
        raw = logistic(x[is_train], targets[is_train], wt, np.r_[x[is_test], swapped[is_test]])
        p[is_test, 1], p[is_test, 2] = np.split(raw, 2)
    panels = {}
    for site in sorted(set(sites)):
        indices = np.flatnonzero(sites == site)
        stats = []
        for day in sorted(set(dates[indices])):
            selected = indices[dates[indices] == day]
            stats.append(np.square(p[selected] - targets[selected, None]).mean(axis=0))
        panels[site] = np.array(stats)
    loss = np.concatenate(list(panels.values())).mean(axis=0)
    rng = np.random.default_rng(20261225)
    bs = np.zeros((4000, 2))
    for panel in panels.values():
        for j, picks in enumerate(rng.integers(len(panel), size=(4000, len(panel)))):
            bs[j] += panel[picks, :2].sum(axis=0)
    return p, loss, np.quantile(100 * (1 - bs[:, 1] / bs[:, 0]), [.025, .975])


def verify_cases(path, rows, predictions):
    expected = {}
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            item = json.loads(line)
            key = tuple(item[:3])
            if key in expected:
                raise ValueError("Duplicate case in scorer packet")
            expected[key] = item[3:]
    if len(expected) != len(rows):
        raise ValueError(f"Case counts differ: {len(expected)} != {len(rows)}")
    feature_error = prediction_error = 0.0
    for row, estimates in zip(rows, predictions):
        key = row[:3]
        reference = expected.pop(key)
        if reference[0] != row[3]:
            raise ValueError("Endpoint target differs")
        feature_error = max(feature_error, np.max(np.abs(np.array(reference[1:-3]) - row[-1])))
        prediction_error = max(prediction_error, np.max(np.abs(np.array(reference[-3:]) - estimates)))
    if feature_error > 1e-9 or prediction_error > 1e-9:
        raise ValueError(f"Replay differs: features {feature_error:.3g}, predictions {prediction_error:.3g}")
    return {"max_feature_difference": float(feature_error), "max_probability_difference": float(prediction_error)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("--match-cases", type=Path)
    args = cli.parse_args()
    rows = reconstruct(args.source)
    probabilities, losses, bounds = compare(rows)
    check = verify_cases(args.match_cases, rows, probabilities) if args.match_cases else {}
    print(json.dumps({
        "issues": len(rows), "ends": sum(row[3] for row in rows),
        "losses_rival_timing_swapped": losses.tolist(),
        "gain_percent": float(100 * (1 - losses[1] / losses[0])),
        "interval": bounds.tolist(), **check,
    }, indent=2))


if __name__ == "__main__":
    main()