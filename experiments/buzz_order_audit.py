"""Exploratory challenges after T-613. Keep the primary forecasts fixed."""

import sys
from dataclasses import replace
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

import numpy as np

study = SimpleNamespace(**run_path(str(Path(__file__).with_name("buzz_order.py"))))
base = study.base


def reuse(group, rows, gain):
    # Link by the positive A minute and require consecutive B targets.
    early = {(r.a, r.b, r.rows[0], r.t): i for i, r in enumerate(rows) if not r.x}
    links = []
    for i, r in enumerate(rows):
        j = early.get((r.a, r.b, r.rows[1], r.t + study.MINUTE))
        if r.x and j is not None:
            links.append((i, j))
    used = np.zeros(len(rows), dtype=bool)
    y = np.array([r.y for r in rows])
    x = np.array([r.x for r in rows])
    first, second = np.array(links, dtype=int).reshape(-1, 2).T
    used[first] = used[second] = True
    assert used.sum() == 2*len(links)
    gap = np.array([not any(r.own[-4:]) for r in rows])
    print("reuse", group, "links, first, second, first-only, second-only", len(links),
          y[first].sum(), y[second].sum(), sum(y[first] > y[second]), sum(y[first] < y[second]),
          "linked and remaining gain", gain[used].mean(), gain[~used].mean())
    for flag in (1, 0):
        k = gap & (x == flag)
        print("gap", group, "01" if flag else "10", y[k].sum(), "/", k.sum())


def first_run(tags, group, rows):
    # Histories already require complete baseline. Check the last bin used on each tag.
    ends = {}
    for name in base.LATE[group]:
        tag = tags[name]
        start = np.flatnonzero(tag.base)[0]
        ends[name] = tag.t[start] + study.MINUTE * np.cumprod(tag.base[start:]).sum()
    return [r for r in rows if r.start + 2*study.MINUTE <= ends[r.a] and r.t < ends[r.b]]


def review_checks(train, samples):
    """Same test decisions and order propensity q, two different starting forecasts."""
    own_scores, nulls, gains = {}, {}, {}
    fixed_rng = np.random.default_rng(701)
    joint_rng = np.random.default_rng(701)
    for group, (rows, x, y, p, q, gain) in samples.items():
        own = base.logistic(base.forecast(train, rows, "own", "y"))
        step = own * (1-own) * (x-q)
        loss = np.mean((y-own-.5*step)**2)
        saved = np.mean((y-own)**2) - loss
        own_scores[group] = (loss, saved, 2*np.mean((y-own)*step), np.mean(step**2))
        print("B update", group, "loss gain", loss, saved, "01-10 predicted observed",
              own[x == 1].mean()-own[x == 0].mean(), y[x == 1].mean()-y[x == 0].mean())

        # Rotating the residual x-q moves both quantities by the same offset.
        fixed = study.rotations(rows, x, q, p, y, fixed_rng)
        joint = study.rotations(rows, x-q, np.zeros_like(q), p, y, joint_rng)
        nulls[group] = np.stack([fixed, joint])
        gains[group] = gain.mean()

    loss, saved, a, b = np.mean(list(own_scores.values()), axis=0)
    w = np.clip(a/(2*b), 0, 1)
    print("B update equal loss gain", loss, saved, "gain without 259",
          np.mean([v[1] for g, v in own_scores.items() if g != "259"]),
          "best weight and saving", w, a*w-b*w*w)

    def counts(groups):
        observed = np.mean([gains[g] for g in groups])
        shifted = np.mean([nulls[g] for g in groups], axis=0)
        return np.sum(shifted >= observed-1e-14, axis=1)

    for g in samples:
        print("context rotations x / joint", g, *counts([g]))
    print("context rotations x / joint equal", *counts(samples), "without 259",
          *counts([g for g in samples if g != "259"]))


def sensitivity(tags, train, offset, original):
    scores, initial, samples = [], {}, {}
    rng = np.random.default_rng(701)
    for g, names in base.LATE.items():
        b = names[1]
        moved = replace(tags[b], t=tags[b].t + offset*10)
        rows = study.decisions({**tags, b: moved}, g, names)
        keys = {(r.a, r.b, *r.rows) for r in rows}
        common = len(keys & original.setdefault(g, keys))
        p, q = (base.logistic(base.forecast(train, rows, "both", k)) for k in ("y", "x"))
        x, y = (np.array([getattr(d, key) for d in rows]) for key in ("x", "y"))
        step = p*(1-p)*(x-q)
        gain = (y-p)**2 - (y-p-.5*step)**2
        scores.append([gain.mean(), 2*np.mean((y-p)*step), np.mean(step**2)])
        print("clock", offset, g, "same lost new gain", common, len(original[g])-common,
              len(keys)-common, gain.mean())
        if offset == 0:
            reuse(g, rows, gain)
            samples[g] = (rows, x, y, p, q, gain)
            print("first baseline", g)
            initial[g] = study.report(g, train, first_run(tags, g, rows), rng, False)
    saved, a, b = np.mean(scores, axis=0)
    print("equal", offset, saved)
    if offset == 0:
        print("first baseline only, exploratory")
        study.summarize(initial)
        review_checks(train, samples)
        _, slope, curvature = scores[0]  # 241 must improve
        limit = slope/curvature
        w = np.clip(a/(2*b), 0, min(1., limit))
        print("241 break-even", limit, "equal-pair upper bound with 241", a*w-b*w*w)


if __name__ == "__main__":
    tags = base.read(Path(sys.argv[1]), False)
    train = [r for g, names in base.EARLY.items() for r in study.decisions(tags, g, names)]
    original = {}
    for shift in (0, -10, 10):
        sensitivity(tags, train, shift, original)
