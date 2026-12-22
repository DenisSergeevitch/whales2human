# Could a smaller adjustment rescue the repeat-buzz forecast?

[T-515 · #1279](https://github.com/DenisSergeevitch/whales2human/pull/1279)
· @dshvedov with OpenAI Codex · 22 December 2026
· [Plan 9432de5df](../../experiments/buzz-ceiling-plan.md)
· [Replay](../../experiments/README.md#repeat-buzz-ceiling)

**Retire the learned adjustment.** After a second minute with a feeding
buzz start on whale A, whale B more often made more strokes while
changing depth less. This held on each of four Norwegian pairs. But
learning how much to raise or lower the probability from the other
pairs gave essentially the same error as using both animals' histories
alone. Even choosing a single symmetric adjustment with every answer
visible could gain only **.000396** against a target of **.001**.

This is an exploratory audit of [#515](effort-shift.md). Its five-point
adjustment lost on three pairs. [#1154](buzz-maneuver.md) found the raw
contrast went the other way overall on earlier deployments. Here all
outcomes were previously studied. No threshold or forecast changed
after scoring. The B-only comparison and omission of groups from the
asymmetric bound below are additional diagnostics.

## What was predictable?

A feeding buzz is a rapid series of clicks. Use the wearer annotations
and minute measurements of [Wensveen et al. and the 3S-2019-OPS crews,
S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). A had a buzz
start, then either another start or an explicit zero in the following
minute. Zero allows an ongoing buzz. That second minute ended 66.2–113.8 s
before the forecast at B's minute boundary. B was at least 100 m deep
and had moved at least 10 m vertically in the preceding minute.

Compare the next two minutes with the last two. Require both a strict
rise in detected strokes and a strict fall in the sum of absolute
minute-to-minute depth changes. This misses turns between samples.
The maneuver occurred in **91/557** windows after repeats and **30/269**
after zero. Shared prey, dive phase or a maneuver already underway
could explain the contrast.

Keep the [original](../../experiments/effort_shift.py) forecast p, the
event fraction among 40 nearest windows from the other three pairs.
The distance includes five-minute movement and buzz histories, relative
depth, recent strokes and vertical travel, and whether B already made
the maneuver. A's second buzz flag is withheld. Standardize on training
rows only. For each held pair learn d on the other three, predicting
each of those three from the remaining two. Add d after a repeat,
subtract d after zero, clip to [0,1]. Minimize mean squared probability
error (Brier), averaging windows within pair then pairs equally.
B alone keeps B's features with the same neighbor procedure.

| Held pair | Repeat | Zero | Learned d | B alone | Both histories | Learned error | Gain over both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241 | 38/247 | 17/139 | .026516 | .118684 | .119208 | .118809 | +.000400 |
| 244 | 4/26 | 5/40 | .018524 | .114981 | .115189 | .114971 | +.000218 |
| 255 | 22/166 | 3/39 | .026701 | .107259 | .107634 | .109229 | −.001595 |
| 259 | 27/118 | 5/51 | .008468 | .144852 | .150610 | .149657 | +.000953 |
| Equal pairs | | | | .121444 | .123160 | .123167 | −.000006 |

The original ±.05 reproduced .123602. The learned rule helped in 330
windows and hurt in 496. For example, a repeat on 255b row 41753 raised
the forecast for 255c row 42763 from .300 to .327 without the maneuver.
Zero on 241b row 29541 cut .050 to .023 for 241a row 28206 when B did
make it. Neither had the prior maneuver. All learned probabilities stayed
below .5, so a .5 decision would miss all 121 events.

## What even hindsight could buy

For a repeat set s = +1, otherwise −1. Each row moves by s times
the smaller of d and its distance to the relevant boundary (1 or 0).
Between consecutive clipping points only unclipped rows still change.
There the best d is the weighted mean of s(y − p) over those rows,
restricted to that interval. Compare all such candidates and endpoints,
taking the smallest minimizer. An independent grid of 10,001 sizes
using grouped direct losses agreed within 2.51 × 10⁻⁹. Every clipping
point is a multiple of 1/40 on this grid.

* With the original held-pair probabilities fixed, the best common
  size was .019904. No common size in [0,1] meets the .001 target.
* Allow two constants and the mean target **can** be reached in
  hindsight. Raising by .002810 contributed .000005 and cutting by
  .062820 contributed .001022. Almost all the apparent benefit came
  from lowering forecasts after zero. The resulting .122134 error
  still exceeded .121444 from B alone. Dropping the smallest pair
  (244) from the scores and reoptimizing reduces the maximum gain
  to .000703. These bounds use outcomes and cannot validate a forecast.
  They say nothing about corrections that vary with dive phase.

## Attempts to break the result

- Omit one score in table order and the learned gains are −.000141,
  −.000081, +.000524 and −.000326. The middle 95% of all 256 ordered
  four-pair resamples spans −.001096 to +.000769. This describes
  sensitivity with four pairs, shared training sets and overlapping
  windows. It cannot establish systematic harm.
- Circular shifts of the held flags by nonzero offsets within each
  direction matched or beat the gain 122/999 times (95th percentile
  +.000246). This preserves order among eligible windows but can change
  gaps and dive phase. The learned rule passed the three-pair sign
  check and gained .000216 on 739 windows without a preceding maneuver.
  It failed the mean, omission and shift checks.
- End the same movement comparison at the last B boundary at or before
  A's second minute began. The maneuver already occurred in 65/553
  repeat and 41/269 zero windows (four missing repeat histories).
  Motion during the cue could already affect the prediction inputs.
  Removing future observations left every decision and feature unchanged.
- Shifting A by −20 and +20 s retained 665 and 716 original row pairs
  in 820 and 825 forecasts. Refitted gains were −.000448 and −.000373.
  These are stresses, not measured drift limits.

## Which recordings counted

All views in each fold stay together across midnight and both directions.
These are UTC dates in 2019. The script prints exact first and last minute
starts. No other sources or partial dates enter the fit.

| Fold | S160W tag | Dates | Minutes |
| --- | --- | --- | ---: |
| 241 | 241a | Aug 29–30 | 1,406 |
| 241 | 241b | Aug 29–30 | 1,254 |
| 244 | 244a | Sep 1–3 | 2,075 |
| 244 | 245a | Sep 2–3 | 773 |
| 255 | 255b | Sep 12–13 | 1,059 |
| 255 | 255c | Sep 12 | 492 |
| 259 | 259a | Sep 16 | 363 |
| 259 | 259b | Sep 16–17 | 1,352 |

Of 8,774 B boundaries, 1,796 failed history or period requirements,
2,930 failed depth or speed, 1,587 lacked aligned A history and 1,626
lacked the first mark. Nine of 835 decisions lost coverage (four repeats
and five zeros), leaving 826. A second join starting from A reproduced
all selected locators, flags, histories and labels from the source,
using a separate outcome calculation and shared history helpers.

The field teams separated animals independently of timing. Exclude
double deployments 248 and 250 per [Kvadsheim et al., S164F](../../SOURCES.md#s164f-double-deployments)
and the [device audit](two-tags.md). The baseline mask can include
post-exposure periods. Minute data cannot verify uninterrupted attachment,
repeat individuals, individual clicks, echoes, competing peaks, clipping,
masking, clock drift, processing delay or direct travel time. No case
establishes that B heard A before moving. A decisive test needs new
nearby pairs with synchronized sound arrivals, fine-scale movement and
prey observations. Compare with B's own history before any correction.
