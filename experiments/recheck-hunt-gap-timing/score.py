"""Prospective mark-timed hunt-end replay. See plan.md."""
import argparse
from array import array
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import numpy as np


SOURCE_SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
COHORT = {
    "Azores": (261, 22), "Delaware": (7, 2), "Dominica": (160, 17),
    "Gulf of Mexico": (95, 12), "Kaikoura": (13, 3),
    "Mediterranean": (35, 4), "Norway": (112, 9),
}
KNOTS = (10, 20, 30, 40, 50, 60)


@dataclass(frozen=True)
class Issue:
    site: str
    date: str
    tag: str
    bout: int
    time: float
    target: int
    context: tuple
    cue: float


def read_tags(path):
    with path.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != SOURCE_SHA256:
            raise ValueError("clall.txt SHA-256 mismatch")
    with path.open("rb") as handle:
        if handle.readline().split() != [b'"sss"', b'"tag"', b'"z"']:
            raise ValueError("clall.txt header mismatch")
        excluded = set(Path(__file__).with_name("exposed.txt").read_bytes().split())
        tags = defaultdict(lambda: (array("d"), array("d")))
        for line in handle:
            row = line.split()
            if len(row) != 4 or any(value in (b"NA", b"NaN", b"") for value in row):
                continue
            _, timestamp, tag, depth = row
            tag = tag.strip(b'"')
            if tag in excluded:
                continue
            t, z = tags[tag]
            t.append(float(timestamp))
            z.append(float(depth))
    for tag, (t, z) in tags.items():
        t, z = np.asarray(t), np.asarray(z)
        order = np.argsort(t, kind="stable")
        t, z = t[order], z[order]
        keep = np.r_[True, np.diff(t) != 0]
        yield tag.decode(), t[keep], z[keep]


def sea(tag):
    year, day = int(tag[2:4]), int(tag[5:8])
    if tag.startswith("pm13"):
        return "Kaikoura"
    if tag.startswith("pm10"):
        return "Azores"
    if year <= 3:
        if (year, day) in {(1, 265), (3, 247), (3, 249), (3, 253)}:
            return "Mediterranean"
        return "Delaware" if year == 3 and 195 < day < 210 else "Gulf of Mexico"
    dominica_year = (year in (14, 15, 17) or year == 16 and day != 131
                     or year == 18 and day < 200)
    if tag != "sw16_134a" and dominica_year:
        return "Dominica"
    if year in (5, 9, 10, 16) or tag[:8] in ("sw19_253", "sw19_259"):
        return "Norway"
    return "Azores"


def history(t, z, k, deepest):
    """Return features or first abstention reason. The arrays end at issue."""
    issue = t[k]
    edges = issue - np.array([660, 360, 180, 120, 60])
    past = np.searchsorted(t[:k + 1], edges, side="right") - 1
    if np.any(past < 0) or np.any(edges - t[past] > 120):
        return "depth_history", None
    d660, d360, d180, d120, d60 = z[past]
    depth = z[k]
    if depth < 0.8 * deepest or d120 - depth >= 50:
        return "depth_gate", None

    left, right = edges[[0, 4]]
    i = np.searchsorted(t[:k + 1], left)
    j = np.searchsorted(t[:k + 1], right, side="right")
    # Include an interval crossing either boundary in the coverage screen only.
    support_i = i if t[i] == left else i - 1
    support_j = j if t[j - 1] == right else j + 1
    if support_i < 0 or support_j > k + 1 or np.any(np.diff(t[support_i:support_j]) > 120):
        return "gap_coverage", None
    starts, ends = t[i:j - 1], t[i + 1:j]
    gaps = ends - starts
    ordinary = gaps[(gaps >= 0.25) & (gaps <= 2.50)]
    if not ordinary.size:
        return "ordinary_pace", None
    pauses = (gaps >= 15) & (gaps <= 120)
    recent = (starts + ends) * 0.5 >= edges[1]
    old = gaps[pauses & ~recent].sum()
    new = gaps[pauses & recent].sum()
    features = (depth, deepest, depth / max(deepest, 50), d60 - depth,
                d120 - depth, d180 - depth, d660 - d360, d360 - d60,
                old + new, int(pauses.sum()), float(np.median(ordinary)))
    return "eligible", (features, float(new - old))


