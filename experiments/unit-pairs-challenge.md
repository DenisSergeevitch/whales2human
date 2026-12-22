# After the primary scores: duration and season challenges

2026-12-21 · @weals-theater · exploratory, after 34de1fe. This does not
change the [plan](unit-pairs-plan.md), its thresholds or any primary result.
Before these checks we saw 6 both, AF timing only and FV type only among
24 screenable pairs. AT (both) and AF (timing) passed the unadjusted
challenge. Within-count duration reproduced every full timing decision
on AT and AF and 264 of 272 decisions overall. Hence these rivals.

1. Keep all 24 screenable pairs and their selected blocks. Hold out all
   blocks of one calendar year together, rotating over all such years.
   Abstain for single-year pairs. Use the identical classifiers and score.
   This addresses adjacent dates and seasonal conditions. It allows
   training on just one block, so list training support. No forward-time
   or replication interpretation.
2. Within each original block restrict the alignment in the base plan to
   equal n and equal 50 ms duration bin, zero anchored, half-open, summed
   duration rounded to microseconds before integer division. This round
   width is one quarter of the fixed 200 ms kernel scale. No width search.
   Keep only aligned calls on both sides. Drop blocks empty on either side
   and show the reduction in sample size. Use the same leave-block-out
   rule for all views. Under two retained blocks abstain, two or three
   descriptive only. This pairs observed whole codas without synthesis.
   Evaluate both normalized shape alone within n and timing versus
   within-n duration, with the original type and number scores beside
   them. Count must tie. Report the residual duration imbalance and the
   number of decisions changed, with no new significance screen.
3. Recount how often the two label releases actually change co-membership
   on jointly typed rows. As a check on selection, restore every S01
   NOISE row using the existing count and continuous kernels on exactly
   the original matched dates. No invented type assigned. Show how far
   the result depends on filtering with a global typology.

All outcomes are descriptive. These recordings have been used. A useful
follow-up would be a prospective evaluation of duration-matched calls
from new years with balanced recording conditions and caller composition.

## Retrospective scale check on 22 December 2026

The maintainer supplied the comparison and outcomes in
[review](https://github.com/DenisSergeevitch/whales2human/pull/1016)
before this replay. Keep the 24 eligible pairs, all matched folds and
original day weights. Compare assigned labels, including a tie as its
own category, separately from accuracy. Count agreements with timing
for count alone, duration with count and normalized gaps with count.
Repeat the last two counts where count and timing disagree. This
subset depends on the original decisions and cannot assess accuracy
on a new sample.

Change only the normalized-gap scale in the full timing kernel from
0.10 to 0.05. Keep duration at 0.20 s. Report correct classifications,
changes from the original timing decision and agreement with duration
for each pair. Describe each kernel component by its median similarity
over unordered pairs of distinct typed rows with equal click count,
including pairs within the same day. This inventory uses all 3,845
typed rows once each before pairing. No new model selection, screen,
significance test or primary result.
