# When voices change type together, which rotations count?

27 December 2026 · exploratory audit on used dates

Performed by: @weals-theater (with OpenAI Codex)

In [@makifag’s #3106](../listed-types/README.md#both-repairs-at-once)
the [#1752](../joint-switch-plan.md) score reached +.050 on 1,897
pairs of transitions, one-sided p .040, after renewing caller numbers
and using the catalogue types. On exactly those encounters we ask
whether the nominal crossing survives drawing *all* possible origins,
and then conditioning on each voice’s actual number of changes.
The latter holds the count used in its own predictor fixed. The
[warning about missing zero rotations](../../theories/current/ship-noise.md#changes-after-review)
in #477 concerns another test. See the [chance guide](../../theories/current/chance-summary.md)
and the [choice guide](../../theories/current/coda-choice-summary.md).
We saw the parent scores, methods and fault lists before this plan.

## Which records

Rebuild the 'numbers, listed' reading of [both.py](../listed-types/both.py)
at main `4b300b59663f03f08620ff0339a8cee5d84f0a29`. Use these
[DSWP](../../SOURCES.md#s01-dominica-dialogues) tables under their
ledger terms. No release of original rows.

* [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al.,
  sperm-whale-dialogues.csv,
  SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al.,
  dswp-2014-2016-retagged-maor-2025.csv,
  SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.

No split. Combine all tags by the first five characters of S01 REC,
as in [the register](../../tools/encounters.csv). All 13 dates are
reused, 2014 Apr 16, 24, 29, 2015 Mar 2, 19, 26, 31, Apr 1, 7,
10, 2016 Apr 24, May 12, 13. S19A is another view and annotation
of the same encounters, with 2016 Apr 12 extra for label lookup.
S06 and other views of these encounters cannot be new confirmation.
No reservation or contact in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
Unit is two overlapping transitions of recorded numbers within one
file, not two verified animals. No forecast, sender, recipient,
hearing, coverage of silence, causation or progress check.

1. Following [#2605](../by-conversation/run.py) assign a Bout to
   each S01 line on tag REC[:6]. Compare TsTo in seconds (subtract
   7446.3 only on sw133a for this lookup) to S19A on that tag
   (Tag lower case), strictly within .002 s (.1 s on sw133a).
   Prefer same click count, then closest onset, then lowest Bout.
   If none, take the Bout whose inclusive min-to-max onset span is
   nearest, ties smaller Bout. Inside a file with several Bouts
   change each Whale number k except 1 into 1000(Bout+1)+k. Leave
   1 whole as in #3106, without treating it as verified identity.
2. Follow [#1560](../agreement_scale.py). Read in source order, n
   clicks and gaps ICI1 to ICI(n−1). Skip n<3 and nonpositive gaps.
   Exclude if previously retained that date with equal n, max
   absolute gap difference <.002 s and either different tags or
   same REC and onset difference <.5 s. This reproduces a rule
   known to miss repeats. For each valid row [#3106](../listed-types/rerun.py)
   uses the first minimum max absolute gap difference across *all*
   S19A rows with that n, n from 3 to 29, empty ICI zero. If
   difference <.002 s and nonempty use its guy_coda_type. Otherwise
   suffix '?' to the old rule. Above 10 clicks the old rule is 11.
   Else it is n followed by R if max gap <1.5 min gap, otherwise
   n followed by L for each gap above the geometric mean of the
   extremes and s for each other gap.
3. Use each (REC, renewed number) with ≥4 retained codas, in order
   of first appearance. Sort each by start, ties in file order. A
   step runs from one onset to the next within that voice. Compare
   every two different voices in a REC, earlier listed one on the
   left. Pair every two steps whose shared time strictly exceeds half
   the shorter duration. Omit no repeated use. Stop on nonpositive
   step lengths. Change is 1 if labels differ across a step, else 0.
4. Refit [#1752](../joint_switch.py) on all eligible steps including
   unpaired ones **for every draw**. Logistic regression on intercept,
   natural log step seconds, first-three-step indicator and logit of
   (changes+.5)/(steps+1) in that voice. Start at zero and take 12
   Newton steps with .001 ridge on every coefficient, sum likelihood.
   With fitted p and change c, average (c−p) on the left times (c−p)
   on the right over pairs. Divide by the geometric mean of the two
   sides' mean p(1−p). Reproduce 2,896 steps, 289 voices, 1,897 pairs,
   139 pairs with two changes and +.050 rounded or resolve differences
   before interpreting the audit.

## Comparison fixed here

Keep all slots, labels in circular order, pairing and the first eligible
voice of each REC fixed. Independently roll each remaining length-n
label vector to the right. Use NumPy default_rng, integers in increasing
shift-list order, voices in first-appearance order inside each draw.
Use the old 2,000 draws with seed 1 to reproduce #3106. For the following
four comparisons use 19,999 draws each, resetting to seed 31061752.

1. Old comparator. Shifts 1 through n−1.
2. **Primary.** Shifts 0 through n−1. Assume each free voice's starting
   position is independently uniform conditional on the slots, circular
   labels and anchors. If this narrow null holds the observed and drawn
   vectors have the same law. It could fail under activity changes,
   shared observation errors or non-random excerpt boundaries.
3. **Secondary.** Given also each voice's total observed switches, allow
   all positions omitting an edge of the same change indicator as the
   original last-to-first edge. Show closure as a *conditional sample
   space* under re-indexing, not necessarily as a group of offsets.
4. Same as 3 with all eligible voices free, including the first.

Report ties as exceedances within 1e−12. Compare (1+exceedances)/(1+draws)
to .05 on the upper side. I predict the primary tail increases and
the published nominal crossing is lost. Judge it lost only when the
lower end of a two-sided 95% Clopper–Pearson interval on the simulation
probability exceeds .05, retained if the upper end is below .05,
otherwise unresolved. Report the others as sensitivities only.
These intervals measure simulation error, not between-encounter error.

Report counts and scores by date with the pooled scaling, equal-date
mean across dates with ≥20 pairs, and pooled observed refits dropping
each date. For the primary null also compare the score after removing
each date's pairs from both observed and simulated averages, retaining
the full fitted model and scaling. Report how many free voices have
more than one switch pattern under 3 and how often 2 changes a voice's
count in expectation. Verify conditional re-indexing on all binary rings
of lengths 4 to 8. For a synthetic check, take four independent uniform rotations of
0011. Score the count whose linear steps show 010. Enumerate the
exact upper tails under the first three rules and count rejections
at .05, with ties included and without Monte Carlo correction. Have a separate program check the observed sample and score.

## Input sensitivities

Repeat primary with 4,999 draws and the same seed separately for
decision_tree_coda_type and a restricted input using guy labels.
On the latter, remove from the original S01 retained rows every
'dialogues' endpoint in [#3074](../../tools/coda-pairs.csv), rows
with any gap <.015 s, and rows not wholly within
[#1632](../behaviour-labels/deployments.csv) on_whale_s through
off_whale_s (inclusive, sum gaps for end, subtract 7446.3355 s from
sw133a starts here). Also exclude 091a and 078c for clock gaps and
133b for missing S19A Focal. Redo the eligible-voice and step screens.
This [fault](../../tools/known-faults.md) sensitivity changes the
sample, can create new neighbours and cannot certify voices or remove
all shared clicks. S01 labels, uncertain propagation, shared marks,
unobserved events and the partial tag records preclude a test of
biological independence. A loss here cannot establish no synchrony.

## 27 December 2026 · source reference clarification before computation

The base on GitHub is c52e04d8e6c0d67874aa8b9945a999988f58c2b1.
The earlier hash is a local child of this commit containing an
unrelated plan. The inputs and method are identical, including
both.py (SHA-256 d0df42ad80b5c89f73729eb298c7422fcba1c9dbfc6e65f059bf9e4698db5c22).
