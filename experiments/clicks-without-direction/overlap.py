"""T-3557 exploratory extension. Assign two overlapping trains, one per list."""

import argparse
import csv
import sys
from contextlib import nullcontext
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as sc

EXTRA = [("106a", "106b", 12898, 2), ("114a", "114b", 4286, 2), ("100a", "100b", 2751, 5)]
REFERENCE = [(*p, 1) for p in sc.PAIRS if p[0] != "078a"]
NAMES = ("A", "A-17", "A+17", "A-.25", "A+.25", "length", "direction", "flat")
PINS = {
    "three-more-pairs/three_more_pairs.py": "b8a9fe8301179e2da6b65dd65d519b0b81868f3212e15183782f48040c55d47f",
    "dive-order/clocks.txt": "cc5e4129b3241ace7216d4f4ab629faf0b425696db3bd4a939c09f98550c0f02",
}


def match(groups, clock, error):
    """Mutual first maxima in chronological order among eligible partners."""
    left, right = groups
    a, b = clock[left, :1], clock[left, -1:]
    c, d = clock[right, 0], clock[right, -1]
    overlap = np.minimum.reduce(
        [np.minimum(b, d + s) - np.maximum(a, c + s) for s in (-error, error)]
    )
    overlap[2 * overlap < np.maximum(b - a, d - c)] = -1
    j = overlap.argmax(axis=1)
    i = np.arange(len(left))
    ok = (overlap[i, j] > 0) & (overlap.argmax(axis=0)[j] == i)
    return np.column_stack((left[ok], right[j[ok]]))


def select_day(data, spec):
    _, wear, times, rows = data
    first, second, offset, error = spec
    (owner, side), native, _ = sc.select([first, second], times, rows, wear, offset, error)
    clock = native[1] + offset
    groups = [[np.flatnonzero((owner == i) & (side == s)) for i in (0, 1)] for s in (0, 1)]
    ready = np.array([min(map(len, half)) >= 20 for half in groups])
    matches = [
        match(g, clock, error) if all(map(len, g)) else np.empty((0, 2), int) for g in groups
    ]
    pairs = np.concatenate(matches)
    sc.require(len(np.unique(pairs)) == 2 * len(pairs), "Reused block")
    keep = ready[1 - side]
    usable = keep[pairs[:, 0]]
    complete = bool(ready.all() and len(pairs) >= 20 and all(map(len, matches)))
    print(
        first[:3],
        "matches early/late before calibration",
        *map(len, matches),
        "unmatched by list",
        *(np.bincount(owner) - len(pairs)),
    )
    print(
        first[:3],
        "calibration losses by list",
        *np.bincount(owner[~keep], minlength=2),
        "lost matches",
        int((~usable).sum()),
        "complete",
        complete,
    )
    if not complete:
        print("INCOMPLETE, separate results only")
    pairs = np.searchsorted(np.flatnonzero(keep), pairs[usable])
    return owner, side, native, clock, groups, pairs, keep, complete


def pace(clock, groups, pairs, side, keep):
    gaps = np.rint(np.diff(clock, axis=1) * 1_000_000)
    typical = [
        np.median(gaps[a]) - np.median(gaps[b]) if min(len(a), len(b)) >= 20 else np.nan
        for a, b in groups
    ]
    difference = np.subtract(*np.median(gaps[keep][pairs], axis=2).T)
    return difference * np.asarray(typical)[1 - side[pairs[:, 0]]]


