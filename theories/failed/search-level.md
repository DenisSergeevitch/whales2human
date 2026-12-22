# T-316 · Does a quieter opening on A predict one on B?

**Retire the 10 percentage point increase.** On July 5 the cue
improved a level forecast slightly. It lost on July 1. Requiring
at least six detections and at most five per second in the target
train turned both comparisons into losses. Across **all eleven
other tags**, low measured opening levels were also disproportionately
common in trains failing that check.

[Plan, checks and amendments](../../experiments/search-level-plan.md)
· [Replay and per-case ledger](../../experiments/README.md#search-level)
· [Owner and investigation](https://github.com/DenisSergeevitch/whales2human/pull/316).
This extends [regular click time](regular-time.md).
[#292](https://github.com/DenisSergeevitch/whales2human/pull/292)
examines feeding and [#299](https://github.com/DenisSergeevitch/whales2human/pull/299)
examines the opening interval and reports the detection count concern.
Here the outcome is the first click's measured pressure.

## What counts as a soft opening?

Isojunno and colleagues' [S299R](../../SOURCES.md#s299r-regular-search-trains)
provides the zero-to-peak level of the first detected click of
each audited regular search train (RC), measured off axis by a
tag. Levels of 187.9 dB or more are right-censored in their analysis.
Cap them at 187.9 before computing medians. A click at least 3 dB
below the median of the tag's five preceding qualifying openings
counts as soft. A soft target is itself below the cap. A censored
reference can hide a true difference. On 182b alone 262 of 334
distinct positive-duration rows are at or above the cap.

Use both directions within each of two known simultaneous pairs in
the [3S report](../../SOURCES.md#s101t-paired-tag-times), July 1
(182a,b) and July 5 (186a,b), 2017, keeping each overnight deployment
together. The two tag wearers supply the assignments. Focal marks
the experimental designation. No acoustic localization or proof
of direct arrival. Tag aspect, noise, shared changes in search
range, depth, prey or exposure could all contribute. The paper
describes detection and manual review. Its quality screens address
unreliable detections including possible other sources. Neither
the level nor its change identifies the level received by another
whale. No unmarked period is coded as silence.

Use [recording origins from #101](../../SOURCES.md#s101c-clock-comparison)
and verify against every RC timestamp to the stored whole second.
Times are integer milliseconds. Remove 43 empty records among 2,236
RC rows on these tags. Collapse 11 duplicated start-duration pairs,
differing only in row key or nextLabel. No remaining RC spans overlap
on the same device. Of 2,182 distinct records, 456 are outside
the paired clock bounds, 119 more lack a target level, 373 lack
six recent qualifying records on each side and 422 have stale
history. Retain 812 observations. These dates have been used in
other studies. No fitted coefficients or independent pair replication.

## The paired forecast

Issue five seconds before a marked target start, conditional on its
later annotation. This is a retrospective alignment. Apart from
locating the target, no feature of that train enters the prediction.
Use the last six qualifying completed trains on each tag starting in
the prior 30 minutes and within joint coverage. Require measured
levels, starting depth and pitch, rms1_25, more than five detections
and rate ≤5 Hz. The latest qualifying train on each tag must have
ended 5–180 s before issue. Thus at least 10 s separate the cue's
end and target start, without a guarantee of receipt.

History uses the fraction of B's six measured levels below or at
the soft threshold for its next train, adding one success and one
failure. Context averages that smoothed estimate with the analogous
estimate for the three histories closest to B's most recent one in
depth, pitch, noise and BP exposure status. The plan specifies the
distances. If A's latest opening was soft relative to its own five
predecessors, raise Context by .10. Compare mean Brier error, lower
is better. The global increase applies .10 regardless of A.

| Date | Targets | Soft A / B / both | History | Context | Add on A | Subtract on A | Global increase |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| July 1 | 285 | 32 / 83 / 9 | .202741 | .197010 | .197229 | .199036 | .202063 |
| July 5 | 527 | 152 / 208 / 65 | .245464 | .243505 | .241641 | .251138 | .243349 |

Neither date cleared the planned .002 gain over every rival. Of
999 within-direction cue rotations, 317 and 136 matched or beat
the gain, respectively. Omitting each half-hour block in turn gave
gains over Context from −.001529 to +.000133 on July 1 and +.000630
to +.002614 on July 5. Cases share calls and histories. These are
sensitivity checks, without a population interval from two pairs.

| Subset | July 1 N, Context → cue | July 5 N, Context → cue |
| --- | --- | --- |
| B is tag a | 159, .223422 → .223673 | 208, .221719 → .221166 |
| B is tag b | 126, .163681 → .163859 | 319, .257711 → .254992 |
| First use of each A | 164, .135573 → .138225 | 307, .241171 → .239656 |
| B not already soft | 229, .185280 → .185378 | 370, .251160 → .248654 |
| Both latest BP | 261, .201608 → .201675 | 425, .239404 → .237669 |
| Target passes count and rate | 241, .147343 → .151389 | 447, .208693 → .214191 |

For B row 58301 and A row 64202, the 107-detection B train
did not open softly. The cue raised .1625 to .2625. On B row
58342 after A row 64272, raising .325 to .425 helped, but there
was just **one** detection on B. These IDs are the table's first
column. A second implementation using GMTtime and fractional
elapsed seconds matched the assignments and scores of all 812.

## Why the target filter matters

The quality of a future train is unknown at issue. The last row
is a sensitivity analysis, not a way to screen live forecasts.
Of 37 cued targets removed by the count and rate limits, **36**
were soft, compared with 38/147 among retained cued targets.
After scoring we also checked the paper's wording of at least five
detections rather than the released code's more than five. July 1
is unchanged. July 5 gains one target and still loses .209065 → .214299.

With or without an A cue, the paired records had 120/124 soft
openings among removed targets and 171/688 among retained ones.
This prompted a separate, fixed check of the other eleven tags,
without pairing. Use the same B rule and omit joint deployment
bounds. Of 5,230 RC rows, 4,182 supplied distinct scored targets.
The script prints every exclusion. **Every tag** had higher soft
fractions among records failing the count/rate threshold.

| Tag | Soft among failed | Soft among passed |
| --- | ---: | ---: |
| 2016 126a | 109/158 | 152/539 |
| 130a | 58/62 | 40/144 |
| 131a | 46/71 | 54/244 |
| 134a | 21/29 | 12/34 |
| 134b | 54/54 | 70/242 |
| 135a | 78/83 | 106/396 |
| 136a | 73/100 | 92/264 |
| 2017 180a | 13/13 | 51/329 |
| 184a | 39/42 | 41/335 |
| 188a | 31/33 | 158/496 |
| 191a | 37/39 | 77/475 |
| All | 559/684 | 853/3,498 |
| 2016 alone | 439/557 | 526/1,863 |

These are eleven other deployments on ten start dates. The two
134 tags do not overlap. The same processing was used throughout.
A weak click might be hard to detect, a weak train might genuinely
be short or the assigned first peak could be spurious. The table
cannot distinguish these explanations. Recheck first clicks with
unclipped waveforms and blind annotations on new simultaneous tags
before attributing any gain to a partner's behaviour.
