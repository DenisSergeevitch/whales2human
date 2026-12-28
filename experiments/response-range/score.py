"""Worst-case attribution on six response schedules. See plan.md."""
from argparse import ArgumentParser
from fractions import Fraction as F
import json
from pathlib import Path
from statistics import mean
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import D, Problem
from frontier import B, GOAL, trace
from panel import DROPS, TAGS, active, panels
from validation import artificial, visible_rank


def weights(problem, calls):
    """Optional local certificate. Never distribute row timings."""
    values = {}
    for t, events in active(calls).items():
        key = tuple(sorted(((j, int(c*problem.den)) for j, c in events),
                           key=lambda pair: -pair[1]))
        w = problem.weights.get(key, 0)
        if w:
            values[t] = str(F(w, problem.wden))
    return {"beta": [str(F(b, D)) for b in problem.beta], "w": values}


def report(name, result):
    lo, hi = result[:2]
    verdict = "excluded" if hi < GOAL else "possible" if lo >= GOAL else "open"
    print(name, f"{float(B*lo):.12f}", f"{float(B*hi):.12f}", verdict)
    return hi < GOAL


def combine(scores):
    def pooled(drop=()):
        return [mean(scores[tag][i] for tag in TAGS if tag not in drop) for i in (0, 1)]

    full = report("all", pooled())
    cuts = {tag: (tag,) for tag in TAGS} | DROPS
    ok = [report("minus "+label, pooled(drop)) for label, drop in cuts.items()]
    return full and all(ok)


def primary(data, output):
    cert, scores = {}, {}
    hits = 0
    for tag, calls in data.items():
        problem = Problem([calls])
        scores[tag] = problem.solve(F(1, 10), F(1, 10))
        hits += report(tag, scores[tag])
        if output:
            cert[tag] = weights(problem, calls)
    if output:
        output.write_text(json.dumps(cert), encoding="utf8")
    held = combine(scores)
    print("primary dates", hits, "gate", hits >= 4 and held)


def followup(data, restrict):
    print("shared templates on", "anchors only" if restrict else "all typed fives")
    zero, noisy = {}, {}
    for tag, calls in data.items():
        if restrict:
            calls = [(r, k if c else 2, c) for r, k, c in calls]
        print(tag, "clean times, rank, augmented rank", *visible_rank(calls))
        problem = Problem([calls], (0, 0, 1))
        zero[tag] = problem.solve(1, 0)
        noisy[tag] = problem.solve(1, F(1, 10))
        report("no noise", zero[tag])
        report("noise .0024", noisy[tag])
    print("no noise")
    combine(zero)
    print("noise .0024")
    combine(noisy)


def main(args):
    artificial()
    data = panels(args.csv)
    primary(data, args.certificates)
    dates = list(data.values())
    isolated = Problem(dates, isolated=True)
    for u, v in ((1, 0), (F(1, 10), F(1, 10)), (0, F(1, 4))):
        result = isolated.solve(u, v)
        exact = 2*min(1, v)
        assert result[0] <= exact <= result[1]
        report("isolated (analytic)", (exact, exact))
    report("only five-click classes free", Problem(dates, (1, 1, 0)).solve(1, 0))
    for restrict in (False, True):
        followup(data, restrict)
    full = Problem(dates)
    shared = full.solve(0, 0)
    free = full.solve(1, 0)
    report("all common", shared)
    report("all free", free)
    for result, expected in ((shared, F(0)), (free, F("0.018447"))):
        assert all(abs(r*B - expected) <= F(1, 10**6) for r in result[:2])
    points, lines = trace(full)
    if args.figure:
        from figure import draw
        draw(points, lines, args.figure)


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable Python assertions for this replay.")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--certificates", type=Path, help="write local coefficients as JSON")
    parser.add_argument("--figure", type=Path, help="draw the frontier as SVG")
    main(parser.parse_args())
