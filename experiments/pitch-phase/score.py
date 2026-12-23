"""T-408. Date-weighted forecasts. Index 0 is arrival, 1 is earlier comparison."""
from collections import Counter
from dataclasses import dataclass, replace
from itertools import combinations, product

import numpy as np


def days(rows):
    return list(dict.fromkeys(r.tag for r in rows))


def daily(rows, stat):
    return np.array([np.mean([stat(r) for r in rows if r.tag == tag], axis=0)
                     for tag in days(rows)])


def mean(rows, stat):
    return daily(rows, stat).mean(axis=0)


def fit(train):
    x = np.concatenate([r.x for r in train])
    y = np.concatenate([r.y for r in train])
    n = Counter(r.tag for r in train)
    weight = np.repeat([1 / (2 * len(n) * n[r.tag]) for r in train], 2)[:, None]
    center = (weight * x).sum(axis=0)
    scale = np.sqrt((weight * (x - center)**2).sum(axis=0))
    scale[scale < 1e-12] = 1
    z = (x - center) / scale
    base = (weight * y).sum(axis=0)
    beta = np.linalg.solve(z.T @ (weight * z) + .05 * np.eye(z.shape[1]),
                           z.T @ (weight * (y - base)))

    def predict(values):
        return base + ((values - center) / scale) @ beta

    def difference(r):
        a, b = r.y - predict(r.x)
        return a - b

    contrasts = dict(zip(days(train), daily(train, difference)))
    return predict, contrasts


def norm2(a):
    return (a * a).sum(axis=-1)


def gains(residual, d):
    a, b = residual
    gain = 2 * a @ d - d @ d
    paired = (a - b) @ d - d @ d
    placebo = 2 * b @ d - d @ d
    return np.array([gain, paired, placebo])


@dataclass
class Result:
    tag: str
    pair: object
    residual: np.ndarray
    d: np.ndarray
    gain: np.ndarray
    early: np.ndarray | None


def evaluate(dev, replay=None, swaps=False):
    """Fit H with no labels. Under every date swap only its contrasts change sign."""
    tests = dev if replay is None else replay
    tags = days(tests)
    signs = np.array(list(product((-1, 1), repeat=len(tags)))) if swaps else None
    null = np.zeros(len(signs)) if swaps else None
    results = []
    for i, tag in enumerate(tags):
        train = [r for r in dev if r.tag != tag]
        predict, contrasts = fit(train)
        d = np.mean(list(contrasts.values()), axis=0) / 2
        differences = []
        for r in tests:
            if r.tag != tag:
                continue
            residual = r.y - predict(r.x)
            differences.append(residual[0] - residual[1])
            early = None
            if r.early is not None:
                x, y = r.early
                early = gains(y - predict(x), d)
            results.append(Result(tag, r, residual, d, gains(residual, d), early))
        if swaps:
            v = d
            if replay is None:
                training = np.array([contrasts.get(k, [0, 0]) for k in tags])
                v = signs @ training / (2 * len(contrasts))
            null += (signs[:, i] * (v @ np.mean(differences, axis=0)) - norm2(v)) / len(tags)
    return results, null


def fmt(values):
    return " ".join(f"{z:.9f}" for z in np.ravel(values))


def summarize(label, results):
    if not results:
        print(label, 0)
        return
    gain = daily(results, lambda r: r.gain)
    wins = (np.array([r.gain for r in results]) > 0).sum(axis=0)
    print(label, len(results), len(gain), "wins", *wins[:2], "dates", *(gain > 0).sum(axis=0)[:2],
          "gains", fmt(gain.mean(axis=0)))


def losses(r):
    y = r.pair.y
    h = norm2(r.residual)
    cue = norm2(r.residual - np.array([r.d, -r.d]))
    return np.array([norm2(y[0] - r.pair.x[0, :2]), h[0], cue[0], h.mean(), cue.mean()])


def bound(rows, name, stat):
    """Best possible fixed vector with hindsight. Give a conflicting triple if found."""
    vectors = daily(rows, stat)
    avg = vectors.mean(axis=0)
    print("ceiling", name, fmt(norm2(avg) / 4), "best_vector", fmt(avg / 2))
    candidates = []
    for idx in combinations(range(len(vectors)), 3):
        triangle = vectors[list(idx)]
        system = np.vstack([triangle.T, np.ones(3)])
        if abs(np.linalg.det(system)) > 1e-12:
            w = np.linalg.solve(system, [0, 0, 1])
            if min(w) > 1e-10:
                candidates.append((min(w), idx, w))
    if candidates:
        _, idx, w = max(candidates, key=lambda x: x[0])
        print("conflict", name, *(days(rows)[i] for i in idx), "weights", fmt(w),
              "vectors", fmt(vectors[list(idx)]))


