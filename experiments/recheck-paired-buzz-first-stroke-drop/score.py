"""Frozen forecasts on minute summaries. Source rows are written only to --cases."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, replace
import json
from math import ceil, inf, isfinite, log
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source import PAIRS, PRIMARY, Row, original, repair, pin, DIGESTS, np

LABELS = ("B", "A", "U", "N")


@dataclass
class Case:
    group: str
    a: str
    b: str
    t: int
    issue: str
    x: int | None = None
    h: tuple = ()
    c: tuple = ()
    label: str | None = None
    indices: tuple = ()
    earlier: str | None = None
    future: int | None = None
    locators: tuple = ()
    pred: tuple = ()
    q: float | None = None


class Tag:
    def __init__(self, rows, stop):
        self.time = [row.time for row in rows]
        self.rows = {row.time: row for row in rows}
        self.stop = stop

    def read(self, t, count, step=60):
        rows = [self.rows.get(t + step * i) for i in range(count)]
        if any(row is None or not row.baseline or row.time >= self.stop for row in rows):
            return None
        return rows

    def movement(self, t):
        i = bisect_right(self.time, t) - 1
        if i < 0 or t - self.time[i] >= 60:
            return None
        h = self.time[i]
        window = self.read(h - 240, 5)
        if window is None:
            return None
        depths = tuple(row.depth for row in window)
        strokes = tuple(row.stroke for row in window[:-1])
        if (not all(map(isfinite, depths)) or depths[-1] < 100
                or any(not isfinite(x) or x < 0 for x in strokes)
                or not 0 < strokes[-2] <= strokes[-1]):
            return None
        age, truncated = self.age(h)
        changes = tuple(y - x for x, y in zip(depths, depths[1:]))
        return h, depths[-1], strokes, changes, age, truncated, strokes[-2]

    def age(self, h):
        for age in range(21):
            sample = self.read(h - 60 * age, 1)
            if sample is None or not isfinite(sample[0].depth):
                return age - 1, 1
            if sample[0].depth < 20:
                return age, 0
        return 20, 0

    def acoustic(self, end, count):
        i = bisect_right(self.time, end - 60) - 1
        if i < 0 or end - 60 - self.time[i] >= 60:
            return None
        chosen = self.time[i]
        rows = self.read(chosen - (count - 1) * 60, count)
        if rows is None or any(row.buzz not in (0, 1) for row in rows):
            return None
        return rows

    def drop(self, t, floor):
        i = bisect_left(self.time, t)
        if i == len(self.time) or self.time[i] - t >= 60:
            return None
        rows = self.read(self.time[i], 4)
        if rows is None or any(not isfinite(row.stroke) or row.stroke < 0 for row in rows[:3]):
            return None
        index = next((j for j, row in enumerate(rows[:3]) if row.stroke < floor), -1)
        return index, tuple(row.loc for row in rows)


def outcome(a, b, strict=False):
    if a < 0 and b < 0:
        return "N"
    if a < 0 or b < 0:
        if strict or max(a, b) == 2:
            return "U"
        return "B" if a < 0 else "A"
    if abs(a - b) < 2:
        return "U"
    return "A" if a < b else "B"


def collect(tags, pairs, shift=0, strict=False):
    result = []
    for first, second in pairs:
        first_rows = [replace(row, time=row.time + shift) for row in tags[first]]
        second_rows = tags[second]
        stop = min((row.time for row in first_rows + second_rows if row.exposed), default=inf)
        devices = {first: Tag(first_rows, stop), second: Tag(second_rows, stop)}
        left = ceil(max(first_rows[0].time, second_rows[0].time) / 60) * 60
        right = min(first_rows[-1].time, second_rows[-1].time)
        for b, a in sorted(((first, second), (second, first))):
            ta, tb = devices[a], devices[b]
            for t in range(left, right + 1, 60):
                case = Case(first, a, b, t, "A movement")
                result.append(case)
                ma = ta.movement(t)
                if ma is None:
                    continue
                case.issue = "B movement"
                mb = tb.movement(t)
                if mb is None:
                    continue
                case.issue = "A acoustic"
                ca = ta.acoustic(t - 30, 3)
                if ca is None:
                    continue
                u = ca[-1].time + 60
                case.issue = "B acoustic"
                cb = tb.acoustic(u - 60, 2)
                if cb is None:
                    continue

                ha, za, sa, da, agea, cuta, fa = ma
                hb, zb, sb, db, ageb, cutb, fb = mb
                case.issue, case.x = "issued", int(ca[-1].buzz)
                case.h = (*sb, zb, *db, ageb, cutb, *(row.buzz for row in cb), t - hb)
                case.c = (*case.h, *sa, za, za - zb, *da, agea, cuta,
                          ca[0].buzz, ca[1].buzz, t - u, t - ha)
                case.locators = (ta.rows[ha].loc, tb.rows[hb].loc,
                                 tuple(row.loc for row in ca), tuple(row.loc for row in cb))
                ya, yb = ta.drop(t, fa), tb.drop(t, fb)
                if ya is None or yb is None:
                    continue
                case.indices = ya[0], yb[0]
                case.locators += ya[1], yb[1]
                case.label = outcome(*case.indices, strict)
                early = t - 420
                ea, eb = ta.movement(early), tb.movement(early)
                if ea is not None and eb is not None:
                    la, lb = ta.drop(early, ea[-1]), tb.drop(early, eb[-1])
                    if la is not None and lb is not None:
                        case.earlier = outcome(la[0], lb[0], strict)
                future = ta.acoustic(t + 390, 1)
                if future is not None:
                    case.future = int(future[0].buzz)
    return result


def nudge(c, residual):
    weight = 1.25 ** residual
    p = np.array([c[0] * weight, c[1] / weight, c[2], c[3]])
    return p / p.sum()


def model(cases):
    by_group = defaultdict(list)
    for item in cases:
        if item.label is not None:
            by_group[item.group].append(item)
    groups = sorted({case.group for case in cases})
    if any(not by_group[group] for group in groups):
        return False
    for held in groups:
        pools = {g: sorted(by_group[g], key=lambda c: (c.b, c.t, c.a))
                 for g in groups if g != held}
        for feature in ("h", "c"):
            matrix = {g: np.asarray([getattr(c, feature) for c in pool], dtype=float)
                      for g, pool in pools.items()}
            union = np.vstack(list(matrix.values()))
            center, scale = union.mean(axis=0), union.std(axis=0)
            scale[scale == 0] = 1
            matrix = {g: (data - center) / scale for g, data in matrix.items()}
            labels = {g: np.array([LABELS.index(c.label) for c in pool]) for g, pool in pools.items()}
            buzz = {g: np.array([c.x for c in pool]) for g, pool in pools.items()}
            for item in (c for c in cases if c.group == held and c.issue == "issued"):
                v = (np.asarray(getattr(item, feature)) - center) / scale
                values, cues = [], []
                for g, data in matrix.items():
                    distances = np.sum((data - v) ** 2, axis=1)
                    nearest = np.argsort(distances, kind="stable")[:30]
                    counts = np.bincount(labels[g][nearest], minlength=4) + .5
                    values.append(counts / counts.sum())
                    cues.append((buzz[g][nearest].sum() + .5) / (len(nearest) + 1))
                p = np.mean(values, axis=0)
                if feature == "h":
                    item.pred = (tuple(p),)
                else:
                    item.q = float(np.mean(cues))
                    item.pred += (tuple(p), tuple(nudge(p, item.x - item.q)))
    return True


def loss(item, model_i, conditional=False):
    index = LABELS.index(item.label)
    p = item.pred[model_i]
    return -log(p[index] / (sum(p[:2]) if conditional else 1))


def average(values):
    return float(np.mean(values)) if len(values) else None


def effect(cases, cue, label):
    arms = [[((v := getattr(c, label)) == "B") - (v == "A")
             for c in cases if getattr(c, cue) == value] for value in (0, 1)]
    return {"n": [len(x) for x in arms],
            "effect": average(arms[1]) - average(arms[0]) if all(arms) else None}


def describe(data):
    summary = {}
    for g in sorted({c.group for c in data}):
        candidates = [c for c in data if c.group == g]
        scored = [c for c in candidates if c.label is not None]
        ordered = [c for c in scored if c.label in LABELS[:2]]
        earlier = [c for c in scored if c.earlier is not None]
        future = [c for c in scored if c.future is not None]
        summary[g] = {
            "exclusions": dict(Counter(c.issue for c in candidates if c.issue != "issued")),
            "abstentions": [sum(c.issue == "issued" and c.label is None and c.x == x
                               for c in candidates) for x in (0, 1)],
            "counts": [[sum(c.x == x and c.label == y for c in scored) for y in LABELS]
                       for x in (0, 1)],
            "directions": {b: [[sum(c.b == b and c.x == x and c.label == y for c in scored)
                                for y in LABELS] for x in (0, 1)]
                           for b in sorted({c.b for c in candidates})},
            "ordered_two_drops": [sum(c.label == y and min(c.indices) >= 0 for c in ordered)
                                  for y in LABELS[:2]],
            "loss": [average([loss(c, i) for c in scored if c.pred]) for i in range(3)],
            "ordered_loss": [average([loss(c, i, True) for c in ordered if c.pred]) for i in range(3)],
            "wins_ties_losses": [sum((loss(c, 2) > loss(c, 1)) - (loss(c, 2) < loss(c, 1)) == sign
                                      for c in scored if c.pred) for sign in (-1, 0, 1)],
            "contrast": effect(scored, "x", "label"),
            "earlier_matched": [effect(earlier, "x", "label"), effect(earlier, "x", "earlier")],
            "future_matched": [effect(future, "x", "label"), effect(future, "future", "label")],
            "earlier_ordered": [sum(c.label == y for c in earlier) for y in LABELS[:2]],
            "future_ordered": [sum(c.label == y for c in future) for y in LABELS[:2]],
        }
    return summary


def rotate(cases):
    grouped = defaultdict(list)
    for c in cases:
        if c.label is not None and c.pred:
            grouped[c.group, c.b, c.a].append(c)
    if not grouped:
        return None
    data, runs = [], []
    for key in sorted(grouped):
        last = None
        for c in sorted(grouped[key], key=lambda item: item.t):
            if last is None or c.t - last > 60:
                runs.append([])
            runs[-1].append(len(data))
            data.append(c)
            last = c.t
    context = np.array([c.pred[1] for c in data])
    x = np.array([c.x - c.q for c in data])
    y = np.array([LABELS.index(c.label) for c in data])
    counts = Counter(c.group for c in data)
    weights = np.array([1 / (len(counts) * counts[c.group]) for c in data])
    keys = np.arange(len(data))
    rng = np.random.default_rng(26122622)

    def score(residual):
        powers = 1.25 ** residual
        p = context.copy()
        p[:, 0] *= powers
        p[:, 1] /= powers
        return float(np.dot(weights, np.log(p[keys, y] / p.sum(axis=1))))

    observed = score(x)
    hits = 0
    for _ in range(499):
        shifted = x.copy()
        for run in runs:
            offset = rng.integers(len(run))
            shifted[run] = np.roll(x[run], offset)
        hits += score(shifted) >= observed
    return {"tail": (1 + hits) / 500, "hits": hits,
            "movable": sum(len(run) for run in runs if np.ptp(x[run]) > 0)}


def common(versions):
    keyed = [{(c.group, c.a, c.b, c.t): c for c in cases if c.label is not None and c.pred}
             for cases in versions]
    shared = sorted(set.intersection(*(set(index) for index in keyed)))
    return {"total": len(shared),
            "scores": [describe([index[k] for k in shared]) for index in keyed]} if shared else {}


def test_logic():
    assert outcome(0, 2) == "A" and outcome(2, 0) == "B"
    assert outcome(0, 1) == outcome(1, 1) == outcome(-1, 2) == "U"
    assert outcome(-1, 0) == "B" and outcome(-1, 0, True) == "U"
    assert outcome(-1, -1) == "N"
    rows = [Row(t, t + 900, 120., float(3 if t < 0 else 1), 0., True, False)
            for t in range(-600, 601, 60)]
    altered = [replace(r, stroke=19., buzz=1.) if r.time >= 0 else r for r in rows]
    full, future = Tag(rows, inf), Tag(altered, inf)
    assert full.movement(0) == future.movement(0)
    assert full.acoustic(-30, 3) == future.acoustic(-30, 3)
    assert full.drop(0, 3)[0] == 0 and future.drop(0, 3)[0] == -1
    assert Tag([r for r in rows if r.time != 60], inf).drop(0, 3) is None
    assert Tag(rows, 180).drop(0, 3) is None


def main():
    parser = argparse.ArgumentParser()
    for name in ("s160w", "s148m", "plots"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--published-only", action="store_true",
                        help="Development run without the optional PDF extraction dependency")
    args = parser.parse_args()
    test_logic()
    pin(args.s148m, DIGESTS[1])
    pin(args.plots, DIGESTS[2])
    raw = original(args.s160w)
    versions = [
        ("primary", raw, PRIMARY, 0, False),
        ("minus20", raw, PRIMARY, -20, False),
        ("plus20", raw, PRIMARY, 20, False),
        ("strict", raw, PRIMARY, 0, True),
        ("published", raw, PAIRS, 0, False),
    ]
    qc = None
    if not args.published_only:
        filled, masked, qc = repair(args.s160w, args.s148m, args.plots, raw)
        versions.extend((("restored", filled, PAIRS, 0, False),
                         ("excluded", masked, PAIRS, 0, False)))
    case_sets = {}
    summary = {"repair": qc}
    for version, data, pairs, shift, strict in versions:
        cases = collect(data, pairs, shift, strict)
        case_sets[version] = cases
        fitted = model(cases)
        summary[version] = {"fitted": fitted, "groups": describe(cases)}
        if version == "primary":
            summary[version]["rotation"] = rotate(cases)
    if qc is not None:
        summary["common_versions"] = common([case_sets[key] for key in
                                             ("published", "restored", "excluded")])
    if args.cases:
        with args.cases.open("w", encoding="utf-8") as file:
            for version, cases in case_sets.items():
                for case in cases:
                    file.write(json.dumps({"version": version, **asdict(case)}) + "\n")
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
