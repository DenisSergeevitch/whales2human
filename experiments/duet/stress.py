"""Post-score counterexamples, see challenge.md. No refitting to test outcomes."""

import csv
import runpy
import sys
from dataclasses import replace
from itertools import pairwise
from pathlib import Path
from statistics import median

import numpy as np

d = runpy.run_path(str(Path(__file__).with_name("duet.py")))
groups, weights, near = d["groups"], d["weights"], d["NEAR"]


def alternatives(f):
    period = d["DIFF"] * 250000 + f.r.b.t - f.r.a.t
    base = 1.0 + (abs(period) <= 750000)
    u, v = f.t[0].sum(1), f.t[0].sum(0)
    return (
        d["balance"](base * (1.0 + (abs(period) <= 500000)), u, v),
        d["balance"](base * (1.0 + 3 * near), u, v),
    )


def close(f):
    return f.r.b.t - f.r.a.t <= 500000


def actual(r):
    a, b = r.future
    return abs(b.t - a.t) <= 500000


def cue(v, n=1999):
    rng = np.random.default_rng(142212)
    flag = np.array([int(f.r.same) for f in v])
    gain = d["weights"](v) * np.array(
        [np.log2(alternatives(f)[1][f.r.ij] / f.t[2][f.r.ij]) for f in v]
    )
    blocks = groups(range(len(v)), lambda i: (v[i].r.a.rec, v[i].r.a.who, v[i].r.b.who))
    moving = [g for g in blocks.values() if np.ptp(flag[g])]
    true = gain @ flag
    null = []
    for _ in range(n):
        shifted = flag.copy()
        for g in moving:
            shifted[g] = np.roll(flag[g], rng.integers(len(g)))
        null.append(gain @ shifted)
    return (
        sum(map(len, moving)),
        (1 + sum(q >= true - 1e-12 for q in null)) / (1 + n),
        true,
        *np.quantile(null, [0.025, 0.5, 0.975]),
    )


def evaluation(name, v):
    if not v:
        print(name, "empty")
        return
    w = weights(v)
    rows = []
    for f in v:
        tight, always = alternatives(f)
        i, j = f.r.ij
        mat = np.stack([*f.t[1:], tight, always, always if close(f) else f.t[2]])
        ll = np.log2(mat[:, i, j])
        p = mat[:, near].sum(1)
        rows.append(
            [
                ll[1] - ll[0],
                ll[1] - ll[3],
                ll[2] - ll[1],
                ll[2] - ll[4],
                ll[2] - ll[5],
                *((p - near[i, j]) ** 2)[:2],
            ]
        )
    late = [f for f in v if f.r.ij[0] != f.r.ij[1]]
    after = (
        weights(late) @ [d["parts"](f.t, *f.r.ij)[1] for f in late] if late else np.nan
    )
    print(
        name,
        len(v),
        len({f.r.tag for f in v}),
        sum(near[f.r.ij] for f in v),
        sum(actual(f.r) for f in v),
        len(late),
        sum(near[f.r.ij] for f in late),
        sum(actual(f.r) for f in late),
        d["floats"]([*list(w @ np.array(rows)), after]),
    )


def shuffle(clips, rng, local):
    out = []
    for clip in clips:
        new = []
        for g in groups(clip, lambda c: c.who).values():
            steps = [b.t - a.t for a, b in pairwise(g)]
            if local:
                for i in range(int(rng.integers(2)), len(steps) - 1, 2):
                    if rng.integers(2):
                        steps[i], steps[i + 1] = steps[i + 1], steps[i]
            else:
                rng.shuffle(steps)
            t = g[0].t
            new.append(g[0])
            for h, c in zip(steps, g[1:], strict=True):
                t += h
                new.append(replace(c, t=t))
        out.append(sorted(new, key=lambda c: (c.t, c.i)))
    return out


def overlaps(clips):
    return {
        (a.rec, a.i, b.i)
        for clip in clips
        for g in groups(clip, lambda c: c.who).values()
        for a, b in pairwise(g)
        if a.t + a.dur >= b.t
    }


def scored(clips):
    return d["eligible"](d["build"](clips))


def rate(rs):
    return np.mean(
        [np.mean([actual(r) for r in g]) for g in groups(rs, lambda r: r.tag).values()]
    )


