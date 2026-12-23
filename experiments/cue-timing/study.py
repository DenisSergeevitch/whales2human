"""T-804. Run from the repository root. Only --cases prints individual misses."""

import argparse
import sys
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clock_audit
from curves import (
    Case,
    audit,
    check_perm,
    fit,
    groups,
    history,
    match,
    scale,
    step_predict,
    timing,
    transform,
    value,
)
from layers import layer
from restriction import audit_limits, restrictions
from samples import prepare
from scores import report, reuse_witness
from simple import best_step, decomposition, gaps_after_answer, prefix_slots


def verify_reference(root, rows, folds):
    """Verify SQL extraction and integer-distance forecasts against #88 itself."""
    bank = clock_audit.recount(root)

    def check(pool, actual):
        with redirect_stdout(StringIO()):
            fs = clock_audit.original.predict(pool)
        for f, r in zip(fs, actual, strict=True):
            q = f.case
            assert r == Case(
                q.day,
                (q.b.rec, q.a.role, q.b.role),
                q.b.start + q.b.gaps[0],
                q.a.start + sum(q.a.gaps[:2]),
                f.surprise,
                f.base,
                q.b.gaps[1],
                q.b.gaps[0],
                q.clear(),
            )

    check(bank, rows)
    for train, test in folds:
        check([q for q in bank if q.day != test[0].day], train)
    assert [r for _, test in folds for r in test] == rows
    print("SQL and #88 agree:", len(rows), "outer,", sum(len(t) for t, _ in folds), "inner rows")
    return bank


def weight_gain(rows, reassign):
    """Reproduce the unclipped common-weight limit of #346.
    For each sign, order the cues, then take a weighted median of r/x.
    """
    w, den = scale(rows)
    best = 0
    for sign in (-1, 1):
        sample = transform(rows, match(rows, sign)) if reassign else rows
        knots = sorted(
            (Fraction(r.r, r.x), int(m) * abs(r.x)) for r, m in zip(sample, w, strict=True) if r.x
        )
        total = sum(m for _, m in knots)
        count = 0
        for slope, mass in knots:
            count += mass
            if 2 * count >= total:
                slope = max(0, sign * slope) * sign
                best = max(best, value(sample, [r.x * slope for r in sample], clip=False))
                break
    return float(best / den)


def check_shuffle(rows):
    rng = Random(499346)
    ordered = transform(rows, match(rows))
    for _ in range(32):
        p = list(range(len(rows)))
        for g in groups(rows):
            donors = g.copy()
            rng.shuffle(donors)
            for i, j in zip(g, donors, strict=True):
                p[i] = j
        check_perm(rows, p)
        trial = transform(rows, p)
        assert transform(trial, match(trial)) == ordered
    print("32 shuffled cue lists yield the same rank-aligned training table")


def limits(rows):
    d = scale(rows)[1]
    print("inventory", audit(rows), "after B3", gaps_after_answer(rows))
    for anchored in (True, False):
        fixed = fit(rows, anchor=anchored)
        rank = fit(transform(rows, match(rows)), anchor=anchored)
        upper = layer(rows, anchor=anchored).bound
        assert upper == rank.numerator
        # Confirm the underlying assignment itself is a legal within-block permutation.
        check_perm(rows, match(rows))
        down = layer(rows, sign=-1, anchor=anchored).bound
        reverse = fit(rows, sign=-1, anchor=anchored).numerator
        assert down < upper and reverse < fixed.numerator
        assert layer(rows, anchor=anchored, lead=0, clock="raw").bound == fixed.numerator
        unclipped = fit(transform(rows, match(rows)), anchor=anchored, clip=False)
        assert unclipped.numerator == upper
        print(
            "zero" if anchored else "free",
            "fixed / joint / decreasing upper (ms)",
            f"{fixed.numerator / d:.9f} {upper / d:.9f} {down / d:.9f}",
            "joint fraction",
            upper,
            "/",
            d,
        )


def predict(train, test, mode, fitter=None):
    """Only training targets can determine assignments. No held response
    is used to choose a knot, a donor or a test-time correction."""
    assert not {r.day for r in train} & {r.day for r in test}
    if mode == "step":
        fn, _, _ = best_step(train, True)
    else:
        if mode == "rank":
            train = transform(train, match(train))
        elif mode == "history":

            def past(xs):
                p = history(xs)
                check_perm(xs, p, reuse=True, lead=0)
                return transform(xs, p)

            train, test = past(train), past(test)
        else:
            assert mode == "current"
        fn = step_predict(train, fit(train).steps) if fitter is None else fitter(train)
    return [fn(r.x) for r in test]


def held(rows, later, folds, mode, fitter=None):
    steps = [z for train, test in folds for z in predict(train, test, mode, fitter)]
    summary = report(rows, steps)
    clean = [(r, z) for r, z in zip(rows, steps, strict=True) if r.clear]
    x, y = zip(*clean, strict=True)
    gains = [summary["gain_ms"], report(x, y)["gain_ms"]]
    if later:
        gains.append(report(later, predict(rows, later, mode, fitter))["gain_ms"])
    print(
        mode,
        "gains ms",
        *(f"{g:+.6f}" for g in gains),
        "wins",
        summary["wins"],
        "omit",
        *(f"{v:+.6f}" for v in summary["drop_ms"]),
    )
    return summary, steps


