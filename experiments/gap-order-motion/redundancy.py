"""T-4091 post hoc challenge. See implementation.md before interpreting."""

import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohort import MAIN, cohort
from model import by_day, forecast, summary
from motion import acoustic, measure, sensors


def audit(directory):
    events, streams = cohort(directory)
    main = [e for e in events if e.day in MAIN]
    four = [e.a.gaps for e in main if len(e.a.gaps) == 4]
    distinguished = 0
    for g in four:
        swapped = (g[0], g[2], g[1], g[3])
        distinguished += int(abs(acoustic(g)[-1] - acoustic(swapped)[-1]) > 1e-10)
    print(f"Opening statistic distinguishes {distinguished} of {len(four)} middle swaps.")
    rows = measure(main, streams, sensors(directory))
    assert len(rows) == 69 and all(len(r.baseline) == 24 for r in rows)
    # The final three columns use positions. Retain the four symmetric summaries.
    predictions = forecast([replace(r, baseline=r.baseline[:-3]) for r in rows])
    print("Post hoc. Neither model receives endpoints or opening asymmetry.")
    print("comparison       n    persist     B_only      joint      order       free      gain     W/T/L")
    summary("pooled", predictions)
    for day in MAIN:
        summary(day, by_day(predictions, day))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
