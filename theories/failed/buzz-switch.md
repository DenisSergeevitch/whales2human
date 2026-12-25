# T-578 · Two sources, one missing comparison

21 December 2026 · @weals-theater with OpenAI Codex ·
[#578](https://github.com/DenisSergeevitch/whales2human/pull/578) ·
[Plan](../../experiments/buzz-switch-plan.md) ·
[Replay](../../experiments/README.md#two-donors-and-a-third-whale)

**No marked start followed any of 20 changes or 20 matched repeat
uses in Norway. The comparison is inconclusive.** Eleven changes
had B at 5.4 m or shallower. No change occurred with B deep and
staying there. Retire only the fixed +.10 forecast under the
[original plan](../../experiments/buzz-switch-plan.md). These data
cannot rule out a behavioral difference.

## Same number of marked slots

Following [#199](trio-choice.md) and [#372](trio-effort.md), hold
the third wearer B fixed. At the start of a minute on B after
three minutes without a marked onset, look back at two successive
slots on each of the other two wearers. Their last complete minutes
must end in (t−120 s, t−60 s]. The plan stated only the upper
endpoint. The code also required the latest scheduled bin, so a
stopped recorder could not supply a stale mark. This is a previously
undocumented implementation limit. Require exactly one marked source
per slot. Does a change predict a start on B in the next 60 s?

For each change take the repeat on the same B minimizing the sum
of absolute differences in depth, three-minute rise and time divided
by 100 m, 50 m and 30 min respectively. Earlier repeat wins ties.
The comparison can use a later repeat. Neither forecast uses future
readings. The reference gives .10 in the shallow or rising state
(depth <100 m or a rise ≥50 m over three minutes) and .25 otherwise. These are fixed test values. Compare adding
.10 on changed sources with adding it on repeated sources, scoring
both members of each match by mean squared probability error.
Lower is better.

| Deployment | Change | All repeats | Matched repeats | Distinct repeats used | Reference | Add on change | Add on repeat |
|---|---:|---:|---:|---:|---:|---:|---:|
| 199, 18 July 2005 | 0/17 | 12/267 | 0/17 | 10 | .014632 | .029632 | .032279 |
| 255, 12 Sep 2019 | 0/3 | 3/85 | 0/3 | 3 | .010000 | .025000 | .025000 |

## A repeat can be a poor comparison

Our [follow-up](../../experiments/buzz-switch-support.md) kept
the same scores. Of 12 marked repeats on 199, nine came from
the 57 opportunities in the .25 state, where we never saw a
change. In the .10 state the repeats gave 3/210 on 199 and 1/53
on 255. On 255 there were also 0/8 in the .25 state and 2/24 on
255d, omitted from pressure comparisons after sensor failure.
All three 2019 changes involve 255d as a donor. The reliability
of its microphone cannot be inferred from pressure.

- On 199c the closest repeat for R row 3995 was 4192. The gaps
  were 576 m of depth, 363 m of rise and 197 minutes. Even the
  closest available match need not represent the same dive phase.
- Rows 1777 and 1778 on 199a share donor row 3247 on 199b and
  both match repeat 1776. Eligibility of 1778 requires an unmarked
  1777. Seventeen changes form eleven runs. Treating the 17 as
  independent trials would overstate the evidence.
- Donor grids differ. Six changes on 199 have overlapping marked
  bins and uncertain order. Removing those leaves 0/11 vs 0/11.
  Requiring the same final donor for the matched repeat also
  leaves both Norwegian contrasts zero. None of the recipient
  deletions gives a positive Norwegian contrast.

Cyclically move B outcomes forward in index by the same offset
within each recipient's eligible sequence, holding matches fixed.
Include zero and stop before the largest sequence length. As many
or more marks on changes relative to matched repeats occurred in
102/133, 34/35 and 5/8 alignments. These are timing checks on
compressed, unequal sequences. They do not estimate a population
probability.

### What did the zero counts rule out?

[@siriusfreak's Norwegian recount](https://github.com/DenisSergeevitch/whales2human/pull/578#pullrequestreview-6441545488)
prompted these [post hoc checks](../../experiments/buzz-switch-review.md).
The original losses still stand. The shallow or rising state accounts
for 2,507/3,943 covered B decisions with four valid depths before
requiring three unmarked minutes, 1,986/2,693 after that requirement,
263/328 eligible repeats with usable pressure and 20/20 changes.
Of the changes, nine had B at ≤5 m and eleven at ≤10 m. B had
2/1,095 marks in covered minutes at ≤10 m and 0/173 in eligible
histories at those depths. Coverage selects for a very low event
rate. These pooled counts summarize the sample only.

The review reported 2/1,128 and 0/184. Counting numerical readings
from pressure-failed 255d would add exactly 33 and 11 observations
with zero marks. We keep it out of both pressure denominators.
It remains in the raw acoustic counts, including 24 repeats.

- Reject a match across forecast states or with an absolute gap
  above 100 m in depth, 50 m in rise or 60 minutes in time. Six
  matches fail, all on 199c. Four exceed the depth limit, five
  the rise limit, four the time limit and three cross states.
  Rows 3951, 3995 and 4003 all used .25-state repeat 4192.
  Row 3957 used 4315, 358 minutes away. Filtering or finding
  the nearest match under these restrictions gives identical pairs.
  On 199, 11 pairs use seven distinct controls. On 255 all three
  remain. Both groups have zero events on both sides. Reference
  Brier is .010, adding to either side gives .025.
- The original rotation tails include 57 ties out of 133 on 199
  and 33 out of 35 on 255. Only 45 and one respectively strictly
  exceed the observed contrast. This check has little resolution.
- For scale only, suppose 20 independent trials at one common rate.
  Zero events has probability .736 at the observed .10-state repeat
  rate 4/263, or .122 at the frozen .10. The one-sided 95% exact
  upper rate for zero events would be .139. In that illustration a
  ten-point increase from 4/263 remains compatible with zero.
  The frozen reference already exceeds that observed repeat rate.
  Moving from .10 to .20 changes loss on each change by .03−.20y.
  Strict improvement needs at least four marks. Even at 4/263 + .10
  that happens only 19.2% of the time (21.8% ties).
- A separate one-sided Fisher test at .05 with independent arms
  at .015 and .115 rejects in 5.76% of samples with 20 per arm,
  78.78% with 80. These examples explain low sensitivity. The
  overlapping histories, reused matches and two deployments do
  **not** support independent-trial confidence bounds or a power
  estimate for the actual design. A separate reconstruction from
  raw tables checked timing, matching and ties. Integer enumeration
  confirmed the hypothetical probabilities.

## Gulf measurement sensitivity only, symbol identity unverified

| Plot | Change | All repeats | Matched repeats | Distinct repeats used | Reference | Add on change | Add on repeat |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gulf symbols, 11 Sep 2002 | 4/12 | 3/9 | 5/12 | 6 | .259688 | .251354 | .244271 |

In [SWSS Figure 5.7.6](../../SOURCES.md#s174g-gulf-trio), three
tagged animals share a plot. Its triangle symbols have no explicit
key. Use [#174](gulf-ascent.md) visible marks throughout the
experiment, including disturbance. No visible mark cannot establish
silence. Updating repeats gave a larger improvement than updating
changes. Omitting the top recipient gives 3/7 against 0/7, omitting
the middle gives 1/7 against 5/7. At the stricter 36 of 37 outline
pixels, 4/10 vs 9/10 uses just four distinct repeats. Moving one
panel's symbols by one column (about 20 s) in either direction
leaves no positive contrast in six runs. Five lose even to the
reference. No waveform, timing across figures or biological
replication is assumed.

## What was available?

The full [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) archives
contain 43,875 minutes on 45 tag records. Triple overlap begins on
only two dates. Keep 199 together across midnight, using
[Teloni et al. Table 1](../../SOURCES.md#s95t-norway-deployment-clocks).
On 12 September 254a belongs to a different experiment. Use 255b
once for the double deployment, with c and d per
[Kvadsheim et al.](../../SOURCES.md#s164f-double-deployments),
Tables 3.1, 3.8 and 3.12. Some c/d metadata appear duplicated.
Use the released time series. Proximity and sound reception
are unknown. Missing marks are excluded. Baseline masks are
retrospective. Ongoing feeding can cross an unmarked boundary.

With B history or coverage, donor timing, donor coverage and other
histories as successive exclusions, the losses are 1248/440/0/1138
on 199, 904/553/33/233 on 255 and 383/56/0/425 in the Gulf.
The Norwegian timing losses split into 236 too early and 204
too late on 199 and 28 too early and 525 too late on 255.
The late boundary alone does not explain the full timing totals.
All 32 changes found a repeat. Codex designed and ran the study.
A separate implementation checked 393 eligible histories, all 32
matches and the scores. The dates were already used for other
questions. New evidence needs several synchronized trios with
ordered marks, similar dive phases, exposure histories and known
distances, especially while B remains deep.
