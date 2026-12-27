"""One unchanged forecast against context, date mix and annotation controls."""

import runpy
import sys
from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

c = runpy.run_path(str(Path(__file__).with_name("challenge.py")))
s = c["s"]


def constant(rows):
    days = Counter(r.day for r in rows)
    total = F(0)
    for r in sorted(rows, key=lambda x: abs(x.f)):
        total += F(1, len(days) * days[r.day])
        if total >= F(1, 2):
            return abs(r.f)
    raise ValueError("empty")


def params(train):
    return c["best"](c["curve"](train))[0], constant(train)


def block(r):
    return r.key[0], r.roles


def score(v, models):
    groups = s["grouping"](v, block)
    errors = []
    for r in v:
        k, level = models.get(r.day, models[None])
        g = abs(r.f)
        # Under uniform shifts each d in this block visits this target once.
        context = mean(abs(g - k * t.d) for t in groups[block(r)])
        errors.append((abs(g - r.d), abs(g - k * r.d), abs(g - level), context))
    return errors


def audit(v, models, full=False):
    if not v:
        print("empty")
        return
    errors = score(v, models)
    byday = s["grouping"](range(len(v)), lambda i: v[i].day)
    days = {day: s["average"]([errors[i] for i in ids]) for day, ids in byday.items()}
    keep, k, flat, context = s["average"](days.values())
    oracle = constant(v)
    oracle_loss = mean(
        mean(abs(abs(r.f) - oracle) for r in v if r.day == day) for day in days
    )
    gains = [a - b for a, b, _, _ in days.values()]
    print(
        "n days wins / keep k flat rotated / gains / oracle level,loss",
        len(v),
        len(days),
        sum(g > 0 for g in gains),
        s["ms"](
            keep, k, flat, context, keep - k, flat - k, context - k, oracle, oracle_loss
        ),
    )
    if full:
        print(
            " reductions >20,100,250; >100 same order",
            *[sum(r.d - abs(r.f) > x for r in v) for x in (20000, 100000, 250000)],
            sum(0 < r.f < r.d - 100000 for r in v),
        )
        a, b, z, t = s["average"](errors)
        print(" pooled gains", s["ms"](a - b, z - b, t - b))
        for day, (a, b, z, t) in sorted(days.items()):
            print(" day", day, len(byday[day]), s["ms"](a - b, z - b, t - b))
    return keep, k, flat, context


def compare(base, other):
    original = {r.key: r for r in base}
    newer = {r.key: r for r in other}
    overlap = original.keys() & newer.keys()
    same = [
        (original[k], newer[k])
        for k in overlap
        if original[k].target == newer[k].target
    ]
    print(
        " shared keys,targets; direction/shrink switches on same targets",
        len(overlap),
        len(same),
        sum((a.f < 0) != (b.f < 0) for a, b in same),
        sum((abs(a.f) < a.d) != (abs(b.f) < b.d) for a, b in same),
    )


def ample(v):
    days = Counter(r.day for r in v)
    return [r for r in v if days[r.day] >= 3]


def get(clips, **kwargs):
    return s["complete"](s["collect"](clips, **kwargs))


def run(data):
    panels = s["api"]["data"](data)
    train = get(panels["fit"])
    frozen = {None: params(train)}
    print("k and fixed gap us", *frozen[None])
    folds = frozen | {
        d: params([r for r in train if r.day != d])
        for d in sorted({t.day for t in train})
    }
    for name, clips in panels.items():
        print("---", name)
        models = folds if name == "fit" else frozen
        v = get(clips)
        audit(v, models, True)
        for disjoint, strict in [
            (False, False),
            (True, False),
            (False, True),
            (True, True),
        ]:
            x = get(clips, space=disjoint, strict=strict)
            for min3 in [False, True]:
                if disjoint or strict or min3:
                    print(" disjoint strict min3", disjoint, strict, min3, end=" ")
                    audit(ample(x) if min3 else x, models)
        for shift in [-20000, 20000]:
            print(" shift", shift, end=" ")
            x = get(clips, delta=shift)
            audit(x, models)
            compare(v, x)
        if name in ("fit", "later"):
            x = get([[replace(r, who=int(r.who == 1)) for r in clip] for clip in clips])
            print(" binary", end=" ")
            audit(x, models)
            compare(v, x)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
