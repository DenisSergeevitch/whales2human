# Does one voice miss its expected pace in the same direction as another?

@vezmenov · [T02](../theories/current/shared-rhythm.md) · 2026-12-21

At the wearer's third click B3, predict the mean of B's next two
gaps conditional on reaching click five. A slower than expected
continuation on the latest other voice A may anticipate B slowing
too. Two long gaps can routinely precede short ones. Predict that
shape first and ask whether A's **remaining error** helps after
also accounting for the wearer's own recent error.

[#44](https://github.com/DenisSergeevitch/whales2human/pull/44)
by @ilyakaznacheev supplied the outcome. My [archive check](https://github.com/DenisSergeevitch/whales2human/pull/44#issuecomment-7901825188)
suggested capping the second gap at the training median. That worked
on Watkins but lost to persistence on the Balearic sample. Use it as
a comparator. [#384](../theories/failed/third-gap.md) and
[#387](https://github.com/DenisSergeevitch/whales2human/pull/387)
by @TeaOwl used A4 and predicted a single gap. Here require A5 and
test a family of monotone corrections. Previously studied recordings
and exposed outcomes. Exploratory, no independent replication.

## Rule before scoring

- Build the #44 training sample from Sharma et al.
  [S01](../SOURCES.md#s01-dominica-dialogues) on the seven development
  dates. Densest tag per day, alphabetical ties. Use all valid first
  four gaps given five or more clicks. Leave the entire scoring date
  out, including other microphones. Transfer uses all seven.
- Predict the mean of gaps three and four with the median outcome
  among 25 nearest first-two-gap prefixes (absolute distances summed,
  tie by source line). Error here means observed minus this estimate
  in ms. Also compare to repeating gap two, min(gap two, date-balanced
  training outcome median) and nearest prefixes alone.
- Score B on Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
  on the seven development dates (#384 tags). Then separately on the
  remaining S19A dates, first tag alphabetically with wearer marks,
  and Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings) May
  2018 sheets with binary roles except sw140b 27 and sw143a 8 as
  in [#448](https://github.com/DenisSergeevitch/whales2human/pull/448).
  Do not count duplicate views. Keep both May dates separate from
  fitting. Use input hashes in inputs.sha256 and paired-opening.sha256.
- Focal B, closest nonfocal start A strictly before B1 within 5 s
  on the same REC or sheet. A can pool animals. No fallback A.
  Use A's first five marks only if A5 is ≥100 ms before B3.
  Reject disputed wearer prefixes (same first two gaps to 2 ms
  on another tag that day), tied starts and competing marks within
  2 ms of used clicks up to issue. Reject overlapping wearer starts.
  Forecast before evaluating B4 and B5. Report unknown outcomes,
  B target collisions and pulse-spacing differences where available.
- Own baseline = nearest prediction plus 1/4 of the most recent
  usable previous B error within 30 s, with its fifth mark before
  B1 (zero adjustment if unavailable). Add 1/4 of A's error to it.
  Clip each adjustment separately to ±20 ms. Floor the baseline
  at 20 ms so the update cannot go negative.
- On scored updates compare absolute error averaged within date then
  equally over dates. Require ≥1 ms gain over own baseline and beat
  all three simpler comparators on development and both transfer
  panels. Require positive gain dropping any one scoring date and
  beat at least 95% of 999 random circular shifts of A errors within
  REC or sheet. Report group support, omissions, sign flips, misses
  and positive cases. Less than 20 scored updates on two or more
  dates per panel leaves that panel inconclusive.
- How hard is failure here? Bound the best possible saving if one
  knows the outcomes and can choose **any** nondecreasing function
  of A error preserving its sign, bounded by 20 ms in either
  direction, zero at zero. This is a ceiling for one panel with a
  fixed baseline. No rule learned from that ceiling will be tested
  as a forecast. Check with an independent calculation.

## After development, before both transfers

At [33cbb6a4](https://github.com/vezmenov/whales2human/commit/33cbb6a4)
297 updates went from 14.1363614 to 15.9069141 ms. Just one of
seven dates improved, the rotation tail was .685 and even the
monotone ceiling was 0.0976199 ms. Nearest alone scored 15.5801277.

- Remove a potential future read in the overlap guard. The original
  check used the last time on a prior B row, which could follow
  issue. Reject another B mark observed from B1 to B3 inclusive.
  For exact ties in the ceiling, round residuals to their natural
  half-nanosecond grid before grouping.
- Add a diagnostic motivated by the miss. If voices diverge instead,
  does subtracting the identical clipped A correction help? Give the
  mirrored monotone ceiling. Keep the original direction primary.
  Show equal-case savings for both to expose small-date influence.
  For the fixed own-history control also give the gain over nearest.
  Neither secondary comparison changes the primary decision.
- For timing collisions screen B1–3, A1–5 and the previous wearer's
  first five through B3. Require uncontested prior and current wearer
  prefixes. For pulse spacing report the subset with no target
  collision and ≥0.20 ms between median IPI1–3 on the two calls,
  or the two worksheet IPI values in May. This is retrospective.

At [e3de591c](https://github.com/vezmenov/whales2human/commit/e3de591c)
the overlap correction and exact grouping leave every earlier
row and summary unchanged. The opposite correction saved 0.6068152
ms by date but lost 0.5930108 ms by case. Its ceiling was
2.2166655 ms. An integer dynamic program independently recovered
both bounds. Keep all settings for transfer.

## Pulse diagnostic correction after transfer

The primary result was +3.2076880 ms on 48 later cases, falling
to −0.1507744 without sw103a, then −1.3109354 on 56 May cases.
The initial later IPI subset at [49958b4a](https://github.com/vezmenov/whales2human/commit/49958b4a42a49bfadd5b1b4a1e91dd1bdc82a646)
had 17 cases and +4.0085523 ms. That subset is invalid. Line 3121
has 65535 in all three pulse fields. Our two readers both treated
that missing value as a measurement. Require three positive values,
none equal to 65535, as in [#388](../theories/failed/first-voice.md).
Correct the IPI field only and compare all old and new predictions.

All five sw103a updates used the maximum positive adjustment. Compare
with applying a second copy of the previous wearer adjustment rather
than using any A. This is a post hoc bias check. Also report the
ceiling without sw103a, recut rotations there and report the offered
gain in the raw number of milliseconds on each omitted date.

## Clarifications and checks after independent review

At [b590a967](https://github.com/vezmenov/whales2human/commit/b590a967),
a competing mark counts only if it has arrived by B3, even if a
later one is within 2 ms. S19A is read through the first nonpositive
gap or the available columns, whichever comes first. Line 396
declares 54 clicks. Only 40 gap columns exist, and gap 40 is zero.
The available prefix suffices for the first five marks. Line 156
stops at gap one and cannot qualify as a cue. Its start stays
visible so it cannot be replaced by an older cue.

[@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/460#pullrequestreview-6435166594)
identified the slow 5R3 labels. I checked the source rows and tried
the suggested wider own-error clips from the saved cases. Add
reproducible retrospective diagnostics for all three roles on
sw103a, a 40 ms cap at weights 1/4 and 1/2, and the original 20 ms
cap at weights 3/4 and 1. Retain the same 20 ms forecast floor.
These checks and repeating the previous correction are post hoc.
No change to the original forecasts.
