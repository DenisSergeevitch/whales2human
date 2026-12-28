"""Cross-role prediction at click five. See plan.md. No raw files are written."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from itertools import groupby
from math import comb, log, log1p, sqrt
from pathlib import Path
import runpy
from statistics import mean
import sys

parent = runpy.run_path(str(Path(__file__).resolve().parents[1]
                            / "recheck-third-click-partner-late-contour/score.py"))
Mark = parent["Mark"]
Section, views = parent["Section"], parent["VIEWS"]
minimum, quiet = parent["MIN_GAP"], parent["QUIET"]


@dataclass(frozen=True)
class Forecast:
    cue: Mark
    anchor: int
    base: tuple
    q: float

    @property
    def t(self):
        return self.cue.clicks[4]


@dataclass(frozen=True)
class Case:
    forecast: Forecast
    target: int
    y: float
    margin: float

    @property
    def date(self):
        return self.forecast.cue.date


def shape(section, row, cutoff, strict=False):
    if len(row.clicks) < 5 or row.clicks[4] > cutoff or (strict and row.clicks[4] == cutoff):
        return None
    gaps = [b-a for a, b in zip(row.clicks[:4], row.clicks[1:5])]
    if min(gaps) < minimum or section.conflict(row, range(5), cutoff, strict):
        return None
    a, b, c, d = map(log, gaps)
    return ((a+b+c+d)/2, (-3*a-b+c+3*d)/sqrt(20),
            (a-b-c+d)/2, (-a+3*b-3*c+d)/sqrt(20))


def issue(section, counts):
    landmarks = []
    for row in section.marks:
        if row.role is None or row.role == 1:
            continue
        if len(row.clicks) < 5:
            counts["short_A"] += 1
        else:
            landmarks.append((row.clicks[4], row.line, row))
    used = set()
    for t, group in groupby(sorted(landmarks), key=lambda x: x[0]):
        possible = []
        for _, _, cue in group:
            i = bisect_right(section.boundary_times, t) - 1
            if i < 0:
                counts["no_anchor"] += 1
                continue
            b = section.boundaries[i]
            if b.role != 1 or (i and section.boundary_times[i-1] == b.start):
                counts["ambiguous"] += 1
                continue
            if b.start >= cue.start:
                counts["B_already_started"] += 1
                continue
            if b.line in used:
                counts["already_issued"] += 1
                continue
            if t-b.start > 30:
                counts["old_anchor"] += 1
                continue
            prior = shape(section, b, cue.start, strict=True)
            last = bisect_left(b.clicks, cue.start) - 1
            if prior is None or cue.start-b.clicks[last] <= quiet:
                counts["unusable_anchor"] += 1
                continue
            current = shape(section, cue, t)
            if current is None:
                counts["unusable_A"] += 1
                continue
            activity = bisect_left(section.starts, t) - bisect_left(section.starts, t-10)
            base = (*prior, *current[:3], abs(current[3]), log1p(float(t-b.start)), activity)
            possible.append(Forecast(cue, b.line, base, current[3]))
        if len(possible) == 1:
            used.add(possible[0].anchor)
            counts["issued"] += 1
            yield possible[0]
        elif possible:
            counts["tied_A"] += len(possible)


def cutoff_check(section, f):
    marks = [replace(m, clicks=m.clicks[:bisect_right(m.clicks, f.t)], kind="")
             for m in section.marks if m.start <= f.t]
    clipped = list(issue(Section(marks), Counter()))
    assert replace(f, cue=replace(f.cue, clicks=f.cue.clicks[:5], kind="")) in clipped
    inserted = replace(f.cue, line=-1, clicks=(f.t,), role=1, possible_b=True)
    assert all(r.cue.line != f.cue.line for r in issue(Section(marks + [inserted]), Counter()))


def follow(section, f):
    i = bisect_right(section.boundary_times, f.t)
    deadline = f.t + 20
    if i == len(section.boundaries) or section.boundary_times[i] > deadline:
        return ("edge" if section.click_times[-1] < deadline else "no_mark"), None
    b = section.boundaries[i]
    if b.role != 1 or section.boundary_times[i+1:i+2] == [b.start]:
        return "ambiguous_B", None
    if len(b.clicks) < 5:
        return "short_B", None
    z = shape(section, b, b.clicks[4])
    if z is None:
        return "unusable_B", None
    return "scored", Case(f, b.line, z[3], float(b.start-f.t))


def collect(folder):
    streams, audit = parent["load"]((folder/"dswp-2014-2016-retagged-maor-2025.csv",
                                     folder/"sperm-whale-dialogues.csv"))
    print("reader", dict(audit))
    selected = [rows for (date, tag, _), rows in streams.items() if tag == views[date][0]]
    print("selected sections rows", len(selected), sum(map(len, selected)))
    screen, outcome = Counter(), Counter()
    cases = []
    for date, (tag, *_) in views.items():
        local, linked = Counter(), Counter()
        for key in sorted(streams):
            if key[:2] != (date, tag):
                continue
            section = Section(streams[key])
            for f in issue(section, local):
                cutoff_check(section, f)
                reason, case = follow(section, f)
                linked[reason] += 1
                outcome[(f.q > 0) - (f.q < 0), reason] += 1
                print("issue", date, f.anchor, f.cue.line, f.t, f.q, reason)
                if case:
                    cases.append(case)
        print("coverage", date, tag, local["issued"], dict(linked))
        screen.update(local)
    print("screen", dict(screen))
    print("link_by_sign", sorted(outcome.items()))
    if cases:
        margins = [c.margin for c in cases]
        print("margin_s", min(margins), max(margins), "within_1.5", sum(m <= 1.5 for m in margins))
    return cases


def summarize(label, table):
    if not table:
        print(label, "unsupported")
        return
    base, full, other = (mean(mean(x[j] for x in rows) for rows in table.values())
                         for j in range(3))
    gain = (base-full)/base if base else None
    print(label, "dates", len(table), "n", sum(map(len, table.values())),
          "base full other gain", base, full, other, gain)


def fit(cases, label, reduced=False):
    dates = sorted({c.date for c in cases})
    if len(dates) < 3:
        print(label, "insufficient training dates")
        return []

    def features(c):
        base = c.forecast.base
        return base[:4] + base[-2:] if reduced else base

    table, predictions = {}, []
    wins = positive = 0
    for date in dates:
        train = [c for c in cases if c.date != date]
        test = [c for c in cases if c.date == date]
        y = [c.y for c in train]
        base, _, _ = parent["ridge"]([features(c) for c in train], y,
                                     [features(c) for c in test])
        full, _, beta = parent["ridge"]([(*features(c), c.forecast.q) for c in train], y,
                                        [(*features(c), c.forecast.q) for c in test])
        positive += beta > 0
        rows = []
        for c, b, p in zip(test, base.tolist(), full.tolist()):
            losses = (b-c.y)**2, (p-c.y)**2, (c.forecast.base[3]-c.y)**2
            rows.append(losses)
            predictions.append((c, p, beta, losses))
            if label == "primary":
                print("case", date, c.forecast.cue.line, c.target, c.margin, c.y, b, p,
                      "miss" if losses[1] > losses[0] else "tie" if losses[1] == losses[0] else "win")
        table[date] = rows
        m0, m1, repeat = map(mean, zip(*rows))
        wins += m1 < m0
        if label == "primary":
            print("date", date, len(test), sum(a < b for a, b, _ in rows), m0, m1, repeat, beta)
    summarize(label, table)
    if label == "primary":
        n = len(dates)
        print("winning_dates", wins, "positive_beta", positive,
              "sign_tail", sum(comb(n, k) for k in range(wins, n+1)) / 2**n)
    return predictions


def repertoire(predictions):
    groups = defaultdict(list)
    for record in predictions:
        cue = record[0].forecast.cue
        if record[0].forecast.q and cue.kind.lower() not in ("", "nan", "none", "unknown", "?"):
            groups[cue.date, cue.tag, cue.rec, cue.role, cue.kind].append(record)
    comparable, informative = defaultdict(list), defaultdict(list)
    for group in groups.values():
        if len(group) < 2:
            continue
        signs = [1 if c.forecast.q > 0 else -1 for c, *_ in group]
        for i, (c, p, beta, (base, full, _)) in enumerate(group):
            q = c.forecast.q
            displaced = mean((p + beta*(abs(q)*s-q) - c.y)**2
                             for j, s in enumerate(signs) if i != j)
            row = (base, full, displaced)
            comparable[c.date].append(row)
            if len(set(signs)) == 2:
                informative[c.date].append(row)
                print("informative", c.date, c.forecast.cue.line, *row)
    summarize("donors", comparable)
    summarize("both_signs", informative)


def partial_copy(cases, label):
    """Compare copying the current cue with shrinking toward a fixed training mean."""
    days = defaultdict(list)
    for c in cases:
        days[c.date].append((c.forecast.base[3], c.forecast.q, c.y))

    def average(days, f):
        return mean(mean(f(*row) for row in rows) for rows in days.values())

    def fraction(train, constant=None):
        def step(b, a):
            return (a if constant is None else constant) - b
        bottom = average(train, lambda b, a, y: step(b, a)**2)
        top = average(train, lambda b, a, y: step(b, a)*(y-b))
        return min(1., max(0., top/bottom)) if bottom else 0.

    by_date = []
    for day, rows in days.items():
        train = {d: r for d, r in days.items() if d != day}
        center = average(train, lambda b, a, y: a)
        w, k = fraction(train), fraction(train, center)
        forecasts = [(b, b+w*(a-b), b+k*(center-b), a) for b, a, y in rows]
        errors = [mean((p-y)**2 for p, (_, _, y) in zip(column, rows))
                  for column in zip(*forecasts)]
        by_date.append(errors)
        print("mix_date", label, day, len(rows), w, k, *errors)
    repeat, copy, shrink, direct = map(mean, zip(*by_date))
    best = fraction(days)
    floor = average(days, lambda b, a, y: (b+best*(a-b)-y)**2)
    print("mix", label, "repeat copy shrink direct", repeat, copy, shrink, direct,
          "wins_vs_repeat_shrink", sum(e[1] < e[0] for e in by_date),
          sum(e[1] < e[2] for e in by_date), "dates", len(days),
          "gains", 1-copy/repeat, 1-copy/shrink, "hindsight", best, floor)


def main(folder):
    cases = collect(folder)
    predictions = fit(cases, "primary")
    repertoire(predictions)
    fit(cases, "prior_only", reduced=True)
    for date in sorted({c.date for c in cases}):
        fit([c for c in cases if c.date != date], "omit_"+date)
    fit([c for c in cases if c.forecast.cue.tag[2:5] not in ("119", "090", "091", "078")],
        "clock_credit_screen")
    fit([c for c in cases if c.margin > 1.5], "later_start")
    partial_copy(cases, "all")
    for day in ("2016-04-12", "2015-03-02"):
        partial_copy([c for c in cases if c.date != day], "without_"+day)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
