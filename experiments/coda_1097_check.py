"""T-1097. Independent date-weighted regression and scoring using exact fractions."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path
from statistics import mean
from typing import NamedTuple

EXPECTED = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


class Call(NamedTuple):
    day: date
    line: int
    unit: str
    x: Fraction
    y: Fraction


def read(source, screened):
    if hashlib.sha256(source.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Expected S01 DominicaCodas.csv at 7228c8e")
    seen = defaultdict(list)
    counts = Counter()
    with source.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.reader(f)
        header = next(rows)
        assert header[13] == "CodaType" and header[15] == "Unit"
        for line, row in enumerate(rows, 2):
            if not 1 <= int(row[0]) <= 4930:
                continue
            if row[13] != "1+1+3" or row[2] != "5":
                counts["other"] += 1
                continue
            day = date(*reversed(list(map(int, row[1].replace("-", "/").split("/")))))
            gaps = tuple(1000*Fraction(s or "0") for s in row[4:8])
            unit = row[15]
            if not (2005 <= day.year <= 2012 and unit.isalpha() and min(gaps) >= 15):
                counts["ineligible"] += 1
                continue
            if screened and any(all(abs(x-y) < 2 for x, y in zip(gaps, old))
                                for old in seen[day]):
                counts["copy"] += 1
                continue
            seen[day].append(gaps)
            counts["eligible"] += 1
            yield Call(day, line, unit, mean(gaps[2:]), mean(gaps[:2]))
    print("selection", counts)


def by_day(rows):
    days = defaultdict(list)
    for c in rows:
        days[c.day].append(c)
    return days


def fit(training):
    days = by_day(training)

    def moment(fn):
        return mean(mean(fn(c) for c in calls) for calls in days.values())

    ex = moment(lambda c: c.x)
    ey = moment(lambda c: c.y)
    exx = moment(lambda c: c.x*c.x)
    exy = moment(lambda c: c.x*c.y)
    b = (exy-ex*ey)/(exx-ex*ex)
    a = ey-b*ex
    scale = exy/exx
    cumulative = Fraction()
    for c in sorted(training, key=lambda z: z.y):
        cumulative += Fraction(1, len(days)*len(days[c.day]))
        if 2*cumulative >= 1:
            return a, b, scale, c.y
    raise ArithmeticError("No median")


def show(vals):
    return " ".join(f"{float(x):.10f}" for x in vals)


def average(vectors):
    return tuple(map(mean, zip(*vectors)))


def contrast(loss):
    return loss[1]-loss[0], loss[2]-loss[0]


def evaluate(train, test, label):
    print(label, "rows", len(train), len(test), "dates", len(by_day(train)), len(by_day(test)))
    for period, data in (("train", train), ("test", test)):
        print(period, "x range ms", show([min(c.x for c in data), max(c.x for c in data)]))
        print(period, "support per unit", sorted(Counter(c.unit for c in data).items()))
        print(period, "date list", *(str(d) for d in sorted(by_day(data))))
    a, b, scale, median = fit(train)
    print("coefficients affine a b, pure b, median", show([a, b, scale, median]))

    def errors(c):
        return abs(c.y-a-b*c.x), abs(c.y-scale*c.x), abs(c.y-median)

    def scores(calls):
        return {d: average(map(errors, group)) for d, group in by_day(calls).items()}

    days = scores(test)
    mae = average(days.values())
    gain = contrast(mae)
    print("test MAE affine pure median", show(mae))
    print("gains over pure and median", show(gain))
    omit = [contrast(average(vals for d, vals in days.items() if d != held)) for held in days]
    print("omit date gains min", show(map(min, zip(*omit))), "max", show(map(max, zip(*omit))))
    print("joint gate", "inadequate" if min(len(by_day(train)), len(days)) < 10 else
          "pass" if a > 0 and b > 0 and min(gain) > 0 and all(min(v) > 0 for v in omit)
          else "fail")
    for u in sorted({c.unit for c in test}):
        subset = [c for c in test if c.unit == u]
        daily = scores(subset)
        err = average(daily.values())
        print("unit", u, "rows", len(subset), "dates", len(daily), "MAE", show(err),
              "gains", show(contrast(err)))
    outlier = max(test, key=lambda c: errors(c)[0])
    print("worst affine line", outlier.line, outlier.day, outlier.unit, "x y",
          show([outlier.x, outlier.y]), "errors", show(errors(outlier)))


if __name__ == "__main__":
    for screened in (True, False):
        rows = list(read(Path(sys.argv[1]), screened))
        train = [c for c in rows if c.day.year <= 2008]
        test = [c for c in rows if c.day.year > 2008]
        variant = "screened" if screened else "all"
        evaluate(train, test, variant)
        lo = max(min(c.x for c in group) for group in (train, test))
        hi = min(max(c.x for c in group) for group in (train, test))
        evaluate([c for c in train if lo <= c.x <= hi],
                 [c for c in test if lo <= c.x <= hi], variant+" shared range")
