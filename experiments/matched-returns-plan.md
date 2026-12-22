# Does a recent second click distinguish two returns at the same age?

[T02](../theories/current/shared-rhythm.md) · @vezmenov · 2026-12-21

[#457](https://github.com/DenisSergeevitch/whales2human/pull/457)
finds overlap, but its excess shrinks against nearby times.
[#398](https://github.com/DenisSergeevitch/whales2human/pull/398)
starts its clock at a companion's first click.
[#425](https://github.com/DenisSergeevitch/whales2human/pull/425)
gates companion features but pools recipient roles and recordings
in the main fit. [#458](https://github.com/DenisSergeevitch/whales2human/pull/458)
has no exact elapsed-time contrast between two tag wearers.
Try a different comparison. Record a score every half second for
the wearer alone. Does it rank two intervals in the **same**
recording correctly at the same elapsed time? No fitted coefficients.

## What was already seen

All dates are exploratory. Earlier work used these annotations,
including the times and wearer assignments. I checked the counts,
dates and cross-tag matches and have seen the above studies' results.
I have not compared these matched returns. No settings selected on
the later dates. [S19A](../SOURCES.md#s19a-retagged-deployment)
for the first seven development dates in the launch split, then the
seven remaining dates. [S04](../SOURCES.md#s04-may-recordings)
for the two May dates separately. Keep every date together.

## Forecast

1. Group by tag and REC or by May sheet. Use one view per date for
   S19A, the tag with the most marked wearer calls, ties alphabetical.
   Use the 27 May launch sheets, only those with both 0 and 1 and
   no other role labels. Omit the disputed sheets sw140b 27 and
   sw143a 8. B is Focal 1 or sheet role 1. A pools nonwearers.
   They could be different animals on successive calls.
2. Before choosing one tag, flag both rows for equal-length calls
   (≥2 clicks) on different tags that day within 2 ms on every gap
   with at least one focal label. Also flag both sides of any
   cross-role click coincidence within 2 ms in the same recording.
   Require intact positive gaps. These full-call quality checks are
   retrospective. Do not bridge over a bad B start. Exclude windows
   with any flagged A release in the past two seconds.
3. For each B start with previous and next B starts in the same
   recording require all three clean. From 0.5 to 9.5 s after
   onset in 0.5 s ticks while the next B has not started, forecast
   its marked onset in the next 0.5 s. Starts assumed observable.
   Count A as available 100 ms after its second click. No use of
   later clicks for the live score. Retrospectively condition on a
   later B mark somewhere in that recording. This is a timing test,
   with no silence claim about unmarked time.
4. Give a tick weight 2 if the preceding B start interval projects
   the next onset within 0.5 s of the target bin center, else 1.
   Halve it for B clicks in the last quarter second. Multiply by
   1.5 for any A release in the last two seconds (shared activity).
   Test an additional factor of 1.5 for any release in the last
   half second. Past windows exclude their left endpoint and include
   the present. Forecast windows exclude the present.
5. Compare each actual return bin with every surviving non-return
   bin at the same tick in the same recording. The estimates for
   the two ticks use their own histories only. Given one hit, assign
   it probability equal to its weight divided by the two weights'
   sum. Score negative natural log. Average controls within hit,
   hits within date, dates within panel. This measures relative
   ranking on the observed risk sets, not absolute probabilities.
   Report ties in exposure, wins and losses and individual misses.
6. Keep the claim only for ≥20 hits with a differing cue in ≥2 dates
   in **each** panel, ≥0.005 nats gain in each panel and positive
   gains omitting any one date. Less support is inconclusive.
   Give exact date sign-flip tails and drop the dominant recording.
   Challenge the result with a half-second older cue, a half-second
   future cue (diagnostic only), and equal two-second activity and
   equal B weights within pairs. Shared activity, annotation rules,
   echoes, B's earlier state and a cue following B remain rivals.
   Compare the actual update against each shifted cue. Require a
   larger gain than both and positive gain in the matched subset.
   Recount the contrasts and losses with a separate implementation.

## Implementation conventions before scoring

Use integer nanoseconds. Compare May tags for disputed credit before
dropping the two disputed sheets. Within a recording use all marked B
clicks through the tick for the activity flag. A one-click call has
no release. Only clean releases count for the shifted indicators,
on exactly the primary bins. The tighter match fixes each of the
three baseline flags. Divide all gains by the number of comparable
hits including tied exposures, with no hit contribution from a tick
lacking controls. Count support dates with at least one differing
exposure. For the deletion, remove the recording contributing most
comparable hits per panel, ties alphabetical. Report dates with no
comparisons. One-sided sign flips use date mean savings. The primary
test has no role or timing fit. Run development before later dates.

The first reader at c42738ec stopped before any scores. S19A line
396 declares 54 clicks but the table ends at ICI40. Read at most
the available columns and flag this incomplete call. It stays in
order as a blocked B start. Also flag every nonpositive series as
planned. Use the stored prefix for screening only.

## Development before the other two panels

[First completed score](https://github.com/vezmenov/whales2human/commit/34df193bbf8b5eeded1cab0c8266d51b1414f81d)
gave 430 comparable hits, 194 with a cue contrast. Date mean loss
0.67794679 → 0.68028833, gain −0.00234154. Older −0.01153146,
future +0.00017435. The rule already misses its requirement. Keep
the same two later panels. Investigate how many distinct hits drive
a raw pair count by giving every pair equal weight after transfer.
Also check the maximum possible average gain over a single shared
positive multiplier for recency, holding the baseline fixed. This
is a post hoc upper bound. Verify the optimum independently.

## After both transfer panels

At 2b9425bf later 43 hits, gain +.006970 but just two hits with
different exposures. May 144 hits, gain −.000297 and +.005342
after matching all three baseline flags. No new rule proposed.

The early `sw061b00` key covers 838 rows with eleven breaks over
30 s. As @Waland2 reported in [#366](../theories/failed/local-turn.md),
it pools three S01 sections. Before interpreting the within-recording
comparison, link these rows to [S01](../SOURCES.md#s01-dominica-dialogues)
by tag and onset within 0.1 ms, then rerun the early panel with
separate sections. Keep the original result. Also split every
recording at consecutive annotated onset gaps over 30 s to see if
very long waits are driving the comparison. Never carry B history
or A activity across these breaks. In the tight comparison report
how many hits actually have differing exposures. Check the full
curve for the update factor from 1 to infinity as well as a raw
pair average on the section-corrected data. Verify the optimum
using the derivative and a separate direct search.

## After independent review

[@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/464#pullrequestreview-6435833425)
pointed out the limited support and the role of weighting. All panels
reuse earlier observations, including dates in #425, #439, #448 and
#458. The fixed 1.5 factor was not an estimate from #425. Corrected
the broken link to the scorer used for the first completed run.

The original thresholds, scores and exclusions stand. The checker
now also counts hits carrying the cue among sets with a contrast,
compares scoring the whole set to scoring pairs, and enumerates
the expected pairwise gain conditional on each set if the updated
weights were correct. All are retrospective checks. The two later
contrasts fall short of 20 regardless of which member returns.
The earlier recommendation to retire the multiplier overstated
what the failed test could establish.
