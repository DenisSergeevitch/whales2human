"""Paired forecast errors on the same opportunities, with equal day weights."""

from collections import Counter, defaultdict
from itertools import product

import numpy as np


def fit(cases):
    """Fit once on development. Predict the fractional residual from available context."""
    x = np.array([c.features() for c in cases])
    center, scale = x.mean(0), x.std(0)
    scale[scale < 1e-10] = 1
    z = (x - center) / scale
    y = np.array([c.outcome / c.b.period - 1 for c in cases])
    coef = np.linalg.solve(z.T @ z + 10 * np.eye(x.shape[1]), z.T @ (y - y.mean()))

    def forecast(c):
        return c.b.period * (1 + y.mean() + ((c.features() - center) / scale) @ coef)

    return forecast


def by(cases, field="day"):
    groups = defaultdict(list)
    for c in cases:
        groups[getattr(c.rec, field)].append(c)
    return dict(sorted(groups.items()))


def predictions(c, model=None):
    p, d, last = c.b.period, c.correction, c.b.gaps[-1]
    forecasts = {
        "median": p,
        "adjusted": p + d,
        "opposite": p - d,
        "anticipated": p + c.projected,
        "last": last,
        "last_plus": last + d,
        "blend": (p + last) / 2,
        "blend_plus": (p + last) / 2 + d,
        "lag2": c.b.gaps[-2],
        "lag2_plus": c.b.gaps[-2] + d,
    }
    if model:
        base = model(c)
        forecasts.update(context=base, context_plus=base + d, innovation=base + d - c.projected)
    return forecasts


def saving(c):
    e = c.outcome - c.b.period
    return 1000 * (abs(e) - abs(e - c.correction))


def average(cases, measure=saving):
    return np.mean([np.mean([measure(c) for c in g]) for g in by(cases).values()])


def uncertainty(values):
    """Resample whole recording days. Sign flips need day-effect symmetry."""
    x = np.asarray(values)
    boot = np.random.default_rng(482).choice(x, size=(19999, len(x))).mean(1)
    if len(x) <= 16:
        flips = np.array(list(product((-1, 1), repeat=len(x))))
        tail = np.mean(flips @ x >= x.sum() - 1e-10)
    else:
        flips = np.random.default_rng(483).choice([-1, 1], size=(99999, len(x)))
        tail = (1 + np.sum(flips @ x >= x.sum() - 1e-10)) / 100000
    return np.percentile(boot, [2.5, 97.5]), (x.sum() - x) / (len(x) - 1), tail


def rotations(scored):
    # Rotate dimensionless phases in file order, reapply on each anchor's own period.
    rng = np.random.default_rng(481)
    sims = np.zeros(9999)
    mutable = 0
    days = by(scored)
    for group in days.values():
        for seq in by(group, "name").values():
            p = np.array([c.b.period for c in seq])
            err = np.array([c.outcome for c in seq]) - p
            frac = np.array([c.phase - 0.5 for c in seq]) * 0.1
            if np.ptp(frac) > 0:
                mutable += len(seq)
            vals = [np.sum(abs(err) - abs(err - p * np.roll(frac, k))) for k in range(len(seq))]
            sims += rng.choice(vals, size=len(sims)) * 1000 / (len(group) * len(days))
    return mutable, sims.mean(), (1 + np.sum(sims >= average(scored) - 1e-10)) / 10000


def show(label, rows):
    if rows:
        print(f"  {label} n={len(rows)} days={len(by(rows))} gain={average(rows):+.6f}")
    else:
        print(f"  {label} n=0")


def readiness(cases):
    """At issue the decision can be made from marks through the phase cutoff."""
    from predict import ARRAY, BUOY, distance

    cutoff = [c for c in cases if c.status != "before_cut"]
    ready = [c for c in cutoff if c.issue <= c.rec.end + 0.038 + 1e-10]
    print(
        "  at cutoff",
        len(cutoff),
        "through issue",
        len(ready),
        "too late",
        sum(c.status == "in_buffer" for c in ready),
    )
    gate = ARRAY if cases[0].rec.source == "array" else BUOY
    ok = [
        c
        for c in ready
        if c.target
        and c.target.corroboration is not None
        and distance(c.b.end.feature, c.target.feature) <= gate.inner
    ]
    uses = Counter((c.rec.name, c.target.locator) for c in ok)
    show("including late, unique corroborated", [c for c in ok if uses[c.rec.name, c.target.locator] == 1])


