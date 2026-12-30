"""Post-hoc range and bearing sensitivity on the frozen T-4513 episodes."""
from collections import Counter
from math import ceil, cos, radians, sqrt
from pathlib import Path
from runpy import run_path

study = run_path(str(Path(__file__).with_name("score.py")))
CAP = 0.05
EPSILON = study["EPSILON"]


def distance_squared(point, middle, radius=None, bearing_offset=0):
    r, bearing, depth = point
    m, angle, z = middle
    r = r if radius is None else radius
    return r*r + m*m - 2*r*m*cos(radians(bearing + bearing_offset - angle)) + (depth-z)**2


def range_extrema(point, middle, cap):
    r, angle, _ = point
    low, high = r * (1 - cap), r * (1 + cap)
    vertex = middle[0] * cos(radians(angle - middle[1]))
    nearest = min(high, max(low, vertex))
    return (sqrt(distance_squared(point, middle, nearest)),
            sqrt(max(distance_squared(point, middle, radius) for radius in (low, high))))


def approach_limits(current, later, middle, cap):
    near_start, far_start = range_extrema(current, middle, cap)
    near_end, far_end = range_extrema(later, middle, cap)
    return near_start - far_end, far_start - near_end


def threshold(predicate, high):
    assert not predicate(0) and predicate(high)
    low = 0.0
    for _ in range(48):
        mid = (low + high) / 2
        if predicate(mid):
            high = mid
        else:
            low = mid
    return high


def bearing_approach(current, later, middle, offset):
    return (sqrt(distance_squared(current, middle, bearing_offset=offset))
            - sqrt(distance_squared(later, middle, bearing_offset=-offset)))


def check():
    cases = list(study["episodes"](study["load"](), study["pick_trio"]))
    nominal = Counter()
    range_reversed = Counter()
    all_away = Counter()
    repaired = Counter()
    shared = Counter()
    residuals = []
    caps = []
    measure = study["measure"]
    coordinates = study["coordinates"]
    for case in cases:
        result = measure(case)
        if not result.vertical_positive or not result.approach:
            continue
        u, middle, v = map(coordinates, case.current)
        pairs = list(zip((u, v), map(coordinates, case.later), strict=True))
        limits = [approach_limits(*pair, middle, CAP) for pair in pairs]
        period = case.period
        if result.spatial_positive:
            nominal[period] += 1
            range_reversed[period] += any(low < -EPSILON for low, _ in limits)
            all_away[period] += all(low < -EPSILON for low, _ in limits)
        if not result.strict_counterexample:
            continue
        if all(high > EPSILON for _, high in limits):
            repaired[period] += 1
            cap = threshold(lambda c: all(approach_limits(*pair, middle, c)[1] > EPSILON
                                          for pair in pairs), CAP)
            caps.append(cap)
        else:
            for role, pair, (_, high) in zip("UV", pairs, limits, strict=True):
                if high <= EPSILON:
                    cap = threshold(lambda offset: bearing_approach(*pair, middle, offset) > EPSILON, 1)
                    witness = ceil(cap * 100000) / 100000
                    assert bearing_approach(*pair, middle, witness) > EPSILON
                    residuals.append((period, case.ordinal, role, -high, cap, witness))
        # The same range factor applies to both outer endpoints AND M.
        # One strictly growing side throughout the interval suffices.
        shared[period] += any(
            min(h * k*k + z for k in (1 - CAP, 1 + CAP)) > 0
            for h, z in result.decomposition
        )

    assert len(cases) == 94 and shared == {"earlier": 7, "later": 6}
    assert repaired == {"earlier": 7, "later": 4}
    assert nominal == range_reversed == {"earlier": 2, "later": 7}
    assert [(period, issue, role) for period, issue, role, *_ in residuals] == [
        ("later", 12, "V"), ("later", 26, "U")
    ]
    print("94 verified issues. Joint approach feasible by range alone: 7/7 earlier, 4/6 later.")
    print(f"Range-only threshold caps: {100*min(caps):.3f}% to {100*max(caps):.3f}%.")
    print(f"Loss of joint approach feasible: 9/9 nominal; both outer distances can grow on {sum(all_away.values())}/9.")
    for period, issue, role, away, tie, witness in residuals:
        print(f"{period} {issue} {role}: at least {away:.3f} m away under range-only bounds; "
              f"bearing tie at {tie:.5f} deg, strict witness +{witness:.5f}/-{witness:.5f} deg.")
    print("Common range scale 0.95 to 1.05 preserves all 13 strict discordances.")


if __name__ == "__main__":
    check()
