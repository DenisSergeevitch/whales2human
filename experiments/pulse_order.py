"""T-120. Forecast recorded returns, never absences. See pulse-order-plan.md."""

import argparse
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import islice
from math import comb, floor
from pathlib import Path
from statistics import fmean

from openpyxl import load_workbook

SHA = "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e"
EPS = 1e-9  # inclusive comparisons on Excel floats, in the units being tested
PHASE_MIN_MS = 1.5
SOURCE_PHASE_MAX_MS = 4.5
ORIGINAL_PHASE_MAX_MS = 5.5


@dataclass(frozen=True)
class Mark:
    row: int
    t: float
    ipi: float
    agrees: bool


def recordings(path, year):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the unmodified S120 workbook")
    book = load_workbook(path, read_only=True, data_only=True, keep_links=False)
    files = defaultdict(lambda: defaultdict(list))
    for sheet in book:
        for i, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), 2):
            y, kind, day, name, *values = row[:8]
            if y == year and day.date().isoformat() != "2023-07-08":
                key = sheet.title, kind.strip(), day.date().isoformat()
                files[name.strip()][key].append((i, *values))
    book.close()
    for name, groups in sorted(files.items()):
        if len(groups) != 1:
            print("conflicting name omitted", name, sum(map(len, groups.values())))
            continue
        (sheet, kind, day), rows = next(iter(groups.items()))
        yield kind, day, sheet, name, rows


def clean(rows, counts, phase_max_ms):
    counts["rows"] += len(rows)
    marks = []
    for row, t, phase, cep, auto in rows:
        if not isinstance(t, (float, int)):
            counts["bad_time"] += 1
            continue
        agrees = any(isinstance(x, (int, float)) and abs(x - phase) <= .10 + EPS
                     for x in (cep, auto))
        marks.append(Mark(row, t, phase, agrees))
    marks.sort(key=lambda m: m.t)
    # Reject both sides of a close pair, including invalid-IPI neighbours.
    close = set()
    for x, y in zip(marks, marks[1:]):
        if y.t - x.t <= .020 + EPS:
            close.update((x.row, y.row))
    kept = [m for m in marks if m.row not in close
            and PHASE_MIN_MS <= m.ipi <= phase_max_ms]
    counts["close"] += len(close)
    counts["bad_phase"] += len(marks) - len(close) - len(kept)
    counts["kept"] += len(kept)
    return kept


@dataclass(frozen=True)
class Forecast:
    file: str
    history: tuple
    b: Mark
    a: Mark
    p: float
    target: Mark | None

    @property
    def sign(self):
        return 1 if self.a.ipi > self.b.ipi else -1

    def error(self, direction):
        return 1000 * abs(self.target.t - self.b.t - self.p * (1 + .05 * direction))


def forecasts(name, marks, counts):
    counts["no_previous"] += bool(marks)
    for j, (b, a) in enumerate(zip(marks, marks[1:]), 1):
        if abs(a.ipi - b.ipi) < .40 - EPS:
            counts["similar"] += 1
            continue
        past = (marks[k] for k in range(j - 2, -1, -1)
                if abs(marks[k].ipi - b.ipi) <= .20 + EPS)
        history = list(islice(past, 2))
        if len(history) < 2:
            counts["short"] += 1
            continue
        y, x = history
        u, v = y.t - x.t, b.t - y.t
        if (min(u, v) < .30 - EPS or max(u, v) > 1.50 + EPS
                or abs(v - u) > .20 * u + EPS):
            counts["irregular"] += 1
            continue
        p = v + .5 * (v - u)
        if not .08 - EPS <= a.t - b.t <= .70 * p + EPS:
            counts["phase_window"] += 1
            continue
        # Forecast frozen. Only now look for a positive return.
        target = None
        for k in range(j + 1, len(marks)):
            m = marks[k]
            if m.t - b.t > 2 + EPS:
                break
            if abs(m.ipi - b.ipi) <= .20 + EPS:
                target = m
                break
        counts["scored" if target else "missing"] += 1
        yield Forecast(name, (x.row, y.row), b, a, p, target)


def rotated(cases):
    # Across all nonzero shifts each position receives every other sign once.
    groups = defaultdict(list)
    for f in cases:
        groups[f.file, floor(2 * f.b.ipi)].append(f)
    errors, switchable = [], 0
    for group in groups.values():
        signs = Counter(f.sign for f in group)
        if len(signs) == 2:
            switchable += len(group)
        for f in group:
            if len(group) == 1:
                errors.append(f.error(f.sign))
            else:
                errors.append(sum((n - (s == f.sign)) * f.error(s)
                                  for s, n in signs.items()) / (len(group) - 1))
    return fmean(errors), switchable


