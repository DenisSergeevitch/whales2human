"""Fixed opening-order forecasts on the pinned S01 dialogues."""
import argparse
import csv
import hashlib
import io
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
SOURCE_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
LINK_SHA = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
DATES = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
}
MIXED_REC = {"sw061b002", "sw061b003", "sw061b004"}
BAD_LINES = {52, 129}
LABELS = ("own", "recent", "actual", "reversed", "own-order")


@dataclass(frozen=True)
class Mark:
    time: Fraction
    line: int
    role: int
    gaps: tuple

    @property
    def third(self):
        return self.time + sum(self.gaps)

    @property
    def shape(self):
        first, second = self.gaps
        return (second - first) / (first + second)


@dataclass(frozen=True)
class Case:
    rec: str
    marks: tuple

    @property
    def date(self):
        return DATES[self.rec[:6]]

    @property
    def lines(self):
        return tuple(mark.line for mark in self.marks)


def checked_rows(path, expected, normalize=False):
    contents = path.read_bytes()
    if normalize:
        contents = contents.replace(b"\r\n", b"\n")
    if hashlib.sha256(contents).hexdigest() != expected:
        raise ValueError(f"Checksum mismatch for {path.name}")
    return list(csv.DictReader(io.StringIO(contents.decode("utf-8-sig"), newline="")))


def opening(row):
    try:
        gaps = tuple(Fraction(row[col]) for col in ("ICI1", "ICI2"))
        if int(row["nClicks"]) >= 3 and min(gaps) > 0:
            return gaps
    except (ValueError, ZeroDivisionError):
        pass
    return ()


def read_input(path):
    rows = checked_rows(path, SOURCE_SHA)
    links = checked_rows(ROOT / "tools/coda-pairs.csv", LINK_SHA, normalize=True)
    credits = set()
    for link in links:
        if link["table"] == "dialogues":
            first, second = int(link["line"]), int(link["other_line"])
            if all(rows[line - 2]["Whale"] == "1" for line in (first, second)):
                credits.update((first, second))
    traces = defaultdict(list)
    for line, row in enumerate(rows, 2):
        rec = row["REC"]
        if rec[:6] in DATES:
            role = int(row["Whale"]) if row["Whale"].isdigit() else 0
            traces[rec].append(Mark(Fraction(row["TsTo"]), line, role, opening(row)))
    return traces, credits


def collect(traces):
    """Return parent cases, issued decisions, and attrition by date."""
    cases = []
    issued = []
    count = defaultdict(Counter)
    for rec, unsorted_marks in sorted(traces.items()):
        trace = sorted(unsorted_marks, key=lambda mark: (mark.time, mark.line))
        times = Counter(mark.time for mark in trace)
        stats = count[DATES[rec[:6]]]
        for i in range(2, len(trace)):
            first, second, cue = window = tuple(trace[i - 2:i + 1])
            stats["triples"] += 1
            if min(mark.role for mark in window) <= 0 or first.role != second.role or cue.role == second.role:
                stats["roles"] += 1
                continue
            if (any(times[mark.time] != 1 for mark in window)
                    or max(second.time - first.time, cue.time - second.time) > 10):
                stats["times"] += 1
                continue
            if not all(mark.gaps for mark in window):
                stats["prefix"] += 1
                continue
            if (first.third >= second.time or second.third >= cue.time
                    or (i + 1 < len(trace) and trace[i + 1].time <= cue.third)):
                stats["overlap"] += 1
                continue
            stats["issued"] += 1
            issued.append(Case(rec, window))
            target = next((mark for mark in trace[i + 1:] if mark.role == second.role), None)
            if target is None or target.time > cue.third + 5:
                stats["no_return"] += 1
                continue
            if times[target.time] != 1 or not target.gaps:
                stats["invalid_return"] += 1
                continue
            stats["scored"] += 1
            cases.append(Case(rec, (*window, target)))
    return cases, issued, count


def primary(case):
    return (not BAD_LINES.intersection(case.lines)
            and (case.rec not in MIXED_REC or case.marks[1].role == 1))


def guarded(case, credits):
    *_, cue, target = case.marks
    return (not credits.intersection(case.lines)
            and min(gap for mark in case.marks for gap in mark.gaps) >= Fraction(15, 1000)
            and target.time - cue.third > Fraction(20, 1000))


