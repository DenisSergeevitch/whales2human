"""Third-role forecast on S19A. See plan.md. Keep --details output private."""

import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction
from itertools import accumulate
from pathlib import Path
from statistics import mean
from typing import NamedTuple

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
BAD = {52, 129, 899, 900, 901, 902}
PAIR = ["106a", "114a", "119a", "078a", "090a"]
PRIMARY = PAIR + ["061b", "085a"]
PREFIX = D(".6")


class Call(NamedTuple):
    i: int
    talk: tuple
    who: str
    t: D
    marks: tuple

    def shape(self):
        x, y, z = self.marks[:3]
        return Fraction(z - 2 * y + x) / Fraction(z - x)


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("S19A version mismatch")
    tags = defaultdict(list)
    with path.open(encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f)):
            tag = r["Tag"][2:]
            if tag[:3] + "a" not in PAIR and tag not in PRIMARY:
                continue
            t = D(r["TsTo"])
            gaps = []
            for j in range(1, 41):
                g = D(r[f"ICI{j}"] or 0)
                if g <= 0:
                    break
                gaps.append(g)
            talk = tag, r["REC"], D(r["Bout"])
            tags[tag].append(Call(i, talk, r["Whale"], t, tuple(accumulate(gaps, initial=t))))
    return {k: sorted(v, key=lambda x: (x.t, x.i)) for k, v in tags.items()}


def clocks(history, decision, c):
    times = defaultdict(list)
    for r in history:
        times[r.who].append(float(r.t))
    gaps = [float(y.t - x.t) for x, y in zip(history[-5:], history[-4:])]
    speed = min(2, max(0.5, sum(gaps[2:]) / sum(gaps[:2])))
    weights = []
    for role, starts in times.items():
        age = float(decision) - starts[-1]
        h = max(0.25, starts[-1] - starts[-2]) if len(starts) > 1 else 4
        recent = 1 / (1 + age / 4)
        weights.append(
            (
                role,
                recent,
                *((1 + len(starts)) * recent / (1 + abs(age / h / s - 1)) for s in (1, speed)),
            )
        )
    return tuple(
        next(w[j] for w in weights if w[0] == c) / sum(w[j] for w in weights) for j in (1, 2, 3)
    )


def direction(delta):
    return int(delta >= Fraction(1, 10)) - int(delta <= Fraction(-1, 10))


def predict(history, future, conflict, delay, radius):
    """future is only the starts after B through decision, never the endpoint."""
    if len(history) < 2:
        return "no A"
    A, B = history[-2:]
    if A.who == B.who or B.t - A.t > 4 or A.t == B.t:
        return "not pair"
    if len({r.t for r in history}) < len(history) or any(r.talk != B.talk for r in history):
        return "boundary/tie"
    prev = history[:-2]
    C = next((r for r in reversed(prev) if r.who not in (A.who, B.who)), None)
    if not C:
        return "no C"
    last = {r.who: r for r in prev}
    if not {A.who, B.who} <= last.keys():
        return "no repeat"
    a, b = last[A.who], last[B.who]
    if any(r.i in BAD for r in history):
        return "fault"
    end, decision = B.t + PREFIX, B.t + delay
    for r in (a, b, A, B):
        if len(r.marks) < 3 or any(
            not D(".015") <= y - x <= PREFIX for x, y in zip(r.marks[:2], r.marks[1:3])
        ):
            return "opening"
        if (r in (a, b) and r.marks[2] >= A.t) or r.marks[2] > end:
            return "late"
    if any(A.t <= t <= end for t in C.marks):
        return "C active"
    if any(conflict(t, r.i, end, radius) for r in (a, b, A, B, C) for t in r.marks if t <= end):
        return "collision"
    old = abs(a.shape() - b.shape())
    d = old - abs(A.shape() - B.shape())
    turn = direction(d)
    if future:
        return ("started" if future[0].t <= end else "buffer", turn, role(future[0], A, B, C))
    if any(end < t <= decision for t in C.marks):
        return "C buffer", turn
    strict = A.marks[2] < B.t and C.t < min(a.t, b.t)
    return {
        "tag": B.talk[0],
        "talk": B.talk,
        "rows": (a.i, b.i, A.i, B.i, C.i),
        "strict": strict,
        "older": C.t < min(a.t, b.t),
        "delta": float(d),
        "cue": turn,
        "flip": direction(old - abs(A.shape() + B.shape())),
        "p": clocks(history, decision, C.who),
    }


def role(r, A, B, C):
    return {A.who: "A", B.who: "B", C.who: "C"}.get(r.who, "other")


def issue(calls, delay, radius, counts):
    marks = sorted((t, r.i) for r in calls for t in r.marks)
    times = [r.t for r in calls]
    by_id = {r.i: r for r in calls}

    def conflict(t, i, limit, width):
        j = bisect_left(marks, (t - width,))
        while j < len(marks) and marks[j][0] <= min(limit, t + width):
            if marks[j][1] != i:
                return True
            j += 1
        return False

    for j, B in enumerate(calls):
        decision = B.t + delay
        h = calls[bisect_left(times, B.t - 30) : j + 1]
        k = bisect_right(times, decision)
        pred = predict(h, calls[j + 1 : k], conflict, delay, radius)
        if not isinstance(pred, dict):
            counts[pred] += 1
            continue
        A, _, C = (by_id[i] for i in pred["rows"][2:])
        nxt = calls[k] if k < len(calls) and times[k] <= decision + 4 else None
        if not nxt:
            result = "missing"
        elif nxt.talk != B.talk:
            result = "boundary"
        elif nxt.i in BAD:
            result = "fault"
        elif conflict(nxt.t, nxt.i, nxt.t + D(".002"), D(".002")):
            result = "contested"
        else:
            result = role(nxt, A, B, C)
        yield dict(pred, next=nxt.i if nxt else None, result=result)


