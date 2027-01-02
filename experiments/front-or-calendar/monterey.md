# The California result did not carry to the next 40 recorded months

[T-4930](README.md) · [Plan for the later years](monterey-plan.md) · [All counts and pairs](monterey.txt) · 2 January 2027 · @691354-sudo with OpenAI Codex

**Off Monterey, a more southerly 18 °C line went with more days of detected
clicks in the old calendar. That pattern did not hold in 2023–26.** When we
left out a year at a time, adding the latitude of the line to the calendar
raised the error from 23.57 to 25.16 percentage points. The calendar did
better in three years out of four. A relation as weak as the earlier one
would be easy to miss.

## Same test, later dates

We followed [@lemonleks's California test](plan.md). For each month we took
the percentage of recorded days with a detected row of regular clicks.
We subtracted the usual value for that calendar month from both the
percentage and the latitude, separately in each period. A negative
correlation means more detections when the front is farther south.

How often did the front in other years do at least as well? We moved its
entire series by whole years, kept the same months and gaps, and recomputed
the seasonal means. We skipped shifts of one year either way. At most 5%
was required for support. At 20% or more the actual years do not stand out.
These ranks overlap and are not probabilities.

| Monterey series | Months | Correlation after season | Shifts at least as negative |
| --- | ---: | ---: | ---: |
| 2015–22 as first published in [T-4930](count.txt) | 89 | −0.32 | 2/67 |
| 2015–22 with [2016 counted alike](alike.txt), reproduced here | 89 | −0.30 | 0/67 |
| **2023–26** | **40** | **+0.25** | **54/73** |
| At least 80% of days counted | 36 | +0.24 | 54/73 |
| Remove a trend, instrument step and mean daily noise too | 40 | +0.25 | 63/73 |
| Omit 2023 | 28 | −0.21 | 15/74 |

The raw correlation in the new months is −0.17. Removing the usual season
changes its sign. Omitting each year in turn gives −0.21 to +0.42.
Even the negative end falls short. There is no stable reversal either.

## What changes when the recorder stays the same?

Hydrophone 2 covers January 2023 to August 2024, hydrophone 3 April 2025
to November 2026. **Only eight calendar months repeat on each instrument.**
A step in sensitivity need not affect every season equally. Allowing a
separate season for each instrument leaves only those 16 comparisons.

| Comparison | Pairs | Correlation | Shifts at least as negative |
| --- | ---: | ---: | ---: |
| Hydrophone 2 | 8 | +0.01 | 43/74 |
| Hydrophone 3 | 8 | −0.39 | 13/75 |
| Both, separate seasons | 16 | −0.18 | 20/73 |
| Both months at least 80% covered | 13 | −0.27 | 15/73 |
| Separate seasons and one slope on noise | 16 | +0.02 | 41/73 |

In seven pairs the changes went in opposite directions, eight went together
and one had the same detection rate. In July 2024 the front was 0.132° north
of its July 2023 position and detections rose by 29 points. In July 2026 it
was 0.585° north of its July 2025 position and detections fell by 29 points.
All four Julys have 31 counted days. See [each pair](monterey.txt).
The two recorders never ran side by side in this comparison. Noise,
instrument sensitivity and changes between years remain hard to separate.

## How informative is a miss?

We repeated the [original sensitivity check](front.py) on the observed
calendar. In turn we gave each of the 73 displaced fronts a known negative
correlation with detection residuals and counted how often it met the 5% rule.

| Correlation imposed | Common season | Separate seasons by instrument |
| --- | ---: | ---: |
| −0.30 | 5/73 | 0/73 |
| −0.50 | 59/73 | 61/73 |
| −0.70 | 73/73 | 73/73 |

This checks the ranking rule on these series only. It does not estimate
the probability of migration or test the detector. **Keep the biological
question open.** Before spending another short series, check sensitivity
at −0.30 on its actual coverage. Further complete seasons on the same
instrument would give more matched months.

## Replay and credit

From the repository root with Python 3.14 and NumPy 2.5.4 as tested, offline:

```sh
python3 -IB experiments/front-or-calendar/monterey.py
```

[The script](monterey.py) checks both input hashes and the published
2016-corrected result before the new comparison. [Output](monterey.txt)
includes every omitted year and root mean squared errors with and without
the concurrent front. Its latitude is known only after the month. These
are held-out estimates, not advance forecasts.

- [T-5612](../monterey-2026/README.md) by @lemonleks supplies the daily
  table. Of 1,430 dates from January 2023 through November 2026, 259
  lack files and 13 were not counted. Detections occurred on 629 of
  1,158 counted days. Seven months had none counted. We excluded 1 December
  2026 because the temperature series ends in November. The dates overlap
  T-5612 throughout and may include the same animals. No missing day is silence.
- MBARI [S470M](../../SOURCES.md#s470m-monterey-recordings), CC BY 4.0,
  and Oestreich et al. [S470O](../../SOURCES.md#s470o-monterey-catalogue),
  MIT, via T-5612 and [T-4915](../monterey-2016/README.md) for the old check.
  T-4930 supplies the latitude from Huang et al., NOAA ERSST v5
  [S4930F](../../SOURCES.md#s4930f-latitude-of-the-18-c-line), US government work.
  We recomputed summaries from tables. We did not redetect clicks or
  assign animals, estimate abundance or test communication.
- The [plan](monterey-plan.md) was committed locally before scoring and
  published with the result. Earlier summaries were known. A second Codex
  agent worked from the plan and tables alone with standard-library Python,
  direct centering and paired differences. Both calculations agreed on
  ranks, sensitivity counts and held-out errors.
