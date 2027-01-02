"""First curve starts on reused T-4386 Gulf tables, with date-block uncertainty."""

import csv
import hashlib
from bisect import bisect_right
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from fractions import Fraction
from pathlib import Path
from statistics import mean

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "group-turns"
GRID = [0] + [60 * t for t in (*range(-48, -14, 3), *range(15, 55, 3))]
OFFSETS = sorted(x for x in GRID if 1800 <= abs(x) <= 2340)
SHA = {
    "new": {
        "encounters": "2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58",
        "leaving": "52de98342c0092298051dd0157f23d4c58000cf7e9d7ae00bd59f8a70d73f794",
        "moments": "7936b0d5ec379a57d831cf4c295647fc46398c40090a7197c6ff2a9c443c37b0",
        "pieces": "58ae787b6736edf40048f7d3f011691d8a642bb85c3b864dbf6bc635530810fa",
    },
    "known": {
        "encounters": "f83497f2de8ebe8ef2c362d2660df09523bc133599b03c1ab36539629584cbed",
        "leaving": "add967a31aba7a384ef9560f07cf63cfa69bcd72c2538db6462ecdf5b604917d",
        "moments": "f4b3806c159a96df591a77e53f27b032fd5aaebfd4649815b17c991d5d0ef7de",
        "pieces": "372b7e8d91c32ec4e98d681df778a3c17b52fed0e1d1f1b623d0cdf7a2277285",
    },
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def rows(panel, source):
    path = ROOT / panel / (source + ".csv")
    check(hashlib.sha256(path.read_bytes()).hexdigest() == SHA[panel][source], path.name)
    with path.open(newline="") as handle:
        yield from csv.DictReader(handle)


def utc(t):
    return datetime.fromtimestamp(t, timezone.utc).date()


@dataclass
class Encounter:
    key: int
    deployment: str
    clock: float
    holes: list
    starts: list = field(default_factory=list)
    pieces: list = field(default_factory=list)
    whole: dict = field(default_factory=dict)
    group: date | None = None

    def intact(self, m):
        return self.whole[m] and not any(m - 1140 < t + 5 and t < m + 1500 for t in self.holes)

    def phase(self, m):
        near = sum(m - 360 < t <= m for t, _ in self.pieces)
        ways = [v for t, v in self.pieces if m - 900 < t <= m]
        score = sum((v >= .299999) - (v <= -.299999) for v in ways) / (len(ways) + 3)
        return near, score

    def no_prior(self, m):
        return not any(m - 360 < t <= m for t in self.starts)


def read(panel):
    out = {}
    for row in rows(panel, "encounters"):
        k = int(row["encounter"])
        check(k not in out, k)
        out[k] = Encounter(k, row["deployment"], float(row["clock"]),
                           [5 * int(x) - 4080 for x in row["holes"].split()])
    for row in rows(panel, "leaving"):
        out[int(row["encounter"])].starts.append(float(row["at"]))
    for row in rows(panel, "pieces"):
        out[int(row["encounter"])].pieces.append((float(row["at"]), float(row["way"])))
    for row in rows(panel, "moments"):
        e, m = out[int(row["encounter"])], int(row["moment"])
        check(m not in e.whole, (panel, e.key, m))
        e.whole[m] = bool(int(row["whole"]))
        count = sum(m + 360 < t <= m + 720 for t in e.starts)
        check(count == int(row["leave"]), (panel, e.key, m, count))
        valid = not any(m - 1140 < t + 5 and t < m + 1080 for t in e.holes)
        check(valid == e.whole[m], "coverage mismatch")
    for e in out.values():
        check(set(e.whole) == set(GRID), "unexpected offsets")
        e.starts.sort()
        check("_s9" not in e.deployment or utc(e.clock + 4320) < date(2020, 4, 2), "S9")
    return [out[k] for k in sorted(out)]


def group_dates(all_encounters):
    end, first = date.min, None
    for e in sorted(all_encounters, key=lambda x: x.clock):
        start = utc(e.clock - 4080)
        if start > end:
            first = start
        e.group = first
        end = utc(e.clock + 4320)
    # Check transitive closure independently, allowing one date on two panels.
    linked = [{utc(e.clock - 4080), utc(e.clock + 4320)} for e in all_encounters]
    for i, e in enumerate(all_encounters):
        reached = linked[i].copy()
        while True:
            more = set().union(*(x for x in linked if x & reached))
            if more == reached:
                break
            reached = more
        check(e.group == min(reached), "date closure")


def eligible(panel, data):
    data = [e for e in data if e.whole[0] and sum(e.whole.values()) >= 6]
    total, earlier = [], []
    starts = calls = 0
    for e in data:
        def count(m):
            return sum(m + 360 < t <= m + 720 for t in e.starts)
        starts += count(0)
        calls += count(0) > 0
        total.append(mean(count(m) for m in GRID if m and e.whole[m]))
        earlier.append(mean(count(m) for m in GRID if m < 0 and e.whole[m]))
    print(f"{panel} parent: {len(data)} calls, {starts} starts in {calls}, "
          f"all {sum(total):.6f}, earlier {sum(earlier):.6f}")
    kept = []
    for e in data:
        offsets = [m for m in OFFSETS if e.intact(m)]
        if e.intact(0) and offsets and min(offsets) < 0 < max(offsets):
            kept.append((e, offsets))
    print("Primary calls", len(kept), "controls", sum(len(ms) for _, ms in kept),
          "UTC call dates", len({utc(e.clock) for e, _ in kept}),
          "groups", len({e.group for e, _ in kept}),
          "deployments", len({e.deployment for e, _ in kept}))
    return kept


def recount(sample):
    # Direct indicators and fractions, with no sorted search or array means.
    scores = []
    for e, ms in sample:
        def value(m):
            active = [any(m + j < t <= m + j + 360 for t in e.starts)
                      for j in (0, 360, 720)]
            early, middle, late = active
            middle = middle and not early
            late = late and not (early or middle)
            return middle - early, middle - late
        scores.append([v - Fraction(sum(value(m)[k] for m in ms), len(ms))
                       for k, v in enumerate(value(0))])
    return [mean(col) for col in zip(*scores)]


def label(e, m, mode, shift):
    edges = [bisect_right(e.starts, m + t - shift) for t in range(0, 1081, 360)]
    counts = [j - i for i, j in zip(edges, edges[1:])]
    if mode == "all":
        return counts
    if mode == "any":
        return [int(x > 0) for x in counts]
    first = [int(x > 0 and pos == edges[0]) for x, pos in zip(counts, edges)]
    # Independent version using an explicit veto for any earlier band.
    marks = [t + shift - m for t in e.starts]
    recount = [int(any(lo < t <= lo + 360 for t in marks)
                   and not any(0 < t <= lo for t in marks)) for lo in (0, 360, 720)]
    check(first == recount, "first start mismatch")
    return first


def paired(sample, mode="first", shift=0):
    call = np.array([label(e, 0, mode, shift) for e, _ in sample])
    other = np.array([np.mean([label(e, m, mode, shift) for m in ms], axis=0)
                      for e, ms in sample])
    return call, other


def contrasts(c, o):
    # Both global comparisons subtract off the corresponding control difference.
    d = c - o
    return np.stack([d[..., 1] - d[..., 0], d[..., 1] - d[..., 2]], axis=-1)


def fmt(seq):
    return " ".join(f"{x:+.5f}" for x in seq)


def describe(name, sample, mode="first", shift=0):
    if not sample:
        print(name, "no support")
        return
    call, other = paired(sample, mode, shift)
    n = len(sample)
    delta = contrasts(call, other).mean(axis=0)
    print(f"{name:15} {n:2} {sum(len(m) for e, m in sample):3} "
          f"starts {' '.join(map(str, call.sum(axis=0)))} "
          f"expected {fmt(other.sum(axis=0))} contrasts {fmt(delta)}")


def bootstrap(sample):
    call, other = paired(sample)
    d = call - other
    values = np.column_stack((d, contrasts(call, other)))
    groups = sorted({e.group for e, m in sample})
    index = np.array([e.group for e, m in sample])
    totals = np.array([values[index == g].sum(axis=0) for g in groups])
    size = np.array([(index == g).sum() for g in groups])
    rng = np.random.default_rng(4386)
    means = []
    for _ in range(50):
        k = rng.integers(len(groups), size=(1000, len(groups)))
        means.append(totals[k].sum(axis=1) / size[k].sum(axis=1, keepdims=True))
    bounds = np.percentile(np.vstack(means), [2.5, 97.5], axis=0)
    print("Excess early, middle, late, middle minus early, middle minus late")
    print("means", fmt(values.mean(axis=0)))
    print("lower", fmt(bounds[0]))
    print("upper", fmt(bounds[1]))
    rational = recount(sample)
    check(np.allclose(values[:, -2:].mean(axis=0), list(map(float, rational)),
                      atol=1e-12, rtol=0), "scores disagree")
    print("Exact contrasts", *rational)
    return call, other


def challenge(sample, older):
    for side in (-1, 1):
        describe("earlier" if side < 0 else "later",
                 [(e, [x for x in ms if x * side > 0]) for e, ms in sample])
    for mode in ("all", "any"):
        describe(mode, sample, mode)
    prior, strict = [], []
    for e, ms in sample:
        ok = [m for m in ms if e.no_prior(m)]
        if e.no_prior(0) and ok:
            prior.append((e, ok))
        n, x = e.phase(0)
        close = [m for m in ms if e.phase(m)[0] <= n and e.phase(m)[1] <= x + 1e-9]
        if close:
            strict.append((e, close))
    describe("no prior", prior)
    describe("phase", strict)
    # Extra decomposition, added after seeing the reduced phase support.
    keys = {e.key for e, _ in strict}
    describe("phase sample", [(e, ms) for e, ms in sample if e.key in keys])
    if older:
        describe("no older dates", [(e, ms) for e, ms in sample if e.group not in older])
    values = {s: contrasts(*paired(sample, shift=s)).mean(axis=0) for s in range(-90, 91, 5)}
    for i, flank in enumerate(("early", "late")):
        lo, hi = (func(values, key=lambda s: values[s][i]) for func in (min, max))
        print(f"middle minus {flank}, minimum {values[lo][i]:+.5f} at {lo:+} s, "
              f"maximum {values[hi][i]:+.5f} at {hi:+} s")
    print("Drop deployment, n, contrasts")
    for dep in sorted({e.deployment for e, _ in sample}):
        rest = [(e, ms) for e, ms in sample if e.deployment != dep]
        print(dep, len(rest), fmt(contrasts(*paired(rest)).mean(axis=0)))


def report(panel, data, older):
    print()
    print("Read", panel, len(data), "encounters,", sum(len(e.whole) for e in data), "moments")
    sample = eligible(panel, data)
    print("Sample, n, controls, observed, expected, middle minus early and late")
    describe("primary", sample)
    call, other = bootstrap(sample)
    drops = {e.key: [int(t) for t in e.starts if 0 < t <= 1080] for e, _ in sample
             if any(360 < t <= 720 for t in e.starts) and
             sum(0 < t <= 720 for t in e.starts) > 1}
    print("Calls losing a middle-band mark, starts in seconds", drops)
    challenge(sample, older)
    print("Encounter, deployment, UTC call date, group, controls, first bin (0 absent), "
          "control hits by first bin")
    for i, (e, ms) in enumerate(sample):
        b = next((j + 1 for j, x in enumerate(call[i]) if x), 0)
        print(e.key, e.deployment, utc(e.clock), e.group, len(ms), b,
              *np.rint(other[i] * len(ms)).astype(int))


if __name__ == "__main__":
    panels = {name: read(name) for name in ("new", "known")}
    group_dates(panels["new"] + panels["known"])
    print("Eight SHA-256 checks and all stored 6-12 minute counts and whole flags agree")
    report("new", panels["new"], {e.group for e in panels["known"]})
    report("known", panels["known"], set())