def sign_test(gains):
    wins = sum(g > EPS for g in gains)
    losses = sum(g < -EPS for g in gains)
    n = wins + losses
    tail = sum(comb(n, i) for i in range(min(wins, losses) + 1))
    return wins, losses, min(1., 2 * tail / 2**n)


def numbers(values):
    return " ".join(f"{v:.3f}" for v in values)


def report(by_day, agreement, details):
    print("agreement" if agreement else "all", "errors in ms")
    print("date forecast missing scored distinct longer shorter win tie loss "
          "switchable own signed reverse late early rotated gain")
    scores, sizes, totals = [], {}, Counter()
    forecast_files, scored_files = set(), set()
    for day, events in sorted(by_day.items()):
        events = [f for f in events if not agreement or f.b.agrees and f.a.agrees]
        cases = [f for f in events if f.target]
        forecast_files.update(f.file for f in events)
        scored_files.update(f.file for f in cases)
        n = len(cases)
        if details:
            for f in events:
                result = "missing"
                if f.target:
                    errors = [1000 * (f.target.t - f.b.t), f.error(0), f.error(f.sign)]
                    result = f"{f.target.row} " + numbers(errors)
                print("case", day, f.file, *f.history, f.b.row, f.a.row, f.sign,
                      int(f.a.agrees and f.b.agrees), f"{1000*f.p:.4f}", result)
        if not n:
            print(day, len(events), len(events), 0)
            totals["forecast"] += len(events)
            totals["missing"] += len(events)
            continue
        sizes[day] = n
        gains = [f.error(0) - f.error(f.sign) for f in cases]
        wins = sum(g > EPS for g in gains)
        losses = sum(g < -EPS for g in gains)
        longer = sum(f.sign == 1 for f in cases)
        null, switchable = rotated(cases)
        counts = dict(forecast=len(events), missing=len(events)-n, scored=n,
                      distinct=len({(f.file, f.target.row) for f in cases}),
                      longer=longer, shorter=n-longer, win=wins, tie=n-wins-losses,
                      loss=losses, switchable=switchable)
        totals.update(counts)
        scores.append([fmean(f.error(0) for f in cases),
                       fmean(f.error(f.sign) for f in cases),
                       fmean(f.error(-f.sign) for f in cases),
                       fmean(f.error(1) for f in cases),
                       fmean(f.error(-1) for f in cases), null, fmean(gains)])
        print(day, *counts.values(), numbers(scores[-1]))
    print("total", dict(totals))
    print("files with forecasts", len(forecast_files), "with scores", len(scored_files))
    if scores:
        gains = [row[-1] for row in scores]
        busiest = max(sizes, key=sizes.get)
        print("scored dates", len(sizes), "means", numbers(map(fmean, zip(*scores))))
        print("date wins, losses, nominal two-sided p (assuming independent date signs)",
              *sign_test(gains))
        if len(scores) > 1:
            print("gain without", busiest,
                  numbers([fmean(g for d, g in zip(sizes, gains) if d != busiest)]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--year", required=True, type=int, choices=(2022, 2023))
    parser.add_argument("--phase-max-ms", type=float,
                        choices=(SOURCE_PHASE_MAX_MS, ORIGINAL_PHASE_MAX_MS),
                        default=SOURCE_PHASE_MAX_MS,
                        help="upper phase IPI bound in ms (4.5 source-aligned default, "
                             "5.5 original-plan sensitivity)")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    label = ("source-aligned" if args.phase_max_ms == SOURCE_PHASE_MAX_MS
             else "original-plan sensitivity")
    print(f"phase IPI filter {PHASE_MIN_MS} to {args.phase_max_ms} ms ({label})")
    data = defaultdict(lambda: defaultdict(list))
    counts = defaultdict(Counter)
    for kind, day, sheet, name, rows in recordings(args.workbook, args.year):
        c = counts[kind]
        c["files"] += 1
        marks = clean(rows, c, args.phase_max_ms)
        data[kind][day].extend(forecasts(f"{sheet}/{name}", marks, c))
    for kind in sorted(data, reverse=True):
        c = counts[kind]
        assert c["rows"] == c["bad_time"] + c["close"] + c["bad_phase"] + c["kept"]
        outcomes = ("no_previous", "similar", "short", "irregular",
                    "phase_window", "missing", "scored")
        assert c["kept"] == sum(c[k] for k in outcomes)
        print(args.year, kind, dict(c))
        if args.details:
            print("case date sheet/file history1 history2 B A sign agreement "
                  "p_ms return_row observed_ms own_ms signed_ms")
        for agreement in (False, True):
            report(data[kind], agreement, args.details and not agreement)


if __name__ == "__main__":
    main()