def evaluate(data, spec, writer, votes):
    first, second, _, error = spec
    day = first[:3]
    files, wear, _, _ = data
    owner, side, native, clock, groups, pairs, keep, complete = select_day(data, spec)
    owner, side = owner[keep], side[keep]
    if not len(owner):
        return None
    grid = np.arange(-10 * error, 10 * error + 1) / 10
    per_tag = np.zeros((len(owner), 2, len(NAMES)))
    per_clock = np.zeros((len(pairs), 2, len(grid), 2))
    exchanged = np.zeros_like(per_clock)
    for i, tag in enumerate((first, second)):
        # Each sensor scores both lists. A shift of inter-tag clock affects only the other list.
        own, other = pairs[:, i], pairs[:, 1 - i]
        single = per_tag[:, i]
        stressed = per_clock[:, i]
        signals = sc.load(tag, files[tag], wear[tag], False)[1]
        sign = 1 - 2 * (owner != i).astype(int)
        for key in ("A", "length", "direction"):
            d = np.diff(signals[key], n=2, axis=0)
            v = sc.features(d, native[i], 10, sc.SHIFTS[:5] if key == "A" else sc.SHIFTS[:3])
            fits = np.stack(
                [
                    sc.fit(v[g[i]]) if min(map(len, g)) >= 20 else np.full(v.shape[2], np.nan)
                    for g in groups
                ]
            )
            weights = fits[1 - side]
            v = v[keep]
            scores = (v * weights[:, None, :]).sum(axis=2)
            if key == "A":
                vector_w = weights
                single[:, :5] += sign[:, None] * scores
            else:
                single[:, NAMES.index(key)] += sign * scores[:, 0]
            if key == "length":
                continue
            intact = (v[:, 0] * vector_w).sum(axis=1)
            if key == "direction":
                single[:, -1] += sign * intact
            if not len(other):
                continue
            other_times = native[i, keep][other]
            own_times = native[i, keep][own]
            for j in range(0, len(grid), 8):
                queries = (1 - 2 * i) * grid[j : j + 8]
                rival = sc.features(d, other_times, 10, queries)
                swapped = (rival * vector_w[other, None, :]).sum(axis=2)
                stressed[:, j : j + 8, int(key == "direction")] += intact[own, None] - swapped
                own_shifted = sc.features(d, own_times, 10, queries)
                moved = (own_shifted * vector_w[own, None, :]).sum(axis=2)
                exchanged[:, i, j : j + 8, int(key == "direction")] = moved - intact[other, None]

    single = per_tag.sum(axis=1)
    separate = per_tag[pairs].sum(axis=1)
    stressed = per_clock.sum(axis=1)
    margins = np.column_stack((single[pairs].sum(axis=1), pace(clock, groups, pairs, side, keep)))
    sc.require(np.allclose(stressed[:, 10 * error], margins[:, [0, 7]], atol=1e-10, rtol=0), day)
    sc.require(
        np.allclose(per_clock[:, :, 10 * error], separate[:, :, [0, 7]], atol=1e-10, rtol=0), day
    )
    sc.require(
        np.allclose(exchanged[:, :, 10 * error], per_clock[:, :, 10 * error], atol=1e-10, rtol=0),
        day,
    )
    if writer:
        for index, row in enumerate(single):
            writer.writerow([day, "single", index, owner[index], side[index], *row])
        for k, (i, j) in enumerate(pairs):
            writer.writerow(
                [
                    day,
                    "pair",
                    i,
                    j,
                    side[i],
                    *margins[k],
                    *stressed[k].ravel(),
                    *separate[k].ravel(),
                    *per_clock[k].ravel(),
                    *exchanged[k].ravel(),
                ]
            )
    print("single tag n A length direction flat")
    singles = []
    for i, tag in enumerate((first, second)):
        block = single[owner == i][:, [0, 5, 6, 7]]
        singles.append(sc.credit(block).mean(axis=0))
        print(tag, len(block), *sc.credit(block).sum(axis=0))
    print(day, "single mean", *np.round(np.mean(singles, axis=0), 6))
    if not len(pairs):
        print(day, "no scoreable matched pairs")
        return None
    print(day, "matched | wins losses ties | A, controls, other readings and pace")
    for name, row in zip((*NAMES, "pace"), margins.T):
        print(name, np.sum(row > 0), np.sum(row < 0), np.sum(row == 0))
    hits, clocks = sc.credit(margins), sc.credit(stressed)
    if complete:
        votes[day] = (separate, per_clock, hits, exchanged)
    a, baseline = hits[:, 0], hits[:, -1]
    misses = np.flatnonzero(a == 0) + 1
    print(
        day,
        "first A loss",
        int(misses[0]) if len(misses) else "none",
        "A wins, pace loses",
        np.sum((a == 1) & (baseline == 0)),
        "pace wins, A loses",
        np.sum((a == 0) & (baseline == 1)),
        "different tie status",
        np.sum((a == 0.5) != (baseline == 0.5)),
    )
    print(day, "grid step, A and flat wins, grid ties", np.sum(clocks == 0.5))
    counts = clocks.sum(axis=0)
    for k in range(2):
        print(("A", "flat")[k], " ".join(f"{n:g}" for n in counts[:, k]))
    values = clocks.mean(axis=0)
    gap = values[:, 0] - values[:, 1]
    line = np.r_[hits.mean(axis=0), values.min(axis=0), values.max(axis=0), gap.min(), gap.max()]
    return (day, len(pairs), line, np.mean(singles, axis=0)) if complete else None


def panel(name, results):
    full = all(r is not None for r in results)
    if not full:
        print(name, "INCONCLUSIVE. Descriptive only on complete dates. No panel decision.")
    dates, sizes, scores, singles = zip(*(r for r in results if r is not None))
    x = np.asarray(scores)
    linked = 0 if name == "extra" else 1
    merged = 0.5 * (x[linked] + np.delete(x, linked, axis=0).mean(axis=0))
    loo = (x.sum(axis=0) - x) / (len(x) - 1)
    print("\n" + name, "matched", sum(sizes), "per date", *sizes)
    print("single A length direction flat", *np.round(np.mean(singles, axis=0), 6))
    print(
        "A -17 +17 -.25 +.25 length direction flat pace minA minFlat maxA maxFlat minDiff maxDiff"
    )
    for label, row in zip(dates, x):
        print(label, *np.round(row, 6))
    avg = x.mean(axis=0)
    for k, v in (
        ("mean", avg),
        ("omit low", loo.min(axis=0)),
        ("omit high", loo.max(axis=0)),
        ("linked", merged),
    ):
        print(k, *np.round(v, 6))
    for col in (0, 9):
        diffs = np.array(
            [x[:, col] - x[:, a:b].mean(axis=1) for a, b in ((1, 3), (3, 5), (8, 9))]
        ).T
        leave = (diffs.sum(axis=0) - diffs) / (len(x) - 1)
        passes = (
            avg[col] >= 0.65
            and (x[:, col] > 0.50).all()
            and (diffs.mean(axis=0) >= [0.10, 0.10, 0.05]).all()
        )
        print(
            ("central" if col == 0 else "worst"),
            "gains over 17, .25, pace",
            *np.round(diffs.mean(axis=0), 6),
            "pass",
            bool(passes) if full else "NA",
        )
        print("omit low", *np.round(leave.min(axis=0), 6), "high", *np.round(leave.max(axis=0), 6))
    drop = loo[:, 0] - loo[:, 7]
    print(
        "intact minus flat, omissions low/high, mean worst at same clock",
        *np.round([avg[0] - avg[7], min(drop), max(drop), avg[13]], 6),
        "pass",
        bool(avg[0] - avg[7] >= 0.01 and min(drop) > 0 and avg[13] > 0) if full else "NA",
    )


