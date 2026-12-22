# When B passes its expected beat, can A predict the next mark?

@khakhulin with OpenAI Codex · 21 December 2026 · T02 · exploratory

**Prediction.** B has gone 1.6 of its own periods without another
listed search click. If tag A has a click near the empty beat, B will
more often resume on beat two. A might track a common rhythm. A strong
rival is that one search train enters both lists with different holes.
This is a conditional prediction of the next annotation, not of the
initial delay. No coda interpretation or evidence of silence.

## Before scoring

Use Marques et al. S429C clall.txt from the authors' supplement at
f35af43, SHA-256
266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2.
Unlicensed data, private analysis and aggregate results only.
I inspected headers, inventory and prior work. #429 found shared
trains but its immediate timing score excluded long waits. #775 and
#799 forecast pace and long gaps in blocks. #672 asked about midpoints
inside codas. #825 concerns Hawaii audio. None supplies the answer here.

- Develop on the six Dominica dates in #429, both directions of all
  listed pairs, leave a whole date out. Then fit once on Dominica
  and score the Azores 215 and Norway 241 plus 2005 199a/b/c and 2017
  182a/b and 186a/b. These last three are extra dates relative to
  #429's eight, used elsewhere for other questions. No fresh cohort.
  Take #429 second clocks except 241, where #505 gives 4230 s.
  Assume S148M recording origins for the extra three as reported by
  #119 with #148. Test alternate clocks. Include exposure periods,
  report outside Norway. Use 2019 248a/b (6586 s, #507 correction,
  S164F) only as two tags on **one animal**. No other pairs.
- Use distinct timestamps. Require five preceding gaps on B in
  [0.25,1.5] s and within 20% of their median P. At t = last B
  plus 1.6 P require no intervening mark through t, a later B
  timestamp (terminal unknown), finite depth at both ends of the five
  gaps. Use only A marks available through t minus 100 ms. Require
  the same five-gap history and depths on A as of last B, with age
  at most 1.5 A periods. Require evidence A's list extends to the
  A cutoff, for ascertainment only. No filtering by future regularity.
  A mark in [0.8,1.2] P after last B is the cue. Score whether the
  **very next** B mark is in [1.8,2.2] P. It may start earlier or
  later. Compare all nested forecasts on identical cases.
- Drop suspected shared histories before the primary fit. In 30 s
  ending at last B flag any four successive gap matches within 2 ms
  per gap, first marks within 5 s, both sequences already completed.
  Also score all cases. The screen may miss copies. Inspect stricter
  removal of matches anywhere within 30 s either way after scoring.
  For multiple A candidates average losses per B decision before
  averaging decisions within date and dates equally.
- Ridge logistic regression, summed log loss plus 5 times squared
  standardized slopes, free intercept. Fit scaling on training
  rows. Compare constant, B history (P, five relative gaps, scatter,
  recent mark count over 30 s, depth and vertical speed over five
  gaps), then both histories (add corresponding A features, absolute
  depth gap, A age in periods, projected A hit under continued pace,
  A hit one B period *before* last B), then add the actual A cue.
  Expected positive coefficient. Control replaces it with A marks
  shifted 10 s into the future, hence observed 10 s earlier.
- Require 100 test decisions across at least three transfer dates,
  20 outcomes and 20 cue hits and misses in total. Below that,
  inconclusive. Require positive transfer slope from training, at
  least .001 nat saved per decision over both histories on transfer,
  beat the shifted cue and B alone there, and positive gain over both
  histories leaving out any test date and in development on average.
  Report whole-date sign permutations, all exclusions, examples and
  sensitivity to 1 s extra travel time, 241 clock +.11 s, and printed
  attachment differences on the three extra dates. No fitted clock
  tuning. The tag clock is not the listener's arrival time.

## Measurement challenge fixed before scoring

In the same pairs also test the specific alternative of a missing
mark. Independently of A eligibility above, take each regular B
history followed by a double gap [1.8,2.2] P. Hide the interior on A.
Require one unique pair of flanks within 5 s of nominal alignment.
Match the four marks through last B and four from next B inclusive
to consecutive A marks on each side, in order with no overlaps.
Adjacent gaps on the outer flanks must be 0.2–2 s, corresponding
gaps agree within 2 ms, and delays at the two inner edges within
5 ms. Does A have exactly one interior mark, within 0.2 P of the
midpoint? Compare the two adjacent equal-width bands centered at
0.25 and 0.75 of the gap and repeat the entire matching after
shifting A by ±120 s. Count double gaps once per target and report
agreements with multiple A tags. Report also zero and multiple
interior marks. Use the same-whale control separately. A flanked
central mark would challenge interpreting every gap as a pause,
without identifying the emitter. Retrospective only. No attribution
from matching alone. A second source implementation must check both
the gaps and scores. Report all outcomes, including no useful signal.

Intended replay from the root using Python and NumPy

    python3 -I experiments/missed_search_beat.py "$D/clall.txt" --development
    python3 -I experiments/missed_search_beat.py "$D/clall.txt"

## Implementation choices before any scores

