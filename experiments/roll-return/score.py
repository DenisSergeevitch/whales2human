"""T-2251 recovery audit. Only aggregates go to stdout."""

import csv
import hashlib
import itertools
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "experiments/recheck-belly-projection")]
import coda_pairs
import numpy as np
import s06
import score as parent

TAGS = ["sw106a", "sw061b", "sw078a", "sw085a", "sw090b", "sw100b"]
FORK = TAGS[2:5]
STEP = 0.024


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def verify(folder):
    pins = (ROOT / "experiments/same-call/inputs.sha256").read_text().splitlines()
    expected = {Path(p).name: h for h, p in (line.split() for line in pins)}
    for name in ["retag.csv"] + [parent.TAGS[t][1] for t in TAGS]:
        key = "dswp-2014-2016-retagged-maor-2025.csv" if name == "retag.csv" else name
        with (folder / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected[key]:
                raise ValueError(f"wrong release: {name}")


def original(marks, angles, bounds, counts):
    cells = defaultdict(lambda: [[], []])
    for m in marks:
        reason = m.eligibility
        if reason == "eligible":
            if any(k.line != m.line and k.start <= m.end + 0.01 and k.end >= m.start - 0.01 for k in marks):
                reason = "overlap"
            else:
                reason, value = parent.movement(angles, 10, m.start, m.end, bounds)
        if reason == "eligible":
            cells[m.group][m.target].append((m, value[:, 2]))
        else:
            counts[reason, m.target] += 1
    selected, weights, effects = [], [], []
    for controls, targets in cells.values():
        n = min(len(controls), len(targets))
        for m, _ in controls + targets:
            counts["supported" if n else "unsupported", m.target] += 1
            if n:
                selected.append(m)
        if n:
            weights.append(n)
            effects.append(np.mean([x for _, x in targets], 0) - np.mean([x for _, x in controls], 0))
    return selected, np.average(effects, axis=0, weights=weights)


def magnetic(field, stays, b, r, pitch, roll):
    fits = [row for row in stays if float(row["from_s"]) <= b / 10 and (r + 49) / 10 < float(row["to_s"])]
    if len(fits) != 1:
        return np.nan
    axes = np.array([[float(fits[0][f"{k}_{j}"]) for j in "xyz"] for k in ("right", "up")])
    angles = []
    for i in (b, r):
        y, z = axes @ field[i : i + 50].mean(0)
        if math.hypot(y, z) <= 1e-9:
            return np.nan
        angles.append(math.atan2(y, z))
    return np.mean(np.cos(pitch) * (np.cos(roll + (angles[1] - angles[0])) - np.cos(roll)))


@dataclass
class Event:
    mark: parent.Mark
    own: bool
    deep: bool
    b: int
    stop: int
    prior: float
    trend: float
    gap: float
    change: float
    roll: float
    mag: float

    def residual(self, recovery=0.5, early=False):
        gap = self.gap + self.trend if early else self.gap
        return (self.trend if early else self.change) - self.own * recovery * gap


def history(m, marks, focal):
    return {k.line for k in marks if k.line in focal and m.start - 5 <= k.end < m.start}


def measure(m, own, angles, record, bounds, jumps, stays, shift):
    a, b, r, _ = parent.window_indices(10, m.start, m.end)
    a, b, r = a + shift, b + shift, r + shift
    first, stop = a - 300, r + 50
    if first / 10 < bounds[0] or stop > len(angles) or (stop - 1) / 10 >= bounds[1]:
        return "attachment"
    if any(first / 10 < j <= (stop - 1) / 10 for j in jumps):
        return "jump"
    if any(not np.isfinite(x[first:stop]).all() for x in (angles, record["p"], record["M"])):
        return "nonfinite"
    x = np.cos(angles[first:stop]).prod(1)
    u, e, p, c = (v.mean() for v in (x[:300], x[300:350], x[b - first : b - first + 50], x[-50:]))
    pitch, roll = angles[b : b + 50].T
    roll_change = np.mean(np.cos(pitch) * (np.cos(angles[r : r + 50, 1]) - np.cos(roll)))
    mag = magnetic(record["M"], stays, b, r, pitch, roll)
    return Event(
        m, own, record["p"][b : b + 50].mean() >= 2, b, stop, p, p - e, u - p, c - p, roll_change, mag
    )


def pairs(events):
    targets = [x for x in events if x.mark.target]
    controls = [x for x in events if not x.mark.target]
    return [(t, c) for t, c in itertools.product(targets, controls) if t.mark.group == c.mark.group]


def match(pool, verbose=False):
    sizes = [len(pool)]
    recent = [sum(t.own and c.own for t, c in pool)]
    best = math.inf
    for i, key in enumerate((lambda x: x.own, lambda x: x.deep, lambda x: x.trend > 0, lambda x: x.gap > 0)):
        pool = [(t, c) for t, c in pool if key(t) == key(c)]
        sizes.append(len(pool))
        recent.append(sum(t.own and c.own for t, c in pool))
        if i == 1 and pool:
            best = min(
                max(abs(t.prior - c.prior), abs(t.trend - c.trend), abs(t.gap - c.gap)) for t, c in pool
            )
    if verbose:
        print("pairs, own, depth, trend, gap", sizes, "both recent", recent, "minimum", round(best, 6))
    return pool


def metrics(t, c):
    d = t.residual() - c.residual()
    base, cue = abs(d), abs(d - STEP)
    extra = []
    for fraction, early in ((0, False), (1, False), (0.5, True)):
        v = t.residual(fraction, early) - c.residual(fraction, early)
        extra.append(abs(v) - abs(v - STEP))
    return np.array(
        [
            d,
            base,
            cue,
            base - cue,
            base - abs(d + STEP),
            *extra,
            t.mag - c.mag,
            t.roll - c.roll,
            t.change - c.change,
        ]
    )


def report(label, groups):
    days = {}
    print(label, "pairs misses D base cue gain swapped persist full earlier magnetic roll change")
    for tag, pool in groups.items():
        if not pool:
            continue
        scores = np.array([metrics(t, c) for t, c in pool])
        days[tag] = np.mean(scores, axis=0)
        print(tag, len(pool), sum(scores[:, 3] <= 0), *days[tag].round(6))
    if days:
        print("equal dates", *np.mean(list(days.values()), axis=0).round(6))
    if label in ("matched", "own"):
        for omit in [[tag] for tag in days] + [FORK]:
            kept = [v for tag, v in days.items() if tag not in omit]
            if kept:
                print("without", "+".join(omit), "gain", round(np.mean(kept, 0)[3], 6))


def run(folder):
    verify(folder)
    path = folder / "retag.csv"
    marks, bad = parent.read_marks(path)
    focal = {i for i, row in enumerate(read(path), 2) if parent.number(row["Focal"]) == 1}
    disputed = {
        i for i, others in coda_pairs.other("S19A").items() if i in focal and focal.intersection(others)
    }
    attached = {
        r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"]))
        for r in read(ROOT / "experiments/behaviour-labels/deployments.csv")
    }
    frames = read(ROOT / "experiments/nose-axis/stays.csv")
    counts, legacy, groups = Counter(), [], defaultdict(dict)
    for tag in TAGS:
        date, filename = parent.TAGS[tag]
        name = filename.split("prh")[0]
        bounds = attached[name]
        stays = [s for s in frames if s["tag"] == name]
        fs, published = parent.record(folder, filename)
        if fs != 10:
            raise ValueError(filename)
        for label in (False, True):
            counts["bad_clock", label] += bad[tag, label]
        selected, effect = original(marks[tag], published, bounds, counts)
        legacy.append(effect)
        record = s06.loadmat(
            folder / filename,
            squeeze_me=True,
            repair=s06.KNOWN,
            blame="acc",
            variable_names=["pitch", "roll", "p", "M", "fs"],
        )
        print(date, tag, len(marks[tag]), len(selected), s06.notes(record))
        fixed = np.column_stack((record["pitch"], record["roll"]))
        jumps = s06.jumps(name)
        for label, shift in (("matched", 0), ("minus", -1), ("plus", 1)):
            events = []
            for m in selected:
                own = history(m, marks[tag], focal)
                v = (
                    "disputed"
                    if own & disputed
                    else measure(m, bool(own), fixed, record, bounds, jumps, stays, shift)
                )
                if isinstance(v, str):
                    counts[label + "_" + v, m.target] += 1
                else:
                    events.append(v)
            pool = pairs(events)
            kept = groups[label][tag] = match(pool, not shift)
            if shift:
                continue
            groups["all"][tag] = pool
            groups["own"][tag] = [(t, c) for t, c in kept if t.own]
            for pair in groups["own"][tag]:
                for item in pair:
                    lines = history(item.mark, marks[tag], focal)
                    lag = min(item.mark.start - k.end for k in marks[tag] if k.line in lines)
                    print(
                        "recent pair",
                        tag,
                        "target",
                        item.mark.target,
                        "own count",
                        len(lines),
                        "last end lag",
                        round(lag, 3),
                        "U E P C",
                        np.round(
                            [
                                item.prior + item.gap,
                                item.prior - item.trend,
                                item.prior,
                                item.prior + item.change,
                            ],
                            6,
                        ),
                    )
            groups["published"][tag] = [
                tuple(measure(x.mark, x.own, published, record, bounds, jumps, stays, 0) for x in pair)
                for pair in kept
            ]
            print(
                "anchors T/C",
                *(len({p[i].mark.line for p in kept}) for i in range(2)),
                "cells",
                len({t.mark.group for t, c in kept}),
                "bouts",
                len({t.mark.group[0] for t, c in kept}),
                "disjoint",
                sum(t.stop <= c.b or c.stop <= t.b for t, c in kept),
                "magnetic",
                sum(math.isfinite(t.mag - c.mag) for t, c in kept),
            )
    print("counts", counts, "original roll", np.mean(legacy, 0))
    groups["field"] = {
        tag: [(t, c) for t, c in pool if math.isfinite(t.mag - c.mag)]
        for tag, pool in groups["matched"].items()
    }
    for key in ("minus", "plus"):

        def locators(label):
            return {(t.mark.line, c.mark.line) for pool in groups[label].values() for t, c in pool}

        nominal, shifted = locators("matched"), locators(key)
        print(key, "lost", len(nominal - shifted), "added", len(shifted - nominal))
    for label, by_day in groups.items():
        report(label, by_day)
    n = sum(any(t.own for t, c in pool) for pool in groups["field"].values())
    print("dates with own and field", n, "unresolved" if n < 5 else "evaluate remaining guards")
    return groups


def test_cutoff():
    # A half-return is exactly predicted. Neither a later mark nor movement at
    # the forecast cutoff can change the baseline or the matching state.
    m = parent.Mark(2, 60.0, 60.8, (1, 2), True, "eligible")
    own = parent.Mark(3, 54.0, 55.0, (1, 1), False, "role_or_bout")
    angles = np.zeros((700, 2))
    angles[548:598, 1] = np.pi / 2
    angles[610:, 1] = np.pi / 3
    sensor = {"p": np.ones(700), "M": np.ones((700, 3))}

    def trial(extra):
        flag = bool(history(m, [own] + extra, {3, 4}))
        return measure(m, flag, angles, sensor, (0, 70), [], [], 0)

    first = trial([])
    assert first.own and abs(first.residual()) < 1e-12
    angles[610:, 1] = 0
    second = trial([parent.Mark(4, 61.0, 61.5, (1, 1), False, "role_or_bout")])
    assert (first.own, first.deep, first.prior, first.trend, first.gap) == (
        second.own,
        second.deep,
        second.prior,
        second.trend,
        second.gap,
    )
    assert abs(second.residual() - 0.5) < 1e-12


if __name__ == "__main__":
    test_cutoff()
    run(Path(sys.argv[1]))
