"""Recompute T-2389's scores after screening the disputed test matches."""
from collections import Counter, defaultdict

import numpy as np

from score import GROUPS, audit, rows, support


def measurements(group, station, prefix):
    result = {}
    for row in rows(f"experiments/aeon/{prefix}pace.csv"):
        if row["station_day"][:-8] == station:
            pace = np.log(float(row["pace"]))
            level = float(row["snr"] or "nan") + float(row["noise"] or "nan")
            result[group, row["recording"], row["whale"]] = pace, level
    return result


def closest_disputed(flagged):
    disputed = defaultdict(list)
    for company, lone in flagged:
        disputed[lone, company.recording].append(company)
    kept = set()
    for (lone, _), candidates in disputed.items():
        # Peak spacings are reported to 0.001 ms. Compare integer differences
        # so equal reported gaps are treated as ties.
        gaps = [round(1000 * abs(company.peak - lone.peak)) for company in candidates]
        closest = min(gaps)
        if gaps.count(closest) == 1:
            kept.add((candidates[gaps.index(closest)], lone))
    return kept


def summarize(label, edges, values):
    _, _, appearances, _, weeks = support(edges)
    print(f"{label}: {len(edges)} pairs, {appearances} appearances, {weeks} recorder-weeks")
    counts = Counter(company for company, _ in edges)
    ordered = sorted(edges, key=lambda edge: tuple((t.group, t.recording, t.whale) for t in edge))
    differences = np.array([
        np.subtract(values[company.group, company.recording, company.whale],
                    values[lone.group, lone.recording, lone.whale])
        for company, lone in ordered
    ])
    if not np.isfinite(differences).all():
        raise ValueError("a comparison is missing pace or level")
    weights = np.array([1 / counts[company] for company, _ in ordered])
    # Match the parent's lexical ordering of group/week strings before sampling.
    week = [f"{company.group} {company.week[1]}" for company, _ in ordered]
    groups = np.unique(week, return_inverse=True)[1]
    totals = np.bincount(groups, weights)
    draw = np.random.default_rng(0).integers(weeks, size=(4000, weeks))
    for column, name, unit in ((0, "log click interval", "log units"), (1, "received level", "dB")):
        sums = np.bincount(groups, weights * differences[:, column])
        estimate = sums.sum() / totals.sum()
        low, high = np.percentile(sums[draw].sum(1) / totals[draw].sum(1), [2.5, 97.5])
        print(f"  {name}: {estimate:+.3f} ({low:+.3f} to {high:+.3f}) {unit}")


def main():
    original = set()
    flagged = set()
    values = {}
    for group, station, prefix in GROUPS:
        if group == "2022":
            continue
        edges, disputed, *_ = audit(group, station, prefix)
        original.update(edges)
        flagged.update(disputed)
        values.update(measurements(group, station, prefix))
    retained = original - flagged
    summarize("Original", original, values)
    summarize("Drop all disputed matches", retained, values)
    summarize("Keep only closest disputed match per case",
              retained | closest_disputed(flagged), values)


if __name__ == "__main__":
    main()
