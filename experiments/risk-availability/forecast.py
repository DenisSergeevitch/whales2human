"""Forecast checks. Learned quantities are rebuilt without the outer test date."""

from collections import defaultdict
from fractions import Fraction as Q
from statistics import mean

from curves import calibration, excess, learned, monotone
from samples import GOAL, gain, groups, macro
from transport import step

MODES = (
    "plain",
    "weights",
    "offset",
    "flag_offset",
    "calibration",
    "group_calibration",
    "excess",
    "shift",
    "rank_excess",
    "rank_shift",
    "history",
    "single",
    "relative",
    "single_relative",
    "rank_weights",
    "history_flag",
)


def history(rows):
    x = [r.x for r in rows]
    v = x.copy()
    for g in groups(rows):
        for k, i in enumerate(g):
            assert all(rows[j].q.now <= rows[i].q.now for j in g[: k + 1])
            v[i] = sorted(x[j] for j in g[: k + 1])[k // 2]
    return v


def train_fn(rows, mode):
    from curves import relative, single_step

    if mode in ("single", "single_relative", "relative"):
        x = excess if mode == "single" else relative
        solve = monotone if mode == "relative" else single_step
        return lambda rs: [x(r) for r in rs], solve(rows, x)[0]
    if mode == "rank_weights":
        from transport import family

        w = family(rows)[2]
        return lambda rs: [r.z for r in rs], lambda r, v: step(r, v, w)
    if mode == "history_flag":
        return lambda rs: [int(x > 0) for x in history(rs)], lambda r, v: r.adjust(v)
    if mode == "calibration":
        fn = calibration(rows)
        return lambda rs: [0] * len(rs), lambda r, _x: fn(r, r.p)
    if mode == "group_calibration":
        # Fit P(Y | p,z) monotonically in p within each flag. Only a specification
        # challenge: this changes the dependence on p that #932 held fixed.
        by = {z: calibration([r for r in rows if r.z == z]) for z in (0, 1)}
        return lambda rs: [r.z for r in rs], lambda r, x: by[x](r, r.p)
    if mode == "history":
        from dataclasses import replace

        tr = [replace(r, x=u) for r, u in zip(rows, history(rows), strict=True)]
        return history, monotone(tr, excess)[0]
    signal, predict = learned(rows, mode)
    if mode == "shift" or mode == "rank_shift":
        # Shift control follows #156: rotate the flag and evaluate it against
        # the receiving query's peer table, not against the donor's p.
        return lambda rs: [r.z for r in rs], lambda r, z: predict(r, r.adjust(z))
    return lambda rs: [signal(r) for r in rs], predict


def issue(rows, model):
    feature, adjust = model
    xs = feature(rows)
    out = [adjust(r, v) for r, v in zip(rows, xs, strict=True)]
    assert all(0 <= r.p + s <= 1 for r, s in zip(rows, out, strict=True))
    other = [None] * len(rows)
    for g in groups(rows):
        for i in g:
            r = rows[i]
            other[i] = mean((r.e - adjust(r, xs[j])) ** 2 for j in g if j != i or len(g) == 1)
    return out, other


def report(rows, steps, rot=None, constant=Q(159, 509)):
    d = defaultdict(list)
    for i, (r, s) in enumerate(zip(rows, steps, strict=True)):
        d[r.day].append(
            (
                r.e**2,
                (r.e - s) ** 2,
                rot[i] if rot is not None else Q(0),
                (r.y - constant) ** 2,
                r.y,
            )
        )
    daily = {}
    gains = []
    for day, v in sorted(d.items()):
        b, model, control, flat, events = map(mean, zip(*v, strict=True))
        delta = b - model
        gains.append(delta)
        daily[day] = dict(
            n=len(v),
            misses=sum(t[-1] for t in v),
            base=float(b),
            loss=float(model),
            gain=float(delta),
            exact=str(delta),
            shift=float(control) if rot is not None else None,
        )
    v = mean(gains)
    assert gain(rows, steps) == v
    base = macro(rows, [r.e**2 for r in rows])
    shift_loss = macro(rows, rot) if rot is not None else None
    flat = macro(rows, [(r.y - constant) ** 2 for r in rows])
    drop = [(sum(gains) - x) / (len(gains) - 1) for x in gains] if len(gains) > 1 else []
    clear = [(r, s) for r, s in zip(rows, steps, strict=True) if r.q.clear]
    cg = gain(*zip(*clear, strict=True)) if clear else None
    wins = sum(t > 0 for t in gains)
    gates = {
        "threshold": v >= GOAL,
        "winning_dates": wins >= (5 if len(d) == 7 else len(d) // 2 + 1),
        "omissions": bool(drop) and min(drop) > 0,
        "beats_shift": shift_loss is not None and base - v < shift_loss,
    }
    if len(d) == 7:
        gates["positive_clear"] = cg is not None and cg > 0
        gates["both_flags"] = sum(len({r.z for r in rows if r.day == day}) == 2 for day in d) >= 5
        gates["mixed_slots"] = (
            sum(len(g) for g in groups(rows) if len({rows[i].z for i in g}) > 1) >= 50
        )
        gates["pooled_direction"] = mean(r.y for r in rows if r.z) > mean(
            r.y for r in rows if not r.z
        )
    else:
        gates["beats_constant"] = base - v < flat
        gates["support"] = len(d) >= 4 and len({r.y for r in rows}) == 2
    return dict(
        n=len(rows),
        misses=sum(r.y for r in rows),
        base=float(base),
        loss=float(base - v),
        gain=float(v),
        exact=str(v),
        wins=wins,
        dates=daily,
        omit=list(map(float, drop)),
        gates=gates,
        passes=all(gates.values()),
        gain_clear=None if cg is None else float(cg),
        rotated=None if shift_loss is None else float(shift_loss),
        constant=float(flat),
    )


def evaluate(early, later, alt, folds, mode):
    steps = []
    control = []
    for day, tr in folds.items():
        test = [r for r in early if r.day == day]
        assert not any(r.day == day for r in tr)
        a, b = issue(test, train_fn(tr, mode))
        steps.extend(a)
        control.extend(b)
    assert [r.day for r in early] == sorted(r.day for r in early)
    f = train_fn(early, mode)
    return dict(
        held=report(early, steps, control),
        later=report(later, *issue(later, f)),
        alternate=report(alt, *issue(alt, f)),
    )
