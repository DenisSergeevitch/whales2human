"""T-2648 follow-up. Direct swaps between matched search trains. See plan.md."""
import argparse
import sys
from itertools import product
from pathlib import Path

import numpy as np
from scipy.stats import t as student_t

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "click-imprint"))
import order
from score import template, vector

ANCHORS = [0, 16, 32, 47]
INNER = np.setdiff1d(np.arange(48), ANCHORS)


def match(late):
    """Greedy, chronological and blind to both sensors."""
    duration = np.diff(late[:, ANCHORS], axis=1)
    total = late[:, -1] - late[:, 0]
    used = np.zeros(len(late), bool)
    pairs = []
    for i, row in enumerate(late):
        if used[i]:
            continue
        candidates = np.flatnonzero(~used & (late[:, 0] - row[-1] >= 36))
        if not len(candidates):
            continue
        a, b = duration[candidates], duration[i]
        worst = (np.maximum(a, b) / np.minimum(a, b)).max(axis=1)
        x, y = total[candidates], total[i]
        allowed = (worst <= 1.10) & (np.maximum(x, y) / np.minimum(x, y) <= 1.05)
        if allowed.any():
            j = candidates[np.argmin(np.where(allowed, worst, np.inf))]
            used[[i, j]] = True
            pairs.append((i, j))
    return np.asarray(pairs, dtype=int).reshape(-1, 2)


def swap(trains, anchors):
    """The two rows of each pair exchange their internal timing in both directions."""
    other = trains[:, ::-1]
    result = trains.copy()
    for a, b in zip(anchors, anchors[1:]):
        span = other[..., b] - other[..., a]
        scale = (trains[..., b] - trains[..., a]) / span
        rel = other[..., a+1:b] - other[..., a, None]
        result[..., a+1:b] = trains[..., a, None] + rel * scale[..., None]
    assert np.all(np.diff(result, axis=-1) > 0)
    return result


def translate(trains):
    """Post-score check. Keep the donor gaps and subsecond positions intact."""
    mid = trains[..., [0, -1]].mean(axis=-1)
    offset = np.rint(mid - mid[:, ::-1])
    donor = trains[:, ::-1]
    moved = donor + offset[..., None]
    assert np.all(abs(mid - moved[..., [0, -1]].mean(axis=-1)) <= .5 + 1e-9)
    assert np.all(abs(np.diff(moved) - np.diff(donor)) <= 1e-9)
    return moved


def compare(data, rate, early, trains, extra=False):
    # Use a single fit on early blocks for every alternative and clock shift.
    d = np.diff(data.astype(float), 2, axis=0)
    w = template(np.stack([vector(d, t, rate) for t in early]))

    def scores(rows):
        return np.array([vector(d, t, rate)[:3] @ w
                         for t in rows.reshape(-1, 48)]).reshape(-1, 2, 3)

    actual = scores(trains)
    yield .5 + .5 * np.sign(actual - scores(swap(trains, ANCHORS)))
    if extra:
        yield .5 + .5 * np.sign(actual - scores(swap(trains, [0, 47])))
        yield .5 + .5 * np.sign(actual - scores(translate(trains)))


def control(early, late, rate, end, index):
    rng = np.random.default_rng(28122026 + index)
    raw = rng.standard_normal((int(np.ceil((end + 50) * rate)), 3))
    yield "noise", raw
    # Retain the same realization of nuisance motion for the pulse control.
    at = np.concatenate([*early, *late]) * rate
    j = at.astype(int)
    f = at - j
    np.add.at(raw[:, 0], j, .5 * (1 - f))
    np.add.at(raw[:, 0], j + 1, .5 * f)
    yield "pulse", raw


def lift(scores):
    return scores[..., 0] - scores[..., 1:].mean(axis=-1)


def date_scores(results):
    days = {}
    for day in order.DAYS:
        rows = [results[tag].mean(axis=(0, 1)) for tag in day if tag in results]
        if rows:
            days[day[0][:-1]] = np.mean(rows, axis=0)
    return days


def summarize(label, results):
    days = date_scores(results)
    if not days:
        print(label, "empty")
        return days
    votes = np.concatenate(list(results.values()))[:, :, 0]
    values = np.stack(list(days.values()))
    print(label, "tags/dates/pairs", len(results), len(days), len(votes),
          "W/T/L", *(int((votes == v).sum()) for v in (1, .5, 0)))
    for name, row in [*days.items(), ("average", values.mean(axis=0))]:
        print(label, name, "actual/-17/+17/lift %", *(f"{100*v:.4f}" for v in (*row, lift(row))))
    return days


def displacement_groups(votes, distances):
    # Group whole pairs, never the individual directions of exchange.
    edges = (0, .5, 1, 2, np.inf)
    for lo, hi in zip(edges, edges[1:]):
        group = {}
        for tag, d in distances.items():
            mask = (lo <= d) & (d < hi)
            if mask.any():
                group[tag] = votes[tag][mask]
        yield f"A [{lo},{hi})", group


def gain_interval(delta):
    n = len(delta)
    if n < 2:
        return None
    half = student_t.ppf(.975, n - 1) * delta.std(ddof=1) / np.sqrt(n)
    return delta.mean() - half, delta.mean() + half


def review_summary(label, group):
    days = date_scores(group)
    n = len(days)
    print(label, "tags/dates/pairs", len(group), n, sum(map(len, group.values())), end=" ")
    if not n:
        print("empty")
        return
    values = np.stack(list(days.values()))
    delta = 100 * lift(values)
    mean = values.mean(axis=0)
    bounds = gain_interval(delta)
    interval = "unavailable" if bounds is None else f"[{bounds[0]:+.1f}, {bounds[1]:+.1f}]"
    print(f"listed {mean[0]:.2%} shifted {mean[1:].mean():.2%} "
          f"gain {delta.mean():+.1f} points, 95% t interval {interval}")


