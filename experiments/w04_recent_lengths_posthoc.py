"""Replay the post hoc controls on the frozen W04 primary cohort."""
import argparse
import sys
from dataclasses import replace
from math import log
from pathlib import Path
from statistics import mean


sys.path.insert(0, str(Path(__file__).resolve().parent))
from w04_recent_lengths import cohort, folds, load, losses  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    groups = load(args.source)
    cases, _ = cohort(groups)
    rows = {(rec, row.line): row for rec, group in groups.items() for row in group}
    with_gap3 = [replace(case, context=case.context + (log(rows[case.rec, case.line].gaps[2]),))
                 for case in cases]

    # The primary baseline already encodes the share of 7+ same-role proxies.
    has_long_history = [case for case in cases if case.context[5] > 0]
    print(f"same_role_7plus {len(has_long_history)}/{len(cases)} "
          f"on_2015-03-02={sum(case.day == '2015-03-02' for case in has_long_history)}")
    print(f"sevens_without_same_role_7plus "
          f"{sum(case.seven and case.context[5] == 0 for case in cases)}/{sum(case.seven for case in cases)}")

    frozen = folds(cases)
    gap3 = folds(with_gap3)
    scores = []
    print("Brier columns: history and pace, plus sharp, plus log gap 3, plus log gap 3 and sharp")
    for day in frozen:
        values = losses(frozen[day]) + losses(gap3[day])
        scores.append(values)
        print(day, *(f"{value:.9f}" for value in values))
    baseline, sharp, gap, both = map(mean, zip(*scores))
    print("equal_date", *(f"{value:.9f}" for value in (baseline, sharp, gap, both)))
    print(f"gain_log_gap3={baseline-gap:+.9f} gain_sharp_beyond_log_gap3={gap-both:+.9f}")

    for omitted in ("2015-03-02", "2015-03-31"):
        refit = folds([case for case in cases if case.day != omitted])
        gain = mean(base - cue for base, cue in map(losses, refit.values()))
        print(f"omit_refit {omitted} {gain:+.9f}")


if __name__ == "__main__":
    main()
