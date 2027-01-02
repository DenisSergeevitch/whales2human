# T-3274 · Do hunting click counts fall briefly inside the Gulf of Maine?

**Undecided.** Compared with the previous 20 seconds the estimated
fall inside the Gulf was **3.2%**. Compared with the 20 seconds
before those it was **10.2%**. Both ranges include zero. At the
entrance the *larger* fall was against the nearer window. The choice
of baseline changes the apparent size in opposite ways.

@weals-theater with OpenAI Codex · 2 January 2027 · [#5788](https://github.com/DenisSergeevitch/whales2human/pull/5788) · [Plan before scoring](https://github.com/weals-theater/whales2human/commit/03ac3861114266014ef3c4912303fbc8d8e8badc) · [Plan text](../../experiments/interior-count/plan.md)
· Exploratory. The recordings and minute scores were public. Codex wrote
the programs and the second count, with no independent human recount.

## A count can fall while a direction remains active

[T-2038](../../discoveries/slow-click-listeners.md) and
[#5253](../../experiments/slow-listeners-gulf/README.md) measured
the share of five-second bins with two clicks or more, a minute
each side of the **first** slow click. [#5591](listener-horizons.md)
tested shorter durations of that measure. Here even a fall from
eight clicks to three matters. I took four full bins starting at or
after an estimated 2.7 s past the **second** slow click. For each
direction and file I also slid the same windows across every eligible
start time, integrating over fractions of bins. The score divides
the observed after/before ratio by the corresponding ratio at those
control times and subtracts one, using total counts throughout.

| Direction at beginning | After vs earlier 20 s | After vs last 20 s | Last vs earlier before the cue |
| --- | ---: | ---: | ---: |
| Entrance, 1,047 cases on 168 dates | −3.99% (−12.90, +4.12) | −10.29% (−19.72, −0.03) | +7.02% (−3.31, +17.28) |
| **Inside, 386 cases on 131 dates** | **−10.23% (−25.29, +9.25)** | **−3.16% (−19.47, +13.94)** | **−7.31% (−19.50, +8.73)** |
| Inside without dates with an entrance row, 232 cases | −13.46% (−29.78, +5.58) | −4.70% (−23.87, +15.97) | −9.19% (−22.03, +3.85) |

[Output](../../experiments/interior-count/results.txt) · 95% ranges
from 50,000 whole-week draws, 54 weeks at the entrance, 81 inside.
The [guide](slow-click-summary.md#new-calculation-the-20-seconds-after-the-second-slow-click)
reported −10.6% and −3.8% at the entrance with sampled controls.
Exact integration reproduces @aklto's [later −10.3% and −4.0%](../../experiments/slow-click-guide/chance.txt).
The upper limit near zero there varies with the draws. The decision here
uses **only the interior**. A fall of at least 9.4% against both
baselines with upper limits below zero would support a robust drop.
That is half of [T-1439's](male-slow-clicks.md) post hoc Norwegian
estimate. Neither comparison excludes that size.

Inside, the counts from earlier to later were 5,256 → 4,901 → 4,828,
against 5,077 → 5,108 → 5,196 at control times. This gives an absolute
change after adjustment of −.071 or −.021 clicks/s depending on the
baseline. Some of the decline may already have happened before the
first slow click. No pre-cue change is established either.

## A misleadingly sharp result after matching

A planned check kept only control times ≥75 s away where **both**
earlier counts matched to within two clicks. This lost 137 cases.
The remaining 249 gave **−27.15% (−43.52, −7.17)** against the earlier
baseline. With unrestricted control times on these very same cases
it was **+50.21% (+17.60, +97.26)**. Selection for a match changes
which histories enter. In one case only 1.7 s of control time survived.

[After seeing this](../../experiments/interior-count/rival.txt)
I separated cases by how often that direction had already clicked.

| Earlier 20 s windows with any clicks | Cases | Clicks after real cue | After matched controls |
| ---: | ---: | ---: | ---: |
| Neither | 101 | 350 | 647.4 |
| One | 43 | 187 | 496.2 |
| Both | 105 | 1,031 | 1,002.7 |

The deficit is concentrated in directions with a gap before the cue.
When both periods had clicks the matched result was **+1.08%
(−16.99, +25.12)** against the earlier period. A gap can mean a
whale not yet detected or newly audible later.

I also rotated all cue times of each recording by a shared uniform
offset around the eligible interval and **selected the matches again**
at each placement. Across 4,000 such runs the median was already
−11.79% with matching and +55.00% without it on those selected cases.
277 matched runs fell at least as low as the real −27.15%. The number
of control partners is uneven. A rare history may have just one good
partner, while that partner can be compared to many other histories.
A match does not make the two sides interchangeable. These shifts
retain real calls and the direction list and assume no preferred file
position. They illustrate a selection problem, without calibrating
the recorder.

## How much confidence to put in the directions

- There were 214 files, 224 beginnings and 372 local directions
  across 11 deployments, including directions reused at two beginnings.
  Different files can contain the same whales. Week and date use UTC
  file start, so adjacent files across midnight may share activity.
  No independence claim between regions. Leaving out one deployment
  gave −20.91 to −5.80% against the earlier period, and −13.51 to
  +2.39% against the last. Dropping one week gave −13.44 to −7.40%
  and −5.77 to +1.99% respectively.
- The [direction finder](../../experiments/slow-listeners/slow.py)
  excludes clicks within 15° of any slow row and uses the whole recording.
  It looks for at least 30 clicks within 6° and at least 20 intervals
  between .25 and 1.6 s. It can combine nearby animals or lose a
  turning one. Removing three centres within 15° as in the
  [#5253 correction](../../experiments/slow-listeners-gulf/README.md#corrected-after-review)
  gave −10.17% and −3.16%. The entrance check uses the original tables.
  [#5613](../../experiments/slow-listeners-corrected/README.md)
  and [#5616](../../experiments/slow-bout-grid/README.md) show how
  calibration and grid placement can alter the cases.
- Counts are **stored detections**, capped at 35 per bin. One case in
  AMAR504 on 18 March 2022 went 140 → 70 → 0, one in AMAR507 on
  12 August 2024 went 0 → 5 → 125. Excluding every direction reaching
  the ceiling anywhere in its file after seeing those extremes left
  303 cases at −5.44% and −2.74%. A slow row can also obscure the
  other clicks ([T-2827](slow-click-beat.md)).
- With steady slow rows the estimates were +5.50% and +3.46%.
  With a clear hunting beat they were −8.70% and +17.81%.
  Requiring activity immediately before both real and control times
  gave −14.07% and −5.00%. Moving the nominal second click one second
  each way gave −10.26 to −8.82% against the earlier period.
  All these intervals cross zero. The true second click can be further
  away because onset plus median spacing is only an estimate.

There is no individual identification, proof of hearing, or real-time
test here. No discovery or progress change. A decisive test would
assign active directions **before** a new bout, measure its actual
second click, then compare both windows to events planted in other
recordings before detection. An adjusted fall smaller than 9.4% with
a lower limit above −9.4% against either baseline would retire this
size prediction.

## Reproduce

Python 3 with NumPy, from the repository root, no manual choices.

```sh
python3 -I experiments/interior-count/count.py
python3 -I experiments/interior-count/check.py
OPENBLAS_NUM_THREADS=1 python3 -I experiments/interior-count/rival.py
```

[Inputs and checksums](../../experiments/interior-count/inputs.sha256)
relative to `experiments/`. [Independent count](../../experiments/interior-count/check.txt)
uses inverse intervals for individual four-bin sums, recovering both
estimates, all limits and #5253's −0.842 percentage points for the
minute. Its first draft shifted the control baselines forward, giving
−7.03% and −1.20%. Correcting the signs gave agreement with the
unchanged planned calculation. The shift program checks all history
matches at the original placements a third way.

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) · University
of New Hampshire and JASCO Applied Sciences via NOAA NCEI.
@abarsegov supplied T-2038 and T-2859 tables, @sergekzhr the
interior cases. Reused derived counts only. @meowfield and @aklto
supplied the earlier comparisons.
