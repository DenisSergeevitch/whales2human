"""Frozen stagger diagnostics; timestamps and losses in microseconds."""

import argparse
import csv
import hashlib
import random
import runpy
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import pairwise, product
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
api = runpy.run_path(str(HERE.parent / "duet" / "duet.py"))
S = 1_000_000
H = S // 2
GUARD = 600_000
CAP = 3 * H
LIMIT = GUARD + 8 * S


def contrast(d, f):
    signed = abs(f - d) - abs(f - d / 2)
    absolute = abs(abs(f) - d) - abs(abs(f) - d / 2)
    # If B overtakes A the signed gain is always d/2, even far apart.
    excess = 2 * max(0, min(-f, d) - d / 2)
    if signed - absolute != excess:
        raise ValueError("loss identity")
    return signed, absolute, excess


@dataclass(frozen=True)
class Entry:
    key: tuple
    roles: tuple
    d: int
    match: bool
    kind: str
    f: int | None
    target: tuple

    @property
    def day(self):
        return self.key[0][:6]


def collect(clips, delta=0, space=False, strict=False):
    rows = []
    for q in api["build"](clips, delta=delta, space=space):
        d = q.b.t - q.a.t
        if not H < d <= CAP or (strict and not api["strict"](q)):
            continue
        a, b = q.future
        kind = "both" if a and b else "A" if a else "B" if b else "none"
        rows.append(
            Entry(
                q.key,
                (q.a.who, q.b.who),
                d,
                q.same,
                kind,
                b.t - a.t if a and b else None,
                tuple(e.i if e else None for e in q.future),
            )
        )
    return rows


def mirror(clips):
    out = {}
    for clip in clips:
        seq = sorted(clip, key=lambda q: q.t)
        mult = Counter(q.t for q in seq)
        for a, b in pairwise(seq):
            d = b.t - a.t
            if not H < d <= CAP or a.who == b.who:
                continue
            if any(
                mult[q.t] != 1 or not q.g or not 20000 <= q.g[0] <= GUARD
                for q in (a, b)
            ):
                continue
            roles = (a.who, b.who)
            window = [
                q for q in seq if q.who in roles and a.t - LIMIT <= q.t <= b.t + LIMIT
            ]
            if any(
                a.t - GUARD <= q.t < a.t or b.t < q.t <= b.t + GUARD for q in window
            ):
                continue
            past = [
                max((q.t for q in window if q.who == w and q.t < a.t), default=None)
                for w in roles
            ]
            future = [
                min((q.t for q in window if q.who == w and q.t > b.t), default=None)
                for w in roles
            ]
            if None in past + future:
                continue
            out[a.rec, a.i, b.i] = (
                d,
                abs(past[1] - past[0]),
                abs(future[1] - future[0]),
            )
    return out


def verify_reverse(clips):
    back = mirror([[replace(c, t=-c.t) for c in clip] for clip in clips])
    direct = mirror(clips)
    if direct != {(rec, b, a): (d, f, p) for (rec, a, b), (d, p, f) in back.items()}:
        raise ValueError("reflection did not exchange past and future")
    return direct


def grouping(rows, fn):
    grouped = defaultdict(list)
    for r in rows:
        grouped[fn(r)].append(r)
    return grouped


def margins(r, typical):
    g = abs(r.f)
    keep, half, flat = abs(g - r.d), abs(g - r.d / 2), abs(g - typical)
    switched = half if r.match else flat
    return (
        g,
        keep,
        half,
        flat,
        switched,
        *contrast(r.d, r.f),
        flat - half,
        flat - switched,
    )


def average(rows):
    return tuple(map(mean, zip(*rows, strict=True)))


def loss(rows, train, develop=False):
    stats = []
    for day, group in grouping(rows, lambda r: r.day).items():
        typical = median(abs(t.f) for t in train if not develop or t.day != day)
        stats.append(average([margins(r, typical) for r in group]))
    return average(stats)