def describe(cases, model=None, extension=False):
    scored = [c for c in cases if c.status == "scored"]
    issued = [c for c in cases if c.status not in ("before_cut", "in_buffer")]
    if cases and cases[0].rec.source in ("array", "buoy"):
        readiness(cases)
    for side in (True, False):
        group = [c for c in issued if (c.correction < 0) == side]
        print("early" if side else "late/tie", dict(sorted(Counter(c.status for c in group).items())))
    if issued:
        for sign in (-1, 1):
            bound = average(
                issued,
                lambda c, sign=sign: saving(c) if c.status == "scored" else sign * 1000 * abs(c.correction),
            )
            print(f"  unresolved bound {sign:+d} {bound:+.6f}")
    if not scored:
        print("No scored returns")
        return
    groups = by(scored)
    x = np.array([average(g) for g in groups.values()])
    n = len(scored)
    wins = sum(saving(c) > 1e-9 for c in scored)
    losses = sum(saving(c) < -1e-9 for c in scored)
    print(
        f"n={n} days={len(groups)} days10={sum(len(g) >= 10 for g in groups.values())}",
        f"wins/losses/ties={wins}/{losses}/{n - wins - losses} mean={x.mean():+.6f}",
        f"pooled={np.mean(list(map(saving, scored))):+.6f}",
    )
    for name in predictions(scored[0], model):
        mae = average(scored, lambda c, name=name: 1000 * abs(c.outcome - predictions(c, model)[name]))
        print(f"  {name:14s} {mae:.6f}")
    m, null, tail = rotations(scored)
    print(f"  rotations movable={m} mean={null:+.6f} upper={tail:.6f}")
    if len(x) > 1:
        ci, loo, tail = uncertainty(x)
        print(
            f"  bootstrap=[{ci[0]:+.6f},{ci[1]:+.6f}] leave-day-out=[{min(loo):+.6f},{max(loo):+.6f}]",
            f"sign-flip upper={tail:.6f}",
        )
    for group in by(scored, "encounter").values():
        print(f"  {group[0].rec.day} {group[0].rec.encounter} n={len(group)} gain={average(group):+.6f}")
    for early in (True, False):
        show("early" if early else "late/tie", [c for c in scored if (c.correction < 0) == early])
    show("also local returns", [c for c in cases if c.status in ("scored", "local_only")])
    show(
        "all nine corroborated",
        [c for c in scored if all(m.corroboration is not None for m in c.a.marks + c.b.marks)],
    )
    if scored[0].rec.source == "array":
        show(
            "blind sensor on both anchors and return",
            [c for c in scored if c.a.end.blind and c.b.end.blind and c.target.blind],
        )
        show("lead over 100 ms", [c for c in scored if c.target.time - c.a.end.time > 0.1])

    def before(c):
        # A diagnostic only. The cue came AFTER the gap being 'predicted'.
        err = c.b.gaps[-1] - sum(c.b.gaps[:2]) / 2
        return 1000 * (abs(err) - abs(err - c.correction))

    print(f"  preceding B placebo={average(scored, before):+.6f}")
    if scored[0].rec.source == "array":
        prior = {
            "2017-07-16",
            "2017-07-31",
            "2017-08-11",
            "2017-08-19",
            "2017-09-04",
            "2017-09-17",
            "2017-09-18",
            "2017-10-02",
            "2017-10-25",
            "2017-10-28",
            "2017-11-07",
            "2017-12-01",
        }
        show("excluding F01/#55/#74 dates", [c for c in scored if c.rec.day not in prior])
    if extension:
        from tetra import manifest

        prior_files = {r["file"][:-5] for r in manifest("test")}
        show("new files", [c for c in scored if c.rec.encounter not in prior_files])
        show("new dates", [c for c in scored if c.rec.day in ("2023-12-21", "2024-01-05")])
    elif scored[0].rec.source == "buoy" and scored[0].rec.day != "2023-12-29":
        prior = (
            "2023-11-30",
            "2023-12-01",
            "2023-12-03",
            "2023-12-07",
            "2023-12-11--22",
            "2023-12-14",
            "2023-12-15--23",
            "2023-12-24",
            "2023-12-28",
            "2024-01-01",
            "2024-01-08",
            "2024-01-11",
        )
        show(
            "excluding overlapping windows",
            [c for c in scored if not (c.rec.name.startswith(prior) and "_120_" in c.rec.name)],
        )
        show("strict date screen", [c for c in scored if c.rec.day in ("2023-12-22", "2024-01-04")])
    for k in (0, 0.5, 1, 2):

        def injected(c, k=k):
            err = c.outcome - c.b.period + k * c.correction
            return 1000 * (abs(err) - abs(err - c.correction))

        print(f"  imposed {k} times the shift on fixed labels: {average(scored, injected):+.6f}")
    for flag in (min, max):
        c = flag(scored, key=saving)
        print(
            f"  {flag.__name__} {c.rec.name} B={c.b.end.locator} A={c.a.end.locator}",
            f"next={c.target.locator} gain={saving(c):+.6f}",
        )


def decoy_summary(data):
    """Pair each shifted day with its observed day. Never pool different supports."""
    real = by([c for c in data[0] if c.status == "scored"])
    diffs, mid, matched, pairs = [], [], [], 0
    for shift, cases in data.items():
        if shift == 0:
            continue
        decoy = by([c for c in cases if c.status == "scored"])
        common = sorted(real.keys() & decoy.keys())
        if common:
            lhs = np.mean([average(real[day]) for day in common])
            rhs = np.mean([average(decoy[day]) for day in common])
            diffs.append(lhs - rhs)
            mid.append(rhs)
            matched.append(lhs)
            pairs += len(common)
    if diffs:
        print(
            f"  {len(diffs)} whole-stream shifts, {pairs} matched day-shifts",
            f"mean actual={np.mean(matched):+.6f} shifted={np.mean(mid):+.6f}",
            f"shifts at least as good={sum(d <= 1e-10 for d in diffs)}",
        )
