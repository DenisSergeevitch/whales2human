"""Score the first marked continuation after a W01 alarm in S02 v2."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from math import log, sqrt
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import mean, median


HERE = Path(__file__).resolve().parent
KEY = "S02/pacific_coda_data.csv"
FIELDS = ("row", "date", "status", "remaining", "earlier_below_100ms",
          "return_error", "relaxed_error", "carry_error")
ERRORS = FIELDS[-3:]


def issue(gaps):
    for k in range(7, len(gaps)):
        long_gap = gaps[k]
        if long_gap >= 0.100:
            previous = median(gaps[k-3:k])
            return k, (previous, sqrt(previous * long_gap), long_gap)
    return None


def iter_results(source, opening):
    for i, record in enumerate(csv.DictReader(source), 2):
        day = record["date"]
        row = {"row": i, "date": day}
        try:
            calendar_date = date.fromisoformat(day)
            valid_date = calendar_date.isoformat() == day and calendar_date.year == int(record["year"])
        except ValueError:
            valid_date = False
        if not valid_date:
            yield dict(row, status="uncertain date")
            continue
        gaps = [float(value or 0) for key, value in record.items() if key.startswith("ICI")]
        while gaps and gaps[-1] == 0:
            gaps.pop()
        if len(gaps) < 8:
            yield dict(row, status="short")
            continue
        if min(gaps) <= 0:
            raise ValueError(f"Row {i}: nonpositive gap inside Pacific call")
        if opening(gaps) is None:
            yield dict(row, status="ineligible opening")
            continue
        prediction = issue(gaps)
        if prediction is None:
            yield dict(row, status="no crossing")
            continue
        k, expected = prediction
        assert opening(gaps[:k+1]) == opening(gaps)
        assert issue(gaps[:k+1]) == prediction
        count = len(gaps) - k - 1
        if not count:
            yield dict(row, status="no marked continuation", remaining=0)
            continue
        observed = gaps[k+1]
        losses = dict(zip(ERRORS, (abs(log(observed / gap)) for gap in expected)))
        yield dict(row, status="scored", remaining=count,
                   earlier_below_100ms=int(expected[0] < 0.100), **losses)


def daily_scores(rows):
    dates = defaultdict(list)
    for row in rows:
        dates[row["date"]].append(row)
    return {
        day: (len(group), *(mean(r[key] for r in group) for key in ERRORS))
        for day, group in sorted(dates.items())
    }


def describe(rows):
    for key, count in sorted(Counter(row["status"] for row in rows).items()):
        print(f"{key}: {count}")
    scored = [row for row in rows if row["status"] == "scored"]
    print("count of remaining marks (1, 2, and 3+):",
          [sum(min(3, row["remaining"]) == count for row in scored) for count in (1, 2, 3)])
    daily = daily_scores(scored)
    if not daily:
        print("Inconclusive: no marked continuations.")
        return
    print("date,rows,return_error,relaxed_error,carry_error")
    for day, (n, *errors) in daily.items():
        print(",".join((day, str(n), *(f"{value:.9f}" for value in errors))))
    print("Equal-date errors (return, relaxed, carry):",
          " ".join(f"{mean(col):.9f}" for col in list(zip(*daily.values()))[1:]))
    gains = {day: relax - back for day, (_, back, relax, _) in daily.items()}
    values = list(gains.values())
    gain = mean(values)
    rng = Random(26122204)
    boot = sorted(mean(rng.choices(values, k=len(values))) for _ in range(9999))
    lo, hi = boot[249], boot[9749]
    print(f"Gain: {gain:+.9f}; date bootstrap [{lo:+.9f}, {hi:+.9f}]")
    print("Positive/tied/negative dates:",
          sum(g > 0 for g in values), sum(g == 0 for g in values), sum(g < 0 for g in values))
    if len(values) > 1:
        omitted = {day: mean(g for d, g in gains.items() if d != day) for day in gains}
        largest = max(daily, key=lambda day: daily[day][0])
        print(f"Largest date: {largest} n={daily[largest][0]}; gain without it {omitted[largest]:+.9f}")
        lower, upper = min(omitted.values()), max(omitted.values())
        print(f"Leave-date-out range: [{lower:+.9f}, {upper:+.9f}]")
        supported = len(scored) >= 20 and len(daily) >= 8
        if supported and gain >= .05 and lo > 0 and lower > 0:
            verdict = "return beats relaxed slowdown in marked continuations"
        elif supported and gain <= -.05 and hi < 0 and upper < 0:
            verdict = "relaxed slowdown beats return in marked continuations"
        else:
            verdict = "inconclusive"
        print(f"Verdict: {verdict}")
    else:
        print("Verdict: inconclusive")
    subset = daily_scores(row for row in scored if row["earlier_below_100ms"])
    if subset:
        change = mean(relax - back for _, back, relax, _ in subset.values())
        print(f"Recent median below 100 ms: {sum(v[0] for v in subset.values())} rows, "
              f"{len(subset)} dates, gain {change:+.9f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--details", type=Path, required=True)
    args = parser.parse_args()
    if args.details.resolve().is_relative_to(HERE.parent):
        parser.error("keep private row details outside the checkout")
    if args.details.resolve() == args.input.resolve():
        parser.error("input and details must use different files")
    closing = run_path(str(HERE / "closing.py"))
    closing["verify"](KEY, args.input)
    with args.input.open(encoding="utf-8-sig", newline="") as source:
        rows = list(iter_results(source, closing["opening"]))
    with args.details.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    describe(rows)


if __name__ == "__main__":
    main()