def rotate(rows, n=1999):
    rng = random.Random(1604)
    days = Counter(r.day for r in rows)
    blocks = grouping(rows, lambda r: (r.key[0], r.roles)).values()
    # Integer weights via LCM keep equality exact on identity draws.
    import math

    scale = math.lcm(*days.values())
    moved = 0
    costs = []
    for block in blocks:
        if len({r.d for r in block}) > 1:
            moved += len(block)
        factor = scale // days[block[0].day]
        costs.append(
            [
                factor
                * sum(
                    abs(2 * abs(r.f) - block[(i + k) % len(block)].d)
                    for i, r in enumerate(block)
                )
                for k in range(len(block))
            ]
        )
    real = sum(b[0] for b in costs)
    sims = [sum(rng.choice(b) for b in costs) for _ in range(n)]
    return (
        moved,
        mean(sims) / (2 * len(days) * scale),
        (1 + sum(t <= real for t in sims)) / (n + 1),
    )


def array(rows, strict):
    groups = defaultdict(list)
    deny = {"double", "endfire"}
    if strict:
        deny.update({"edge", "turning"})
    for row in rows:
        if float(row["likely"]) < 0.5 or deny.intersection(row["flags"].split()):
            continue
        groups[row["encounter"]].append(
            (int(Decimal(row["start"]) * S), Decimal(row["delay_ms"]))
        )
    pairs = []
    separated = 0
    issued = 0
    for enc, marks in groups.items():
        marks.sort()
        counts = Counter(t for t, d in marks)
        for k, ((s, x), (t, y)) in enumerate(pairwise(marks)):
            if (
                not H < t - s <= CAP
                or counts[s] != 1
                or counts[t] != 1
                or abs(x - y) <= (4 if strict else 1)
            ):
                continue
            separated += 1
            targets = {}
            veto = False
            for u, h in marks[k + 2 :]:
                if u > t + LIMIT:
                    break
                for band in (x, y):
                    if abs(band - h) <= Decimal("0.5"):
                        if u <= t + GUARD:
                            veto = True
                        targets.setdefault(band, u)
            if veto:
                continue
            issued += 1
            if len(targets) == 2:
                pairs.append((enc, abs(targets[x] - targets[y])))
    dates = {n[:10] for n, g in pairs}
    if strict and len(pairs) >= 25 and len(dates) >= 4:
        print("descriptive only: close", sum(g <= H for n, g in pairs))
    return (
        sum(map(len, groups.values())),
        len(groups),
        len({key[:10] for key in groups}),
        separated,
        issued,
        len(dates),
        len(pairs),
    )


def hawaii(root):
    for line in (HERE / "hawaii.tsv").read_text().splitlines():
        digest, name, _ = line.split("\t")
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    with (root / "hawaii.csv").open() as fh:
        rows = list(csv.DictReader(fh))
    print(
        "Hawaii: raw,encounters,likely =",
        len(rows),
        len({r["encounter"] for r in rows}),
        sum(float(r["likely"]) >= 0.5 for r in rows),
    )
    print("retained,encounters,dates,separated,issued,complete_dates,both")
    for strict in (True, False):
        for name, f in [
            ("all", rows),
            ("development", [r for r in rows if len(r["encounter"]) == 10]),
            ("other", [r for r in rows if len(r["encounter"]) > 10]),
        ]:
            print("strict" if strict else "relaxed", name, *array(f, strict))


def complete(rows):
    return [r for r in rows if r.f is not None]


def stats(v):
    return (
        len(v),
        sum(r.f < 0 for r in v),
        sum(abs(r.f) < r.d for r in v),
        sum(r.f == 0 for r in v),
        sum(abs(r.f) <= H for r in v),
        sum(2 * abs(r.f) < r.d for r in v),
        sum(2 * abs(r.f) == r.d for r in v),
    )


def bounds(rows):
    n, _, lower, *_ = stats(complete(rows))
    return lower, lower + len(rows) - n, len(rows)


def omit(v, train, dev):
    days = sorted({r.day for r in v})
    if len(days) < 2:
        return float("nan"), float("nan")
    runs = [loss([r for r in v if r.day != d], train, dev) for d in days]
    return min(s[6] for s in runs), min(s[8] for s in runs)


