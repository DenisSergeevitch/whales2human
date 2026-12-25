"""Lead-time certificates. The thresholds are in integer microseconds."""

from itertools import combinations

from curves import check_perm, fit, groups, scale, timing, transform
from layers import Impossible, layer


def at_lead(rows, h, clock, anchor):
    z = layer(rows, anchor=anchor, lead=h, clock=clock)
    g = fit(transform(rows, z.perm), anchor=anchor).numerator
    assert z.witness <= g <= z.bound
    return g, z


def decide(rows, h, clock, anchor, goal, fixed=None):
    """Certify existence or refute it for the whole class at this lead.
    A positive answer needs one feasible witness. A negative answer needs
    an upper bound, even when a particular fitted witness falls short.
    Returns (upper bound, feasible gain or None, permutation or None, nodes).
    """
    if fixed is None:
        fixed = {}
    z = layer(rows, anchor=anchor, lead=h, clock=clock, fixed=fixed)
    if z.bound < goal:
        return z.bound, None, None, 1
    lower = fit(transform(rows, z.perm), anchor=anchor).numerator
    assert z.witness <= lower <= z.bound
    if lower >= goal:
        return z.bound, lower, z.perm, 1
    # The gap is real for this witness. Partition all assignments by one
    # chronological target in a block with incompatible layer choices.
    assert z.gaps
    _, t, d = min(z.gaps, key=lambda g: len(g[1]))
    target = t[0]
    children = []
    nodes = 1
    for donor in d:
        if getattr(rows[donor], clock) <= rows[target].now + h:
            try:
                bound, g, p, calls = decide(rows, h, clock, anchor, goal, {**fixed, target: donor})
            except Impossible:
                continue
            nodes += calls
            if p is not None:
                return z.bound, g, p, nodes
            children.append(bound)
    assert children and max(children) < goal
    return max(children), None, None, nodes


def first(rows, clock, anchor):
    den = scale(rows)[1]
    if clock not in ("now", "raw") or any(getattr(r, clock) > r.now for r in rows):
        raise ValueError("Each original cue must be available by its own decision.")
    candidates = sorted(
        {0}
        | {
            max(0, getattr(rows[j], clock) - rows[i].now)
            for g in groups(rows)
            for i, j in combinations(g, 2)
        }
    )
    target = 2 * den
    # An extra sentinel after the last release handles unreachable goals.
    low, high = -1, len(candidates)
    while high > low + 1:
        m = (low + high) // 2
        _, _, p, _ = decide(rows, candidates[m], clock, anchor, target)
        if p is not None:
            high = m
        else:
            low = m
    if high == len(candidates):
        ub, _, p, visits = decide(rows, candidates[-1], clock, anchor, target)
        assert p is None and ub < target
        return dict(first_us=None, denominator=den, upper=ub, upper_ms=ub / den, nodes=visits)
    h = candidates[high]
    bound, g, p, _ = decide(rows, h, clock, anchor, target)
    assert p is not None and target <= g
    upper, nodes = None, 0
    if h:
        upper, _, prev, nodes = decide(rows, h - 1, clock, anchor, target)
        assert prev is None and upper < target
    check_perm(rows, p, lead=h, clock=clock)
    return dict(
        first_us=h,
        denominator=den,
        previous_upper=upper,
        previous_upper_ms=None if upper is None else upper / den,
        nodes=nodes,
        witness=g,
        witness_ms=g / den,
        upper=bound,
        upper_ms=bound / den,
        usage=timing(rows, p),
    )
