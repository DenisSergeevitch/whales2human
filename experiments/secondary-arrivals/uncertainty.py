"""Post-review uncertainty on fixed paired short forecasts. No waveform fitting."""

import argparse
import sys
from collections import Counter
from datetime import datetime
from math import log, sqrt
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


def gains(rows, shift, by_date):
    n, _, hit, early, late, *rates = audit.tally(rows, shift)
    if not n:
        raise ValueError("no represented date")
    if by_date:
        hit, early, late = rates
        n = 1
    x, y = (hit - early) / n, (hit - late) / n
    return x, y, min(x, y)


def jackknife(values):
    """Descriptive delete-one-deployment standard error of one paired contrast."""
    k = len(values)
    if k < 2:
        return None
    center = mean(values)
    return sqrt((k - 1) / k * sum((x - center) ** 2 for x in values))


def interval(gain, weights):
    # Conditional on fixed support and independent deployments, each deployment
    # contributes a bounded paired difference in [-w,w]. Union over two shifts.
    if not weights or min(weights) <= 0 or abs(sum(weights) - 1) > 1e-12:
        raise ValueError("expected positive deployment shares summing to one")
    half = sqrt(2 * log(4 / 0.05) * sum(w * w for w in weights))
    return max(-1, gain - half), min(1, gain + half)


def estimate(rows, shift, by_date):
    eligible = [x for x in rows if x.eligible(shift)]
    dates = {(x.ocean, x.week, x.station) for x in eligible}
    counts = Counter(s for _, _, s in dates) if by_date else Counter(x.station for x in eligible)
    point = gains(eligible, shift, by_date)
    se = (None,) * 3
    if len(counts) > 1:
        deleted = [gains([x for x in eligible if x.station != s], shift, by_date) for s in sorted(counts)]
        se = tuple(jackknife(c) for c in zip(*deleted, strict=True))
    bounds = interval(point[-1], [n / sum(counts.values()) for n in counts.values()])
    return len(eligible), len(dates), len(counts), *point, *se, *bounds


def report(folder):
    roster, rows = audit.load(folder)
    dates = {}
    for line in (folder / "roster.txt").read_text().splitlines()[3:]:
        i, ocean, week, _, station, _, start, *_ = line.split()
        day = datetime.fromisoformat(start).date()
        assert roster[int(i)] == (ocean, week, station) and day.strftime("%G-W%V") == week
        dates[ocean, week] = day, station
    assert len({day for day, _ in dates.values()}) == len(roster) == len(dates)
    assert all(dates[x.ocean, x.week][1] == x.station for x in rows)
    print(
        "shift_ms ocean weighting trials dates deployments gain_early gain_late min_gain SE_early SE_late SE_min low95_min high95_min"
    )
    for j in (300, 600, 1600):
        for ocean in ("both", "Atlantic", "Pacific"):
            sample = [x for x in rows if ocean == "both" or x.ocean == ocean]
            for by_date in (False, True):
                n, b, k, *values = estimate(sample, j, by_date)
                print(
                    j / 200,
                    ocean,
                    "date" if by_date else "trial",
                    n,
                    b,
                    k,
                    *("NA" if value is None else f"{value:.6f}" for value in values),
                )
    print("UTC_day ocean week deployment 1.5ms_n/hit/early/late 3ms_n/hit/early/late 8ms_n/hit/early/late")
    for (ocean, week), (day, station) in sorted(dates.items()):
        group = [x for x in rows if (x.ocean, x.week) == (ocean, week)]
        cells = []
        for j in (300, 600, 1600):
            n, _, hit, early, late, *_ = audit.tally(group, j)
            cells.append(f"{n}/{hit}/{early}/{late}")
        print(day, ocean, week, station, *cells)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=audit.HERE)
    report(parser.parse_args().folder)
