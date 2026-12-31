# What does another click train add when B's depth is hidden?

29 December 2026 · @levdikpavel with OpenAI Codex · exploratory

[One table of forecasts](../../discoveries/neighbour-forecast.md)
found depth information in another whale's ordinary clicks when B's
history was absent, little when its depths were known. On overlapping
Blake Escarpment dates, **does the information survive B's rhythm and
level, and does B's direct elevation angle take some of its place?**
If yes, one source helps estimate another's location even before we
use B's own surface echoes. We predict a shared hunting layer can do
this. A response to a sound is unnecessary.

[Shared depth](../../discoveries/shared-depth.md), [its other sites](../../discoveries/shared-depth-elsewhere.md),
[shared hour](../../discoveries/shared-hour.md), [nearby vs earlier](https://github.com/DenisSergeevitch/whales2human/pull/4486),
[depth updates](../../theories/current/depth-refresh.md) and
[competing neighbours](../../theories/failed/competing-neighbours.md)
motivate the comparison. Same place and reused dates, different
information available to the forecast. This is a measurement experiment.
Even the rhythm model gets track assignments made by an array.

## Split before scoring

[14 pinned files](inputs.sha256) at 273e5f634ca09fb6b9900fbf0cec730cccaa318a.
Use all BLE dates in [T-2986](../../tools/whale-minutes.md) by
@lemonleks, tracking by @abarsegov. University of New Hampshire and
JASCO Applied Sciences with ADEON via NOAA NCEI, [2020](https://doi.org/10.25921/0ysj-0c90).
[SADEON terms](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
apply. The [day table](../whale-minutes/days.py) also credits Martin
and Miksis-Olds [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata).
Only use day kind derived from tracks. No new audio.

All views stay with their UTC file start date. Develop through 2018,
evaluate from 2019. No decision spans the boundary. All dates are
[spent](../../SOURCES.md#which-recordings-overlap), including the T-2069
survey. I read the findings above and worked on earlier forecasts
including #2904, #3245, #3795 and #4415. I counted coverage at one
and two minutes and inspected dates before this plan, no new forecast
scores. Outside BLE, Savannah and Wilmington together gave only six
scores at one minute. Use BLE only. No reserved batch.

| Recorder | Day span | Issued | Next depth | Current depth absent among scores |
| --- | --- | ---: | ---: | ---: |
| BLE2017-501 | 20171202–20180604 | 35 | 21 | 4 |
| BLE2018-508 | 20180614–20181029 | 1552 | 813 | 85 |
| BLE2018-384 | 20181107–20191111 | 2041 | 1143 | 100 |
| BLE2019-705 | 20191028–20201127 | 1989 | 1223 | 106 |

All dates with decisions follow (YYYYMMDD, inclusive ranges). Join
consecutive issue dates across instruments into blocks, even when
targets are missing. Keep midnight crossings on 5 November 2019,
8 June and 3 July 2020 with the next day. No matching IDs across
files. The two arrays in autumn 2019 may share the same animals.

```text
development
20180206 20180217 20180330–20180401 20180430 20180625
20180710–20180712 20180714 20180909–20180912 20181004 20181006
20181008 20181125–20181126 20181129 20181205 20181213 20181218–20181219
evaluation
20190130 20190208 20190323 20190410–20190411 20190416 20190616–20190617
20190629 20190826 20191003–20191004 20191015–20191016 20191023
20191028–20191102 20191104–20191106 20191111 20200113 20200126
20200415 20200428 20200518 20200601 20200607–20200609
20200615–20200616 20200621 20200625–20200626 20200703–20200704
20200706 20201024
```

## One decision per B per minute

- Four channels per recorder on a single clock, 8 kHz for 501/508,
  16 kHz for 384/705. No offsets or cross-instrument alignment.
  [Echo removal and direction tracking](../whale-minutes/listen.py#L143-L177)
  and [duplicate rejection](../whale-minutes/tables.py#L66-L76)
  reduce copies. IDs are local directions. Mixing, swaps, missing
  direct paths, masking and selection by later sound remain. No bound
  on arrival at B. No listener or species identification.
- Follow the [table screens](../../tools/whale-minutes.md#columns)
  and [known faults](../../tools/known-faults.csv). File fit ≥70,
  omit days marked other. Empty kind allowed. Require steady ≥60 and
  0.5 ≤ uneven <10 for all tracks. Use the same tracking run throughout,
  including corrected verticals for 501, changing tilt for 384 and
  depths as printed with 868 m for 705. No joining positions, old
  range estimates, heading errors, speed, north or onset claims.
- Minutes are zero-based, half-open. Issue at t = 60(m+1) seconds
  after file start for m ≥1 and t+60 ≤ file seconds. All tracks used
  must have [first centre + 150 s ≤ t](../prefix-replay/README.md)
  to allow five 60 s detection windows spaced 30 s apart. This is
  necessary only. Never read the track end or require another detection.
  Last listed minutes can be used both as history and as targets.
- B needs valid minutes m−1 and m. Valid means ≥15 clicks, bearing,
  height, loud and interval all present. Interval is the median of
  ≥5 steady gaps ending in that minute. A companion needs a valid m
  with depth. Use **all** such other tracks at least 15° from B in m.
  For elevations h,j and bearing difference d in degrees, require
  sin h sin j + cos h cos j cos d ≤ cos 15°. Require ≥1 companion.
  Use the unweighted mean of their current depths in metres as A.
- Target y is B's published depth in m+1, in m below surface.
  Require only that number, no later pace or track-length screen.
  Keep all issues including those with missing y. Use B's own depths
  only for checks, never in the four main predictors. Do not select
  on their availability. Erase later rows and plant values at t to
  check that issues and features remain unchanged.

## Four forecasts on identical rows

H uses B's intervals in seconds, counts and loudness above background
in dB, for each of the two minutes separately, the number of eligible
companions and sine and cosine of UTC time of day at t (24 h period,
including seconds). P adds A. E adds B's two direct elevations in
degrees to H. Q adds A to E. No interactions or clipping. Comparing
H to P asks what the other depths add to click history. Comparing
E to Q tests what they still add given B's own vertical direction.

Fit each by ridge regression minimizing weighted mean squared error
plus λ times the sum of squared slopes. Unpenalized intercept. Standardize
each feature on the fit rows by its weighted population mean and SD,
using zero if constant. Fit and score on observed y only. Give equal
weight to recordings (recorder, file) and equal weight within each.
Use only development rows for fitting. Choose λ from .01, .1, 1
by smallest sum of H and E held-out MSEs on development, each scored
recording predicted once with its entire date block omitted. Break
ties toward larger λ. Publish that choice and the development scores
before evaluating once with all development rows for fitting.

## What could this study detect?

The main quantity is S = (MSE_H − MSE_P)/MSE_H. A 5% saving removes
one twentieth of squared error, about a quarter of the no-history
gain in T-2331. With 2,085 measurable outcomes on 35 evaluation dates
we can examine a partial-information forecast. We do not test for an
absent response, reserve new encounters or seek a listener progress
check. Shared prey, time of day or common measurement error can produce
a real forecast. Repeated animals may span blocks.

Require S ≥.05, a positive lower bootstrap endpoint, positive S under
each single scored block deletion, a positive A coefficient in P
and smaller MSE than the other-day control on matched opportunities
to call this a predictive lead. Retire this addition if S ≤0, otherwise
inconclusive when any guard fails. Only for a lead test the second
prediction: the saving shrinks when elevation is known. Require
T = S − (MSE_E − MSE_Q)/MSE_H positive with a positive lower endpoint.
The common denominator compares metres squared saved. Also show the
gain relative to E. Take 20,000 draws of as many scored blocks as
observed, with replacement in chronological order using CPython 3.10
Random(2331).choices, pooling whole recordings at each draw without
refitting. Middle 95%, indices 499 and 19499 in sorted draws.
The uncertainty is conditional on the fitted rules.

For the other-day control replace A in P by each other issued A
on the same recorder at least seven UTC start dates away in absolute
difference, within the evaluation split. Average squared losses over
donor rows, then as above. Exclude cases without donors from this
comparison only. This breaks particular times and identities but also
the day's prey conditions. It is not a test of direct interaction.

## Stress tests

Use the same fitted rules. Show S by recorder, block, equal rows and
equal blocks (recordings equal inside each block), on sperm-labelled
days, B loud ≥20 dB at m, and omitting October and November 2019.
Show S and the elevation comparison where B lacks depth in m and
where it has no depth through m in that file. Where B has a depth in
m, compare simply repeating that depth. Score the same predictions
at m+2 when that full minute has a depth. Report issues without y
by whether A is above or below 500 m (500 goes with deeper), and give
the largest help and harm. Inspect each date block and dominant blocks.
A second calculation must recover nominations and the primary score.

From the root use `python3 -I experiments/depth-from-clicks/score.py develop`
and, after locking λ, `python3 -I experiments/depth-from-clicks/score.py evaluate --rows FILE`
with a new path outside the checkout for every decision and miss.
