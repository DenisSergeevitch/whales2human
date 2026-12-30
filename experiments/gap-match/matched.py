"""Match clicks by the side and duration of the nearest gap before scoring."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rate-subsets"))
from subsets import N, RATES, base, direction, partition, rates, show, terms, windows

STARTS = (288, 320)
LIMIT = .0005
SIDES = ("earlier", "later", "interval")


def match(gaps, r, w):
    """Optimal ordered prefixes. Break ties by pairing, skipping W, then skipping R."""
    g = gaps.ravel()

    def ordered(mask):
        idx = np.flatnonzero(mask)
        return idx[np.argsort(g[idx], kind="stable")]

    left, right = ordered(r), ordered(w)
    # A tuple stores count and negative cost. Only the actions need a full table.
    step = np.zeros((len(left)+1, len(right)+1), dtype=np.int8)
    prev = [(0, 0.)] * (len(right)+1)
    for i, a in enumerate(left, 1):
        row = [(0, 0.)]
        for j, b in enumerate(right, 1):
            score, action = max((prev[j], 1), (row[-1], 2))
            distance = abs(g[a]-g[b])
            if distance <= LIMIT:
                n, cost = prev[j-1]
                score, action = max((score, action), ((n+1, cost-distance), 3))
            step[i, j] = action
            row.append(score)
        prev = row
    i, j = len(left), len(right)
    pairs = []
    while i and j:
        action = step[i, j]
        if action == 3:
            pairs.append((left[i-1], right[j-1]))
        if action != 2:
            i -= 1
        if action != 1:
            j -= 1
    return np.array(pairs[::-1], dtype=int).reshape(-1, 2)


def design(times):
    """All indices point into complete listed blocks, including the 49th mark."""
    groups = partition(times)
    r, w = groups[:2]
    gaps = np.diff(times, axis=1)
    before = np.pad(gaps, ((0, 0), (1, 0)), constant_values=np.inf)
    after = np.pad(gaps, ((0, 0), (0, 1)), constant_values=np.inf)
    earlier = before <= after
    nearest = np.minimum(before, after)
    eligible = (nearest >= .300) & (nearest < .320)
    if np.any(r & ~eligible):
        raise ValueError("mark on both grids outside the short gap range")

    # Count marks whose membership comes from the OTHER neighbor.
    mismatches = []
    for group, rate in ((r, RATES[1]), (w, RATES[0])):
        three = np.diff(np.floor(rate*times), axis=1) == 3
        defining = np.where(earlier, np.pad(three, ((0, 0), (1, 0))),
                            np.pad(three, ((0, 0), (0, 1))))
        mismatches.append((group & eligible & ~defining).sum())

    pairs, counts = [], []
    for side in (earlier, ~earlier):
        a, b = r & eligible & side, w & eligible & side
        matched = match(nearest, a, b)
        pairs.append(matched)
        counts.append([a.sum(), b.sum(), len(matched)])

    # Isolated gaps enter once by their left endpoint. The outer edges have
    # no competing neighbor and the final mark cannot be a left endpoint.
    isolated = (gaps >= .300) & (gaps < .320)
    isolated &= (before[:, :-1] >= .320) & (after[:, 1:] >= .320)
    low, high = [np.diff(np.floor(f*times), axis=1) == 3 for f in RATES]
    a, b = [np.pad(isolated & low & m, ((0, 0), (0, 1))) for m in (high, ~high)]
    intervals = match(after, a, b)
    counts.append([a.sum(), b.sum(), len(intervals)])
    return (*pairs, intervals), np.array(counts), nearest, np.array(mismatches), groups


def paired(values, pairs, interval=False):
    """Use one score per focal mark, or one mean per interval."""
    if not len(pairs):
        return np.full(2, np.nan)
    v = values.reshape(2, -1)
    x = v[:, pairs]
    if interval:
        x = (x + v[:, pairs+1])/2
    return (x[:, :, 0] - x[:, :, 1]).mean(axis=1)


def measure(values, groups, pairs):
    r, _, _, w = groups
    flat = np.concatenate(pairs[:2])
    stats = {"matched": paired(values, flat),
             "earlier": paired(values, pairs[0]), "later": paired(values, pairs[1]),
             "interval": paired(values, pairs[2], interval=True)}
    for name, view in (("occurrences", windows), ("unique", np.asarray)):
        x = view(values)
        means = [x[:, view(mask)].mean(axis=1) if mask.any() else np.full(2, np.nan)
                 for mask in (r, w)]
        stats[name] = means[0] - means[1]
    stats["matched minus unique"] = stats["matched"] - stats["unique"]
    return stats


def record(rep):
    times = [base.schedule(rep, stream) for stream in (0, 1)]
    late = times[0][1]
    pairs, counts, nearest, mismatches, groups = design(late)
    matched = np.concatenate(pairs[:2])
    if len(np.unique(matched)) != matched.size:
        raise ValueError("reused focal mark")
    gaps = nearest.ravel()[matched]
    error = gaps[:, 0] - gaps[:, 1]
    if np.any(abs(error) > LIMIT):
        raise ValueError("gap tolerance exceeded")
    # Keep both the assignments and matches fixed across renderings and streams.
    arms = [rates.masks(t, 10, rep, c) for c, t in enumerate(times)]
    marks, votes, ties, phases = [], [], [], []
    for f in RATES:
        _, credit, tied, z = rates.cell(f, rep, arms, [arms[0][0][1]])
        # Complete minus focal, averaged over fits, methods and draws.
        h = (z[:, 0] - z[:, 1]).mean(axis=(3, 4, 5))
        change = h[1] - h[0]
        marks.append(change[0] - change[1])
        votes.append(credit)
        ties.append(tied)
        u = (f*late.ravel()[matched]) % 1
        phases.append(np.minimum(u, 1-u))
    scores = measure(marks[0] - marks[1], groups, pairs)
    return (scores, counts, mismatches, error, np.stack(phases), np.stack(votes),
            np.stack(ties), groups.sum(axis=(1, 2)))


def replay(sizes, scores):
    np.testing.assert_array_equal(sizes, [664, 13363, 61237, 4519])
    listed, unrelated = np.stack([scores[k].mean(axis=0) for k in ("unique", "occurrences")]).T
    np.testing.assert_allclose([listed, listed-unrelated], [[.0278099, .0275053],
                                                            [.0358604, .0350504]],
                               rtol=0, atol=1e-7)
    print("#4969 short-gap replay passed")


def verdict(score, controls):
    if not controls:
        return "inconclusive"
    return {"positive": "supported", "negative": "contradicted",
            "unresolved": "unresolved", "missing": "inconclusive"}[direction(score)]


def output(start, records):
    rows, counts, other, errors, phases, votes, ties, sizes = zip(*records, strict=True)
    scores = {key: np.stack([r[key] for r in rows]) for key in rows[0]}
    n = np.sum(counts, axis=0)
    print("Runs", start, "through", start+N-1)
    sizes = np.sum(sizes, axis=0)
    print("Unique R W B short W", *sizes)
    np.testing.assert_array_equal(n[:2, :2].sum(axis=0), sizes[[0, 3]])
    if start == STARTS[0]:
        replay(sizes, scores)
    print("Eligible R W, matched pairs, unmatched R W")
    for name, (r, w, k) in zip((*SIDES, "marks"), [*n, n[:2].sum(axis=0)], strict=True):
        print(name, r, w, k, r-k, w-k)
    print("Nearest gap does not define membership among eligible R W", *np.sum(other, axis=0))
    print("R W matched by run")
    for j, counts_by_side in enumerate(counts):
        print(start+j, *counts_by_side[:2].sum(axis=0))
    if all(len(x) for x in errors):
        totals = np.stack(counts)[:, :2].sum(axis=1)
        terms.show("fraction of R retained", totals[:, 2]/totals[:, 0])
        terms.show("signed gap error ms", 1000*np.array([x.mean() for x in errors]))
        terms.show("absolute gap error ms", 1000*np.array([abs(x).mean() for x in errors]))
        print("maximum absolute gap error ms", f"{1000*max(abs(x).max() for x in errors):.7f}")
        for f, x in zip(RATES, np.stack([p.mean(axis=1) for p in phases], axis=1), strict=True):
            terms.show(f"{f} Hz R distance to sample", x[:, 0])
            terms.show(f"{f} Hz W distance to sample", x[:, 1])
            terms.show(f"{f} Hz R-W distance to sample", x[:, 0]-x[:, 1])
    controls = []
    votes = np.stack(votes)
    for i, f in enumerate(RATES):
        for j, op in enumerate(("D2", "I")):
            print(f, op, "ties", np.sum(ties, axis=0)[i, :, j].sum())
            controls.append(terms.controls(votes[:, i, :, j]))
    print("Mean and individual 95% intervals")
    for name, x in scores.items():
        show(name, x, start if name == "matched" else None)
    print("Exploratory" if start == STARTS[0] else "Primary",
          verdict(scores["matched"], all(controls)))


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=6) as pool:
        for first in STARTS:
            output(first, pool.map(record, range(first, first+N)))
