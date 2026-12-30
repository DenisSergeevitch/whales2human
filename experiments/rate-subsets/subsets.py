"""Split the fixed 10 Hz assignment by membership at 12.5 Hz, keeping one baseline."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rate-groups"))
import compare_rates as rates
from compare_rates import N, RATES, base, direction, show, terms, windows

STARTS = (256, 288)
GROUPS = ("both", "10-only", "neither", "short 10-only")
PRIMARY = ("A", "U", "V", "U-V", "W part minus R part")


def endpoints(pairs):
    mask = np.zeros((len(pairs), pairs.shape[1]+1), dtype=bool)
    mask[:, :-1] |= pairs
    mask[:, 1:] |= pairs
    return mask


def partition(times):
    low, high = [np.diff(np.floor(f*times), axis=1) == 3 for f in RATES]
    short = np.diff(times, axis=1) < 4/RATES[1]
    if np.any(high & ~low) or np.any(high & ~short):
        raise ValueError("unexpected three-sample pair on the higher grid")
    selected = endpoints(low)
    both = endpoints(high)
    only = selected & ~both
    groups = np.stack([both, only, ~selected, only & endpoints(short)])
    np.testing.assert_array_equal(groups[:3].sum(0), 1)
    return groups


def contrasts(values, groups, total, once):
    """Use one mean over marks outside O10 for BOTH comparisons."""
    if not once:
        values, groups = windows(values), windows(groups)
    n = groups.reshape(len(groups), -1).sum(axis=1)
    means = [values[:, mask].mean(axis=1) if mask.any() else np.full(2, np.nan)
             for mask in groups]
    r, w, b, short = means
    u, v = r-b, w-b
    p = n[0]/(n[0]+n[1]) if n[0]+n[1] else np.nan
    rp, wp = p*u, (1-p)*v
    if n[:3].all():
        np.testing.assert_allclose(u-v, r-w, rtol=1e-12, atol=1e-12)
        np.testing.assert_allclose(rp+wp, total, rtol=1e-12, atol=1e-12)
    pairs = dict(zip(GROUPS, means, strict=True))
    pairs.update({"A": total, "U": u, "V": v, "U-V": u-v, "R part": rp, "W part": wp,
                  "W part minus R part": wp-rp, "both minus short 10-only": r-short})
    return n, p, pairs


def record(rep):
    times = [base.schedule(rep, stream) for stream in (0, 1)]
    groups = partition(times[0][1])
    arms = [rates.masks(t, 10, rep, c) for c, t in enumerate(times)]
    selected = arms[0][0][1]
    np.testing.assert_array_equal(selected, ~groups[2])
    changes, unsplit, counts, ties = [], [], [], []
    for f in RATES:
        h, votes, tied, z = rates.cell(f, rep, arms, [selected])
        # Average over training placements, methods and draws before grouping.
        # Remaining axes after C-S are scale, operator, stream, block and mark.
        mark = (z[:, 0] - z[:, 1]).mean(axis=(3, 4, 5))
        changes.append(mark[1] - mark[0])
        # The parent computes the unsplit O10 minus B contrast independently.
        unsplit.append(h[:, 0, 1] - h[:, 0, 0])
        counts.append(votes)
        ties.append(tied)
    low, high = changes
    values = (low[0] - low[1]) - (high[0] - high[1])
    a, b = unsplit
    total = (a[:, 0] - a[:, 1]) - (b[:, 0] - b[:, 1])
    results = [contrasts(values, groups, total[k], once) for k, once in enumerate((False, True))]
    missing = (~windows(groups).any(-1)).sum(axis=(1, 2))
    return results, missing, np.stack(unsplit), np.stack(counts), np.stack(ties)


def replay(sizes, delta, total):
    np.testing.assert_array_equal(sizes[:, :3], [[1540, 26876, 119040], [782, 13580, 60902]])
    np.testing.assert_allclose(delta, [[.0238941, -.0026166], [-.0061513, -.0000036]],
                               rtol=0, atol=1e-7)
    listed, unrelated = total.T
    np.testing.assert_allclose([listed, listed-unrelated], [[.0326584, .0326807], [.0314540, .0316338]],
                               rtol=0, atol=1e-7)
    print("#4959 counts and eight estimates reproduced")


def verdict(signs, controls):
    if not controls or "missing" in signs:
        return "inconclusive"
    if all(s == "positive" for s in signs):
        return "supported"
    if "negative" in signs:
        return "contradicted"
    return "unresolved"


def output(start, records):
    rows, missing, unsplit, counts, ties = zip(*records, strict=True)
    sizes = np.sum([[x[0] for x in row] for row in rows], axis=0)
    total = np.mean([[x[2]["A"] for x in row] for row in rows], axis=0)
    delta = np.mean(unsplit, axis=0)[:, 0, :, 0]
    print("Runs", start, "through", start+N-1)
    if start == STARTS[0]:
        replay(sizes, delta, total)
    print("Counts in order", *GROUPS, "(last is a subset of 10-only)")
    print("Occurrences", *sizes[0])
    print("Unique", *sizes[1])
    print("Windows missing group", *np.sum(missing, axis=0))
    controls = []
    counts = np.stack(counts)
    for i, f in enumerate(RATES):
        print(f, "unsplit fixed minus ordinary H, D2 then raw", terms.fmt(delta[i]))
        for j, op in enumerate(("D2", "I")):
            print(f, op, "ties", np.sum(ties, axis=0)[i, :, j].sum())
            controls.append(terms.controls(counts[:, i, :, j]))
    for k, label in enumerate(("occurrences", "unique")):
        print(label, "mean and individual 95% intervals")
        n, p, pairs = zip(*(row[k] for row in rows), strict=True)
        print("Smallest group counts per record", *np.min(n, axis=0))
        terms.show("p", np.array(p))
        print("p by run", terms.fmt(p))
        series = {key: np.stack([r[key] for r in pairs]) for key in pairs[0]}
        for key, x in series.items():
            show(key, x, start if k == 0 and key in PRIMARY else None)
        if k == 0:
            signs = [direction(series[key]) for key in PRIMARY]
            for key, sign in zip(PRIMARY, signs, strict=True):
                print(key, "after control", sign)
            print("Exploratory" if start == STARTS[0] else "Primary", verdict(signs, all(controls)))


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=6) as pool:
        for first in STARTS:
            output(first, pool.map(record, range(first, first+N)))
