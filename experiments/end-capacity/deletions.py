"""Verify sensitivity to barring one input while keeping the remaining roster fixed."""
from itertools import combinations

from verify import S, check_set, mixtures, single


def branch(group, omitted, required):
    """Retain every possible member, dropping only exclusions and spacing conflicts."""
    present = [c for c in group if c.line in required]
    assert {a.line for a in present} == required and not required & omitted
    assert all(abs(a.s-b.s) > 18 for a, b in combinations(present, 2))
    return [a for a in group if a.line not in omitted and
            all(a.line == b.line or abs(a.s-b.s) > 18 for b in present)]


def conditional(group, required, obj):
    """Rule out every subset of group containing all the required lines."""
    assert required and required <= {a.line for a in group}
    total = 0
    for line, mass, target, profile in mixtures(group, obj):
        err = max(abs(x-y) for x, y in zip(target, profile, strict=True))
        # Multiply by 10^8 * 10^16 to compare exact lower bounds.
        gap = 10001*mass*S - 10**8*err
        total += gap if line in required else min(0, gap)
    assert total > 0
    print("Conditional exclusion", *sorted(required), "among", len(group), "calls")


def members(sets):
    return {line for obj in sets for line in obj["lines"]}


def check(calls, full, half, controls, extra):
    by_line = {a.line: a for a in calls}
    five = [c for c in calls if c.n == 5 and not single(c)]
    common = members(full["packing"])
    fixed, replacement = extra["alternatives"]
    for alternative in (replacement, extra["without1059"]):
        alt = [fixed, alternative, half["packing"][0], full["packing"][-1]]
        assert len(alt) == len(full["packing"]) == 4
        used = [by_line[line] for row in alt for line in row["lines"]]
        assert all(a.tag != b.tag or abs(a.s-b.s) > 18 for a, b in combinations(used, 2))
        print("Alternative packing")
        for row in alt:
            gain = check_set(by_line, row, 1)
            print("Disjoint", *row["lines"], "minimum", f"{gain:.9g}")
        common &= members(alt)

    # On 19 March the main checks already require all three of these.
    group = [c for c in five if c.tag == "sw078a"]
    required = {1334, 1430, 1434}
    conditional(branch(group, {1320}, required), required, extra["omit1320"])
    necessary = set(full["delete"]) | required | {1320}

    # The intersection of these three packings equals the proved necessary lines.
    assert common == necessary
    half_common = members(half["packing"]) & members([controls["halfTriple"]])
    assert half_common == set(half["delete"])

    for capacity, affected in ((4, necessary), (1, half_common)):
        print("Maximum", capacity, "after each of", len(calls)-len(affected), "deletions")
        print("Maximum", capacity-1, "after deleting any one of", *sorted(affected))
