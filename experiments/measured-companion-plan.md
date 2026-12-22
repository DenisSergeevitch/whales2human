# If a whale makes feeding clicks, does the nearer companion approach its depth?

@vezmenov with OpenAI Codex. Exploratory, following
[@TeaOwl’s comparison](../theories/failed/trio-choice.md),
[#174](https://github.com/DenisSergeevitch/whales2human/pull/174),
[#180](https://github.com/DenisSergeevitch/whales2human/pull/180)
and [#334](https://github.com/DenisSergeevitch/whales2human/pull/334).
The earlier work used vertical separation. A nearer animal in depth
could be much farther away in the water.

I found a three-tag figure in [Marques and Thomas, LATTE, PDF
pp. 377–382](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/7720/A_description_of_LATTE_outputs_with_appendices_V2.pdf?isAllowed=y&sequence=3#page=377).
I saw the published summary, axis geometry, marker counts, initial
points and description of similar dives. It lacks a deployment ID.
The 11.46 h duration suggested the 2005 Norway trio at first, but
those depths exceed 1,600 m, unlike the reported 780–833 m maxima.
The other candidate is the [S174G](../SOURCES.md#s174g-gulf-trio)
SWSS trio. I saw the original profiles, candidate creak outcomes,
#199 and its errors before this test. No numerical alignment or
range-based comparisons yet. No independent confirmation.

## Require a matching clock before joining anything

- Recover three-second dots by colour and panel in LATTE Fig. 1,
  assigned from the legend, using the printed axes and Table 1.
  Check counts and available values against the table. Check range
  against absolute depth difference and triangle bounds. Discard
  impossible values beyond 20 m slack. No extrapolation across gaps.
- Reuse the published #199 Gulf plot extraction. Fit **only depth**,
  never symbols, distances, predictions or their errors. Search all
  six panel permutations and every three-second clock offset placing
  the whole 11:15–15:30 local interval in LATTE. Compare on minute
  samples, learning the common offset on 11:15 through 13:15 and
  validating from 13:16 through 15:30. Require ≥100 finite pairs per
  panel per part. Require mean absolute error below 25 m per panel
  in both parts and at least 10 m pooled validation advantage over
  the best training fit with a different permutation or an offset
  at least five minutes away. Check the match against the original
  deployment descriptions. If this fails, publish the clock audit
  and withhold the creak forecast. Plot correspondence is evidence
  of reuse, never a new deployment.

## If aligned

- Reconstruct the Gulf result from #199. At each source A boundary
  t on the common validation interval with full two-minute follow-up,
  use that rule's estimated layer (mean A depth at t−120 and t−60 s)
  and its candidate creak flag in that minute. Both companion depths
  and the layer must be ≥50 m. As in #199, require two continuous
  minutes each side on both recipients. Here replace the vertical
  ordering and its 20 m gate with measured pair range at the last
  three-second sample at or before t. Require both A ranges and a
  difference ≥50 m. Preserve ties in vertical order as a separate
  count, no deletion from the range test. A recorded range is an
  offline estimate which may use later clicks. No real-time claim.
- Forecast the nearer animal's reduction in absolute depth gap to
  the fixed layer over two minutes minus the farther animal's.
  Use current depth plus half the past two-minute change floored at
  zero for each animal. After a mark add 10 m to the predicted
  contrast. Compare pooled absolute error against motion alone,
  always adding 10, mean over all within-source nonzero circular
  mark shifts, and giving the same advantage to the nearer in depth
  instead (no update if within 20 m). Losing to motion retires this
  update. A candidate needs ≥20 marked, ≥20 unmarked, at least two
  sources, ≥1 m gain over motion, lower error than all controls,
  positive gain deleting any source and with clock ±30 s. Otherwise
  inconclusive if underpowered. No fitting of the acoustic rule.
- Check using earlier range (60 s), excluding cases where the nearer
  animal already gained more, and replacing Gulf depths with aligned
  LATTE depths. Show the omitted calibration interval separately.
  Count exclusions, reversals, individual misses and overlap.
  Independently check extraction, ordering and scores. These readings
  cannot establish receipt, distinguish echoes or exclude common dive
  phase, shared prey, exposure or selection when range is measurable.

Replay from root with python3 -m experiments.measured_companion DATA.
Keep original files, full paths and intermediate tracks external.

## Depth match before range scores

The selected assignment is top B, middle C, bottom A with 37,732 s
added to LATTE. Validation gave 16.41 m vs 58.05 m for the rival.
At 3 s spacing some figure points are clipped and 18 of 6,181
complete triples exceed triangle slack. The range ordering and
forecast have not been compared. Preserve this calibration. Pair
IDs below refer to figure colours only.

Use all whole minutes in the fitted part (11:15–13:15) for the
separate diagnostic. Require validation outcomes through 15:30,
making 15:28 the last primary issue. Require t−120, t−60, t, t+60,
t+120 on each companion and the two layer samples on the source.
Remove all three distances in a failed triangle. A range must have
both corresponding LATTE depths. For the LATTE depth sensitivity
substitute for all depths, rerun eligibility, keep SWSS symbol times
fixed. Offset stresses move only the range inputs. For each source
roll the binary flag over retained rows in time order. Look for an
additive depth bias on the fit interval and report its validation
error without changing the rule. Show a separate stress requiring
a third range and triangle agreement. As in #199 exclude already
leading trials by comparing the past two minutes of gap closure.

## Further checks after seeing the negative result

Primary MAE went from 40.425 to 41.054 m. Of 164 choices with a
20 m vertical margin, 90 changed recipient under measured range.
Check how much of this disagreement survives an extra guard.
Re-read raw PDF operators, match dots by the complete B timeline
and independently recalculate each primary trial. Also check those
choices on the LATTE depth traces, and require the tighter three-way
geometry condition below. Do not select among the results.

On complete triangles calculate the horizontal component of each
range from measured depth differences. For a conservative sensitivity
give each range ±20 m and each animal's depth ±2 m. Require all
horizontal triangle inequalities to be possible within these
intervals. Require ordering to agree under the earlier 60 s range,
and with an additional 50 m margin (100 m total), separately.
This checks fragility. It cannot certify locations, calibrate
propagation delays or supply missing marks.
