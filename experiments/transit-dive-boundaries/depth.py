"""Within-dive depth comparison for #3146. See the dated addition to plan.md."""

import math
import sys
from collections import defaultdict
from itertools import pairwise
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def cells(t, z, edges, start_only=False):
    """Return seconds and long seconds per cell for one leg, without bridging exclusions."""
    dt = np.diff(t)
    valid = (dt > 0) & (np.maximum(z[:-1], z[1:]) <= 0.75 * z.max())
    a, b = z[:-1][valid], z[1:][valid]
    dt = dt[valid]
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    parts = np.zeros((len(dt), len(edges) - 1))
    level = np.ones(len(dt), dtype=bool) if start_only else lo == hi
    parts[level, np.searchsorted(edges, a[level], side="right") - 1] = dt[level]
    if not level.all():
        left, right = lo[~level, None], hi[~level, None]
        overlap = np.minimum(right, edges[1:]) - np.maximum(left, edges[:-1])
        parts[~level] = np.maximum(0, overlap) / (right - left) * dt[~level, None]
    return np.array([parts.sum(axis=0), parts[dt > 2.5].sum(axis=0)])


def match(down, up):
    """Return shared seconds and matched fractions, or None below the exposure floor."""
    weight = np.minimum(down[0], up[0])
    keep = weight > 0
    seconds = weight.sum()
    if seconds < 60:
        return None
    rates = [np.average(x[1, keep] / x[0, keep], weights=weight[keep]) for x in (down, up)]
    return np.array([seconds, *rates])


def recount(t, z):
    """Split each interval at crossed grid lines independently of the array calculation."""
    peak = int(z.argmax())
    limit = 0.75 * max(z)
    legs = []
    for a, b in ((0, peak), (peak, len(t) - 1)):
        times = defaultdict(lambda: [0.0, 0.0])
        for i in range(a, b):
            dt = float(t[i + 1] - t[i])
            lo, hi = sorted((float(z[i]), float(z[i + 1])))
            if hi > limit or dt <= 0:
                continue
            if lo == hi:
                times[math.floor(lo / 50)][int(dt > 2.5)] += dt
                continue
            cuts = range(50 * (math.floor(lo / 50) + 1), math.ceil(hi), 50)
            for x, y in pairwise([lo, *cuts, hi]):
                times[math.floor(x / 50)][int(dt > 2.5)] += dt * (y - x) / (hi - lo)
        legs.append(times)
    d, u = legs
    shared = {k: min(sum(d[k]), sum(u[k])) for k in d.keys() & u.keys()}
    seconds = sum(shared.values())
    if seconds < 60:
        return None
    return [
        seconds,
        *(sum(v * leg[k][1] / sum(leg[k]) for k, v in shared.items()) / seconds for leg in legs),
    ]


def compare(t, z, offset=0, start_only=False):
    peak = z.argmax()
    start = math.floor((z.min() - offset) / 50) * 50 + offset
    edges = np.arange(start, z.max() + 51, 50)
    return match(
        cells(t[: peak + 1], z[: peak + 1], edges, start_only),
        cells(t[peak:], z[peak:], edges, start_only),
    )


def summarize(name, records, groups):
    by_tag = defaultdict(list)
    rejected = defaultdict(list)
    for tag, baseline, matched in records:
        if matched is None:
            rejected[tag].append(baseline)
        else:
            by_tag[tag].append([*baseline, *matched])
    excluded = [np.mean(rows, axis=0) for rows in rejected.values()]
    print(name, "excluded dives, tags", sum(map(len, rejected.values())), len(rejected))
    if excluded:
        d, u = np.mean(excluded, axis=0)
        print("Excluded contrast (pp)", 100 * (u - d))
    if not by_tag:
        print("No support")
        return
    all_rows = np.vstack(list(by_tag.values()))
    means = {k: np.mean(v, axis=0) for k, v in by_tag.items()}
    down, up, _, d, u = np.mean(list(means.values()), axis=0)
    diff = all_rows[:, 4] - all_rows[:, 3]
    print(
        "Retained dives, tags, shared seconds",
        len(diff),
        len(means),
        round(all_rows[:, 2].sum(), 3),
    )
    print(
        "Positive, tied, negative",
        int((diff > 0).sum()),
        int((diff == 0).sum()),
        int((diff < 0).sum()),
    )
    print("Unmatched down, up, difference (pp)", 100 * np.array([down, up, up - down]))
    print("Matched down, up, difference (pp)", 100 * np.array([d, u, u - d]))
    supported = [(a, b, [k for k in tags if k in means]) for a, b, tags in groups]
    supported = [g for g in supported if g[2]]
    print(
        "UTC groups",
        len(supported),
        "lost tags",
        sorted({k for _, _, tags in groups for k in tags} - means.keys()),
    )
    if name == "primary":
        paired = {}
        for tag, (a, b, _, x, y) in means.items():
            paired[tag] = (b - a, y - x, (y - x) - (b - a))
        score.report_groups(supported, paired, "Unmatched, matched", "Matched depth")


def main(click_path, archive_path):
    np.set_printoptions(precision=7, suppress=True)
    data = score.tables(archive_path)
    ranges, samples = {}, {"primary": [], "offset": [], "start": []}
    max_error = 0.0
    for tag, records in score.clicks(click_path, data):
        dives, minutes = data[tag]
        dives = dives[dives[:, 0].argsort()]
        if score.screen(tag, records, dives, minutes):
            continue
        if not len(score.evaluate(records, score.windows(records[:, 0]))[0]):
            continue
        for a, b in score.windows(records[:, 0], dives):
            t, z = records[a:b].T
            legs = score.segment(t, z)
            if isinstance(legs, str):
                continue
            ranges[tag] = (dives[:, 2].min() // 86400, dives[:, 3].max() // 86400)
            dt = np.diff(t)
            raw = [dt[ix].sum() / span for span, ix in legs]
            primary = compare(t, z)
            check = recount(t, z)
            if (primary is None) != (check is None):
                raise ValueError(f"Different eligibility on {tag}")
            if primary is not None:
                np.testing.assert_allclose(primary, check, rtol=0, atol=1e-8)
                max_error = max(max_error, float(np.max(abs(primary - check))))
            samples["primary"].append((tag, raw, primary))
            samples["offset"].append((tag, raw, compare(t, z, offset=25)))
            samples["start"].append((tag, raw, compare(t, z, start_only=True)))
    if len(samples["primary"]) != 437 or len(ranges) != 32:
        raise ValueError("Archive cohort changed")
    groups = score.date_groups(ranges)
    print("Recount: 437 eligibility checks, max absolute error", max_error)
    for name, rows in samples.items():
        summarize(name, rows, groups)


if __name__ == "__main__":
    main(*sys.argv[1:])