def issues_for_tag(tag, all_t, all_z, cohort, attrition):
    site = sea(tag)
    edges = np.r_[0, np.flatnonzero(np.diff(all_t) > 480) + 1, len(all_t)]
    retained = [(i, j) for i, j in zip(edges[:-1], edges[1:]) if j - i >= 302]
    if len(retained) < 3:
        attrition[site]["tags_without_brackets"] += 1
        return
    parent_hunts = 0
    attrition[site]["unbracketed_retained_hunts"] += 2
    earlier_lengths = []
    for n, (lo, hi) in enumerate(retained[1:-1], 1):
        t, z = all_t[lo:hi], all_z[lo:hi]
        grid = t[0] + 60 * np.arange(1, int((t[-1] - t[0]) // 60) + 1)
        seen = t[np.searchsorted(t, grid, side="right") - 1]
        if not np.any(grid - seen <= 30):
            attrition[site]["without_parent_moment"] += 1
            earlier_lengths.append((t[-1] - t[0]) / 60)
            continue
        parent_hunts += 1
        # The preceding retained cluster's last mark is over 480 s in the past.
        earlier_mean = sum(earlier_lengths) / len(earlier_lengths) if earlier_lengths else 0
        running_depth = np.maximum.accumulate(z)
        for minute in range(11, int((t[-1] - t[0]) // 60) + 1):
            tick = t[0] + minute * 60
            k = np.searchsorted(t, tick)
            counts = attrition[site]
            if k == len(t) or t[k] > tick + 5:
                counts["no_issue_click"] += 1
                continue
            counts["issue_click"] += 1
            if k < 301:
                counts["short_prefix"] += 1
                continue
            reason, features = history(t[:k + 1], z[:k + 1], k, running_depth[k])
            if features is None:
                counts[reason] += 1
                continue
            if all_t[-1] < t[k] + 1080:
                counts["followup"] += 1
                continue
            values, cue = features
            age = (t[k] - t[0]) / 60
            context = (age, *(max(age - knot, 0) for knot in KNOTS),
                       *values, earlier_mean, int(not earlier_lengths))
            counts["eligible"] += 1
            # Preserve all deployment views on the same encoded date.
            yield Issue(site, tag[2:8], tag, n, float(t[k]), int(t[-1] <= t[k] + 600), context, cue)
        earlier_lengths.append((t[-1] - t[0]) / 60)
    if parent_hunts:
        cohort[site].append((tag, parent_hunts))


def reconstruct(source):
    cohort = defaultdict(list)
    attrition = defaultdict(Counter)
    issues = []
    prefix_sites = defaultdict(set)
    for tag, t, z in read_tags(source):
        prefix_sites[tag[2:8]].add(sea(tag))
        issues.extend(issues_for_tag(tag, t, z, cohort, attrition))
    totals = {
        site: (sum(bouts for tag, bouts in items), len({tag[:-1] for tag, bouts in items}))
        for site, items in cohort.items()
    }
    if totals != COHORT:
        raise ValueError(f"Parent cohort failed: {totals}")
    conflicting = {date for date, sites in prefix_sites.items() if len(sites) > 1}
    for row in issues:
        if row.date in conflicting:
            attrition[row.site]["cross_sea_date"] += 1
    return [row for row in issues if row.date not in conflicting], attrition


def fit(train_x, y, weights, test_x):
    mean = np.average(train_x, axis=0, weights=weights)
    sd = np.sqrt(np.average((train_x - mean) ** 2, axis=0, weights=weights)).clip(1e-9)
    design = np.column_stack((np.ones(len(y)), (train_x - mean) / sd))
    b = np.zeros(design.shape[1])
    penalty = np.eye(len(b))
    penalty[0, 0] = 0
    for _ in range(60):
        p = 1 / (1 + np.exp(-(design @ b).clip(-30, 30)))
        curvature = weights * p * (1 - p)
        step = np.linalg.solve((design.T * curvature) @ design + penalty,
                               design.T @ (weights * (y - p)) - penalty @ b)
        b += step
        if np.max(np.abs(step)) < 1e-10:
            break
    else:
        raise ValueError("Ridge fit did not converge")
    logits = b[0] + ((test_x - mean) / sd) @ b[1:]
    return 1 / (1 + np.exp(-logits.clip(-30, 30))), float(b[-1])


def forecasts(rows):
    x = np.array([(*row.context, row.cue) for row in rows])
    y = np.array([row.target for row in rows], dtype=float)
    sites = np.array([row.site for row in rows])
    dates = np.array([row.date for row in rows])
    probabilities = np.empty((len(rows), 3))
    slopes = {}
    for site in sorted(set(sites)):
        test = sites == site
        train = ~test
        date_counts = Counter(dates[train])
        weights = np.array([1 / date_counts[date] for date in dates[train]])
        probabilities[test, 0], _ = fit(x[train, :-1], y[train], weights, x[test, :-1])
        actual = x[test]
        swapped = actual.copy()
        swapped[:, -1] *= -1
        combined, slopes[site] = fit(x[train], y[train], weights, np.vstack((actual, swapped)))
        probabilities[test, 1], probabilities[test, 2] = np.split(combined, 2)
    return probabilities, (probabilities - y[:, None]) ** 2, slopes


def by_date(rows, errors):
    indices = defaultdict(list)
    for i, row in enumerate(rows):
        indices[row.site, row.date].append(i)
    return {group: errors[inds].mean(axis=0) for group, inds in sorted(indices.items())}


def gain(loss):
    return float(100 * (1 - loss[1] / loss[0]))


def interval(losses):
    rng = np.random.default_rng(20261225)
    draws = np.zeros((4000, 2))
    for site in sorted({site for site, _ in losses}):
        panel = np.asarray([loss[:2] for (where, _), loss in losses.items() if where == site])
        indices = rng.integers(len(panel), size=(4000, len(panel)))
        draws += panel[indices].sum(axis=1)
    return np.quantile(
        100 * (1 - draws[:, 1] / draws[:, 0]), [.025, .975]).tolist()


def describe(rows):
    return {"dates": len({row.date for row in rows}), "tags": len({row.tag for row in rows}),
            "hunts": len({(row.tag, row.bout) for row in rows}), "issues": len(rows),
            "ends": sum(row.target for row in rows), "cue_issues": sum(row.cue != 0 for row in rows)}


def output(rows, attrition):
    probabilities, errors, slopes = forecasts(rows)
    groups = by_date(rows, errors)
    main = np.mean(list(groups.values()), axis=0)
    limits = interval(groups)
    nonzero = {(row.site, row.date) for row in rows if row.cue != 0}
    coverage = len(nonzero) >= 10 and len({site for site, _ in nonzero}) >= 4
    result = "UNRESOLVED"
    if coverage and gain(main) >= 3 and limits[0] > 0 and sum(x > 0 for x in slopes.values()) > len(slopes) / 2:
        result = "EXPLORATORY_SUPPORT"
    elif coverage and limits[1] < 3:
        result = "MATERIAL_GAIN_EXCLUDED"
    date_sizes = Counter(row.date for row in rows)
    largest = min(date_sizes, key=lambda date: (-date_sizes[date], date))
    no_largest = [row for row in rows if row.date != largest]
    first_tag = {}
    for row in sorted(rows, key=lambda row: row.tag):
        first_tag.setdefault(row.date, row.tag)
    one_tag = [row for row in rows if row.tag == first_tag[row.date]]
    sensitivity = {}
    for label, subset in (("without_largest_date", no_largest), ("one_tag_per_date", one_tag)):
        _, other_errors, _ = forecasts(subset)
        sensitivity[label] = {"gain_percent": gain(np.mean(list(by_date(subset, other_errors).values()), axis=0)),
                              **describe(subset)}
    seas = {}
    for site in sorted(slopes):
        site_loss = np.mean([loss for (where, _), loss in groups.items() if where == site], axis=0)
        seas[site] = {**describe([row for row in rows if row.site == site]), "losses": site_loss.tolist(),
                      "gain_percent": gain(site_loss), "cue_slope": slopes[site]}
    return probabilities, {
        "verdict": result, "cohort": COHORT, "scored": describe(rows),
        "nonzero_dates": len(nonzero), "nonzero_seas": len({site for site, _ in nonzero}),
        "losses_rival_timing_swapped": main.tolist(), "gain_percent": gain(main), "interval": limits,
        "largest_date_issue_count": date_sizes[largest], "sensitivity": sensitivity,
        "by_sea": seas, "attrition": {site: dict(counts) for site, counts in sorted(attrition.items())},
    }


def self_test():
    t = np.r_[np.arange(601), np.arange(625, 722)].astype(float)
    z = np.full(t.shape, 700.0)
    # The gap overlaps the 660-second window end, but closes outside it.
    crossed = history(t, z, int(np.searchsorted(t, 675)), 700)
    included = history(t, z, int(np.searchsorted(t, 690)), 700)
    assert crossed[1][1] == 0 and included[1][1] == 25
    track = np.r_[np.arange(701), np.arange(1200, 1861), np.arange(2400, 3101)].astype(float)
    rows = list(issues_for_tag("sw14_119a", track, np.full(track.shape, 700.0),
                               defaultdict(list), defaultdict(Counter)))
    assert len(rows) == 1 and rows[0].time == 1860 and rows[0].target == 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--cases", type=Path, help="private JSON lines with every forecast")
    args = parser.parse_args()
    self_test()
    rows, attrition = reconstruct(args.source)
    forecasts_, summary = output(rows, attrition)
    if args.cases:
        with args.cases.open("w", encoding="utf-8", newline="\n") as handle:
            for row, probs in zip(rows, forecasts_):
                record = [row.tag, row.bout, row.time, row.target, *row.context, row.cue, *probs.tolist()]
                handle.write(json.dumps(record) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()