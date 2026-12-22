"""T-599. Can the first five clicks predict vertical speed matching?"""
import argparse
from collections import defaultdict
from dataclasses import dataclass
from itertools import product
from math import floor, isfinite
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paired_descent as paired


@dataclass(frozen=True)
class Case:
    a: str
    b: str
    rows: tuple
    k: int
    fast: bool
    prior_a: float
    prior_b: float
    target: float

    def error(self, fraction):
        return abs(self.prior_b + fraction*(self.prior_a-self.prior_b) - self.target)


def measure(trial, traces, shift):
    a, b = trial.caller, trial.listener
    i, j = (floor(c.times[0]*10)-10+shift for c in (a, b))
    k = floor(b.times[4]*10)+5+shift
    p = traces[b.tag][0]
    if min(i, j) < 54 or k < 4 or k+50 >= len(p):
        return None
    values = (traces[a.tag][1, i], traces[b.tag][1, j], (p[k+50]-p[k])/5)
    if not all(map(isfinite, values)):
        return None
    return Case(a.tag, b.tag, trial.ids, k, b.fast, *map(float, values))


def groups(cases, key):
    result = defaultdict(list)
    for c in cases:
        result[key(c)].append(c)
    return result.values()


def score(cases, loss):
    return mean(mean(loss(c) for c in day) for day in groups(cases, lambda c: c.b[:3]))


def report(label, cases):
    if not cases:
        print(label, "empty")
        return
    own = score(cases, lambda c: c.error(0))
    fixed = score(cases, lambda c: c.error(.5))
    rule = score(cases, lambda c: c.error(.5*c.fast))
    print(label, len(cases), sum(c.fast for c in cases), own, fixed, rule,
          own-rule, fixed-rule, sum(c.fast and c.error(.5) < c.error(0) for c in cases),
          sum(c.fast and c.error(.5) == c.error(0) for c in cases))


def rotation(cases, state):
    # Among nonzero shifts every other flag occupies this position once.
    probabilities = {}
    shifts = []
    movable = fast = 0
    for block in groups(cases, lambda c: (c.a, c.b, state and c.prior_b >= .9)):
        block.sort(key=lambda c: (c.k, c.rows))
        n = sum(c.fast for c in block)
        options = [0]
        if 0 < n < len(block):
            movable += len(block)
            fast += n
            options = range(1, len(block))
        shifts.append([{c: block[i-j].fast for i, c in enumerate(block)} for j in options])
        for c in block:
            probabilities[c] = (n-c.fast)/(len(block)-1) if len(block) > 1 else n

    def expected(w):
        return score(cases, lambda c: c.error(0) + probabilities[c]*(c.error(w)-c.error(0)))

    actual = score(cases, lambda c: c.error(.5*c.fast))
    losses = []
    for parts in product(*shifts):
        flags = {c: value for part in parts for c, value in part.items()}
        losses.append(score(cases, lambda c: c.error(.5*flags[c])))
    assert abs(mean(losses)-expected(.5)) < 1e-12
    print("rotation", state, movable, fast, expected(.5),
          sum(v <= actual+1e-12 for v in losses), "of", len(losses))
    print("best gain over rotated, weight", state,
          max((expected(w)-score(cases, lambda c: c.error(w*c.fast)), w)
              for w in knots(cases, False)))


def knots(cases, conditional):
    points = {0., 1.}
    for c in cases:
        if (not conditional or c.fast) and c.prior_a != c.prior_b:
            w = (c.target-c.prior_b)/(c.prior_a-c.prior_b)
            if 0 < w < 1:
                points.add(w)
    return points


def bound(cases, conditional):
    # A sum of absolute affine errors has a minimum at an endpoint or kink.
    points = knots(cases, conditional)

    def loss(w):
        return score(cases, lambda c: c.error(w if c.fast or not conditional else 0))

    best, weight = min((loss(w), w) for w in points)
    print("bound", conditional, len(points), weight, best, loss(0)-best)


