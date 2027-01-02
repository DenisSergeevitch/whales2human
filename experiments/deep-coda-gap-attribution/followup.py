"""Post hoc checks on the fixed eligible window set from #4662.

Run from repository root: python -I -B experiments/deep-coda-gap-attribution/followup.py RETAG_CSV S06_DIR
"""

from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def collect(codas, records):
    _, windows = score.screens(codas, records, 0)
    a_records = {date: records[a] for date, a, *_ in score.cfg.PAIRS}
    by_date = defaultdict(list)
    for (date, row), (caller, t_c, other, t_r) in windows.items():
        # Both directions use the common A clock on this deployment date.
        a_time = t_c if caller is a_records[date] else t_r
        by_date[date].append((a_time, row, caller, t_c, other, t_r))
    return by_date


def endpoints(row, span):
    _, _, c, t_c, r, t_r = row
    c_now, r_now = c.sample(t_c), r.sample(t_r)
    c_observed, r_observed = c.sample(t_c + 60), r.sample(t_r + 60)
    c_prior = max(0.0, c_now + (c_now - c.sample(t_c - span)) * 60 / span)
    r_prior = max(0.0, r_now + (r_now - r.sample(t_r - span)) * 60 / span)
    gap = abs(c_now - r_now)
    return (
        gap - abs(c_observed - r_observed),
        gap - abs(c_prior - r_prior),
        gap - abs(c_prior - r_now),
        gap - abs(c_now - r_prior),
        gap - abs(c_observed - r_prior),
    )


def tally(rows, span):
    all_counts = [0] * 5
    among_closers = [0] * 5
    for row in rows:
        values = endpoints(row, span)
        for j, value in enumerate(values):
            all_counts[j] += value >= 10
            among_closers[j] += values[0] >= 10 and value >= 10
    print(f"  windows={len(rows)} all={all_counts} among_observed_closers={among_closers}")


def spaced(rows):
    kept = []
    for row in sorted(rows, key=lambda row: row[:2]):
        if not kept or row[0] - kept[-1][0] >= 60:
            kept.append(row)
    return kept


def review_clock_and_rounding(codas, records, by_date):
    date = "2015-04-10"
    print("Post hoc intermediate offsets on 2015-04-10")
    for adjustment in (-1.6, -1.5, -1.4):
        _, windows = score.screens(codas, records, 0, offset_adjustments={date: adjustment})
        result = score.scores(windows, floor=True)
        day_values = [v for (day, _), v in result.items() if day == date]
        closer_values = [v for v in day_values if v[3] >= 10]
        both = sum(v[0] >= 10 for v in closer_values)
        recorded_caller = sum(v[1] >= 10 for v in closer_values)
        witness = result[(date, 2872)]
        print(f"  offset={2751 + adjustment:.1f} observed_closers={len(closer_values)}/{len(day_values)}"
              f" both_continue={both}/{len(closer_values)}"
              f" caller_recorded={recorded_caller}/{len(closer_values)}"
              f" witness_caller_recorded={witness[1]:.3f}"
              f" minimum_caller_recorded={min(v[1] for v in closer_values):.3f}")

    # Recompute presentation values directly from nominal endpoint samples.
    prior_date_means = []
    for rows in by_date.values():
        prior_date_means.append(score.mean(
            abs(c.sample(tc - 60) - r.sample(tr - 60)) - abs(c.sample(tc) - r.sample(tr))
            for _, _, c, tc, r, tr in rows
        ))
    observed = [endpoints(row, 60)[0] for row in by_date[date]]
    prior_mean = score.mean(prior_date_means)
    observed_mean = score.mean(v for v in observed if v >= 10)
    print(f"Direct table rounding: {prior_mean:.6f} -> {prior_mean:.2f};"
          f" {observed_mean:.6f} -> {observed_mean:.2f}")


def review_ici_and_within_minute(codas, by_date):
    differences = [
        max(abs(Decimal(str(x)) - Decimal(str(y))) for x, y in zip(a.intervals, b.intervals))
        for _, tag_a, tag_b, _, _ in score.cfg.PAIRS
        for a in codas[tag_a] for b in codas[tag_b]
        if len(a.intervals) == len(b.intervals)
    ]
    print(f"Cross-tag equal-count contour pairs={len(differences)}"
          f" minimum maximum ICI difference={1000 * min(differences):.4f} ms")

    at_end = 0
    anywhere = 0
    extra_groups = set()
    common_crossings = None
    extra_n = 0
    for day, rows in by_date.items():
        for a_time, _, caller, t_c, other, t_r in rows:
            if caller.rate != other.rate:
                raise ValueError("Within-minute recount requires equal sample rates")
            rate = caller.rate
            ticks = range(round(60 * rate) + 1)
            difference = [
                caller.sample(t_c + tick / rate) - other.sample(t_r + tick / rate)
                for tick in ticks
            ]
            initial_gap = abs(difference[0])
            end_closes = initial_gap - abs(difference[-1]) >= 10
            within_closes = initial_gap - min(map(abs, difference)) >= 10
            at_end += end_closes
            anywhere += within_closes
            if within_closes and not end_closes:
                extra_n += 1
                extra_groups.add(day)
                crossings = {
                    (day, round(a_time * rate) + tick)
                    for tick in ticks[1:]
                    if difference[tick - 1] * difference[tick] < 0
                }
                common_crossings = crossings if common_crossings is None else common_crossings & crossings
    total = sum(map(len, by_date.values()))
    print(f"Closure >=10 m at endpoint={at_end}/{total} within-minute={anywhere}/{total}"
          f" extra={extra_n} extra_dates={len(extra_groups)}"
          f" depth-order crossings shared by extras={len(common_crossings or set())}")


def main(csv_path, s06_folder):
    score.require_pin(csv_path, score.cfg.S19A)
    codas, _ = score.read_codas(csv_path)
    records = score.read_records(s06_folder)
    by_date = collect(codas, records)
    rows = [row for day in by_date.values() for row in day]
    print("Columns: observed, both continue, caller continues / other holds,"
          " caller holds / other continues, caller observed / other continues")
    for span in (60, 15, 30, 45, 75, 90):
        print(f"Prehistory {span}s, extrapolated to 60s")
        tally(rows, span)
    print("Greedy 60s spacing on the shared A clock, by date")
    retained = []
    for date, day in sorted(by_date.items()):
        kept = spaced(day)
        retained.extend(kept)
        print(date)
        tally(kept, 60)
    print("All dates, spaced")
    tally(retained, 60)
    review_clock_and_rounding(codas, records, by_date)
    review_ici_and_within_minute(codas, by_date)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: followup.py RETAG_CSV S06_DIR")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