def update(p, sign):
    if not sign:
        return p
    odds = p / (1 - p) * 1.5**sign
    return odds / (1 + odds)


def report(rows, tags, details):
    def resolved(r):
        return r["result"] in ("C", "A", "B", "other")

    def losses(r, y):
        p = r["p"][-1]
        return [(q - y) ** 2 for q in (*r["p"], *(update(p, r[k]) for k in ("cue", "flip", "rot")))]

    def gain(r, y):
        v = losses(r, y)
        return v[2] - v[3]

    days, bounds = [], []
    print(
        "issued",
        len(rows),
        "resolved",
        sum(map(resolved, rows)),
        "older",
        sum(r["older"] for r in rows),
        "rotated changes",
        sum(r["cue"] != r["rot"] for r in rows),
    )
    for sign in (-1, 0, 1):
        sel = [r for r in rows if r["cue"] == sign]
        print(
            sign,
            dict(Counter(r["result"] for r in sel)),
            "days resolved",
            sorted({r["tag"] for r in sel if resolved(r)}),
        )
    print("tag issued resolved C bouts recency clock accelerated cue flip rotated")
    for tag in tags:
        group = [r for r in rows if r["tag"] == tag]
        ok = [r for r in group if resolved(r)]
        print(
            tag,
            len(group),
            len(ok),
            sum(r["result"] == "C" for r in ok),
            len({r["talk"] for r in ok}),
            end=" ",
        )
        if group:
            ranges = [
                [gain(r, r["result"] == "C")] if resolved(r) else [gain(r, 0), gain(r, 1)]
                for r in group
            ]
            bounds.append([mean(f(x) for x in ranges) for f in (min, max)])
        if ok:
            days.append([mean(v) for v in zip(*(losses(r, r["result"] == "C") for r in ok))])
            print(*(round(x, 7) for x in days[-1]))
        else:
            print()
    if days:
        print("equal", *(round(mean(x), 7) for x in zip(*days)))
        gains = [d[2] - d[3] for d in days]
        print(
            "gain",
            mean(gains),
            "delete in nonempty order",
            [mean(gains[:i] + gains[i + 1 :]) for i in range(len(days))] if len(days) > 1 else "NA",
        )
        print("pooled", mean(gain(r, r["result"] == "C") for r in rows if resolved(r)))
    if bounds:
        print("all-issued bounds", *map(mean, zip(*bounds)))
    if details:
        for r in rows:
            p = update(r["p"][-1], r["cue"])
            print(
                r,
                "forecast",
                p,
                "miss",
                (p >= 0.5) != (r["result"] == "C") if resolved(r) else "NA",
            )


def verify_cutoffs(rows, data):
    # Rebuild the annotated prefix, stripping even later clicks of earlier calls.
    for r in rows:
        calls = data[r["tag"]]
        B = next(x for x in calls if x.i == r["rows"][3])
        limit = B.t + D(".8")
        prefix = [
            x._replace(marks=tuple(t for t in x.marks if t <= limit)) for x in calls if x.t <= limit
        ]

        def find(sample, index=B.i):
            return next(
                (x for x in issue(sample, D(".8"), D(".002"), Counter()) if x["rows"][3] == index),
                None,
            )

        rebuilt = find(prefix)
        assert rebuilt and all(rebuilt[k] == r[k] for k in rebuilt if k not in ("next", "result"))
        assert find(prefix + [Call(-1, B.talk, "inserted", limit, (limit,))]) is None
    print("truncations and exact-cutoff vetoes", len(rows))


def run(data, tags, delay=".8", radius=".002", details=False):
    counts, groups = Counter(), defaultdict(list)
    rows = []
    for tag in tags:
        for r in issue(data[tag], D(delay), D(radius), counts):
            groups[r["talk"]].append(r)
            rows.append(r)
    for group in groups.values():
        for j, r in enumerate(group):
            r["rot"] = group[j - 1]["cue"]
    print(tags, delay, radius, "starts", len(rows) + counts.total(), dict(counts))
    report(rows, tags, details)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = read(args.csv)
    primary = run(data, PRIMARY, details=args.details)
    verify_cutoffs(primary, data)
    print("distinct rows in five-call histories", len({i for r in primary for i in r["rows"]}))
    print(
        "outcomes by C before both prior openings (post hoc)",
        Counter((r["older"], r["cue"], r["result"]) for r in primary),
    )
    print("changes in classification and mirror disagreements (post hoc)")
    print(Counter((r["cue"], r["flip"], r["result"]) for r in primary if r["cue"] != r["flip"]))
    print(
        "positive forecasts (clock, updated)",
        Counter(
            (r["p"][-1] >= 0.5, update(r["p"][-1], r["cue"]) >= 0.5)
            for r in primary
            if r["result"] in ("C", "A", "B", "other")
        ),
    )
    print("strict subset")
    report([r for r in primary if r["strict"]], PRIMARY, False)
    run(data, PRIMARY, radius=".010")
    run(data, PRIMARY, delay="1.1")
    run(data, PAIR)
    run(data, [t[:3] + "b" for t in PAIR])