def signed_predictions(history, second, cue):
    sign = (history > 0) - (history < 0)
    return (history, (3 * history + second) / 4, (3 * history + cue) / 4,
            (3 * history - cue) / 4, (3 * history + sign * abs(cue)) / 4)


def losses(case, unsigned=False):
    first, second, cue, target = (mark.shape for mark in case.marks)
    if unsigned:
        first, second, cue, target = map(abs, (first, second, cue, target))
        history = (first + second) / 2
        return tuple(abs(value - target) for value in
                     (history, (3 * history + cue) / 4, (3 * history + second) / 4))
    history = (first + second) / 2
    actual_predictions = signed_predictions(history, second, cue)
    reversed_predictions = signed_predictions(history, second, -cue)
    assert reversed_predictions == (*actual_predictions[:2], actual_predictions[3],
                                    actual_predictions[2], actual_predictions[4])
    return tuple(abs(value - target) for value in actual_predictions)


def conflict(case):
    first, second, cue = case.marks[:3]
    return (first.shape + second.shape) * cue.shape < 0


def daily_loss(cases, unsigned=False):
    values = defaultdict(list)
    for case in cases:
        values[case.date].append(losses(case, unsigned=unsigned))
    return {date: tuple(mean(column) for column in zip(*rows))
            for date, rows in sorted(values.items())}


def column_mean(values):
    return tuple(mean(column) for column in zip(*values))


def format_values(values):
    return " ".join(f"{float(value):.8f}" for value in values)


def summarize(name, cases, show_cases=False):
    counts = Counter(case.date for case in cases)
    daily = daily_loss(cases)
    mean_losses = column_mean(daily.values())
    print(name, "n", len(cases), "days", len(daily), *LABELS)
    for date, estimates in daily.items():
        print(date, counts[date], format_values(estimates))
    print("equal dates", format_values(mean_losses))
    if not cases:
        return
    biggest = min(counts, key=lambda date: (-counts[date], date))
    for i in (0, 1, 3, 4):
        case_diffs = [losses(case)[i] - losses(case)[2] for case in cases]
        date_diffs = {date: losses[i] - losses[2] for date, losses in daily.items()}
        print(LABELS[i], "case wins/ties/losses",
              sum(diff > 0 for diff in case_diffs), sum(diff == 0 for diff in case_diffs),
              sum(diff < 0 for diff in case_diffs), "positive dates",
              sum(diff > 0 for diff in date_diffs.values()))
        if len(daily) >= 2:
            delete = {date: mean(diff for other, diff in date_diffs.items() if date != other)
                      for date in daily}
            print("date deletion min/max", format_values((min(delete.values()), max(delete.values()))),
                  "without", biggest, format_values((delete[biggest],)))
    if show_cases:
        for case in cases:
            values = losses(case)
            print("case", case.date, *case.lines, "conflict", int(conflict(case)),
                  "loss", format_values(values))


def run(path, show_cases=False):
    traces, credits = read_input(path)
    all_cases, issued, counts = collect(traces)
    modern = [case for case in all_cases if primary(case)]
    issued_primary = [case for case in issued if primary(case)]
    clean = [case for case in modern if guarded(case, credits)]
    print("excerpts", len(traces), "issued/scored", len(issued), len(all_cases))
    for day, stats in sorted(counts.items()):
        print("attrition", day, *(f"{key}={stats[key]}" for key in
              ("triples", "roles", "times", "prefix", "overlap", "issued",
               "no_return", "invalid_return", "scored")))
    unsigned = column_mean(daily_loss(all_cases, unsigned=True).values())
    print("parent unsigned", format_values(unsigned))
    assert (len(issued), len(all_cases)) == (140, 90)
    assert format_values(unsigned) == "0.02722638 0.02557674 0.02810117"
    print("primary eligible issued/scored", len(issued_primary), len(modern))
    for name, cases in (("primary", modern), ("all-parent", all_cases), ("guard", clean)):
        summarize(name, cases, show_cases=show_cases)
        summarize(name + " conflicts", [case for case in cases if conflict(case)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    run(args.csv, show_cases=args.cases)
