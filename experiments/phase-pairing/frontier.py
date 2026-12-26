"""Can even an oracle meet both requirements by changing only the cutoff?"""

import numpy as np
import confidence


def attainable(scores):
    """Maximum correct answers for each allowance of false acceptances."""
    false = np.sort(np.unique(scores[:, ::2].max(1)))
    options = np.r_[-np.inf, false]
    accept = scores[:, 1, None] > options
    wins = (scores[:, 1, None] > scores[:, ::2]).sum(1)
    true = (accept * wins[:, None]).sum(0)
    missing = (scores[:, 0] != scores[:, 2])[:, None] & (
        scores[:, ::2].max(1)[:, None] > options
    )
    used = missing.sum(0)
    best = np.zeros(len(scores) + 1, int)
    np.maximum.at(best, used, true)
    return np.maximum.accumulate(best)


def combine(groups, solve=attainable):
    frontier = np.array([0])
    for group in groups:
        part = solve(group)
        updated = np.zeros(len(frontier) + len(part) - 1, int)
        for cost, value in enumerate(part):
            section = updated[cost : cost + len(frontier)]
            np.maximum(section, frontier + value, out=section)
        frontier = updated
    return frontier


def inverse(groups):
    """Independent count in the other direction: least cost to reach a target."""
    costs = {0: 0}
    for group in groups:
        events = {}
        for left, target, right in group.tolist():
            events.setdefault(target, [0, 0])[0] += int(target > left) + int(
                target > right
            )
            if left != right:
                events.setdefault(max(left, right), [0, 0])[1] += 1
        earned = paid = 0
        choices = {0: 0}
        for key in sorted(events, reverse=True):
            earned += events[key][0]
            paid += events[key][1]
            choices.setdefault(earned, paid)
        enlarged = {}
        for n, a in costs.items():
            for m, b in choices.items():
                enlarged[n + m] = min(enlarged.get(n + m, np.inf), a + b)
        costs = enlarged
    return np.array(
        [
            max(k for k, c in costs.items() if c <= j)
            for j in range(1 + sum(map(len, groups)))
        ]
    )


def bound(groups):
    best = combine(groups)
    assert np.array_equal(best, inverse(groups))
    return best


def limits(curve):
    n = len(curve) - 1
    enough = np.flatnonzero(curve >= n)
    return curve[3 * n // 20], int(enough[0]) if len(enough) else "-"


def report(starts, minutes, methods, results):
    print(
        "oracle: subset method n budget track-max min-false minute-max min-false unrestricted"
    )
    for subset, keep in (("full", starts >= 0), ("disjoint", starts % 5 == 0)):
        n = sum(keep)
        if not n:
            continue
        for name in ("phase", "level", "shape", "late"):
            scores = methods[name]
            fixed = bound([scores[keep]])
            separate = bound(
                [scores[keep & (minutes == m)] for m in np.unique(minutes[keep])]
            )
            _, won, _, _, false, _ = results[name][keep].sum(axis=0)
            assert np.all(separate >= fixed) and won <= fixed[false]
            print(
                subset,
                name,
                n,
                3 * n // 20,
                *limits(fixed),
                *limits(separate),
                fixed[-1],
            )

    confidence.check()
    print("minute oracle: method n budget top-only margin monotone")
    for name in ("phase", "level", "shape", "late"):
        groups = [methods[name][minutes == m] for m in np.unique(minutes)]
        if not groups:
            continue
        top = combine(groups)
        gap = combine(groups, confidence.margin)
        both = combine(groups, confidence.monotone)
        assert np.all(both >= np.maximum(top, gap)) and both[-1] == top[-1]
        cap = 3 * len(starts) // 20
        print("both", name, len(starts), cap, top[cap], gap[cap], both[cap])
