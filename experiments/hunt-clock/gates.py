"""Post hoc T-1376: vary both the 200 m gate and the time-depth ordering.

This is conditional on the runs and the random-order law for each retained
sample. It does not show that selecting the sample makes ranks exchangeable.
"""
from itertools import product
from math import prod

import numpy as np
from scipy.stats import beta

from clock import rank_range


def minima(group):
    """Minimum score bound by retained size. Zero denotes an omitted tag."""
    uncertain = [j for j, h in enumerate(group) if h.lo < 200 <= h.hi]
    must = {j for j, h in enumerate(group) if h.lo >= 200}
    cache, by_size = {}, {}
    for flags in product((False, True), repeat=len(uncertain)):
        chosen = sorted(must | {j for j, take in zip(uncertain, flags) if take})
        # Skip first qualifying hunt, then incomplete ones. Keep gaps fixed.
        use = tuple(j for j in chosen[1:] if group[j].whole)
        if len(use) < 4:
            by_size[0] = 0.
            continue
        if use not in cache:
            cache[use] = rank_range([max(200., group[j].lo) for j in use],
                                    [group[j].hi for j in use])
        n = len(use)
        by_size[n] = min(by_size.get(n, np.inf), cache[use][0])
    return by_size, len(cache), sum(not x[2] for x in cache.values())


def challenge(runs, singles):
    """Simultaneous Monte Carlo limit for all combinations of tag lengths."""
    rng, draws = np.random.default_rng(247028), 25000
    fixed, variable = np.zeros(draws), []
    searches = coarse = required = 0
    seq = [h for t in singles for h in runs[t]]
    print("post hoc singleton runs, forced in, forced out, ambiguous, unbounded",
          len(seq), sum(h.lo >= 200 for h in seq), sum(h.hi < 200 for h in seq),
          sum(h.lo < 200 <= h.hi for h in seq), sum(not np.isfinite(h.hi) for h in seq))
    for t in sorted(singles):
        by_size, count, fallback = minima(runs[t])
        searches += count
        coarse += fallback
        required += int(0 not in by_size)
        cols = []
        for n, threshold in sorted(by_size.items()):
            if not n:
                cols.append(np.zeros(draws))
                continue
            # Twice centered ranks. A random order's score depends only on n.
            ranks = rng.permuted(np.broadcast_to(np.arange(n), (draws, n)), axis=1)
            z = 2*ranks - (n-1)
            score = 3*(z[:, 1:]*z[:, :-1]).sum(1)/((n-1)*(n*n-1))
            cols.append(score - threshold)
        if len(cols) == 1:
            fixed += cols[0]
        else:
            variable.append(np.column_stack(cols))
    if not required:
        raise ValueError("the entire cohort could be empty")

    # Compare sums: both sides divide by the same number of retained tags.
    # Skip a draw only if even choosing every length to maximize that draw's
    # margin cannot yield a hit. The margins include slack for rounding.
    size = prod(a.shape[1] for a in variable)
    possible = np.flatnonzero(fixed + sum(a.max(1) for a in variable) >= -1e-9)
    hits = np.zeros(size, dtype=int)
    for j in range(0, len(possible), 32):
        ix = possible[j:j+32]
        total = fixed[ix, None]
        for a in variable:
            total = (total[:, :, None] + a[ix, None, :]).reshape(len(ix), -1)
        hits += (total >= -1e-10).sum(0)

    # For each fixed vector the draws are iid. Reuse across vectors needs
    # no independence for the union bound. The upper limit increases in k.
    k = int(hits.max())
    upper = beta.isf(.01/size, k+1, draws-k) if k < draws else 1.
    print("rank searches, conservative fallbacks, variable tags, length vectors",
          searches, coarse, len(variable), size)
    print(f"worst count {k}/{draws}, simultaneous 99% upper {upper:.8f}")
    return size, k, upper
