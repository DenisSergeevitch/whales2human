# Does quickening sonar predict quieter movement on the other tag?

[T-1367](https://github.com/DenisSergeevitch/whales2human/pull/1367) ·
@SergeyRolich with Codex · 2026-12-22 · exploratory T01 ·
[Plan and corrections](../../experiments/received-run-plan.md) ·
[Replay](../../experiments/README.md#t-1367-shared-sonar)

**Retire the forecast averaged over the two possible listeners.**
After five quickening clicks, reducing predicted movement by 20%
hurt on both tags 36 times, helped on both 22 times and gave
opposite results 20 times. Mean absolute error rose from 0.35726
to 0.36397 log units. The listener-specific prediction remains
unresolved. Choosing the better direction after seeing each
outcome could save 0.04122, above the planned 0.02 threshold.

A whale listening for a companion's search clicks might reduce its
movement. [Earlier work](acceleration.md) tested *increased* movement
after fast social calls. Here we use runs of regular clicks found
on both tags. [Sonar onset](sonar-on.md) showed why counting the two
lists as independent callers can be misleading. The rhythm at a
shared stretch's edge might identify the source in some recordings
([#1338](https://github.com/DenisSergeevitch/whales2human/pull/1338)).
Our preliminary scan seldom found one clear continuing rhythm and
one break. We retain both assignments throughout.

## What the two recorders support

No fresh accessible pair with independently verified direct paths
and synchronized motion was located. See the [Gulf recording lead](../../experiments/buzz-history/availability.md).
Use [Marques and the field teams' S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
click times and depths and [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
10 Hz acceleration and pressure from the Dominica Sperm Whale
Project. Reuse the eight tags from [paired swing](paired-swing.md).
These four dates overlap [pace transfer](pace-transfer.md) and
[#1361](https://github.com/DenisSergeevitch/whales2human/pull/1361).
Keep all views on a date together, including other tags, clips and
reannotations. No uncertain dates, fitting or holdout. FORK and
TBB each recur across dates as noted in [sonar onset](sonar-on.md).

| Date | X/Y | Add to Y (s) | Matches / unique | Unique at −60 / +60 s | Kept / quickening | History | Updated |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119a/b | 1870.17 | 480 / 480 | 3 / 7 | 35 / 23 | .30639 | .31751 |
| 2015-03-19 | 078a/c | 2466.84 | 3 / 3 | 0 / 3 | 3 / 2 | .39528 | .36168 |
| 2015-03-31 | 090a/b | 1449.72 | 455 / 451 | 0 / 0 | 32 / 23 | .32604 | .37563 |
| 2015-04-01 | 091a/b | 2011.47 | 534 / 525 | 0 / 1 | 43 / 30 | .41419 | .44981 |

Apply the [#775 offsets](../../experiments/pace_transfer.py) from
#429. These were estimated retrospectively using shared recordings.
Require five consecutive entries per tag with each gap 0.25–1.5 s,
starts within 3 s and range of five signed delays at most 2 ms.
Remove all 13 nonunique links. The clock-shift counts are diagnostics
for accidental matches, with overlapping windows. They cannot
establish direct arrival independently of the fitted alignment.
The only improving date has as many matches at +60 s. No waveform
test of clipping, missed peaks, echoes, clock drift or travel time
is available here. A third source could reach both tags. Neither
hearing nor a response to another identified whale is established.

## Forecast

If the last two gaps sum to less than the first two on X, lower the
prediction on the possible recipient B. Both tags agree on this flag
for all 113 retained sequences, partly by construction. Issue four
seconds after local click five, flooring to 10 Hz. For five seconds,
compute the root mean square of the lengths of 50 successive changes
in the three-axis tag acceleration vector. Add 0.000001 and take
the natural log. This measure includes tag motion and rotation.
It cannot establish gliding or the noise a whale hears.

Predict the next five seconds by the mean of the last two five-second
values on B, adding ln(0.8) when flagged. Require continuous finite
pressure and acceleration on both tags from 16 s before the first
mark through issue. Stop 30 s before #436 release flags and assume
attachment elsewhere. Slips remain possible. Keep first eligible
issues at least ten seconds apart on both tags. Of 1,459 unique
windows, thin 1,346 and lose none for history or follow-up in either
class. Score 113 sequences (565 marks per tag), 78 flagged, 35
unchanged. Average absolute errors across the two assignments, then
within date. Average the last two dates together to guard against
continuity across midnight and give each of three groups one vote.

## What could overturn the result?

- Rotating flags one retained case forward within date scored .39154.
  Ending the target one second before click one instead raised error
  from .32391 to .38337. Earlier activity, shared dive phase and prey
  movement remain plausible. Removing one group changes savings from
  −.02686 to +.01124 across deletions, always below .02. Without the
  March 31–April 1 group the saving is +.01124. Three groups cannot
  support precise population uncertainty.
- On 119a/b, first row IDs 2167304 and 2201952, movement rose on
  both relative to history. Lowering either forecast cost .22314.
  At 2167400 and 2202048 it saved .22314 on both.
- Hindsight savings range from −.05464 to +.04122 if each pair can
  switch source freely. Requiring a single choice per stretch (break
  after over 60 s between X issues, 13 stretches) caps savings at
  .02491. One choice per date caps them at .01974. Omitting the
  three questionable March 19 matches reduces even the free maximum
  to .01371. These bounds assume one of the two wearers made the
  clicks. They are descriptive and cannot identify that wearer.
- Restricting first residuals to ±0.1 s leaves 33, 0, 32 and 43 cases.
  Error rises .34106 → .36216 over the surviving groups. The best
  per-stretch saving is −.00530. Moving both sensor clocks −1 or
  +1 s changes 16 or 21 of 226 individual win indicators and gives
  .35364 → .36115 or .37893 → .39707. The clock perturbations are
  sensitivities, outside the nominal forecast.

## Corrections and verification

The [first implementation](https://github.com/SergeyRolich/whales2human/commit/c4a88b5e0)
gave .36229 → .36852, rotated .39856, best saving .04895.
Its backward baseline included the target (.17887 → .25608,
invalid). Move history five seconds earlier for that control.
Following [the April clock correction](../current/coda-clock.md),
subtract 11.23 s from all retained 091a search times for sensor
lookup only. All are after the skip. The 113 pairs remain unchanged.

An initial depth diagnostic compared different clicks. Matching
click five to its own pressure sample changed no forecast. Median
absolute discrepancies in metres for X/Y in table order were
.133/.165, 1.341/.398, .024/.029 and 11.777/.061. The large
091a mismatch is consistent with the known problem of depths
attached to uncorrected times. Retain both readings above. These
depths cannot independently certify the motion clock.

Codex wrote the analysis and a second implementation that rebuilt
all links from time differences and all errors from Euclidean
distances. The latter recovered all 113 decisions. On two links
the ±3 s search could in principle extend beyond issue. Cutting
competitors at the earlier issue on the fitted clock changed zero
decisions. Truncating later sensor samples also left predictions
unchanged. This checks calculation on reused data.

Next use new independent pairs with common clock calibration,
source assignment from on-animal signals and verified direct pulses
at B. Compare matched dive phases with similar preceding movement.