def surface(cases, traces):
    def capped(c, w):
        depth = max(0., float(traces[c.b][0, c.k-5]))
        speed = c.prior_b + w*(c.prior_a-c.prior_b)
        return abs(max(-depth/5, speed) - c.target)

    print("speed trigger", score(cases, lambda c: c.error(.5*(c.prior_b >= .9))))
    print("capped own always fast-only",
          score(cases, lambda c: capped(c, 0)), score(cases, lambda c: capped(c, .5)),
          score(cases, lambda c: capped(c, .5*c.fast)))
    for c in cases:
        if c.fast and c.b.startswith("078"):
            print("March 19", *c.rows, traces[c.b][0, c.k-5], capped(c, 0), capped(c, .5))


def review(cases):
    """Post-review diagnostics on the original links, without fitting."""
    for label, subset in (("all", cases), ("fast", [c for c in cases if c.fast]),
                          ("slow", [c for c in cases if not c.fast])):
        print("per link", label, len(subset), mean(c.error(0) for c in subset),
              mean(c.error(.5) for c in subset), mean(c.error(.5*c.fast) for c in subset))
    march = [c for c in cases if c.b.startswith("090")]
    print("March 31 speed trigger", mean(c.error(.5*(c.prior_b >= .9)) for c in march))
    for lo, hi in ((-float("inf"), -.3), (-.3, .3), (.3, .9), (.9, float("inf"))):
        for fast in (True, False):
            part = [c for c in march if lo <= c.prior_b < hi and c.fast == fast]
            if part:
                print("March 31", lo, hi, fast, len(part),
                      mean(c.error(0)-c.error(.5) for c in part),
                      sum(c.error(.5) < c.error(0) for c in part))
    gain = score(cases, lambda c: c.error(0)-c.error(.5*c.fast))
    shallow = score(cases, lambda c: (c.error(0)-c.error(.5*c.fast))
                    if c.b.startswith("078") else 0.)
    print("March 19 gain, share, remainder, slow contribution vs always",
          shallow, shallow/gain, gain-shallow,
          score(cases, lambda c: (c.error(.5)-c.error(.5*c.fast))
                if c.b.startswith("078") else 0.))


def overlap_check(cases, margin, label):
    # k is fifth+5. Margins 0 and 4 allow touching, 5 bars shared samples.
    disjoint = []
    overlaps = 0
    for block in groups(cases, lambda c: c.b):
        previous = last = -1
        for c in sorted(block, key=lambda x: (x.k, x.rows)):
            overlaps += c.k-margin < previous
            previous = c.k+50
            if c.k-margin >= last:
                disjoint.append(c)
                last = c.k+50
    print("overlap with previous", overlaps)
    report(label, disjoint)


def run(root, details):
    calls, contested = paired.read_calls(root)
    links, _ = paired.link(calls, contested, .002)
    traces = {c.tag: paired.movement(root, c.tag) for pair in links for c in pair}
    _, broad = paired.select(links, traces)
    samples = {}
    for shift in (0, -150):
        rows = []
        for trial in broad:
            c = measure(trial, traces, shift)
            if c is None:
                print("skip", shift, *trial.ids)
                continue
            rows.append(c)
            if details:
                print("case", shift, *c.rows, c.a, c.b, c.k, int(c.fast),
                      c.prior_a, c.prior_b, c.target, c.error(0), c.error(.5), c.error(.5*c.fast))
        samples[shift] = rows
    cases = samples[0]
    common = {c.rows for c in cases} & {c.rows for c in samples[-150]}
    print("group N fast own always fast-only gain-own gain-always fast-wins fast-ties")
    report("all", cases)
    for day in sorted({c.b[:3] for c in cases}):
        report(day, [c for c in cases if c.b.startswith(day)])
        report("without-"+day, [c for c in cases if not c.b.startswith(day)])
    for fast in (True, False):
        report("fast" if fast else "slow", [c for c in cases if c.fast == fast])
    for shift in samples:
        report("common"+str(shift), [c for c in samples[shift] if c.rows in common])
    overlap_check(cases, 0, "disjoint")
    surface(cases, traces)
    for flag in (False, True):
        rotation(cases, flag)
        bound(cases, flag)
    review(cases)
    overlap_check(cases, 4, "median endpoints")
    overlap_check(cases, 5, "no shared target samples")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    run(args.data, args.rows)
