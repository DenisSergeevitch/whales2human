"""T-175 transfer. Use only a different year or whole other experiments as peers."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from itertools import permutations
from math import isfinite
from pathlib import Path
from statistics import mean

import rdata

TRAIN = {"1": ("sw19_241a", "sw19_241b"), "3": ("sw19_244a", "sw19_245a"),
         "8": ("sw19_255b", "sw19_255c"), "9": ("sw19_259a", "sw19_259b")}
TEST = {"2005-07-18": ("sw05_199a", "sw05_199b", "sw05_199c"),
        "2017-07-01": ("sw17_182a", "sw17_182b"), "2017-07-05": ("sw17_186a", "sw17_186b")}
FILES = {
    "Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
    "Manuscript_mtab_etab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "Data_Sheet_1.ZIP": "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
}
SCALES = (200, 200, 50, 50, 50, 5, 5, 5, 1, 1)
B_ONLY = (0, 2, 3, 5, 6, 8, 9)
MIN = 600  # integer tenths of a second
K = 25


def checked(folder, name):
    path = folder / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[name]:
        raise ValueError(f"Unexpected release of {name}")
    return path


@dataclass(frozen=True)
class Minute:
    tag: str
    row: int                 # 1-based position in mtab, before any filtering
    time: int
    z: float
    strokes: float
    starts: float            # binary in 2019, count otherwise
    baseline: bool
    elapsed: float           # audit only
    buzz_time: float         # audit only

    @property
    def valid(self):
        return self.baseline and isfinite(self.starts)

    @property
    def positive(self):
        return int(self.starts > 0)


def read(folder, groups):
    training = groups == TRAIN
    name = "Supplementary_data.Rdata" if training else "Manuscript_mtab_etab.Rd"
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda x, attrs: x}
    data = rdata.read_rda(checked(folder, name), constructor_dict=classes)
    table = data["mtab"]
    tags = {tag: {} for group in groups.values() for tag in group}
    for i, row in enumerate(table.itertuples(), 1):
        tag = row.ind if training else row.Tag_ID
        if tag not in tags:
            continue
        if training:
            start, n, fl = row.datetime, row.BUZZ_pres, row.fluken
            base = bool(data["fitBool_baseline"][i - 1])
            elapsed = busy = float("nan")
        else:
            start, n, fl = row.Start_UTC, row.nBUZZ, row.fl_rate
            base = row.Session == "Baseline"
            elapsed, busy = row.sfromtot, row.BUZZ_prop
        t = round(10 * start)
        if abs(10 * start - t) > .001 or t in tags[tag]:
            raise ValueError(f"Ambiguous time on {tag} row {i}")
        if isfinite(n) and (n < 0 or n % 1 or (training and n > 1)):
            raise ValueError(f"Invalid start flag on {tag} row {i}")
        tags[tag][t] = Minute(tag, i, t, row.depth_first, fl, n, base, elapsed, busy)
    for tag, rows in tags.items():
        first = min(rows)
        if any((t - first) % MIN for t in rows):
            raise ValueError(f"Inconsistent bin phase on {tag}")
    print(name, "rows", len(table), "selected", sum(map(len, tags.values())))
    return tags


@dataclass(frozen=True)
class Case:
    group: str
    a: Minute
    b: Minute
    x: tuple
    cue: int
    gap: int
    later: int | None


def window(track, t, offsets):
    rows = [track.get(t + offset * MIN) for offset in offsets]
    return rows if all(r and r.valid for r in rows) else None


def select(tags, groups):
    counts, cases = Counter(), []
    for group, members in groups.items():
        for donor, recipient in permutations(members, 2):
            a, b = tags[donor], tags[recipient]
            phase = min(a) % MIN
            for t, now in sorted(b.items()):
                history = window(b, t, (-3, -2, -1))
                if not history:
                    counts["B history"] += 1
                    continue
                old, prev, last = history
                if not last.positive:
                    counts["no B start"] += 1
                    continue
                # A cue ends >=30 s before the beginning of B's last positive bin.
                s = t - 1500 - (t - 1500 - phase) % MIN
                earlier = window(a, s, (-1, 0))
                if not earlier:
                    counts["A coverage"] += 1
                    continue
                prior, cue = earlier
                if not prior.positive:
                    counts["no prior A"] += 1
                    continue
                if not isfinite(now.z) or not all(isfinite(m.z) and isfinite(m.strokes)
                                                  for m in history + earlier):
                    counts["fields"] += 1
                    continue
                x = (now.z, cue.z, now.z - last.z, last.z - prev.z, cue.z - prior.z,
                     last.strokes, prev.strokes, cue.strokes, old.positive, prev.positive)
                follow = window(b, t, (0, 1))
                if not follow:
                    counts["follow-up"] += 1
                    continue
                gap = int(all(m.starts == 0 for m in follow))
                future = window(a, s, (5, 6))  # post-outcome diagnostic only
                later = 1 - future[1].positive if future and future[0].positive else None
                cases.append(Case(group, cue, now, x, 1 - cue.positive, gap, later))
    print("first exclusions", dict(counts), "eligible", len(cases),
          "B decisions", len({c.b.row for c in cases}))
    return cases


def clip(p):
    return min(1., max(0., p))


def predict(cases, bank):
    out = []
    for c in cases:
        def peers(indices):
            def distance(r):
                return (sum(abs(c.x[i] - r.x[i]) / SCALES[i] for i in indices), r.b.row)
            return sorted((r for r in bank if r.group != c.group), key=distance)[:K]

        full = peers(range(len(SCALES)))
        if len(full) < K:
            continue
        p = mean(r.gap for r in full)
        r = mean(r.cue for r in full)
        b_only = mean(q.gap for q in peers(B_ONLY))
        adjusted = [clip(p + .10 * (flag - r)) for flag in (0, 1)]
        errors = [(value - c.gap) ** 2 for value in adjusted]
        out.append(dict(group=c.group, A=c.a.tag, B=c.b.tag, Arow=c.a.row, Brow=c.b.row,
                        buffer_s=(c.b.time - c.a.time - 2 * MIN) / 10,
                        cue=c.cue, gap=c.gap, guard=c.x[-1], rise10=int(c.x[2] <= -10),
                        later=c.later, p_B=b_only, p=p, r=r, adjusted=adjusted[c.cue],
                        B_only=(b_only - c.gap) ** 2, base=(p - c.gap) ** 2,
                        actual=errors[c.cue], loss0=errors[0], loss1=errors[1],
                        future=errors[c.later] if c.later is not None else None))
    print("abstentions", len(cases) - len(out))
    for rows in by(out, "A", "B").values():
        total = sum(v["cue"] for v in rows)
        for v in rows:
            # At any fixed position each other flag visits once over all nonzero shifts.
            f = (total - v["cue"]) / (len(rows) - 1) if len(rows) > 1 else v["cue"]
            v["rotated"] = (1 - f) * v["loss0"] + f * v["loss1"]
    return out


def by(rows, *keys):
    groups = defaultdict(list)
    for v in rows:
        groups[tuple(v[k] for k in keys)].append(v)
    return groups


def weights(rows):
    # One vote per group, then per recipient decision. Donors share that vote.
    groups = by(rows, "group")
    for group in groups.values():
        targets = by(group, "Brow")
        for target in targets.values():
            for v in target:
                yield v, 1 / (len(groups) * len(targets) * len(target))


def losses(rows, cols):
    return [sum(w * v[k] for v, w in weights(rows)) for k in cols]


def describe(rows):
    counts = []
    for flag in (0, 1):
        gaps = [v["gap"] for v in rows if v["cue"] == flag]
        counts.append(f"{sum(gaps)}/{len(gaps)}")
    decisions = by(rows, "Brow")
    return [len(rows), len(decisions), sum(q[0]["gap"] for q in decisions.values()), *counts]


def report(label, rows, groups):
    cols = ["B_only", "base", "actual", "rotated"]
    if label == "later":
        cols.append("future")
    print(label, "pairs decisions gaps repeat break", *cols, "gain")
    parts = by(rows, "group")
    for key in [*groups, "equal"]:
        sample = rows if key == "equal" else parts.get((key,), [])
        if not sample or (key == "equal" and len(parts) != len(groups)):
            print(key, "incomplete")
            continue
        values = losses(sample, cols)
        print(key, *describe(sample), *(f"{v:.8f}" for v in [*values, values[1] - values[2]]))


def gain(rows):
    base, actual = losses(rows, ["base", "actual"])
    return base - actual


def sensitivity(results, cases):
    for (group,), sample in by(results, "group").items():
        other = [v for v in results if v["group"] != group]
        print("omit", group, "gain", f"{gain(other):+.8f}")
    largest = max(by(results, "group").values(), key=lambda s: len(by(s, "Brow")))
    group = largest[0]["group"]
    removed = defaultdict(set)
    for c in cases:
        if c.group == group:
            t, s = c.b.time, c.a.time
            for lo, hi in [(t - 1800, t + 1200), (s - 600, s + 600)]:
                for block in range(lo // 6000, (hi - 1) // 6000 + 1):
                    removed[block].add((c.a.row, c.b.row))
    for block, drop in sorted(removed.items()):
        kept = [v for v in results if (v["Arow"], v["Brow"]) not in drop]
        value = f"{gain(kept):+.8f}" if len(by(kept, "group")) == len(TEST) else "incomplete"
        print("drop", datetime.fromtimestamp(block * 600, timezone.utc).isoformat(),
              len(drop), len(by(kept, "Brow")), value)


def bound(rows):
    # The clipped squared loss is quadratic between successive saturation points.
    terms = [(w, v["gap"], v["p"], v["cue"] - v["r"]) for v, w in weights(rows)]
    stops = {(int(x > 0) - p) / x for w, y, p, x in terms if x}
    edges = [0., *sorted(c for c in stops if 0 < c < .1), .1]
    candidates = edges.copy()
    for lo, hi in zip(edges, edges[1:]):
        active = [(w, x, y - p) for w, y, p, x in terms if 0 < p + x * (lo + hi) / 2 < 1]
        a = sum(w * x * x for w, x, residual in active)
        b = sum(w * x * residual for w, x, residual in active)
        if a and lo < b / a < hi:
            candidates.append(b / a)

    def loss(c):
        return sum(w * (y - clip(p + c * x)) ** 2 for w, y, p, x in terms)

    best = min(candidates, key=loss)
    print("diagnostic optimum", f"{best:.10f}", "max saving", f"{loss(0) - loss(best):+.10f}")


def audit(folder, tags, cases):
    # Same deployments in S101B, measured from recording start, all btab rows.
    import io
    import zipfile
    from bisect import bisect_left

    starts = defaultdict(list)
    with zipfile.ZipFile(checked(folder, "Data_Sheet_1.ZIP")) as z:
        with z.open("IsojunnoMiller_2018_btab.csv") as f:
            for v in csv.DictReader(io.TextIOWrapper(f, newline="")):
                if v["ind"] in tags:
                    starts[v["ind"]].append(round(1000 * float(v["sfromtot"])))
    used, breaks, gaps = set(), set(), set()
    for c in cases:
        a, b = tags[c.a.tag], tags[c.b.tag]
        past = window(a, c.a.time, (-1, 0))
        history = window(b, c.b.time, (-3, -2, -1))
        outcome = window(b, c.b.time, (0, 1))
        used.update(m.row for m in past + history + outcome)
        if c.cue:
            breaks.add((c.a.row,))
        if c.gap:
            gaps.add(tuple(m.row for m in outcome))
    minutes = {}
    print("audit tag origin_UTC known missing nBUZZ btab all-count-diffs used count-diffs flag-diffs")
    for tag, track in tags.items():
        times = sorted(starts[tag])
        origins, diffs, changed, known = set(), [], [], []
        for m in track.values():
            minutes[m.row] = m
            lo = round(m.elapsed * 1000)
            origins.add(100 * m.time - lo)
            if isfinite(m.starts):
                n = bisect_left(times, lo + 60000) - bisect_left(times, lo)
                known.append(m.starts)
                if n != m.starts:
                    diffs.append(m.row)
                if (n > 0) != bool(m.positive):
                    changed.append(m.row)
        if len(origins) != 1:
            raise ValueError(f"Inconsistent elapsed times for {tag}")
        origin = datetime.fromtimestamp(origins.pop() / 1000, timezone.utc)
        print(tag, origin.isoformat(), len(known), len(track) - len(known), int(sum(known)),
              len(times), len(diffs), sum(m.row in used for m in track.values()),
              sorted(used.intersection(diffs)), sorted(used.intersection(changed)))
    for label, blocks in [("A breaks", breaks), ("B gaps", gaps)]:
        counts = Counter()
        for block in blocks:
            values = [minutes[i].buzz_time for i in block]
            if any(v > 0 for v in values):
                counts["buzz time"] += 1
            elif all(v == 0 for v in values):
                counts["zero"] += 1
            else:
                counts["unknown"] += 1
        print(label, len(blocks), dict(counts))


def replay(folder):
    tags = read(folder, TRAIN)
    bank = select(tags, TRAIN)
    out = predict(bank, bank)
    expected = [451, 451, 58, "38/323", "20/128"]
    rounded = [round(x, 6) for x in losses(out, ["base", "actual", "rotated"])]
    if describe(out) != expected or rounded != [.106263, .104917, .107559]:
        raise ValueError(f"T-175 replay failed: {describe(out)}, {rounded}")
    return bank, out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--replay", action="store_true")
    mode.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", type=Path, help="CSV outside the project")
    args = parser.parse_args()
    bank, results = replay(args.folder)
    groups = TRAIN
    if args.transfer:
        groups = TEST
        tags = read(args.folder, groups)
        cases = select(tags, groups)
        results = predict(cases, bank)
        audit(args.folder, tags, cases)
        if len(by(results, "group")) == len(groups):
            sensitivity(results, cases)
            bound(results)
    print("A B pairs decisions gaps repeat break")
    for pair, rows in by(results, "A", "B").items():
        print(*pair, *describe(rows))
    report("all", results, groups)
    report("guard", [v for v in results if v["guard"]], groups)
    report("later", [v for v in results if v["later"] is not None], groups)
    report("no rise >=10m", [v for v in results if not v["rise10"]], groups)
    if args.details and results:
        with args.details.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=results[0])
            writer.writeheader()
            writer.writerows(results)


if __name__ == "__main__":
    main()