def omissions(dev, replay):
    for train_side, group in [("train", dev), ("test", replay)]:
        if group is None:
            continue
        counts = Counter((r.tag, r.rec) for r in group)
        rec = min(counts, key=lambda k: (-counts[k], k))
        for key in [*days(group), rec]:
            keep = [r for r in group if key not in (r.tag, (r.tag, r.rec))]
            parts = (keep, replay) if train_side == "train" else (dev, keep)
            if len(days(parts[0])) > 1 and (parts[1] is None or parts[1]):
                results, _ = evaluate(*parts)
                summarize(f"omit {train_side} {key}", results)


def planted(rows):
    result = []
    for r in rows:
        y = r.y.copy()
        y[0] = .6 * y[0] + np.array([.4, 0])
        result.append(replace(r, y=y))
    return result


def swapped(label, dev, replay):
    rows, null = evaluate(dev, replay, swaps=True)
    observed = mean(rows, lambda r: r.gain)[1]
    np.testing.assert_allclose(observed, null[-1], atol=1e-12)
    summarize(label, rows)
    print("swaps", label, np.sum(null >= observed - 1e-12), "/", len(null),
          "min_mean_max", fmt([min(null), np.mean(null), max(null)]))
    return rows


def balance(rows):
    x = np.array([r.pair.x for r in rows])
    angle = np.degrees(np.arccos(np.clip((x[:, 0, :2] * x[:, 1, :2]).sum(axis=1), -1, 1)))
    tight = []
    interior = []
    for r, a in zip(rows, angle):
        freq = r.pair.x[:, 2]
        if a <= 30 + 1e-10 and abs(freq[0] - freq[1]) <= .02 + 1e-12:
            tight.append(r)
        if min(freq) > .15 and max(freq) < .40:
            interior.append(r)
    print("lag_and_angle_median", fmt([np.median([r.pair.lag for r in rows]), np.median(angle)]))
    print("mean_history_difference", fmt(mean(rows, lambda r: r.pair.x[0] - r.pair.x[1])))
    print("median_absolute_difference", fmt(np.median(abs(x[:, 0] - x[:, 1]), axis=0)))
    print("weak_future", *(np.array([norm2(r.pair.y) for r in rows]) < 1 - 1e-12).sum(axis=0))
    print("flags", dict(sorted(Counter(f for r in rows for f in r.pair.flags).items())))
    summarize("tight", tight)
    summarize("interior", interior)
    summarize("similar_activity", [r for r in rows
                                    if abs(r.pair.x[0, 9] - r.pair.x[1, 9]) <= 5
                                    and abs(r.pair.x[0, 8] - r.pair.x[1, 8]) <= np.log(2) + 1e-12])
    for flag in ("clean", "distinct", "linked", "clean+linked", "clean+distinct"):
        summarize(flag, [r for r in rows if set(flag.split("+")) <= r.pair.flags])
    summarize("unlinked", [r for r in rows if "linked" not in r.pair.flags])
    summarize("no_later_starts", [r for r in rows if not {"next_arrival", "next_control"} & r.pair.flags])
    early = [r for r in rows if r.early is not None]
    summarize("same_pairs", early)
    summarize("eight_seconds_early", [replace(r, gain=r.early) for r in early])


def report(pairs, dev_tags, replay, details):
    dev = [r for r in pairs if r.tag in dev_tags]
    later = [r for r in pairs if r.tag not in dev_tags] if replay else None
    if len(days(dev)) < 2 or later == []:
        print("insufficient coverage", len(dev), len(later or []))
        return
    rows = swapped("replay" if replay else "development", dev, later)
    print("loss_continue_history_cue_pairedH_pairedCue", fmt(mean(rows, losses)))
    for tag in days(rows):
        group = [r for r in rows if r.tag == tag]
        summarize(tag, group)
        print("daily", tag, "loss", fmt(mean(group, losses)), "d", fmt(group[0].d),
              "residuals", fmt(mean(group, lambda r: r.residual)))
    omissions(dev, later)
    kept = [p for p in dev if "disputed_date" not in p.flags]
    tests = [p for p in later if "disputed_date" not in p.flags] if replay else None
    if len(days(kept)) >= 2 and tests != []:
        swapped("exclude_disputed_dates", kept, tests)
    bound(rows, "paired", lambda r: r.residual[0] - r.residual[1])
    bound(rows, "arrival", lambda r: 2 * r.residual[0])
    balance(rows)
    swapped("planted", planted(dev), None if later is None else planted(later))
    if details:
        for r in rows:
            p = r.pair
            print("case", r.tag, p.row, p.rec, p.lag, fmt(losses(r)), fmt(r.gain),
                  ",".join(sorted(p.flags)) or "-", "early", fmt(r.early) if r.early is not None else "-")
            print("vectors", r.tag, p.row, "x", fmt(p.x), "y", fmt(p.y),
                  "h", fmt(p.y - r.residual), "d", fmt(r.d))
