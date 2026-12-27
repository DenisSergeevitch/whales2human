"""Reconstruct joins, breakpoints, historical score and controls another way."""

import csv
import hashlib
import random
import runpy
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import pairwise, product
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
z = runpy.run_path(str(here / "rivals.py"))
c, s = z["c"], z["s"]
base = runpy.run_path(str(here.parent / "duet" / "check.py"))
ensure = base["ensure"]


def close(x, y, tol=1e-7):
    np.testing.assert_allclose(x, y, rtol=0, atol=tol)


def flanks(marks, part):
    out = {}
    for (panel, rec), clip in marks.items():
        if panel != part:
            continue
        times = Counter(e.start for e in clip)
        for a, b in pairwise(clip):
            lag = b.start - a.start
            if a.role == b.role or not 500000 < lag <= 1500000:
                continue
            if times[a.start] + times[b.start] != 2 or not (
                a.gaps
                and b.gaps
                and 20000
                <= min(a.gaps[0], b.gaps[0])
                <= max(a.gaps[0], b.gaps[0])
                <= 600000
            ):
                continue
            sides = []
            for w in [a.role, b.role]:
                times_w = [x.start for x in clip if x.role == w]
                sides.append(
                    (
                        min(
                            (a.start - t for t in times_w if t < a.start), default=10**9
                        ),
                        min(
                            (t - b.start for t in times_w if t > b.start), default=10**9
                        ),
                    )
                )
            if np.min(sides) > 600000 and np.max(sides) <= 8600000:
                p, g = abs(np.subtract(*sides))
                out[rec, a.line, b.line] = (lag, int(p), int(g))
    return out


def check_flanks(m, clips, part):
    truth = flanks(m, part)
    ensure(truth == s["verify_reverse"](clips), part)
    dates = sorted({k[0][:6] for k in truth})
    diff = {d: [] for d in dates}
    for (rec, _, _), (_, p, g) in truth.items():
        diff[rec[:6]].append(np.clip(p, 0, 1500000) - np.clip(g, 0, 1500000))
    daily = np.array([np.mean(x) for x in diff.values()])
    signs = np.array(list(product([-1, 1], repeat=len(dates))))
    avg, minimum, tail = s["arrow"](truth)
    close(avg, daily.mean())
    if len(dates) > 1:
        close(minimum, (daily.sum() - daily.max()) / (len(dates) - 1))
    close(tail, np.mean(abs(signs @ daily) >= abs(daily.sum()) - 1e-7))
    return len(truth)


def joins(m, clips, part, delta=0, space=False):
    trials = base["independently"](m, part, delta, space)
    lookup = {
        (rec, e.line): (e.role, e.start + delta * int(e.role == 1))
        for (panel, rec), seq in m.items()
        if panel == part
        for e in seq
    }
    ref = {}
    for q in trials:
        if q.lag <= 500000:
            continue
        rec, i, j = q.key
        roles = lookup[rec, i][0], lookup[rec, j][0]
        u, v = q.returns
        f = None if None in (u, v) else lookup[rec, v][1] - lookup[rec, u][1]
        ensure(q.key not in ref, q.key)
        ref[q.key] = q.returns, q.lag, f, q.match, roles
    rows = s["collect"](clips, delta=delta, space=space)
    seen = {r.key: (r.target, r.d, r.f, r.match, r.roles) for r in rows}
    ensure(len(rows) == len(ref) and ref == seen, (part, delta, space))
    return [q for q in trials if None not in q.returns], ref


def weights(rows):
    times = Counter(r.day for r in rows)
    return np.array([1 / len(times) / times[r.day] for r in rows])


def knots(v):
    lags = np.array([r.d for r in v])
    targets = np.abs([r.f for r in v])
    candidates = np.unique(np.clip(np.r_[0, 1, targets / lags], 0, 1))
    costs = abs(targets - np.outer(candidates, lags)) @ weights(v)
    chart = c["curve"](v)
    close(np.array(chart, float), np.column_stack([candidates, costs]))
    return float(candidates[np.isclose(costs, min(costs), atol=1e-7, rtol=0)][0])


def check_scores(v, training, dev):
    days = {r.day for r in v}
    fits = {day: [r for r in training if not dev or r.day != day] for day in days}
    folds = {day: z["params"](items) for day, items in fits.items()}
    k = {day: knots(group) for day, group in fits.items()}
    knots(v)
    median = {day: np.median([abs(x.f) for x in group]) for day, group in fits.items()}
    flat = {}
    for day, group in fits.items():
        g = np.abs([r.f for r in group])
        costs = np.abs(g[:, None] - g) @ weights(group)
        flat[day] = min(g[costs <= min(costs) + 1e-7])
        ensure(flat[day] == folds[day][1], day)
    d = np.array([r.d for r in v])
    f = np.array([r.f for r in v])
    g = abs(f)
    half = abs(g - 0.5 * d)
    raw = abs(g - d)
    baseline = abs(g - [median[r.day] for r in v])
    switched = np.where([r.match for r in v], half, baseline)
    sg = abs(f - d) - abs(f - 0.5 * d)
    wg = weights(v)
    cols = [
        g,
        raw,
        half,
        baseline,
        switched,
        sg,
        raw - half,
        sg - raw + half,
        baseline - half,
        baseline - switched,
    ]
    close(np.array(cols) @ wg, s["loss"](v, training, dev))
    blocks = defaultdict(list)
    for idx, r in enumerate(v):
        blocks[r.key[0], *r.roles].append(idx)
    expected = np.zeros(len(v))
    shifts = []
    movable = 0
    for ids in blocks.values():
        scale = k[v[ids[0]].day]
        if np.ptp(d[ids]):
            movable += len(ids)
        variants = np.stack([np.roll(d[ids], -i) for i in range(len(ids))])
        expected[ids] = np.mean(abs(g[ids] - scale * variants), axis=0)
        shifts.append(abs(g[ids] - variants / 2) @ wg[ids])
    rng = random.Random(1604)
    draws = np.array(
        [sum(t[rng.randrange(len(t))] for t in shifts) for _ in range(1999)]
    )
    close(
        [movable, draws.mean(), (1 + sum(draws <= wg @ half + 1e-7)) / 2000],
        s["rotate"](v),
    )
    model = np.array([k[r.day] for r in v])
    level = np.array([flat[r.day] for r in v])
    close(
        np.column_stack([raw, abs(g - model * d), abs(g - level), expected]),
        np.array(z["score"](v, folds | {None: None}), float),
    )


