"""Post hoc. Can a single stream generate all nine constructed rosters?

This is a witness for matching and pressure outcomes, not a fitted study.
Use synthetic clocks, continuous coverage, distinct caller and listener,
and perfect recognition at the last click. No recordings are used.
"""
from array import array
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
import runpy

SHIFTS = (0, -120, 120, -300, 300, -600, 600, -1200, 1200)
END = 6000 + 539 * 7200 + 4200


def stream(target):
    """One tagged recipient and one other caller in a separate component."""
    depth = array("d", [30.0]) * (END + 1)
    onsets = []
    for k in range(540):
        j, r = divmod(k, 60)
        t = 6000 + k * 7200
        onsets.append(t - SHIFTS[j] - 1)   # one 1 s coda in this block
        for v, early, late in ((t-3600, target[0][j], target[2]),
                               (t, target[1][j], target[3])):
            depth[v-60:v+30] = array("d", [29 + k/1024]) * 90
            if r >= early + late:
                continue
            s = v + (30 if r < early else 181)
            if r >= early:
                depth[s-1] = 29.5
            for d in range(61):
                depth[s+d] = 30 + min(d, 60-d) / 3
    return depth, onsets


def candidates(depth, min_age=30):
    last = None
    for v, z in enumerate(depth):
        if z >= 30:
            continue
        if v and depth[v-1] >= 30:
            last = v
        if last is not None and v-last >= min_age and z-depth[v-30] < 3:
            yield v, (z, (z-depth[v-30])/30, v-last)


def match(grid, calls, shift):
    """Only zero-cost matches needed. Abort if any lacks a unique one."""
    lower, upper = max(0, shift), END + min(0, shift)
    starts = [s+shift for s in calls if lower <= s+shift <= upper-1]
    assert len(starts) == 540 and all(y-x > 122 for x, y in zip(starts, starts[1:]))
    quiet = defaultdict(list)
    used = set()
    pairs = []
    for v, key in grid:
        if v-301 < lower or v+330 > upper:
            continue
        # Read the last onset by v. Every duration is one second. The
        # duration of a future coda is never a feature of a quiet tick.
        k = bisect_right(starts, v) - 1
        if k < 0 or starts[k] + 1 < v - 121:
            quiet[key].append(v)
        elif starts[k] + 1 == v:
            assert k == 0 or starts[k-1]+1 < starts[k]-120
            age = key[2]
            eligible = [u for u in quiet[key] if u <= v-330 and u not in used
                        and u-age != v-age and all(abs(u-x) >= 330 for x in used)]
            # Same depth, speed and age give distance zero. Every other
            # admissible control has strictly positive distance.
            assert len(eligible) == 1 and eligible[0] == v-3600
            assert all(abs(v-x) >= 330 for x in used)
            used.update((v, eligible[0]))
            pairs.append((eligible[0], v))
    assert len(pairs) == 60
    return pairs


def result(depth, v):
    for d in range(1, 301):
        s = v + d
        if (depth[s-1] < 30 <= depth[s] and depth[s+30] >= depth[s]+10
                and min(depth[s:s+31]) >= 30):
            return d
    return None


def main():
    if not __debug__:
        raise RuntimeError("run without -O")
    model = runpy.run_path(str(Path(__file__).with_name("score.py")))
    # Negative control removes every sustained crossing after decisions.
    flat, notes = stream(((0,)*9, (0,)*9, 0, 0))
    flat_grid = list(candidates(flat))
    reference = [match(flat_grid, notes, s) for s in SHIFTS]
    assert all(result(flat, v) is None for pairs in reference for p in pairs for v in p)
    for label, spread, swap in (("concentrated", False, False),
                                ("spread", True, False),
                                ("real swap", False, True)):
        for target in model["panel"](spread, swap):
            depth, calls = stream(target)
            grid = list(candidates(depth))
            assert grid == flat_grid and calls == notes
            for j, s in enumerate(SHIFTS):
                pairs = match(grid, calls, s)
                assert pairs == reference[j]
                for arm in (0, 1):
                    lags = [result(depth, p[arm]) for p in pairs]
                    assert set(lags) <= {None, 30, 181}
                    assert lags.count(30) == target[arm][j]
                    assert lags.count(181) == target[arm+2]
        print(label,
              "6 components x 9 rosters x 60 pairs, all as constructed")
    print("Removing every sustained crossing left all eligible ticks and pairs unchanged.")


if __name__ == "__main__":
    main()