def arrow(direct):
    if not direct:
        return (float("nan"),) * 3
    byday = defaultdict(list)
    for (rec, _, _), (_, p, g) in direct.items():
        byday[rec[:6]].append(min(p, CAP) - min(g, CAP))
    terms = [mean(v) for v in byday.values()]
    n = len(terms)
    minimum = (
        min((mean(terms[:i] + terms[i + 1 :]) for i in range(n)), default=float("nan"))
        if n > 1
        else float("nan")
    )
    tail = (
        sum(
            abs(sum(row)) >= abs(sum(terms)) - 1e-7
            for row in product(*[(t, -t) for t in terms])
        )
        / 2**n
    )
    return mean(terms), minimum, tail


def ms(*nums):
    return " ".join(f"{x / 1000:.3f}" for x in nums)


def report(name, rows, train, dev=False, full=False):
    v = complete(rows)
    kind = Counter(t.kind for t in rows)
    print(
        name,
        "both/A/B/neither",
        *[kind[k] for k in ("both", "A", "B", "none")],
        "shrink bounds",
        *bounds(rows),
    )
    if not v:
        return
    print(name, "score", len({r.day for r in v}), *stats(v), ms(*loss(v, train, dev)))
    if not full:
        return
    print(" omit-min half-vs-keep/flat", ms(*omit(v, train, dev)))
    moved, shift, tail = rotate(v)
    print(" rotated movable/meanErrorMs/tail", moved, ms(shift), tail)
    print(
        " pooled signed/unsigned/excess", ms(*average([contrast(r.d, r.f) for r in v]))
    )
    print(
        " equal-gap / positive-order same-gap / flip without shrink",
        sum(abs(r.f) == r.d for r in v),
        sum(r.f == r.d for r in v),
        sum(r.f <= -r.d for r in v),
    )
    for label, group in sorted(grouping(rows, lambda r: r.day).items()):
        dayv = complete(group)
        if dayv:
            print(" date", label, len(group), *stats(dayv), ms(*loss(dayv, train, dev)))
        else:
            print(" date", label, len(group), "no complete")
    for flag in [False, True]:
        report(" match=" + str(flag), [r for r in rows if r.match == flag], train, dev)
    for key, select in [("loss", min), ("win", max)]:
        q = select(v, key=lambda r: contrast(r.d, r.f)[1])
        print(
            " example",
            key,
            *q.key,
            *q.target,
            "d f signed unsigned excess",
            ms(q.d, q.f, *contrast(q.d, q.f)),
        )


def report_mirror(name, clips):
    m = verify_reverse(clips)
    if not m:
        print("mirror", name, "empty")
        return

    def describe(x):
        return (
            len(x),
            sum(p < d for d, p, g in x),
            sum(g < d for d, p, g in x),
            sum(g < p for d, p, g in x),
            sum(g == p for d, p, g in x),
            ms(
                mean(p for d, p, g in x),
                mean(g for d, p, g in x),
                mean(min(p, CAP) - min(g, CAP) for d, p, g in x),
            ),
        )

    groups = grouping(list(m.items()), lambda item: item[0][0][:6])
    delta, om, tail = arrow(m)
    print(
        "mirror",
        name,
        "days",
        len(groups),
        "pooled",
        *describe(m.values()),
        "date cap/omit/tail",
        ms(delta, om),
        tail,
    )
    for day, group in sorted(groups.items()):
        print(" mirror-date", day, *describe([v for k, v in group]))


def run(data, archive):
    hawaii(archive)
    panels = api["data"](data)
    train = complete(collect(panels["fit"]))
    print("Training median, ms", ms(median(abs(t.f) for t in train)))
    print(
        "score: days n flips shrink f=0 close underHalf exactHalf | ms zero keep half flat switched signed unsigned excess flat-half flat-switched"
    )
    print(
        "mirror: n prevShrink nextShrink nextSmaller equal | ms prev next cappedDifference"
    )
    for name, clips in panels.items():
        print("---", name)
        dev = name == "fit"
        report(name, collect(clips), train, dev, True)
        report_mirror(name, clips)
        for label, opts in [
            ("disjoint", {"space": True}),
            ("strict-complete-only", {"strict": True}),
            ("minus20", {"delta": -20000}),
            ("plus20", {"delta": 20000}),
        ]:
            report(label, collect(clips, **opts), train, dev)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    run(args.data, args.archive)

# END
