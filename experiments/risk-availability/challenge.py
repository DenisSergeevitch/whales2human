"""Attempt to break the frozen one-step result without changing the rule."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import prod
from statistics import mean

from curves import single_step
from forecast import issue, report
from samples import DAYS, GOAL, LATER, build, gain, groups, read, weights


def rotation_law(data, predict):
    """Exact finite reference under all independent block rotations.
    Identity offsets included. The original #932 nonzero-shift average is separate.
    """
    w = weights(data)
    hist = {Q(0): 1}
    blocks = groups(data)
    changes = 0
    for g in blocks:
        part = Counter()
        for k in range(len(g)):
            total = Q(0)
            for h, i in enumerate(g):
                r = data[i]
                z = predict(r, data[g[(h + k) % len(g)]].x)
                total += w[i] * z * (2 * r.e - z)
            part[total] += 1
        changes += int(len(part) > 1)
        merged = Counter()
        for a, u in hist.items():
            for b, v in part.items():
                merged[a + b] += u * v
        hist = merged
    count = prod(len(g) for g in blocks)
    obs = gain(data, [predict(r, r.x) for r in data])
    assert sum(hist.values()) == count and obs in hist
    ge = sum(v for k, v in hist.items() if k >= obs)
    gt = sum(v for k, v in hist.items() if k > obs)
    return dict(
        total=count,
        different=len(hist),
        variable_blocks=changes,
        as_good=ge,
        better=gt,
        fraction_exact=str(Q(ge, count)),
        tail=float(Q(ge, count)),
        mean_gain=float(sum(k * v for k, v in hist.items()) / count),
    )


def model(fn):
    return lambda xs: [r.x for r in xs], fn


def challenge_sample(rows, fn):
    steps, rot = issue(rows, model(fn))
    s = report(rows, steps, rot)
    context = gain(rows, [mean(fn(r, x) for x in r.peer_x) for r in rows])
    v = Q(s["exact"])
    n = Counter(r.day for r in rows)
    d = len(n)
    changed = 0
    misses = 0
    remove = []
    flip = []
    for i, r in enumerate(rows):
        z = steps[i]
        changed += int(z != 0)
        misses += int(z != 0 and r.y)
        one = z * (2 * r.e - z)
        avg = Q(s["dates"][r.day]["exact"])
        reduced = v + (avg - one) / ((n[r.day] - 1) * d)
        moved = v + (2 * z * (1 - 2 * r.y)) / (n[r.day] * d)
        remove.append((reduced, i))
        flip.append((moved, i))
    novents = [k for k, a in s["dates"].items() if not a["misses"]]
    g = [Q(a["exact"]) for a in s["dates"].values() if a["misses"]]
    mask = [i for i, r in enumerate(rows) if r.day not in novents]
    noevt = sum(Q(v["exact"]) for k, v in s["dates"].items() if k in novents)
    rr = min(remove)
    ff = min(flip)
    # Direct check of the worst deletion.
    assert rr[0] == gain(
        [r for i, r in enumerate(rows) if i != rr[1]],
        [z for i, z in enumerate(steps) if i != rr[1]],
    )
    return dict(
        summary=s,
        context_only=float(context),
        above_context=float(v - context),
        changed=changed,
        misses_changed=misses,
        zero_dates=novents,
        zero_contribution=float(noevt / d),
        zero_share=float(noevt / d / v) if v else None,
        changed_zero=sum(z != 0 and r.day in novents for r, z in zip(rows, steps, strict=True)),
        gain_other_days=float(mean(g)),
        rows_other_days=len(mask),
        hits_under_goal_after_deletion=sum(y < GOAL for y, i in remove),
        worst_deleted_case=rows[rr[1]].q.src,
        worst_deleted_gain=float(rr[0]),
        worst_deleted_day=rows[rr[1]].day,
        worst_flip_case=rows[ff[1]].q.src,
        worst_flip_gain=float(ff[0]),
        flip_below=sum(y < GOAL for y, i in flip),
        reference=rotation_law(rows, fn),
    )


def audit(root, early, later, alt, folds):
    f, params = single_step(early)
    known = {r.q.src: r for r in later + alt}
    assert all(known[r.q.src] == r for r in later + alt)
    values = sorted(known.values(), key=lambda r: (r.day, r.key[0], r.q.now, r.q.src))
    choices = {}
    for a, b, c in product("ba", repeat=3):
        keep = {"sw091" + a, "sw097a", "sw100" + b, "sw115b", "sw133" + c, "sw134a"}
        rs = [r for r in values if r.key[0][:6] in keep]
        result = report(rs, *issue(rs, model(f)))
        choices[a + b + c] = dict(result, dates_count=len(result["dates"]))
    for rs, c in ((later, "bbb"), (alt, "aaa")):
        assert report(rs, *issue(rs, model(f)))["exact"] == choices[c]["exact"]
    sensitivity = {}
    bank = read(root, DAYS)
    tests = read(root, LATER)
    for day, train in folds.items():
        fn, (gain_train, cut, delta) = single_step(train)
        refit = build([r for r in bank if r.day != day], tests)
        assert len(later) == len(refit)
        sensitivity[day] = dict(
            cut_us=cut,
            delta=float(delta),
            main=float(gain(later, [fn(r, r.x) for r in later])),
            alt=float(gain(alt, [fn(r, r.x) for r in alt])),
            main_refit=float(gain(refit, [fn(r, r.x) for r in refit])),
            changed_outcomes=sum(r.y != p.y for r, p in zip(later, refit, strict=True)),
        )
    step_training = {}
    for day in sorted(DAYS.values()):
        block = [r for r in early if r.day == day]
        z = [f(r, r.x) for r in block]
        step_training[day] = dict(
            n=len(block), changed=sum(a != 0 for a in z), gain=float(gain(block, z))
        )
    return dict(
        threshold_us=params[1],
        risk_change=float(params[2]),
        change_exact=str(params[2]),
        inside_gain=float(params[0]),
        training=step_training,
        views=choices,
        shared=len(later) + len(alt) - len(known),
        train_drop=sensitivity,
        main=challenge_sample(later, f),
        alternate=challenge_sample(alt, f),
    )
