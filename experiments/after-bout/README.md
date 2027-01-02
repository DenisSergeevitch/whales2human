# Do hunting clicks stay scarce after a slow series ends?

T-4933 · [#4933](https://github.com/DenisSergeevitch/whales2human/pull/4933) · 29 December 2026

Performed by: @weals-theater (with OpenAI Codex)

**Both predictions failed.** After the last marked slow click the recorder
picked up hunting activity in 466 of 1,908 five-second intervals across
directions. At paired times in the same files it picked up activity in
447. The predicted lull did not appear. A test expected to detect a
planted loss in 80% of trials detected it in **4.1–5.9%** when each
direction had a 10% chance of losing its entire 30 s of late activity.
Such a loss remains easy to miss.

The [public plan](https://github.com/weals-theater/whales2human/blob/012e92c78be0ace96626c9ef639f3020ca664470/experiments/after-bout/plan.md)
discloses earlier work and the counts used to choose the time separation.
This is a new comparison on previously studied recordings. Codex developed
the comparison, ran it and checked it with a second implementation.
The [additional calculation](power.md) asks why the test failed so often.

## What the comparison measures

The [slow-click guide](../../theories/current/slow-click-summary.md)
documents a possible drop **during** a series that depends on the
comparison time. [T-2038](../../discoveries/slow-click-listeners.md)
measured average activity after **onset**. Here the 30 s start **over
5 and at most 10 s after the listed end**, past the loud clicks most
likely to hide others. If the only disturbance were a scoring error
confined to the series and those margins, neither window used for the
late comparison would change. A short response could end before either
window. [T-2874](../../theories/failed/slow-cue-forecast.md) and
[T-3105](../../theories/failed/slow-click-activity-clustering.md)
asked what the series itself predicts. Here we ask how activity compares
with a different placement of the entire series.

* **Data.** University of New Hampshire and JASCO Applied Sciences (2025),
  *AEON Raw Passive Acoustic Data*, [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12),
  [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), Northeast Channel.
  @yesetsissenov identified the archive for this project. We used
  @abarsegov's [nine T-2038 tables](https://github.com/DenisSergeevitch/whales2human/tree/5de692c7a38cd3bc88d0163753409a0d8117b2a2/experiments/slow-listeners)
  of recordings, bouts and directions. The archive names no licence.
  No sound was reopened or redistributed. Only derived counts are added.
* **Whose clicks?** The [detector](../slow-listeners/slow.py) groups at
  least five slow clicks. For the other directions it uses detections
  more than 15° from the listed slow callers, then requires 30 clicks
  and 20 intervals between 0.25 and 1.6 s in a sector over the file.
  Two detections in a five-second bin count as active. A direction can
  change occupants, combine whales or include reflections. No direct
  path, received level, individual listener or act of listening is known.
* **When?** One marked series per file. Move both ends by 200–260 s in
  the main set, retaining duration and phase within the five-second bin.
  Each placement has a minute of history ending at least 5 s before
  onset. Even the later history starts over 95 s after the earlier
  ending. Keep the earliest paired file per UTC date and swap all its
  directions together. The [exact rules](plan.md#which-starts-can-trade-places)
  use no activity score to choose between dates or placements. The
  direction list, eligibility and end depend on later observations.
  This comparison is available only in retrospect.

Of 6,349 main files, 615 had a listed series. Excluding 97 with several
series and 57 without a listener leaves 461. At 162 one edge intervened,
86 more had no permitted partner and 83 qualified after another file
on the same day. The 130 retained files were each 533 s long. No file
was joined to another. The nearest listed file was at least 667 s away
from an edge. Only 43 had entries at all of ±20 and ±40 minutes. Missing
entries cannot establish quiet. The [output](results.txt) includes
every retained date, all exclusion counts and the separate diagnostic.

## Main comparison

Actual minus paired, in percentage points of active five-second bins.
Each denominator applies to both counts. The 2022 table contributes
6 May–30 November 2022 and the 2024–25 table 16 May–11 December 2024.

| Sample | Dates | Directions | Actual | Paired | Bins each | Change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 130 | 318 | 466 | 447 | 1,908 | +1.00 |
| AMAR511 | 79 | 193 | 289 | 298 | 1,158 | −0.78 |
| AMAR370 | 51 | 125 | 177 | 149 | 750 | +3.73 |
| Comparison earlier | 67 | 148 | 247 | 207 | 888 | +4.50 |
| Comparison later | 63 | 170 | 219 | 240 | 1,020 | −2.06 |
| Series 18.35–60 s | 108 | 252 | 358 | 363 | 1,512 | −0.33 |
| Series over 60 to 98.06 s | 22 | 66 | 108 | 84 | 396 | +6.06 |
| No other marked file within 45 minutes | 92 | 215 | 311 | 309 | 1,290 | +0.16 |
| Count thresholds met before either protected interval | 26 | 32 | 64 | 74 | 192 | −5.21 |

Activity was lower on 48 dates, equal on 26 and higher on 56. On
11 August 2022 it was 4 versus 13 of 30. On 16 August 2024 it was
12 versus 0 of 30. Giving each date equal weight yields +0.05 points.
The middle 95% of 9,999 whole-week resamples spans −2.64 to +4.44
points. Omitting each of 47 weeks in turn gives +0.43 to +2.08 points.
Resampling describes week variation and cannot correct selection.

**A rival explanation is a changing hunt.** Even with no effect,
the caller might start more often in a quiet or busy stretch. Following
[T-4582](../../tools/onset-state.md), let m and s be the fraction active
over the prior minute and its final 15 s. We allow either placement
odds up to exp(0.60 |Δm| + 0.41 |Δs|), conditional on these pairs and
even after earlier dates' assignments. These are sensitivity scales
from separate fits. They do not cover every trend or shared state.
The [one-sided calculation](plan.md#quantity-timing-rivals-and-decision)
gives each date's lower activity the largest allowed probability
and convolves the counts exactly after rounding that probability up.

The upper tail for a drop was **.91323**, against a required ≤.025.
With fair swaps it was .70720 and with both coefficients doubled
.98445. The change from first to last 15 s of history showed no
qualifying lead drop (+19 on a scale of 954, upper tail .95471).
Support and the lead check passed. The tail, agreement of both
seasons, week omissions and earlier-comparison check all failed.
The opposite signs by order warrant caution even when swapping
the two placements is geometrically possible.

## What the timing protects

Erasing all activity from the actual protected interval or filling
every bin there left both histories and late counts unchanged on
every selected date. The prompt comparison over three bins after
the onset bin would instead go from 227 versus 228 of 954 (−0.10
points) to −23.90 or +76.10 points. These are extreme edits to
the exported bins. [T-2827](../../theories/current/slow-click-beat.md)
and [T-4442](../../theories/current/slow-inserts.md) document actual
detection problems. Here there is no bound on masking outside
the interval, persistent reactions entering later histories, or
reselection of directions in the original sound.

Only 32 directions already had 30 clicks and seven positive
ten-second pace bins before the earlier protected interval.
Those bins certify ≥21 intervals at a fixed bearing
([T-4394](../pace-certificates/README.md)). The [selection study](../slow-silence-selection/README.md)
shows why that distinction matters. One still cannot know which
bearings a detector using only the past would have retained.

## AMAR700 diagnostic

The reused 2023 table contributed 54 dates from 22 May to 3 December
2023, 23 weeks and 131 directions. This season was kept separate
throughout. The direction-weighted difference was **−1.27 points**
(215 versus 225 of 786), with a week range of −5.44 to +3.39.
Deleting one week at a time gave −1.98 to −0.14. Equal date weights
reversed the sign to +1.44. Earlier comparisons contributed 151
versus 161 of 600, later ones 64 versus 64 of 186. Fair, planned and
doubled upper tails were .35073, .57132 and .76474. The lead tail
was .82694. The diagnostic supplies no independent confirmation.

## What could this study detect?

The [planned trials](plan.md#masking-and-what-could-this-study-detect)
reassigned the series once per date and erased all six late bins
independently per selected direction. All original observations stayed
in the backgrounds for both possible assignments. No detector was
rerun. Three choices of timing used equal odds or log odds
±(0.60 Δm + 0.41 Δs) for the earlier slot, with earlier minus later
histories. Each cell gives full-rule detections per 2,000 trials.

| Assignment | 0% chance of erasure | 10% | 20% |
| --- | ---: | ---: | ---: |
| Equal | 6 | 94 | 649 |
| Positive tilt | 3 | 82 | 591 |
| Negative tilt | 4 | 118 | 726 |

All false alarm counts met the planned ≤4% limit. All three 10%
cells fell far short of 80% detection. Even at 20% the best was
36.3%. [Tail alone and Monte Carlo intervals](power.txt).
These frequencies apply to fixed recorded backgrounds, independent
erasures and a fixed list of detections. They cannot bound the share
of whales responding. The [supplement](power.md) separates limited
precision from an order imbalance that would persist under repetition.

## Replay

From the repository root with CPython 3.12 and NumPy 2.3.5, run

```sh
cd experiments/after-bout
python3 -IB score.py
python3 -IB stress.py
python3 -IB limits.py
python3 -IBS audit.py
python3 -IB recheck.py
```

The outputs in order are [counts](results.txt), [trials](power.txt),
[limits](limits.txt), [second calculation](audit.txt) and
[repeated trials](recheck.txt). [tables.py](tables.py) checks all
nine SHA-256 digests against the pinned Git files, allowing checkout
line endings. If the adjacent tables have changed, pass each script
the absolute path to a repository containing the pinned Git objects
as its sole argument. This mode needs Git with `--no-lazy-fetch`.
Neither mode downloads data or requires manual decisions.

The [second implementation](audit.py) forms disjoint intervals in
seconds, computes probabilities with decimal exponentials and counts
signed sums. It independently recovers both sets of totals, all
reported tail probabilities to 12 decimal places and the sensitivity
thresholds. [recheck.py](recheck.py) starts with every sign favourable
and counts missed weights up to the observed budget using bounded
integer arithmetic. Its nine pairs of trial counts agree with
[stress.py](stress.py).
