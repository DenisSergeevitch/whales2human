"""T-322. Exact piecewise-constant sensitivity of the T-237 contact forecast."""
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import sys

from .newborn_contact import NS, STARTS, Case, audio, video, grid, join, parts, summarize

# Twice the nanosecond offset. A midpoint between adjacent ticks is exact.
UNIT = 2 * NS
RADII = [UNIT//10, UNIT//2] + [UNIT*i for i in (1, 2, 5, 10, 15, 30, 60)]
LIMIT = RADII[-1]
EMPTY = (0, False)  # Bracketed by the file but no fifth click in the window.


def endpoints(z, k, record):
    first, last, marks = record
    right = (z.time - 5 - STARTS[k])*NS
    low, high = right-last, right-20*NS-first
    if low > LIMIT//2 or high < -LIMIT//2:
        return set()
    points = {low, high}
    for time, _, _ in marks:
        points.update((right-time, right-20*NS-time))
    return {2*x for x in points if abs(2*x) <= LIMIT}


def state(z, k, record, delta):
    first, last, marks = record
    right = ((z.time - 5 - STARTS[k])*UNIT-delta)//2
    left = ((z.time - 25 - STARTS[k])*UNIT-delta)//2
    if (z.time - 25 - STARTS[k])*UNIT-delta < 2*first or (
            z.time - 5 - STARTS[k])*UNIT-delta > 2*last:
        return None
    i = bisect_right(marks, (right, 10**6))
    if i and marks[i-1][0] > left:
        return marks[i-1][1:]
    return EMPTY


def probes(points, radius):
    edges = sorted({-radius, radius} | {x for x in points if abs(x) <= radius})
    return edges + [(a+b)//2 for a, b in zip(edges, edges[1:])]


def choices(z, rec, radius, integer=False):
    possible = {}
    for k, data in rec.items():
        offsets = (range(-radius, radius+1, UNIT) if integer else
                   probes(endpoints(z, k, data), radius))
        possible[k] = {state(z, k, data, x) for x in offsets}
    # To score with k, every other file must be capable of being absent.
    covered = {k for k, v in possible.items() if v != {None}}
    required = {k for k in covered if None not in possible[k]}
    missing = not required or len(covered) >= 2
    valid = set()
    for k in covered:
        if required - {k}:
            continue
        missing |= EMPTY in possible[k]
        valid.update((k, flag, row) for row, flag in possible[k] - {None, EMPTY})
    return missing, valid


def stability(cases, rec, radius, integer=False, details=False):
    stable = []
    exact = fast_exact = gone = switch = fast_switch = fast_gone = 0
    for c in cases:
        missing, valid = choices(c.obs, rec, radius, integer)
        assert (c.file, c.fast, c.row) in valid
        flip = any(flag != c.fast for _, flag, _ in valid)
        gone += missing
        fast_gone += c.fast and missing
        switch += flip
        fast_switch += c.fast and flip
        if not missing and not flip:
            assert len({k for k, _, _ in valid}) == 1
            stable.append(c)
            exact += len(valid) == 1
            fast_exact += c.fast and len(valid) == 1
        if details:
            print("window", radius, c.obs.time, c.file, c.row, int(c.fast),
                  int(missing), int(flip), len(valid))
            if radius == UNIT//10 and flip:
                for x in sorted(probes(endpoints(c.obs, c.file, rec[c.file]), radius)):
                    print("example", c.obs.time, x/UNIT,
                          state(c.obs, c.file, rec[c.file], x))
    print("integer" if integer else "continuous", radius/UNIT,
          len(cases)-gone, switch, len(stable), exact, fast_gone, fast_switch,
          sum(c.fast for c in stable), fast_exact)
    if not integer:
        summarize(stable, "stable")
        if radius == UNIT:
            for k, group in parts(stable).items():
                summarize(group, k)


def margins(cases, rec):
    # Status is monotone in radius, even if the cue itself changes back.
    for c in cases:
        if not c.fast:
            continue
        edges = {abs(x) for k, data in rec.items() for x in endpoints(c.obs, k, data)}
        for r in sorted(edges):
            # At r+1 include one half-nanosecond beyond the crossing.
            for x in (r, r+1):
                if x > LIMIT:
                    continue
                missing, valid = choices(c.obs, rec, x)
                if missing or any(not flag for _, flag, _ in valid):
                    print("margin", c.obs.time, c.row, r/UNIT,
                          "fails at" if x == r else "fails beyond")
                    break
            else:
                continue
            break


def common(obs, rec, details):
    # Only changed grid windows need re-evaluation at each crossing.
    events = defaultdict(set)
    for z in obs:
        for k, data in rec.items():
            for x in endpoints(z, k, data):
                events[x].add(z)
    for second in range(-60, 61):
        events[second*UNIT]
    ticks = sorted(events)
    events[ticks[0]].update(obs)
    active = {}
    scores, integer = [], []
    width = joint = 0
    best = None
    for i, tick in enumerate(ticks):
        for delta in [tick] + ([(tick+ticks[i+1])//2] if i+1 < len(ticks) else []):
            for z in events[tick]:
                present = [(k, a) for k, data in rec.items()
                           if (a := state(z, k, data, delta)) is not None]
                active.pop(z, None)
                if len(present) == 1 and present[0][1] != EMPTY:
                    k, (row, fast) = present[0]
                    active[z] = Case(z, k, row, fast)
            n = len(active)
            last, history, fast, all_calls = map(sum, zip(*(c.losses() for c in active.values())))
            gain = history-fast
            result = Fraction(gain, 24*n), delta, n
            if best is None or result > best:
                best, sample = result, list(active.values())
            if 50*gain >= 24*n:
                joint += 50*(min(last, history, all_calls)-fast) >= 24*n
                if delta != tick:
                    width += ticks[i+1]-tick
                    if details:
                        print("band", tick/UNIT, ticks[i+1]/UNIT)
            scores.append(result)
            if delta % UNIT == 0:
                integer.append(result)
            if details:
                print("sweep", delta, n, gain)
    for name, seq in [("seconds", integer), ("real", scores)]:
        print(name, len(seq), "range", *((float(g), d/UNIT, n)
                                         for g, d, n in (min(seq), max(seq))))
    print("threshold seconds", width/UNIT, "joint probes", joint)
    summarize(sample, "maximum")


def main(pdf, csv, details):
    obs, rec = list(grid(video(pdf))), audio(csv)
    cases = join(obs, rec, STARTS)
    summarize(cases, "nominal")
    if details:
        for c in cases:
            print("nominal-row", c.obs.time, c.file, c.row, int(c.fast))
    for radius in RADII:
        stability(cases, rec, radius, details=details)
        if radius % UNIT == 0:
            stability(cases, rec, radius, integer=True)
    margins(cases, rec)
    common(obs, rec, details)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), "--rows" in sys.argv)