def surrogate(clips, local, n=499):
    rng = np.random.default_rng(142213 + int(local))
    orig = scored(clips)
    keys = {r.key for r in orig}
    before = overlaps(clips)
    dates = {r.tag for r in orig}
    ref = rate(orig)
    vals = []
    rates = []
    for _ in range(n):
        fake = shuffle(clips, rng, local)
        rs = scored(fake)
        vals.append(
            [len(rs), sum(r.key in keys for r in rs), len(overlaps(fake) - before)]
        )
        if {r.tag for r in rs} == dates:
            rates.append(rate(rs))
    tail = (1 + sum(h >= ref - 1e-12 for h in rates)) / (1 + len(rates))
    print(
        "adjacent" if local else "global",
        "real, tail (full support only), missing draws, null quantiles",
        round(ref, 6),
        round(tail, 6),
        n - len(rates),
        d["floats"](np.quantile(rates, [0.025, 0.5, 0.975]))
        if rates
        else "unavailable",
    )
    print(
        "all draws: scored, retained issue keys among scored, added overlaps: min/median/max",
        np.quantile(vals, [0, 0.5, 1], axis=0).T.tolist(),
    )


def ipi(row):
    vals = [
        float(row["IPI" + str(i)] or "nan") for i in range(1, int(row["nClicks"]) + 1)
    ]
    good = [a for a in vals if 1 <= a <= 10]
    return median(good) if len(good) >= 3 else None


def identity(v, root):
    with (Path(root) / "retag.csv").open(encoding="utf-8-sig", newline="") as fp:
        value = {
            j: ipi(row)
            for j, row in enumerate(csv.DictReader(fp), 2)
            if row["REC"][:6] in d["TEST"]
        }
    sets = [[], [], [], []]
    for f in v:
        r = f.r
        a, b, x, y = [value[c.i] for c in (r.a, r.b, *r.future)]
        if None in (a, b, x, y):
            continue
        sets[0].append(f)
        if min(abs(a - b), abs(x - y)) <= 0.1 + 1e-12:
            continue
        sets[1].append(f)
        if (a - b) * (x - y) <= 0:
            continue
        sets[2].append(f)
        if abs(x - a) + 1e-12 < abs(x - b) and abs(y - b) + 1e-12 < abs(y - a):
            sets[3].append(f)
    for name, g in zip(
        ("measurable", "separated", "same-order", "both-closer"), sets, strict=True
    ):
        evaluation("IPI-" + name, g)


def run(root):
    data = d["data"](root)
    train = scored(data["fit"])
    print(
        "n dates near exact500 untied nearUntied exactUntied | Duet-Pace Duet-TightPace Extra-Duet Extra-Always4 Extra-CloseStart BrierPace BrierDuet conditionalBitsUntied"
    )
    for name in ["fit", "later", "may"]:
        if name == "fit":
            v = [
                f
                for tag in d["DEV"]
                for f in d["forecast"](
                    [r for r in train if r.tag != tag],
                    [r for r in train if r.tag == tag],
                )
            ]
        else:
            v = d["forecast"](train, scored(data[name]))
        evaluation(name, v)
        print("cue movable/tail/real/quantiles", d["floats"](cue(v)))
        for lag in [True, False]:
            subset = [f for f in v if close(f) == lag]
            label = "close" if lag else "staggered"
            evaluation(label, subset)
            for match in [True, False]:
                evaluation(
                    label + "-match" + str(match),
                    [f for f in subset if f.r.same == match],
                )
        if name == "later":
            for tag in d["TEST"]:
                evaluation("omit-" + tag, [f for f in v if f.r.tag != tag])
                evaluation(tag, [f for f in v if f.r.tag == tag])
            print(
                "pooled Duet-Pace",
                d["floats"]([np.mean([sum(d["parts"](f.t, *f.r.ij)) for f in v])]),
            )
            print("real overlaps", len(overlaps(data[name])))
        if name == "may":
            for tag, rows in sorted(groups(v, lambda f: f.r.tag).items()):
                evaluation(tag, rows)
        if name != "fit":
            for local in (False, True):
                surrogate(data[name], local)
    binary = [[replace(c, who=int(c.who == 1)) for c in g] for g in data["later"]]
    v = d["forecast"](train, scored(binary))
    evaluation("binary", v)
    evaluation("binary-no133b", [f for f in v if f.r.tag != "sw133b"])
    identity(d["forecast"](train, scored(data["retag"])), root)


if __name__ == "__main__":
    run(sys.argv[1])
