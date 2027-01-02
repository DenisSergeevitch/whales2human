"""At the other role's fourth click, estimate seconds to B's next listed start."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import permutations
from math import expm1, log1p, sqrt
from pathlib import Path
from runpy import run_path
from statistics import correlation, fmean, median, pstdev

# T-3092 checks three hashes, restores sections and groups views by date.
source = run_path(str(Path(__file__).resolve().parents[1] / "count-roles" / "audit.py"))
DAY, DATES = source["DAY"], source["DATES"]
ORDERS = tuple(permutations(range(3)))
ALIGNMENTS = tuple("".join(str(i + 1) for i in o) for o in ORDERS)
MODELS = ("median", "clock", "base", *ALIGNMENTS)


def span(call, *, require_valid=True):
    gaps = call.gaps[:3]
    if len(gaps) == 3 and (not require_valid or min(gaps) >= .015):
        return sum(gaps)


def distance(p, a):
    return sum(abs(u - v) for u, v in zip(p, a)) / 2


def features(i, p, a, t, group):
    h, age = p.start - i.start, t - p.start
    counts = Counter(x.focal for x in group if t - 30 <= x.start <= t)
    p_span, a_span = span(p), span(a)
    times = (h, age, max(0, h - age), counts[True], counts[False], p_span, a_span)
    u = tuple(g / p_span for g in p.gaps[:3])
    v = tuple(g / a_span for g in a.gaps[:3])
    unordered = distance(sorted(u), sorted(v))
    base = (*map(log1p, times), *u[:2], *v[:2], unordered)
    # Only change the correspondence between positions, never the clock.
    costs = tuple(distance(u, (v[j] for j in order)) - unordered for order in ORDERS)
    return base, costs


def issue(i, p, group, *, select_first=False):
    if not i:
        return "no_I"
    if not 0 < p.start - i.start <= 30:
        return "history"
    width = span(p)
    if width is None:
        return "P"
    openings = []
    for x in group:
        if not x.focal and p.start + width < x.start <= p.start + 30:
            length = span(x, require_valid=not select_first)
            if length is not None and x.start + length <= p.start + 30:
                openings.append((x.start + length, x.row, x))
    if not openings:
        return "no_A"
    t, _, a = min(openings)
    if select_first and span(a) is None:
        return "invalid_A"
    if any(x.focal and (x.start, x.row) > (p.start, p.row) and x.start <= t for x in group):
        return "B_already_started"
    return a, t, *features(i, p, a, t, group)


def screen(i, p, a, q, group, linked, disputed):
    calls = i, p, a, q
    if not all(x.complete and x.gaps and min(x.gaps) >= .015 for x in calls):
        return "gaps"
    if any(x.end >= DATES[DAY[p.tag]][2] - 30 for x in calls):
        return "release"
    if any(x.row in linked for x in calls):
        return "link"
    if any(x.row in disputed for x in (i, p, q)):
        return "dispute"
    if i.end >= p.start or p.end >= a.start or a.end >= q.start:
        return "overlap"
    if any(not x.focal and a.start < x.start < q.start for x in group):
        return "intervening"
    return "keep"


@dataclass(frozen=True)
class Case:
    day: str
    section: str
    lines: tuple
    t: float
    base: tuple
    costs: tuple
    wait: float | None
    flag: str
    before_release: bool


def sections(calls):
    groups = defaultdict(list)
    for x in calls:
        if x.tag == DATES[DAY[x.tag]][1]:
            groups[x.tag, x.section].append(x)
    return groups


def collect(root, *, select_first=False):
    calls, linked = source["read"](root)
    disputed = source["disputes"](calls)
    groups = sections(calls)
    losses, issued = Counter(), []
    for group in groups.values():
        own = sorted((x for x in group if x.focal), key=lambda x: (x.start, x.row))
        for j, p in enumerate(own):
            i = own[j - 1] if j else None
            result = issue(i, p, group, select_first=select_first)
            if isinstance(result, str):
                losses[result] += 1
                continue
            a, t, base, costs = result
            q = own[j + 1] if j + 1 < len(own) else None
            wait = None
            if q is None:
                flag = "absent"
            elif q.start - t > 30:
                flag = "late"
            else:
                wait = q.start - t
                flag = screen(i, p, a, q, group, linked, disputed)
            lines = (i.row, p.row, a.row, q.row if q else "-")
            day = DAY[p.tag]
            # Q is the latest of the four starts. This is a post hoc screen only.
            early = q is not None and q.start < DATES[day][2] - 30
            issued.append(Case(day, p.section, lines, t, base, costs, wait, flag, early))
    print("labelled, selected, sections, B starts:", len(calls), sum(map(len, groups.values())),
          len(groups), losses.total() + len(issued))
    print("losses", dict(losses), "issued", len(issued), dict(Counter(x.flag for x in issued)))
    return sorted(issued, key=lambda x: (x.day, x.t, x.lines[2]))


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def solve(matrix, rhs):
    """Cholesky solve for the small positive definite ridge system."""
    lower, z = [], []
    for j, row in enumerate(matrix):
        v = []
        for k, prev in enumerate(lower):
            v.append((row[k] - dot(v, prev)) / prev[k])
        diag = sqrt(row[j] - dot(v, v))
        z.append((rhs[j] - dot(v, z)) / diag)
        lower.append(v + [diag])
    out = [0.] * len(z)
    for j in reversed(range(len(z))):
        tail = sum(lower[k][j] * out[k] for k in range(j + 1, len(z)))
        out[j] = (z[j] - tail) / lower[j][j]
    return out


def weights_for(train):
    counts = Counter(x.day for x in train)
    return [1 / (len(counts) * counts[x.day]) for x in train]


def fit(train, test, model, compact, *, penalty=.1, weighted_sd=True):
    def inputs(x):
        if model == "clock":
            return x.base[:5]
        if model == "base":
            return x.base
        baseline = x.base[:5] if compact else x.base
        return (*baseline, x.costs[ALIGNMENTS.index(model)])

    weights = weights_for(train)
    cols = list(zip(*(inputs(x) for x in train)))
    means = [dot(weights, col) for col in cols]
    scales = [sqrt(dot(weights, [(v - m) ** 2 for v in col])) if weighted_sd else pstdev(col)
              for col, m in zip(cols, means)]

    def standard(x):
        return [(v - m) / s if s > 1e-12 else 0 for v, m, s in zip(inputs(x), means, scales)]

    y = [log1p(x.wait) for x in train]
    intercept = dot(weights, y)
    z = list(zip(*(standard(x) for x in train)))
    weighted = [[a * b for a, b in zip(col, weights)] for col in z]
    matrix = [[dot(w, col) + (penalty if j == k else 0) for k, col in enumerate(z)]
              for j, w in enumerate(weighted)]
    centered = [v - intercept for v in y]
    coef = solve(matrix, [dot(w, centered) for w in weighted])
    predictions = [expm1(max(0, min(log1p(30), intercept + dot(standard(x), coef)))) for x in test]
    return predictions, coef[-1]


def predict(cases, models=MODELS, compact=False, *, penalty=.1, weighted_sd=True):
    result, slopes = {}, {}
    for day in sorted({x.day for x in cases}):
        train = [x for x in cases if x.day != day]
        test = [x for x in cases if x.day == day]
        if not train:
            continue
        columns = []
        for model in models:
            if model == "median":
                values = [median(x.wait for x in train)] * len(test)
            else:
                values, slope = fit(train, test, model, compact,
                                    penalty=penalty, weighted_sd=weighted_sd)
                if model == "123":
                    slopes[day] = slope
            columns.append(values)
        result.update(zip(test, zip(*columns)))
    return result, slopes


def report(name, preds):
    if not preds:
        print(name, "empty")
        return
    errors = defaultdict(list)
    for x, row in preds.items():
        errors[x.day].append([abs(v - x.wait) for v in row])
    daily = [list(map(fmean, zip(*rows))) for rows in errors.values()]
    print(name, len(preds), len(daily), *(f"{fmean(col):.7f}" for col in zip(*daily)))


def review_checks(root, preds, disjoint):
    """Post-score sensitivities requested in the review. Keep the original fits intact."""
    cases = list(preds)
    calls, _ = source["read"](root)
    rows = {c.row: c for c in calls}
    groups = sections(calls)
    longer = [x for x in cases if rows[x.lines[2]].n != 4]
    print("review: exclude four-click A", len(cases) - len(longer))
    print("refit n dates MAE(s)", *MODELS[:4])
    report("longer A", predict(longer, MODELS[:4])[0])
    alternate = collect(root, select_first=True)
    report("select first", predict([x for x in alternate if x.wait is not None], MODELS[:4])[0])

    counts = Counter()
    for x in cases:
        a, q = (rows[n] for n in x.lines[2:])
        others = [c.start for c in groups[a.tag, x.section]
                  if not c.focal and a.start < c.start < q.start]
        counts["Q before A end"] += q.start < a.end
        counts["other between starts"] += bool(others)
        counts["other after cutoff"] += any(s > x.t for s in others)
        counts["wait under .5"] += x.wait < .5
        counts["strict and disjoint"] += x.flag == "keep" and x in disjoint
        counts["zero cost"] += x.costs[0] == 0
    print("review counts", dict(counts))
    print("release exclusions", dict(Counter(x.day for x in cases if not x.before_release)))
    print("equal cases MAE(s)", *(f"{fmean(abs(x.wait - v[j]) for x, v in preds.items()):.7f}"
                                  for j in range(4)))
    days = sorted({x.day for x in cases})
    april = [x for x in cases if x.day == "2014-04-24"]
    diffs = [abs(preds[x][3] - x.wait) - abs(preds[x][1] - x.wait) for x in april]
    print("24 April zero costs", sum(x.costs[0] == 0 for x in april),
          "contribution (s)", f"{fmean(diffs) / len(days):.7f}")

    print("refit n dates MAE(s) clock base 123")
    for penalty in (0, .01, .1, .3, .5, 1, 3, 10):
        report(f"penalty {penalty}", predict(cases, MODELS[1:4], penalty=penalty)[0])
    for label, sample in (("all", cases), ("omit 2 March", [x for x in cases if x.day != "2015-03-02"])):
        report("unweighted SD " + label, predict(sample, MODELS[1:4], weighted_sd=False)[0])
    fitted, _ = fit(cases, cases, "123", False)
    report("in sample 123", {x: (v,) for x, v in zip(cases, fitted)})
    sizes, ranks = [], []
    for day in days:
        w = weights_for([x for x in cases if x.day != day])
        sizes.append(1 / dot(w, w))
        costs, waits = zip(*((x.costs[0], x.wait) for x in cases if x.day == day))
        if len(set(costs)) > 1 and len(set(waits)) > 1:
            ranks.append((correlation(costs, waits, method="ranked"), len(waits)))
    print("effective row weights", min(sizes), max(sizes))
    print("case-weighted within-date Spearman", fmean([r for r, n in ranks],
                                                       weights=[n for r, n in ranks]))


def main(root, show):
    issued = collect(root)
    cases = [x for x in issued if x.wait is not None]
    print("scored sections, rows, distinct prefix clicks:", len({(x.day, x.section) for x in cases}),
          len({r for x in cases for r in x.lines}), 4 * len({r for x in cases for r in x.lines[1:3]}))
    preds, slopes = predict(cases)
    print("sample n dates MAE(s)", *MODELS)
    report("all", preds)
    for day in DATES:
        report(day, {x: v for x, v in preds.items() if x.day == day})
    print("aligned slopes", {day: round(v, 7) for day, v in slopes.items()})
    gains = [abs(v[2] - x.wait) - abs(v[3] - x.wait) for x, v in preds.items()]
    print("aligned vs base W/L/T", sum(g > 1e-9 for g in gains), sum(g < -1e-9 for g in gains),
          sum(abs(g) <= 1e-9 for g in gains))
    used, disjoint = set(), {}
    for x, v in preds.items():
        if used.isdisjoint(x.lines):
            used.update(x.lines)
            disjoint[x] = v
    report("disjoint", disjoint)
    report("strict", {x: v for x, v in preds.items() if x.flag == "keep"})
    print("refit n dates MAE(s) base 123")
    for day in slopes:
        smaller, _ = predict([x for x in cases if x.day != day], ("base", "123"))
        report("omit " + day, smaller)
    print("post hoc n dates MAE(s)", *ALIGNMENTS)
    report("clock + cost", predict(cases, ALIGNMENTS, compact=True)[0])
    print("post hoc n dates MAE(s)", *MODELS)
    report("before release", predict([x for x in cases if x.before_release])[0])
    review_checks(root, preds, disjoint)
    if show:
        print("date I P A Q flag time cost wait", *MODELS)
        for x in issued:
            print(x.day, *x.lines, x.flag, f"{x.t:.6f}", f"{x.costs[0]:.7f}",
                  "-" if x.wait is None else f"{x.wait:.6f}",
                  *(f"{v:.7f}" for v in preds.get(x, ())))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--cases", action="store_true")
    args = cli.parse_args()
    main(args.root, args.cases)
