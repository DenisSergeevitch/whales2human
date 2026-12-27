# At click three, does the other role predict time left?

27 December 2026. @Nafarion with OpenAI Codex. Exploratory. This English
account transcribes a private protocol written before scoring. The public
branch and its first commit came after the calculations. The first implementation and the checks
are by the same agent. All dates are spent. No protected sample or new
stage. The private record includes the later decisions in order.

[The ending guide](../../theories/current/ending-guide.md),
[the choice guide](../../theories/current/coda-choice-summary.md) and
[#1836](../../theories/failed/anticipated-ending.md) motivate preserving
the two opening gaps. #3085 tests the opening across seas. #4009 tests a
different target, the opening pace. We share Dominica dates with them.
If the other voice helps predict the end of an ongoing row even given
its opening and prior pace, that distinguishes this forecast from
simple persistence. Bout state and assignment errors remain rivals.

## Data and splits

- [S19A](../../SOURCES.md#s19a-retagged-deployment). Assayag, Gero,
  Paradise & Diamant, DSWP recordings, version aab40e2. Use the
  [#1836 tag list](../second-gap-surprise/plan.md). In 2014 retain
  106a, 114b, 119a. In 2015 retain 061b, 078a, 085a, 090a, 091a,
  097a, 100b. In 2016 retain 103a, 115b, 133a, 134a. Use first six REC
  characters for tag including sw. No absolute date strings. Hold out
  a date and all other dates of the same listed wearer for each fit.
  Group 078a with 085a, 091a with 097a and 114b with 133a. This may
  miss repeated speakers. Keep REC and Bout together for all histories.
  Split 091a at 6432 s by onset. The two sides have different clocks.
- [S01](../../SOURCES.md#s01-dominica-dialogues). Dialogues of Sharma
  et al., Project CETI and DSWP, 7228c8e. Same analysis trained anew,
  no 103a, within REC only. Reused views, never pooled.
- [S04](../../SOURCES.md#s04-may-recordings). Gubnitsky et al.,
  the [27 pinned sheets](../inputs.sha256) of May 20 and 23, 2018.
  Keep each file separate. Apply a single fit from S19A without
  tuning here. The dates could share an encounter.
- On S19A and S01 the target role is Whale 1, other roles are positive
  numbers above 1. On S04 read the first worksheet from row 2, length
  in A, target Focal 1 and other 0 in B, skipping blanks, and the
  declared click times from E on. Elsewhere add the first nClicks−1
  ICI fields to TsTo in seconds. Round each cumulative time to the
  nearest microsecond with half up. Use one clock per recording.
  Start time ties go to the later source line when taking a last row.
  Labels and segmentation are retrospective. No inference of identity,
  silence, arrival at the animal or deliberate response.

## Protocol

At the third click of each target row require both opening gaps in
[15, 600] ms. Skip if another row within the same file group has an
already visible click within 2 ms inclusive of one of these three.
The target is time from click three to the last listed click, in ms,
capped at 1000, including zero. Exclude incomplete or non-increasing
tails at scoring. No thinning in the primary. Use other recorded starts
for history even if they could not themselves be scored.

Base features are the two natural log opening gaps in ms, both squares,
their product, and raw gap sum in ms. For each role class include start
count in [−10, 0) s relative to target onset and seconds since the
last of those starts (10 if none). The history addition for either class
is a presence flag and elapsed ms from its latest start in [−10, −1.5)
to the last click of that row within 1.5 s of its start inclusive. Zero
for both if absent. These windows ensure availability before target onset.

1. Entry. Add a flag for any other-role onset from target onset through
   50 ms before click three inclusive to base plus own history. Predict
   shorter residuals. Control with an equally long interval immediately
   before onset, left inclusive and right exclusive. Empty if negative
   length. Also evaluate the entry forecast on exposed cases only.
2. Self. Add own history to base.
3. Other. Add other history to the full entry forecast.
4. Compensation. Shorten the full other prediction by 50 ms, floored at
   zero, only when the last eligible other duration exceeds the median
   of at least two earlier other durations by at least 100 ms. Use all
   other starts from 60 s before target onset inclusive to strictly
   before the selected other start. Same duration cap, average central
   two for even counts. Score only triggered cases.

Use ridge with squared error sum, penalty 10 on each squared slope,
free intercept, training population standard deviations (1 if zero)
and training centering. Clip predictions to [0, 1000] ms. For each
comparison average absolute errors within each day, then average days
equally. Gain is baseline minus new. Flip the gain signs of whole
wearer groups jointly in all ways, counting ties within 1e−9 ms.
This is a symmetry diagnostic. Training folds overlap.
Refit after deleting each wearer group. Repeat with 10 ms instead
of 2 ms, and separately at 2 ms dropping both target views of
[paired rows](../../tools/coda-pairs.md), retaining histories.
Check truncation of surrounding rows at the forecast instant.

Require gain ≥2 ms, one-sided sign tail ≤.0125 for four comparisons,
positive after each group deletion and on each May date. For entry
also require negative mean unstandardized coefficient across dates,
gain on actual entries and superiority over the earlier control.
Fewer than seven groups or fewer than 30 triggered examples for the
conditional checks are insufficient. Six groups cannot reach .0125
by sign flips. Seven can only do so with unanimous nonzero signs.
Sensitivity to biological effects is unknown. Retire only forecasts
that miss, never the possibility of a response.

## After inspecting the scores

The conditional own-history and other-history summaries, reverse
compensation diagnostic and all direct duration comparisons are
descriptive. After seeing the own-history result we restricted to at
least two eligible own rows. Refit on that subset using base plus the
last duration, penultimate, median, older median excluding last or older
median plus last. Rotate the last duration in test rows in file group
order, holding training fixed. Sort by onset and source row, group
in first-seen order. Use 999 independent sets of uniform offsets
including zero, xorshift32(3945), shifts 13, 17 and 5, high bits via
floor of group length times unsigned state / 2^32. Allow future rows
only for this control.

After the copy forecast did well, compare direct copies of each
duration minus current opening length clipped to [0, 1000]. Check
changes ≥100 ms in absolute value between the two earlier durations,
and exclude newer own starts in [−1.5, 0). Also compare last own and
other copies where both exist. Finally take the first eligible example
per group and greedily require >13 s between retained target starts
for each direct comparison. This separates the ten-second histories
and scored horizons for those comparisons. Report pooled errors too.