def log_score(part, test, training, rows, clips, fit):
    # Independent column and row scaling on both alternatives.
    values = {}
    for day in sorted({q.day for q in test}):
        others = [q for q in training if part != "fit" or q.day != day]
        subset = [q for q in test if q.day == day and q.lag > 500000]
        for q, (u, v) in zip(
            subset, base["probabilities"](others, subset), strict=True
        ):
            periods = np.subtract.outer(
                np.arange(32) * 250000 + q.lag, np.arange(32) * 250000
            )
            matrix = (1.0 + (abs(periods) <= 750000)) * (1.0 + (abs(periods) <= 500000))
            for _ in range(60):
                matrix *= v / matrix.sum(axis=0)
                matrix *= (u / matrix.sum(axis=1))[:, None]
            values[q.key] = np.log2(base["table"](u, v, q)[2][q.y] / matrix[q.y])
    import contextlib
    import io

    with contextlib.redirect_stdout(io.StringIO()):
        gains = c["joint"](rows, c["parent"]["scored"](fit), clips, part == "fit")
    close(gains, [values[r.key] for r in rows], 1e-9)
    return weights(rows) @ gains


def directions(archive):
    for file in ["hawaii.tsv", "coverage.tsv"]:
        for line in (here / file).read_text().splitlines():
            digest, name, _ = line.split("\t")
            ensure(
                hashlib.sha256((archive / name).read_bytes()).hexdigest() == digest,
                name,
            )
    with (archive / "hawaii-encounters.csv").open() as f:
        codes = [q["encounter"] for q in csv.DictReader(f)]
    with (archive / "hawaii.csv").open() as f:
        rows = list(csv.DictReader(f))
    seen = {r["encounter"] for r in rows}
    ensure(len(set(codes)) == len(codes) == 50 and seen <= set(codes), "encounters")
    print(
        "Hawaii listed,with rows,no rows", len(codes), len(seen), len(set(codes) - seen)
    )
    for strict in (True, False):
        bad = (
            {"endfire", "double", "turning", "edge"}
            if strict
            else {"endfire", "double"}
        )
        records = defaultdict(list)
        for row in rows:
            if D(row["likely"]) >= D(".5") and bad.isdisjoint(row["flags"].split()):
                records[row["encounter"]].append((D(row["start"]), D(row["delay_ms"])))
        good = []
        sep = issue = 0
        for code in codes:
            marks = sorted(records.get(code, []))
            times = Counter(t for t, _ in marks)
            for (a, x), (b, y) in pairwise(marks):
                if (
                    times[a] + times[b] != 2
                    or not D(".5") < b - a <= D("1.5")
                    or abs(x - y) <= (4 if strict else 1)
                ):
                    continue
                sep += 1
                future = [
                    min(
                        (t - b for t, d in marks if t > b and abs(d - band) <= D(".5")),
                        default=D("Infinity"),
                    )
                    for band in [x, y]
                ]
                if min(future) > D(".6"):
                    issue += 1
                    if max(future) <= D("8.6"):
                        good.append(code)
        check = (
            sum(map(len, records.values())),
            len(records),
            len({x[:10] for x in records}),
            sep,
            issue,
            len({x[:10] for x in good}),
            len(good),
        )
        ensure(check == s["array"](rows, strict), str(check))
        print("strict" if strict else "relaxed", *check)


def run(data, archive):
    directions(archive)
    panels = s["api"]["data"](data)
    marks = base["raw"](data)
    train = z["get"](panels["fit"])
    fit = [q for q in base["independently"](marks, "fit") if None not in q.returns]
    for part, clips in panels.items():
        tests, ref = joins(marks, clips, part)
        for delta, space in [(-20000, False), (20000, False), (0, True)]:
            joins(marks, clips, part, delta, space)
        v = z["get"](clips)
        check_scores(v, train, part == "fit")
        count = check_flanks(marks, clips, part)
        bits = log_score(part, tests, fit, v, clips, panels["fit"])
        print(
            part,
            "issues,complete,mirror,Duet-TightPace",
            len(ref),
            len(v),
            count,
            f"{bits:.7f}",
        )
        for space, strict, minimum in [(True, False, False), (True, True, True)]:
            subset = z["get"](clips, space=space, strict=strict)
            if minimum:
                subset = z["ample"](subset)
            if subset:
                print(
                    " disjoint,strict,min3,n,movable",
                    space,
                    strict,
                    minimum,
                    len(subset),
                    s["rotate"](subset)[0],
                )
    print(
        "OK: joins, loss columns, knots, rotations, paired timing scores, mirror, support"
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