def separate_choices(name, votes):
    """A positive vote prefers the tag's own train. Count who actually agrees."""
    print(
        "\n" + name,
        "nominal | right swap same tie first-same joint-credit-on-same pace-credit-on-divided",
    )
    means = {}
    for day, (individual, grid, hits, exchanged) in votes.items():
        for j, key in enumerate(NAMES):
            x = individual[:, :, j]
            right, swap = (x > 0).all(axis=1), (x < 0).all(axis=1)
            tie = (x == 0).any(axis=1)
            same = ~(right | swap | tie)
            first = np.flatnonzero(same) + 1
            print(
                day,
                key,
                sum(right),
                sum(swap),
                sum(same),
                sum(tie),
                first[0] if first.size else "-",
                hits[same, j].sum(),
                hits[right | swap, -1].sum(),
            )
            means.setdefault(key, []).append(vote_rates(right, swap, hits[:, -1]))
        for j, reading in enumerate(("A", "flat")):
            x, y = grid[:, :, :, j], exchanged[:, :, :, j]
            both = division(x, y)
            sc.require(np.array_equal(division(-y, -x), -both), day)
            half = x.shape[2] // 2
            counts = []
            for radius in range(half + 1):
                part = slice(half - radius, half + radius + 1)
                chosen = division(x[:, :, part], y[:, :, part])
                counts.append(f"{sum(chosen > 0)}/{sum(chosen < 0)}")
            print(day, reading, "either origin right/wrong for radii 0 to E by 0.1 s", *counts)
            for mode, choice in (
                ("stable", division(x)),
                ("swapped-clock", division(y)),
                ("either-origin", both),
            ):
                key = reading + "-" + mode
                right, swap = choice > 0, choice < 0
                print(
                    day,
                    key,
                    "right swap abstain pace-credit",
                    sum(right),
                    sum(swap),
                    sum(choice == 0),
                    hits[right | swap, -1].sum(),
                )
                means.setdefault(key, []).append(vote_rates(right, swap, hits[:, -1]))
    print(name, "complete dates only | coverage accuracy pace minimum coverage")
    for key, rows in means.items():
        coverage, accuracy, pace_score = np.mean(rows, axis=0)
        floor = min(x[0] for x in rows)
        print(key, *np.round([coverage, accuracy, pace_score, floor], 6))


def division(*margins):
    x = np.concatenate(margins, axis=2)
    sc.require(np.isfinite(x).all(), "Missing clock comparison")
    return np.where(x.min(axis=(1, 2)) > 0, 1, np.where(x.max(axis=(1, 2)) < 0, -1, 0))


def vote_rates(right, swap, pace_credit):
    decided = right | swap
    if not decided.any():
        return (0.0, np.nan, np.nan)
    return decided.mean(), right[decided].mean(), pace_credit[decided].mean()


def main():
    # A stable division both ways, a disagreement, a tie and a changing preference.
    test = np.ones((5, 2, 3))
    test[1] *= -1
    test[2, 0] *= -1
    test[3, 1, 1] = 0
    test[4, 0, 2] = -1
    sc.require(np.array_equal(division(test, test), [1, -1, 0, 0, 0]), "Division control")
    sc.require(not division(test, -test).any(), "Conflicting labels")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--cases", type=Path, help="new local CSV outside the repository")
    args = parser.parse_args()
    for path, digest in PINS.items():
        sc.verify(sc.HERE.parent / path, digest, True)
    data = sc.inputs(args.table, args.folder)
    if args.cases:
        sc.require(
            not args.cases.resolve().is_relative_to(sc.HERE.parents[1]), "Use an external path"
        )
    with args.cases.open("x", newline="") if args.cases else nullcontext() as f:
        writer = csv.writer(f) if f else None
        separate = {}
        for name, specs in (("extra", EXTRA), ("reference", REFERENCE)):
            print("\n" + name, "grid wins from -E to +E by 0.1 s in each row")
            separate[name] = {}
            panel(name, [evaluate(data, spec, writer, separate[name]) for spec in specs])
        for name, votes in separate.items():
            separate_choices(name, votes)


if __name__ == "__main__":
    main()