def review_checks(results, distances):
    """Descriptive checks from the independent replay. No change to the decision."""
    print("After scoring: checks from the independent replay")
    for sensor in ("A", "M"):
        review_summary(sensor + " overall", results[sensor])
    for label, group in displacement_groups(results["A"], distances):
        review_summary(label, group)
    votes = np.concatenate(list(results["A"].values()))[:, :, 0]
    if (votes == .5).any():
        print("Skipping binary pair counts with tied votes")
        return
    wins = votes.sum(axis=1)
    print("A both/one/neither", *(int((wins == k).sum()) for k in (2, 1, 0)))
    p = votes.mean()  # Pooled win rate for this count comparison only.
    expected = len(votes) * np.array([p*p, 2*p*(1-p), (1-p)**2])
    print("Expected with independent choices and common p", *np.rint(expected).astype(int))


def diagnose(days, single):
    values = np.stack(list(days.values()))
    omitted = np.array([np.delete(values, i, axis=0).mean(axis=0) for i in range(len(days))])
    for name, row in zip(days, omitted, strict=True):
        print(f"omit {name} accuracy {row[0]:.4%} lift {lift(row):.4%}")
    # Use the mean of the two date scores for adjacent May recordings.
    joined = dict(days)
    if "sw16_133" in days and "sw16_134" in days:
        joined["May"] = (joined.pop("sw16_133") + joined.pop("sw16_134")) / 2
    merged = lift(np.mean(list(joined.values()), axis=0))
    delta = lift(values)
    flips = np.array(list(product((-1, 1), repeat=len(days))))
    count = int(((flips * delta).sum(axis=1) >= delta.sum()).sum())
    print(f"positive dates {(delta > 0).sum()}/{len(days)}, May combined lift {merged:.4%}, "
          f"date sign flips {count}/{len(flips)}")
    all_scores = np.vstack((values.mean(axis=0), omitted))
    return (np.all(all_scores[:, 0] >= .55) and np.all(lift(all_scores) >= .05)
            and (delta > 0).mean() >= .75 and merged > 0
            and lift(np.mean(list(single.values()), axis=0)) > 0)


def main(table, folder):
    clicks, bounds, pins = order.inputs(table)
    labels = ("noise", "pulse") if folder is None else ("A", "single", "M", "wide", "intact")
    results = {label: {} for label in labels}
    distances = {}
    n_early = n_late = 0
    for index, tag in enumerate(t for day in order.DAYS for t in day):
        if folder is None:
            print(tag, end=" ")
            early, late = order.blocks(clicks[tag], *bounds[tag])
            rate = 12.5 if tag == "sw16_134a" else 10
        else:
            raw, rate, early, late = order.record(tag, folder, clicks, bounds, pins)
        n_early += len(early)
        n_late += len(late)
        if min(len(early), len(late)) < 20:
            print(tag, "insufficient blocks")
            continue
        late = np.array(late)
        pairs = match(late)
        print(tag, "pairs/unmatched", len(pairs), len(late) - 2 * len(pairs))
        if len(pairs) < 5:
            continue
        trains = late[pairs]
        distance = rate * abs(trains - swap(trains, ANCHORS))[..., INNER].mean(axis=(1, 2))
        wide = distance >= 1
        print(tag, f"median samples {np.median(distance):.4f}", "at least one", wide.sum())
        if folder is None:
            for label, data in control(early, late, rate, bounds[tag][1], index):
                results[label][tag], = compare(data, rate, early, trains)
        else:
            primary, simple, intact = compare(raw["A"], rate, early, trains, extra=True)
            results["A"][tag] = primary
            distances[tag] = distance
            results["single"][tag] = simple
            results["intact"][tag] = intact
            results["M"][tag], = compare(raw["M"], rate, early, trains)
            a = primary.mean(axis=(0, 1))
            print(tag, f"accuracy {a[0]:.4%} shifted {a[1:].mean():.4%}",
                  "W/T/L", *(int((primary[..., 0] == v).sum()) for v in (1, .5, 0)))
            if wide.any():
                results["wide"][tag] = primary[wide]
            for name, value in (("win", 1), ("loss", 0)):
                ix = np.flatnonzero((primary[..., 0] == value).all(axis=1))
                if len(ix):
                    print(tag, name, "both directions, late blocks", *(pairs[ix[0]] + 1))
    assert (n_early, n_late) == (2005, 2445)
    days = {label: summarize(label, rows) for label, rows in results.items()}
    first = labels[0]
    if len(days[first]) < 6 or sum(map(len, results[first].values())) < 100:
        print("Insufficient coverage")
    elif folder is None:
        null = np.mean(list(days["noise"].values()), axis=0)
        pos = np.mean(list(days["pulse"].values()), axis=0)
        print("Control gates", abs(lift(null)) < .05 and pos[0] >= .55 and lift(pos) >= .05)
    else:
        print("Observed gates", diagnose(days["A"], days["single"]))
        # Odd whole-second translations move the 12.5 Hz tag by half a sample.
        ten = np.mean([v for k, v in days["intact"].items() if k != "sw16_134"], axis=0)
        print(f"Intact, 10 Hz only (post hoc) {ten[0]:.4%} vs {ten[1:].mean():.4%}")
        review_checks(results, distances)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("table", type=Path)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--control", action="store_true")
    mode.add_argument("folder", nargs="?", type=Path)
    args = cli.parse_args()
    main(args.table, args.folder)