def show_dates(rows, folds, summary):
    p = match(rows)
    rank = fit(transform(rows, p))
    hindsight = report(rows, rank.steps)
    print("one joint witness", timing(rows, p))
    initial = fit(rows, clip=False)
    assert initial.numerator == fit(rows).numerator
    extra = (
        (rank.numerator - initial.numerator) / scale(rows)[1]
        - weight_gain(rows, True)
        + weight_gain(rows, False)
    )
    print("interaction of the four unclipped maxima (ms)", extra)
    print(
        "date, n, context, repeat, quarter, held error, joint gain with answers, held gain, refit after removing date [lower, upper]"
    )
    for inside, test in folds:
        day = test[0].day
        res = summary["dates"][day]
        den = scale(inside)[1]
        lo = fit(transform(inside, match(inside))).numerator
        upper = layer(inside).bound
        assert lo <= upper
        print(
            day,
            res["n"],
            *(f"{v:.6f}" for v in res["metrics_ms"]),
            f"{hindsight['dates'][day]['gain_ms']:+.6f}",
            f"{res['gain_ms']:+.6f}",
            f"[{lo / den:.6f},{upper / den:.6f}]",
        )
    stats = decomposition(rows)
    print("same fitted map", stats["means"])
    for date, row in stats["dates"].items():
        print(
            "joint map on original pairs / reassignment increment",
            date,
            row["fixed_ms"],
            row["reassign_delta_ms"],
        )
    print("joint example, pooling 509 rows", hindsight["row_weighted_ms"])
    print(
        "all dates MAE (ms)",
        *(f"{summary[k]:.6f}" for k in ("base_ms", "repeat_ms", "quarter_ms", "mae_ms")),
        "gain fraction",
        summary["gain_exact"],
    )


def extra_checks(rows, later, folds):
    from bounded import bounded
    from budget import certificates
    from noise import sensitivity

    for label, results in certificates(rows).items():
        print(
            "budget",
            label,
            "first swaps / future",
            results["first_k_swaps"],
            results["first_k_future"],
        )
        for r in results["curve"]:
            print(
                r["k"],
                "swap witness",
                r["swap_gain_ms"],
                "upper",
                r["swap_upper"] / results["denominator"] if "swap_upper" in r else "not needed",
                "future max",
                r.get("future_gain_ms", "not needed"),
            )
    for rs in (rows, [r for r in rows if r.clear]):
        for anchor in (True, False):
            print("x and y stress", len(rs), "zero anchor", anchor, sensitivity(rs, anchor))
    for d in (4, 2, 1):
        for mono in (True, False):
            print("slope 1/" + str(d), "nondecreasing", mono)
            for mode in ("current", "rank", "history"):

                def train(bank, d=d, mono=mono):
                    return bounded(bank, d, mono)

                held(rows, later, folds, mode, train)


def run(a):
    rows, later, folds = prepare(a.data, a.transfer)
    bank = verify_reference(a.data, rows, folds)
    print("eligibility by B2", prefix_slots(a.data, False))
    if later:
        assert sorted(Counter(r.day for r in later).values()) == [22, 33, 51]
        print("later eligibility by B2", prefix_slots(a.data, True))
    for rs in (rows, [r for r in rows if r.clear], later):
        if rs:
            limits(rs)
    print("gain columns: all, retrospective clear" + (", transfer" if later else ""))
    for mode in ("current", "history", "step"):
        held(rows, later, folds, mode)
    summary, steps = held(rows, later, folds, "rank")
    show_dates(rows, folds, summary)
    diff = [abs(r.r) - r.loss(z) for r, z in zip(rows, steps, strict=True)]
    print(
        "held better / same / worse",
        sum(g > 0 for g in diff),
        diff.count(0),
        sum(g < 0 for g in diff),
    )
    check_shuffle(rows)
    print(
        "unclipped signed weight, original and reassigned (ms)",
        weight_gain(rows, False),
        weight_gain(rows, True),
    )
    if a.cases:
        print("REC P A B | x, base, held correction, actual gap, context and held errors (us)")
        for q, r, z in zip(bank, rows, steps, strict=True):
            print(q.b.rec, q.p.row, q.a.row, q.b.row, "|", r.x, r.base, z, r.y, abs(r.r), r.loss(z))
    step, choice, _ = best_step(rows, True)
    print("one step with answers", choice)
    print("same step, real order", report(rows, [step(r.x) for r in rows])["gain_ms"])
    print("step optimized on real order", best_step(rows, False)[1])
    p, z, _ = reuse_witness(rows)
    print(
        "reuse with answers, example",
        value(rows, z) / scale(rows)[1],
        "distinct",
        len(set(p)),
        timing(rows, p),
    )
    critical = audit_limits(a.data, rows, bank)
    if a.lock:
        restrictions(rows, bank, critical)
    if later:
        z = report(later, predict(rows, later, "rank"))
        print("later MAEs", *(z[k] for k in ("base_ms", "repeat_ms", "quarter_ms", "mae_ms")))
        print("later date gains", [(d, v["n"], v["gain_ms"]) for d, v in z["dates"].items()])
    if a.stress:
        extra_checks(rows, later, folds)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="Root containing S01/")
    parser.add_argument(
        "--cases", action="store_true", help="Print local S01 row locators and all primary errors"
    )
    parser.add_argument("--transfer", action="store_true", help="Include S19A and S04, needs xlrd")
    parser.add_argument(
        "--stress", action="store_true", help="Also verify budgets, jitter and slope controls"
    )
    parser.add_argument(
        "--lock",
        action="store_true",
        help="Also lock the boundary target, lock screened slots or remove them",
    )
    run(parser.parse_args())
