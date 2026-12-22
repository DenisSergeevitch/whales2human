"""Exact, equal-date bounds for #88's untrimmed common-weight correction."""
from collections import Counter
from fractions import Fraction
from math import lcm


def prepare(groups, mode):
    counts = Counter()
    for key, group in groups.items():
        counts[key[0]] += len(group)
    common = lcm(*counts.values())
    blocks = []
    for key, group in groups.items():
        r = [f.case.b.gaps[1] - f.base for f in group]
        s = [f.surprise for f in group]
        if mode == "original":
            options = [s]
        elif mode == "cyclic":
            options = [s[k:] + s[:k] for k in range(len(s))]
        elif mode in ("any", "negative"):
            r.sort()
            options = [sorted(s, reverse=(mode == "negative"))]
        else:
            raise ValueError(mode)
        blocks.append((common // counts[key[0]], r, options))
    return blocks, 1000 * len(counts) * common


def loss(panel, w):
    blocks, scale = panel
    a, d = w.numerator, w.denominator
    total = 0
    for mult, residuals, options in blocks:
        target = [d * r for r in residuals]
        best = min(sum(abs(t - a*s) for t, s in zip(target, cues)) for cues in options)
        total += mult * best
    return Fraction(total, scale * d)


def optimize(panel, lo=0, hi=1):
    # Inside each gap between knots each assignment is affine. The minimum
    # over them is concave there, hence a minimum occurs at an endpoint.
    knots = {Fraction(t) for t in (lo, hi) if t is not None}
    for _, targets, options in panel[0]:
        for cues in options:
            for r, s in zip(targets, cues):
                if s:
                    w = Fraction(r, s)
                    if (lo is None or lo <= w) and (hi is None or w <= hi):
                        knots.add(w)
    return min((loss(panel, w), w) for w in knots)


def evaluate(groups):
    original = prepare(groups, "original")
    base = loss(original, Fraction(0))
    print("forecasts", sum(map(len, groups.values())), "blocks", len(groups),
          "base ms", f"{float(base):.6f}")
    print("pairing    quarter_loss  best_weight[0,1]  loss  saving (ms)")
    for mode in ("original", "cyclic", "any"):
        panel = prepare(groups, mode)
        quarter = loss(panel, Fraction(1, 4))
        best, w = optimize(panel)
        print(mode, f"{float(quarter):.6f}", w, f"{float(best):.6f}", f"{float(base-best):+.6f}")
    # On each unbounded ray the outermost segment cannot reduce loss
    # further: beyond every zero, moving away from zero increases each term.
    pos = optimize(prepare(groups, "any"), 0, None)
    neg = optimize(prepare(groups, "negative"), None, 0)
    best, w = min(pos, neg)
    print("any signed weight", w, "saving", base-best, "ms", f"{float(base-best):+.6f}")
    return base, best, w
