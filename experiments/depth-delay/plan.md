# Can earlier depths improve a prediction of the next arrival difference?

T-1514 follow-up by @ivanbaluta, 28 December 2026.
Exploratory. Frozen before linking pressure to the matched starts.

## Why this test

On the same two whales, [#4401](https://github.com/DenisSergeevitch/whales2human/pull/4401)
found no links in the first three hours and 42 later links in nine
occupied hours. Even in hindsight one line aligned at most 32 and two
parallel lines 35 within 100 ms. Gaps in depth at the two arrivals
exceeded 45 m on 27 pairs and 180 m on 16. [T-1349](../../theories/failed/range-and-step.md)
estimated range from sound before comparing movements. Here we go
the other way. If a changing vertical gap explains enough of the
path change, recent pressure readings should beat both a fixed
range and older readings on later hours. Horizontal movement,
clock errors, a third source or echoes could defeat the prediction.

The target is the **absolute** difference of the first two arrival
times after a stated clock adjustment, one first mark per list.
Predict neither the sign nor the exact source. Pairing is offline
and needs complete rhythms. Given a B start as a query, can depths
from before either arrival predict the magnitude? This cannot test
hearing, a response or identification of the speaker.

## Same date, two products

One 3S-2019-OPS deployment off Norway, 29-30 August 2019, sw19_241a
(A) and sw19_241b (B). Bind all views across midnight as one spent
encounter. Keep files outside the checkout. No separate data license
identified. Use [the two pinned inputs](../pressure-time.sha256).

- Tiago A. Marques and the original field and annotation teams,
  [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  supplement f35af43. Read only tag and sss in clall.txt. No depth
  from the click rows. Use exact decimal seconds, ascending stable
  order. Require 168025 and 91942 marks.
- Wensveen et al. and the 3S team, [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
  Supplementary_data.Rdata at 0a36e4c7. Use only mtab ind, datetime
  and depth_first (m). These products may share sensor processing.
  Before the plan we checked hashes and table coverage. Expect 1406
  and 1254 finite readings on 60 s grids, staggered by 25 s.
- [S164F](../../SOURCES.md#s164f-double-deployments), Kvadsheim,
  Lam and the cruise team, Table 3.8 via [T-505](../../theories/current/pressure-time.md).
  The field starts are 08:32:44 and 09:43:14 UTC on 29 August. Use
  T-505's +1.40 s on both origins. This is a pressure convention.
  The click estimate of the relative offset differs by 110 ms.
- [Known faults](../../tools/known-faults.md) include partial
  duplication on 243a, uneven buzz coverage on 241b and exposure
  to sonar on both tags. Exclude other tags and rapid trains. Use
  no behavioral fields or exposure labels. Removing exposed tags
  leaves no test. Missing links imply no absence of sound.

## Temporal split

Use [#4401's matching rules](https://github.com/ivanbaluta/whales2human/blob/f78b52418eaa57b648c8e4a176e7cc7e7d7c7a4c/experiments/two-whale-clock/plan.md)
with a **new** calibration boundary. The known occupied hours after
the old cutoff were 2, 4, 5, 7, 8, 12, 13, 14 and 18. Train through
hour 5 to cover the first three occupied hours, leaving six for
testing. The split uses those counts. No claim of a fresh holdout.

1. Add 4230 s to B for boundaries. Let q be the later first mark
   plus 60 s plus 10800 s. Let u = q + 18000 s. Calibration is
   [q + 60 s, u). Test is [u + 60 s, earlier last mark minus 60 s).
   All hours are one-based from q using the first adjusted B time,
   left endpoints included. Do not update after u.
2. From the first mark of full A take consecutive disjoint groups
   of 13, dropping the remainder. B supplies every sliding 13.
   Require all marks inside the same period and all 12 consecutive
   gaps in [0.3, 2] s. Search each period separately. Corresponding
   gaps must agree within 5 ms inclusive, with no start-time screen.
   Each group and window must have exactly one candidate before
   exclusions. Remove both sides of every overlap in B indices among
   unique links. Repeat reversing the order of A gaps as a decoy.
   Check that dropping marks from u onward preserves calibration links.
3. For a link let x be the raw B start and a the raw A start.
   The pressure cutoff T is x + 4230 - 10 seconds on A's scale.
   Verify T strictly precedes both starts on the coarse scale.
   Report any violations and exclude them from every method.
   No A start time or actual lag enters the pressure lookup.
4. Convert minute times to seconds since midnight UTC 29 August,
   rounding to 0.1 s, then subtract 30765.4 s to use A's scale.
   For each tag take the last reading **strictly before T**, no more
   than 60 s old. At the earlier of these times use that tag's
   depth and interpolate the other tag linearly between adjacent
   readings bracketing that time (exact hit if available). Both
   endpoints must precede T and be exactly 60 s apart if distinct.
   Use the absolute vertical difference g. Repeat at T minus 600 s
   for an old-depth control. Require both lookups or abstain on
   all methods. Check by truncation and adding a reading exactly
   at cutoff. No filling gaps, extrapolation or use of future depths.

## Compare three forecasts

The target in seconds is y = abs(a - x - 4230). At c = 1500 m/s
interpret c y as an apparent range only under direct arrival from
one wearer, negligible local path and the stated timing convention.
No horizontal positions or true clock are observed.

Use one fitted length per method. For each calibration pair compute

- fixed distance R = c y,
- recent horizontal distance H = sqrt(max(0, R² - g²)),
- old horizontal distance by the same rule with the older gap.

Count negative radicands before clipping. They warn about conflicting
geometry or timing. Never remove them. For each method take the
median within each calibration hour, then the median of those
medians. Average central values for even n. Predict R/c for the
fixed rule. For each other rule predict sqrt(H² + g²)/c using its
own frozen length and its corresponding test gap. No late fitting,
clock optimization or selection of emitter signs.

Score absolute error in ms. Primary score is the mean of the
within-hour mean errors, giving occupied test hours equal weight.
Also show hourly scores and pooled median, maximum with test rank
in B order (first on ties), counts within 100 ms inclusive, and
paired wins/losses/ties of recent versus fixed and old. Give
eligibility and abstention counts. Use binary64 for geometry and
scores and full precision for decisions.

Require three calibration hours, four test hours, ten usable links
in each period and at least ten times as many usable links as
reversed matches (floor one) per period. Otherwise inconclusive.
Require recent depths to cut the primary error by at least 10 ms
(15 m at the working speed, the scale in [#4395](https://github.com/DenisSergeevitch/whales2human/pull/4395))
against **both** comparisons. Require a strict advantage over both
after dropping any occupied calibration hour (refit) or any occupied
test hour (rescore). A miss retires this rule here.

Hold links and pressure times fixed. Refit and score for y =
abs(a - x - 4230 - d - r x), d = -0.110, 0, +0.110 s crossed with
r = -50, 0, +50 ppm (multiply by 0.000001). Check c = 1450 and
1550 separately at nominal timing. Repeat nominal timing with a
2 ms gap tolerance, rematching from scratch. Report these challenges
separately. They cannot rescue a primary miss. Independently recount
the links, pressure alignment, scores and omissions.

Python 3.12, NumPy 2.2.6, pandas 2.3.3, xarray 2025.6.1, rdata 1.1.0.
[Download instructions](../README.md#t-505-norwegian-pressure-time)
and [input digests](../pressure-time.sha256). Run from the root.

```sh
python -I experiments/depth-delay/test_method.py &&
python -I experiments/depth-delay/run.py "$D"
```
