"""Recount the Blake result using backward distance minimization."""

import math
from pathlib import Path
from runpy import run_path

model = run_path(str(Path(__file__).with_name("reach.py")))
EPS = model["EPS"]


def numeric_slice(previous, old_ray, new_ray, allowed, radius):
    """Find the two roots around the nearest point on the finite new segment."""
    lower, upper = allowed
    old_lo, old_hi = previous
    cosine = math.fsum(x * y for x, y in zip(old_ray, new_ray))
    closest = min(upper, max(lower, old_lo * max(cosine, 0)))

    def inside(y):
        x = min(old_hi, max(old_lo, cosine * y))
        return math.hypot(*(a * x - b * y for a, b in zip(old_ray, new_ray))) <= radius

    if not inside(closest):
        return None
    endpoints = []
    for outer in (lower, upper):
        if inside(outer):
            endpoints.append(outer)
            continue
        inner = closest
        for _ in range(64):
            middle = (inner + outer) / 2
            if inside(middle):
                inner = middle
            else:
                outer = middle
        endpoints.append(inner)
    return tuple(endpoints)


def forward(rays, intervals, radius):
    return model["reach"](rays, intervals, radius, model["forward_slice"])


def backward(rays, intervals, radius):
    return model["reach"](rays[::-1], intervals[::-1], radius, numeric_slice)


def controls(solve):
    x, y = (1, 0, 0), (0, 1, 0)
    rays = [x, y, x]
    intervals = [(3, 3), (3, 10), (3, 3)]
    assert solve(rays, intervals, math.sqrt(18) + EPS)
    assert not solve(rays, intervals, math.sqrt(18) - EPS)
    # Each edge is feasible in isolation, at disjoint middle-radius intervals.
    rays = [x] * 3
    intervals = [(0, 0), (0, 10), (10, 10)]
    assert all(solve(rays[j:j + 2], intervals[j:j + 2], 4) for j in (0, 1))
    assert not solve(rays, intervals, 4)
    assert solve(rays, intervals, 5)


def summary(rows):
    def totals(items):
        return tuple(sum(pair[j] for pair in items) for j in (0, 1))

    for name, *_ in model["SCENARIOS"]:
        decisions = [tuple(not allocation for allocation in results[name]) for _, results, _ in rows]
        print(f"{name}: rejected listed/swap {totals(decisions)} / {len(rows)} decisions")
        if name == "primary":
            flips = [pair for ((_, _, _, _, flip), _, _), pair in zip(rows, decisions) if flip]
            print(f"primary gain flips: rejected listed/swap {totals(flips)} / {len(flips)} decisions")
            extra = sum(
                not rejected[0] and rejected[1] and parent[1][0] <= model["travel"](120) + 300
                for (_, _, parent), rejected in zip(rows, decisions)
            )
            print(f"additional exclusions over 300 m cone with listed surviving: {extra}")
            for group in dict.fromkeys(case[3] for case, _, _ in rows):
                subset = [pair for (case, _, _), pair in zip(rows, decisions) if case[3] != group]
                print(f"omit {group}: rejected listed/swap {totals(subset)} / {len(subset)} decisions")
    for label, predicate in (
        ("cone no extra", lambda cone, speed: cone > model["travel"](120)),
        ("cone 300 m", lambda cone, speed: cone > model["travel"](120) + 300),
        ("restored 1 km", lambda cone, speed: speed > 2.5),
    ):
        counts = totals([[predicate(*p) for p in parent] for _, _, parent in rows])
        print(f"{label}: rejected listed/swap {counts} / {len(rows)} decisions")


def main():
    controls(forward)
    controls(backward)
    results = []
    for case, device, tracks in model["data"]():
        analytic = model["compare"](tracks, device, forward)
        independent = model["compare"](tracks, device, backward)
        assert analytic == independent, (case, analytic, independent)
        parent = [model["comparisons"](tracks, swap) for swap in (0, 1)]
        results.append((case, analytic, parent))
        stamp, minute, ids, _, flip = case
        baselines = [tuple(round(value, 3) for value in pair) for pair in parent]
        print(stamp, minute, ids, device, f"gain flip={flip}", analytic, baselines)
    summary(results)
    print("Forward and reverse reachability agree on all allocations and both controls.")


if __name__ == "__main__":
    main()