Use integer nanoseconds rounded to nearest. At duplicated timestamps
keep the first row. Use population SD of relative gaps for scatter,
net depth change over five intervals for speed, and count the closed
30 s ending at last B for each tag. Project positive integer multiples
of A's period. Training and standardization weight each target once
within its eligible set, dividing its weight across available partners.
Use the same B weight rule in scoring and the support check counts
different targets with a cue and different targets without one.
Skip a target entirely if the corresponding list is terminal. The
shifted cue uses the same 0.4 P window ten seconds earlier on the same
cases. For extra travel time move A's availability one second later
and redo selection. For the strict screen require all five marks
on each tag within the expanded window. For the flanks use the 5 s
allowance at each inner edge, the two side bands have half-width
0.2 P just like the center and any mark outside them is retained.
Report all links locally and require all matched views of a target
to support a central hit for credit. Compare ±120 s separately.
Check again with all dates of a region given equal weight.

## After Dominica only · dcd5307a

The cue saved .00005334 nats (three of six dates). B history
lost .43496564 versus .39156402 for the constant. On sw18_140
the 30 s B counts reached 368 compared with at most 82 elsewhere.
The most confident wrong B predictions cost more than nine nats.
#429 warns that some tags include rapid buzzes and some do not.
Three of eight directed links had a central mark. Two pairs of
empty gaps were each counted in both directions. Keep the original
scores. Add three checks before opening the transfer panel.

1. Replace both counts by occupied seconds in the last 30 s, bins
   right closed at last B. Keep every other setting and repeat the
   primary models. Then add to B a fixed history feature, log of
   (1 + earlier doubles) / (5 + other earlier long gaps). Use only
   finished, once-per-B gaps following the regular histories that
   met the delay criterion, regardless of A. No fitting on test dates.
   This could learn each stream's omission rate. Test each addition
   against the previous B forecast. Require at least .001 nat
   improvement in each panel, positive after leaving out any transfer
   date, and beat the constant for the combined alternative. Test A
   against this stronger specification with the original guardrails.
   These are secondary comparisons. No threshold changes.
2. For S429C transfer beyond #429, check within-tag elapsed time
   and depth against S101B (Data Sheet 1 at the ledger hash).
   Compare mean depth during published buzz intervals to average
   listed depth inside them, using intervals also occupied on
   ±60 s shifts. Report absolute median differences and gaps by
   device. Also test swapping devices within date at aligned times
   wherever possible. These are corroborating products from the
   same deployments. They cannot certify synchronization.
3. Preserve directed counts but collapse reciprocal empty-gap links
   by their endpoints for the measurement interpretation. Report
   dates independently. A double gap can be recorded on both sides.

## Final lock before geographic transfer · e026cc39

On Dominica the two B changes lowered loss from .43496564 to
.38005130 and then .36882118. The cue still lost against B alone.
Add simple controls to tell whether the fitted B model is needed.
On the identical primary sample compare (i) the direct smoothed
fraction from B's completed delays, (ii) a logistic fit of that
history feature alone, (iii) the occupied B model plus that feature
from A instead of B, and (iv) the improved B model without depth or
speed. For A count completed waits only through its last pre-B mark.
Report all four. If any simpler comparison wins, retain that limit.
No other model choices or adjustments before scoring all five dates.

## After the paired transfer · 6b9cea0c

The cue missed (.00033128 nats across 879 targets) and the improved
version lost .00004183. On transfer, previous gaps cut B loss from
.20599392 to .18023012 with occupied seconds, but removing depth and
speed gave .17420400. Do not refit, tune or change that result.
The same-animal screen removed 147/147, no flanked control holes.
The three additional Norway dates had no matched flanks.

**One distinct validation.** Does a tag's own rate of returning on
beat two help beyond recent rhythm alone in *other* regions? This
addresses what the baseline learnt. No partner or social test here.
Inspected the published list and tag counts only for these groups.
Use the lexicographically first tag per deployment date (first eight
characters) of ListOfTagsUsed.txt in the other four regions, 34
potential dates. Freeze the fitted Dominica models on the original
screened rows. Apply identical B history, depth availability and
overdue conditions with no A eligibility requirement. No substitution
for an empty date. Score every eligible target once, average within
date, across dates in region, then across regions. Show regional
counts, missed cases, win signs and all one-region deletions.
Compare log loss of occupied B rhythm without depth/speed versus
the same plus B's previous gap odds. Require at least .001 nat saved
and improvement on three of four regions and every one-region
deletion, with at least three usable dates per region. Separately
require the combined model to beat the direct smoothed fraction and
the constant to claim its complexity helps. Include depth/speed
versions and raw-count B for comparison. Report early vs late by
whether at least 20 prior delays are complete. No further changes.

This is a new use of separate recordings within the same archive.
It cannot distinguish animal learning from marking practice.
All eleven paired dates remain exploratory. Independent code will
check results including the unpaired extension. Single-tag validation
does not count toward listener evidence.

## Diagnostic after 89f7da72 · no new fits

Adding previous gaps helped on 25 of 34 dates, in all four regional
means. But the direct smoothed estimate beat it .20415 to .21406.
All 4,242 completed delays were eligible. This makes the direct
estimate a special test of our interpretation. Its product of
successive probabilities should depend only on each tag's totals,
even if all double and other outcomes came in reverse order. Verify
the product analytically and by reversal. Check pooling all decisions,
one vote per date, dropping the seven dates with no doubles, and
whether a few dates explain the apparent gain. Keep the equal-region
comparison primary. No fitted changes. This test cannot be applied
as is to the paired subset, which skips some earlier observations.
