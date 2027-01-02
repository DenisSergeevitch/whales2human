"""Prefix forecasts on one S19A tag per spent date. See plan.md."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal as D
from math import log
from pathlib import Path
from statistics import fmean

TAGS = [
    "106a",
    "114b",
    "119a",
    "061b",
    "078a",
    "085a",
    "090a",
    "091a",
    "097a",
    "100b",
    "103a",
    "115b",
    "133a",
    "134a",
]
PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


@dataclass(frozen=True)
class Call:
    line: int
    role: int
    times: tuple

    @property
    def s(self):
        return self.times[0]


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Wrong S19A version")
    blocks = defaultdict(list)
    counts = Counter()
    with path.open(newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            tag = row["Tag"][2:]
            if tag not in TAGS:
                counts["other tag"] += 1
                continue
            times = [D(row["TsTo"])]
            for j in range(1, int(row["nClicks"])):
                gap = D(row.get(f"ICI{j}") or 0)
                if gap < D(".015"):
                    counts["truncated"] += 1
                    break
                times.append(times[-1] + gap)
            key = tag, row["REC"], row["Bout"], tag == "091a" and times[0] >= 6432
            blocks[key].append(Call(i, int(row["Whale"]), tuple(times)))
            counts["selected"] += 1
            counts["marks"] += len(times)
    print("input", len(blocks), dict(counts))
    return {k: sorted(v, key=lambda a: (a.s, a.line)) for k, v in blocks.items()}


def collision(a, block, margin, end=D("Infinity")):
    return any(
        abs(x - y) <= margin
        for c in block
        if c.line != a.line
        for y in c.times
        if y <= end
        for x in a.times
        if x <= end
    )


@dataclass(frozen=True)
class Opening:
    block: tuple
    a: Call
    r: Call
    n: int
    x: tuple  # one vector for each issue
    extended: bool

    @property
    def group(self):
        return "090a" if self.block[0] == "091a" else self.block[0]


def opening(key, a, r):
    before = [t for t in r.times if t < a.s]
    n = len(before)
    if n < 3 or before[-1] > a.s - D(".4"):
        return None
    features, vectors = [], []
    for j in range(1, min(n, len(a.times))):
        gap = a.times[j] - a.times[j - 1]
        ref = before[j] - before[j - 1]
        if a.times[j] > a.s + D("1.35") or 5 * abs(gap - ref) > ref:
            break
        features.extend((log(gap), log(gap / ref)))
        vectors.append(tuple(features))
    extended = (
        len(vectors) == n - 1
        and len(a.times) > n
        and a.times[n] - a.times[n - 1] < D(".4")
    )
    return Opening(key, a, r, n, tuple(vectors), extended)


@dataclass(frozen=True)
class Pair:
    o: Opening
    older: Call
    last: Call
    deadline: D
    x: tuple
    reason: str
    b: Call | None

    @property
    def order(self):
        return self.o.a.times[1], self.o.a.line, self.last.line

    @property
    def late(self):
        return self.b.s > self.deadline


def issues(key, block, a, counts):
    past = defaultdict(list)
    for c in block:
        if c.s < a.s:
            past[c.role].append(c)
    own = past.pop(a.role, [])
    if not own or not 2 <= a.s - own[-1].s <= 10:
        counts["no R"] += 1
        return
    o = opening(key, a, own[-1])
    if not o or not o.x:
        counts["no n" if not o else "no matching second"] += 1
        return
    h = a.times[1]
    activity = sum(a.s - 8 <= c.s < a.s for c in block)
    eligible = False
    for role, history in past.items():
        if len(history) < 2:
            continue
        older, last = history[-2:]
        p = last.s - older.s
        deadline = last.s + D("1.25") * p
        if not D(".5") <= p <= 8 or deadline <= a.s:
            continue
        eligible = True
        x = (
            log(p),
            float((a.s - last.s) / p),
            float((h - last.s) / p),
            log(a.s - o.r.s),
            log(o.n),
            log(1 + activity),
        )
        reason = ""
        if h >= deadline:
            reason = "deadline"
        elif any(c.role == role and a.s <= c.s <= h for c in block):
            reason = "started"
        elif any(c.role == a.role and a.s < c.s <= h for c in block):
            reason = "restart"
        elif collision(a, block, D(".002"), h):
            reason = "collision"
        b = next(
            (c for c in block if c.role == role and a.s <= c.s <= last.s + 12), None
        )
        yield Pair(o, older, last, deadline, x, reason, b)
    if not eligible:
        counts["no B clock"] += 1


def challenge(pair, block):
    h, line, last = pair.order
    past = [
        replace(c, times=tuple(t for t in c.times if t <= h)) for c in block if c.s <= h
    ]
    a = next(c for c in past if c.line == line)

    def replay(view):
        return next(
            v for v in issues(pair.o.block, view, a, Counter()) if v.last.line == last
        )

    v = replay(past)
    assert (v.x, v.reason, v.o.x[0], v.o.n) == (
        pair.x,
        pair.reason,
        pair.o.x[0],
        pair.o.n,
    )
    if not pair.reason:
        assert replay(past + [Call(-1, pair.last.role, (h,))]).reason == "started"


def collect(blocks):
    counts, locked = Counter(), set()
    pairs = sorted(
        (
            p
            for key, block in blocks.items()
            for a in block
            for p in issues(key, block, a, counts)
        ),
        key=lambda p: p.order,
    )
    scores = []
    for p in pairs:
        challenge(p, blocks[p.o.block])
        if p.reason:
            counts[p.reason] += 1
        elif p.last.line in locked:
            counts["locked"] += 1
        else:
            locked.add(p.last.line)
            if p.b:
                scores.append(p)
            else:
                counts["unknown"] += 1
    print("flow", len(pairs), dict(counts), "scored", len(scores))
    return {p.o.a.line: p.o for p in pairs}, pairs, scores


def distance(x, y):
    return sum(abs(a - b) for a, b in zip(x, y))


def ranks(data):
    # Precompute label-free distances. Omitted groups cannot enter either fit.
    return {
        i: sorted(
            (j for j in data if data[i][0] != data[j][0]),
            key=lambda j: (distance(data[i][1], data[j][1]), j),
        )
        for i in data
    }


def forecasts(calls, order, details):
    out = {}
    counts = Counter()
    losses = defaultdict(list)
    for i, o in calls.items():
        steps = []
        first = None
        for k in range(2, len(o.x) + 2):
            train = [j for j in order[o.n, k][i] if j in calls]
            m = len(train)
            hits = sum(calls[j].extended for j in train)
            near = sum(calls[j].extended for j in train[:25])
            p = (hits + 1) / (m + 2)
            q = (near + 1) / 27 if m >= 25 else p
            if m < 25:
                counts["unsupported"] += 1
            elif first is None and (near + 1) * (m - hits + 1) >= 2 * (hits + 1) * (
                26 - near
            ):
                first = k
                counts["warning"] += 1
                counts["hit"] += o.extended
                counts["majority"] += q >= 0.5
                # Post hoc: would even zero extensions in 25 suffice?
                counts["automatic"] += m - hits + 1 >= 52 * (hits + 1)
                counts["empty"] += near == 0
            steps.append((p, q))
            if details:
                print("issue", i, k, o.n, int(o.extended), m, p, q, first)
        counts["issues"] += len(steps)
        losses[o.group].append(
            [fmean((s[c] - o.extended) ** 2 for s in steps) for c in (0, 1)]
        )
        out[i] = first, steps
    return out, counts, losses


def timing(pairs, out, details):
    days = defaultdict(Counter)
    for p in pairs:
        o = p.o
        d = days[o.block[0]]
        d["pairs"] += 1
        if len(o.x) < o.n - 1:
            continue
        d["repeat"] += 1
        if not o.extended:
            d["later"] += len(o.a.times) > o.n
            continue
        d["extra"] += 1
        k, steps = out[o.a.line]
        margins = []
        if not p.b:
            d["unknown"] += 1
        else:
            extra = (p.b.s - o.a.times[o.n]) * 1000
            d["early"] += extra <= 0
            d["by second"] += p.b.s <= o.a.times[1]
            if k is None:
                d["no warning"] += 1
                d["early unwarned"] += extra <= 0
            else:
                lead = (p.b.s - o.a.times[k - 1]) * 1000
                d["warn first"] += lead > 0
                d["early reached"] += extra <= 0 < lead
                if details and extra <= 0 < lead:
                    print("advance", o.a.line, "B issue exclusion", p.reason or "none")
                d["warn100"] += lead > 100
                d["early100"] += extra <= 0 and lead > 100
                d["warn tie band"] += abs(lead) <= 7
                margins.append(float(lead))
            d["extra100"] += extra > 100
            d["extra tie band"] += abs(extra) <= 7
            margins.append(float(extra))
        if details:
            print(
                "extra",
                o.block[0],
                o.a.line,
                p.last.line,
                p.b and p.b.line,
                o.n,
                k,
                steps[k - 2] if k else "-",
                margins,
            )
    return days


def behavior(scores, order, out, details):
    shifted = {}
    blocks = defaultdict(list)
    warnings = {i: out[i[0]][0] == 2 for i in scores}
    for i, p in scores.items():
        blocks[p.o.block, p.o.a.role, p.last.role].append(i)
    for seq in blocks.values():
        for j, i in enumerate(seq):
            shifted[i] = warnings[seq[j - 1]]
    losses, days = defaultdict(list), defaultdict(Counter)
    for i, p in scores.items():
        train = [j for j in order[i] if j in scores][:25]
        prob = (sum(scores[j].late for j in train) + 1) / (len(train) + 2)
        raised = 2 * prob / (1 + prob)
        w = warnings[i]
        pred = [prob, raised if w else prob, raised if shifted[i] else prob]
        errors = [(x - p.late) ** 2 for x in pred]
        losses[p.o.group].append(errors + [errors[0] * w])
        d = days[p.o.block[0]]
        d["scores"] += 1
        d["alerts"] += w
        d["late"] += p.late
        d["alert late"] += w and p.late
        d["changed"] += w != shifted[i]
        if details:
            print("return", *i, p.b.line, int(p.late), w, shifted[i], *pred)
    return days, losses


def means(losses):
    return [
        fmean(col)
        for col in zip(*([fmean(c) for c in zip(*rows)] for rows in losses.values()))
    ]


def main(path, details):
    blocks = read(path)
    calls, pairs, targets = collect(blocks)
    stages = defaultdict(dict)
    for i, o in calls.items():
        for k, x in enumerate(o.x, 2):
            clipped = replace(o.a, times=o.a.times[:k])
            assert opening(o.block, clipped, o.r).x == o.x[: k - 1]
            stages[o.n, k][i] = o.group, x
    order = {stage: ranks(data) for stage, data in stages.items()}
    b_order = ranks({p.order[1:]: (p.o.group, p.x) for p in targets})
    bad = {
        a.line
        for block in blocks.values()
        for a in block
        if collision(a, block, D(".007"))
    }
    for omit in ["none", "close"] + sorted({o.group for o in calls.values()}):
        noisy = bad if omit == "close" else set()
        subset = {
            i: o
            for i, o in calls.items()
            if o.group != omit and i not in noisy and o.r.line not in noisy
        }

        def keep(p, subset=subset, noisy=noisy):
            return p.o.a.line in subset and not any(
                c and c.line in noisy for c in (p.older, p.last, p.b)
            )

        show = omit == "none" and details
        out, count, a_loss = forecasts(subset, order, show)
        days = timing(filter(keep, pairs), out, show)
        scores = {p.order[1:]: p for p in targets if keep(p)}
        results, b_loss = behavior(scores, b_order, out, show)
        if omit == "none":
            print(
                "B intervals",
                len({p.last.line for p in targets}),
                "distinct targets",
                len({p.b.line for p in targets}),
                "A rows",
                len({p.o.a.line for p in targets}),
            )
            for name in ("deadline", "started", "restart", "collision", ""):
                print(
                    "screen",
                    name or "eligible",
                    Counter(out[p.o.a.line][0] == 2 for p in pairs if p.reason == name),
                )
            for p in pairs:
                if p.o.extended and p.b and p.b.s <= p.o.a.times[p.o.n]:
                    if out[p.o.a.line][0] == 2 and p.b.s > p.o.a.times[1]:
                        print(
                            "locked A for interval",
                            p.last.line,
                            [q.o.a.line for q in targets if q.last == p.last],
                        )
                        for c in (p.o.a, p.o.r, p.older, p.last, p.b):
                            for other in blocks[p.o.block]:
                                if c != other and collision(c, [other], D(".007")):
                                    print(
                                        "close",
                                        c.line,
                                        other.line,
                                        "ms",
                                        min(
                                            abs(x - y) * 1000
                                            for x in c.times
                                            for y in other.times
                                        ),
                                    )
                    print(
                        "early",
                        p.o.a.line,
                        p.b.line,
                        "7ms",
                        any(
                            c.line in bad for c in (p.o.a, p.o.r, p.older, p.last, p.b)
                        ),
                        "second margin ms",
                        (p.b.s - p.o.a.times[1]) * 1000,
                    )
            for tag in TAGS:
                print("day", tag, dict(days[tag]), dict(results[tag]))
            for g in a_loss:
                print(
                    "loss",
                    g,
                    means({g: a_loss[g]}),
                    means({g: b_loss[g]}) if g in b_loss else "-",
                )
        a, b = means(a_loss), means(b_loss)
        mixed = sum(
            0 < sum(row[3] > 0 for row in rows) < len(rows) for rows in b_loss.values()
        )
        print(
            omit,
            len(subset),
            sum(o.extended for o in subset.values()),
            dict(count),
            dict(sum(days.values(), Counter())),
            dict(sum(results.values(), Counter())),
        )
        print(
            "fit",
            omit,
            *[f"{v:.9f}" for v in (*a, a[0] - a[1], *b, b[0] - b[1])],
            mixed,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    main(args.csv, args.rows)
