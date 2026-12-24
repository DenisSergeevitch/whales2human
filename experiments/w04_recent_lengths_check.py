"""Independent S01 W04 recount using rational time and coordinate descent."""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
from math import log, log1p
from pathlib import Path
from statistics import mean


TAGS = ["sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090a"]
DAYS = ["2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
        "2015-03-26", "2015-03-31"]


def rows(path):
    if sha256(path.read_bytes()).hexdigest() != (
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    ):
        raise ValueError("S01 table digest does not match")
    output = {}
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.reader(stream)
        column = {name: i for i, name in enumerate(next(reader))}
        for line, data in enumerate(reader, 2):
            record = data[column["REC"]]
            if record[:6] not in TAGS:
                continue
            intervals = [Fraction(data[column[f"ICI{k}"]])
                         for k in range(1, int(data[column["nClicks"]]))]
            first = Fraction(data[column["TsTo"]])
            marks = [first + sum(intervals[:j]) for j in range(len(intervals) + 1)]
            output.setdefault(record, []).append((line, data[column["Whale"]].strip(), marks))
    return output


def observations(groups, window, fifth):
    for rec in sorted(groups):
        group = groups[rec]
        day = DAYS[TAGS.index(rec[:6])]
        for line, label, marks in group:
            if not label or len(marks) < (5 if fifth else 4):
                continue
            start = marks[0]
            x, y, z = (1000 * (b - a) for a, b in zip(marks[:3], marks[1:4]))
            if x < 220 or y < 220 or not 15 <= z < 160:
                continue
            relevant = marks[:5] if fifth else marks[:4]
            if any(abs(mark - rival_mark) <= Fraction(1, 500)
                   for other_line, _, rival in group if line != other_line
                   for rival_mark in rival if rival_mark <= relevant[-1]
                   for mark in relevant):
                continue
            accepted = []
            same = []
            for _, other_role, old in group:
                if not 0 < start - old[0] <= 30:
                    continue
                seen = [mark for mark in old if mark < start]
                if start - seen[-1] < window:
                    continue
                accepted.append(len(seen))
                if other_role == label:
                    same.append((old[0], len(seen)))
            same.sort(reverse=True)
            if not same or (len(same) >= 2 and same[0][0] == same[1][0]):
                continue
            features = [log(x), log(y), log1p(len(same)), log1p(len(accepted)),
                        int(same[0][1] >= 7), mean(n >= 7 for _, n in same),
                        mean(n >= 7 for n in accepted)]
            if fifth:
                features.append(1000 * (marks[4] - marks[3]) < 130)
            yield day, rec, line, features, 6 * z < x+y, len(marks) >= 7


def fit(training, cue):
    def inputs(row):
        return row[3] + ([row[4]] if cue else [])

    targets = [row[-1] for row in training]
    intercept = mean(targets)
    centers = list(map(mean, zip(*(inputs(row) for row in training))))
    centered = [[x - m for x, m in zip(inputs(row), centers)] for row in training]
    columns = list(zip(*centered))
    variance = [mean(x*x for x in col) for col in columns]
    slopes = [0.] * len(centers)
    residuals = [y-intercept for y in targets]
    for _ in range(10000):
        biggest = 0.
        for j, col in enumerate(columns):
            if variance[j] == 0:
                continue
            lhs = sum(c*c for c in col) + variance[j]
            update = (sum(c*r for c, r in zip(col, residuals)) - variance[j]*slopes[j]) / lhs
            slopes[j] += update
            residuals = [r - update*c for c, r in zip(col, residuals)]
            biggest = max(biggest, abs(update))
        if biggest < 1e-13:
            break
    else:
        raise RuntimeError("Coordinate descent failed to converge")

    def predict(row):
        value = intercept + sum(b*(x-m) for b, x, m in zip(slopes, inputs(row), centers))
        return min(1, max(0, value))
    return predict


def folds(cases):
    for day in sorted({case[0] for case in cases}):
        train = [case for case in cases if case[0] != day]
        test = [case for case in cases if case[0] == day]
        if train:
            baseline, cue = fit(train, False), fit(train, True)
            yield day, [(row, baseline(row), cue(row)) for row in test]


def report(name, cases, details):
    print(f"\n{name}")
    split = dict(folds(cases))
    gains = []
    for day, cases_by_date in split.items():
        n = len(cases_by_date)
        sharp = sum(r[4] for r, _, _ in cases_by_date)
        sevens = sum(r[5] for r, _, _ in cases_by_date)
        a = mean((baseline-r[-1])**2 for r, baseline, _ in cases_by_date)
        b = mean((cue-r[-1])**2 for r, _, cue in cases_by_date)
        gains.append(a-b)
        print(f"date {day} n={n} sharp={sharp} seven={sevens} baseline={a:.9f} cue={b:.9f} gain={a-b:+.9f}")
        if details:
            for row, base, cue in cases_by_date:
                _, rec, line, features, sharp, seven = row
                quick = features[-1] if name == "click_five_secondary" else None
                errors = [("false_alarm" if p >= .5 else "miss") if (p >= .5) != seven
                          else "correct" for p in (base, cue)]
                print(f"case {rec} {line} {int(sharp)} {quick} {int(seven)} "
                      f"{base:.9f} {cue:.9f} {' '.join(errors)}")
    print(f"mean_gain {mean(gains):+.9f}")
    if name == "primary":
        dominant = min(split, key=lambda d: (-len(split[d]), d))
        dropped = dict(folds([case for case in cases if case[0] != dominant]))
        refit = mean(mean((a-r[-1])**2 - (b-r[-1])**2 for r, a, b in entries)
                     for entries in dropped.values())
        print(f"omit_refit {dominant} {refit:+.9f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    group = rows(args.source)
    for name, window, fifth in (("primary", Fraction(1, 2), False),
                                ("history_timeout_1000ms", 1, False),
                                ("click_five_secondary", Fraction(1, 2), True)):
        report(name, list(observations(group, window, fifth)), args.cases)


if __name__ == "__main__":
    main()
