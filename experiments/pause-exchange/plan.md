# Do close coda starts prefer the inner 150 ms when local pauses stay intact?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory plan before the new conditional scores.** In
[@NikitaZhidkov's T-2357](../../theories/failed/answering-alone.md)
the two role labels had 116 pairs less than 150 ms apart versus
48.4 expected under shifts of 2 to 10 seconds. This was one of
the signals used in [T-2627](../../theories/current/known-callers.md)
to compare their timing to known callers in other species.
[The joining guide](../../theories/current/joining-summary.md),
[our T-2887](../../theories/current/second-voice.md#the-116-pairs-in-the-timing-test)
and [#3197](https://github.com/DenisSergeevitch/whales2human/pull/3197)
leave room for annotation artifacts. We know the counts, the
selection difficulties and the failure to reproduce on other tags.
There are no new observations here.

A local burst could align the two streams loosely. Do starts fall
**inside 150 ms** more often than in the equally wide outer ring
from 150 to 300 ms, beyond a control keeping the number in both
windows combined? Preserve the marked order and durations of all
codas and the exact local set of gaps between a wearer's codas.
Reorder only those pauses. @SeiOkami's
[#3082](https://github.com/DenisSergeevitch/whales2human/pull/3082)
conditioned a dive-stage comparison on one-second counts.
[#4274](https://github.com/DenisSergeevitch/whales2human/pull/4274)
fixed start times to test a click-count contrast. Here neither
click-count sequences nor dive stage are the target.

**Primary prediction.** On movable starts defined below, count every
pair with absolute lag <0.15 s. Given each date's number of pairs
with absolute lag <0.30 s, the inner count will exceed its conditional
mean by at least 20% and have exact upper-tail probability ≤0.01.
Require both criteria on the full sample and after removing the
date with most selected rows after clustering, earliest date for a
tie. The 20% threshold is a prospective minimum contrast for this
audit, well below the earlier 2.40 ratio on different support.
Require a positive expectation and at least three dates on which
the inner count can vary under conditioning, in both samples.
Otherwise call it unresolved. If supported but either contrast or
tail fails, retire the prediction even if the historical count
replicates. Do not equate this rule to the older multi-species vote.

## Data

Reconstruct events from external tables only. Use all 14 previously
examined S19A register dates. Group every alternate spelling, second
tag and reannotation of the same encounter together. No training
or independent holdout. Credit the Dominica Sperm Whale Project for
original recordings and marks. Credit Assayag, Gero, Paradise and
Diamant for S19A and Sharma, Gero, Payne, Gruber, Rus, Torralba and
Andreas with Project CETI for S01. The tables share observations.
External data terms as in the source ledger. No source rows,
identifiers or event lists exported. SHA-256 as supplied for both
external files, convert CRLF to LF for the three project files.

| File | SHA-256 |
| --- | --- |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged CSV | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| [S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| [Register](../../tools/encounters.csv) | `16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21` |
| [Pairs](../../tools/coda-pairs.csv) | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |
| [Faults](../../tools/known-faults.csv) | `c3da4f79ec00c3c7a4d67dbc02cc7f1e74b727e817de44e3d68b1fb64b58d1b0` |

## Historical roster and denominator

Use the [T-2357 plan](https://github.com/DenisSergeevitch/whales2human/blob/58a85a6f9e2fa53c174f75fb2950d6f9ca314be8/experiments/answer-or-together/plan.md) and its
[corrected implementation](https://github.com/DenisSergeevitch/whales2human/blob/58a85a6f9e2fa53c174f75fb2950d6f9ca314be8/experiments/answer-or-together/score.py).
Use exact supplied decimals for this replay. Give any discrepancy
and a binary floating-point reading if a cutoff is affected.

1. For each S19A tag take the modal S01 date matched by
   codaNUM2018, removing the fractional suffix in S19A and
   normalizing slashes to hyphens in S01. Last S01 row per key,
   first encountered date for tied votes. Cross-check against
   register suffixes. On each date take the tag with most Focal 1
   rows, ties by lexically first tag. One is W, zero is O, all
   other entries omitted. No attempt to follow O numbers across
   conversations.
2. Start at TsTo. Add successive numbered gaps through nClicks−1,
   stopping at a missing or nonpositive gap or after ICI40. Use
   the final available mark as the end. On that tag exclude an O
   if **any** W has a mark within 1 ms inclusive of one of its
   marks, or if any W starts within 2 s inclusive with equal
   declared count, equal number of available gaps and corresponding
   gaps within 10 ms inclusive throughout. W rows remain.
3. In onset order, then input line, start a new cluster when the
   next start is more than 30 s beyond the latest end so far.
   Keep clusters with at least two W and two O and span ≥25 s
   between first onset and latest end. No REC cut in this historical
   rule. Count all W–O pairs in the same cluster. Require 65 clusters,
   2,559 rows, 116 pairs below 150 ms and shifted expectation
   48.4 rounded to one decimal before scoring the new comparison.
4. Calculate that expectation over shifts of the O times uniform
   on [−10,−2] and [2,10] s, wrapping at the two cluster limits.
   Integrate the length of shifts placing each O in the target
   window around W after wrapping. Keep shifted times strictly
   within that span, endpoints of zero measure irrelevant.

## Local exchange

Use each retained cluster separately. A usable W has 3 through
41 declared clicks, all requested gaps present and each ≥15 ms.
Split its W sequence at every unusable W, at a change of REC and
where the next W starts less than 2 ms or more than 30 s after
the previous W ends. An unusable W stays fixed.

* In each remaining run of W, group successive **pauses** from
  one W end to the next W start in batches of four, beginning at
  the first pause and including the last shorter batch. Neighboring
  batches share one fixed W endpoint. In each batch enumerate all
  distinct permutations of its pause vector, uniform on this set.
  Keep all W click trains at the same ordinal positions, translating
  them intact along this new schedule. Both endpoint codas stay
  fixed, including their end times. Every O stays fixed.
* For **every** moved W and every original O on the tag, even
  excluded O, preserve the two Boolean results in the historical
  pair screen separately (shared mark, similar nearby sequence).
  Discard an order if either Boolean differs from the original
  on any pair. This conditioning avoids giving a random order
  different eligibility from the observed one. The admissible set
  should be the same starting from any of its members. Check this
  and check cluster membership. Give all surviving orders equal
  weight independently across batches before date conditioning.
* A W is movable if it has at least two different onset times
  across admissible orders of its batch. Score all its pairs with
  the retained O in that cluster. A batch with two pauses has a
  single candidate interior W. A one-pause batch moves nothing.
  Report losses from the full historical selection.

## Support and sensitivity

Count N pairs below 150 ms and T pairs below 300 ms (absolute
lags, strict). For each batch obtain exact multiplicities of
(N,T). Convolve within a date, retain only the observed date total
T, then convolve these conditional counts across dates. Compute
the exact mean, range and inclusive upper tail at the observed
sum of N. Report the same comparisons before conditioning on T
and the shifted mean on identical movable W rows. Give per-date
contributions and the range omitting each whole date and each
maximal run of successive dates. Include fixed counts, counts of
orders and numbers of batches and dates with any freedom.

How sensitive is this conditional test? Report the minimum possible
upper tail and the smallest N in support passing both numeric
criteria, or that no N can pass. On the very same support reweight
each configuration by 2 to the power of N. Report the exact
probability of passing both numeric criteria under that alternative
on each panel. If below 80%, warn that even this preference may
go undetected. The weighting is a constructed timing preference.
It says nothing about statistical power for actual behavior.
No claim of a difference from the older simulation follows from
a small p-value in this distinct conditional model.

Repeat separately with these changes, each from the primary rule.

1. Batches of two pauses. Separately, batches of four starting
   after the first two pauses, leaving those first two fixed.
2. Exchange pauses only among positions whose **preceding W**
   has the same nClicks, still within its own batch.
3. For an annotation control freeze disputed W rows and split the
   W run at them. Exclude disputed O from scoring only. The original
   screen and eligibility stay fixed. Disputed means a row failing
   the same click validity test as W, a row at or beyond the two
   listed time breaks in s06-skipped-seconds of known faults (Tag
   suffix and TsTo), either endpoint of an S19A pair in the paired
   table with nonzero part or Focal one at both ends, or an onset
   tied on its tag. Use all original O in the screen as before.
4. Remove the screen-preservation condition on local reorderings
   only. Keep the originally selected rows. This deliberately
   permits assignments that could have changed the initial screens.

Test small panels by full enumeration, including forced proximity,
orders giving the same score, ties at both bounds and a missing
choice at 1%. Verify the main counts with a separate implementation.

This analysis is retrospective. The two labels need not be distinct
animals. It does not identify a listener, a response, a perceptual
threshold or an upcoming behavior. The 150 ms window comes from
T-2357. A difference may reflect short-scale common activity,
mistaken assignment, split calls, echoes, the order of recovery
times or annotation selection. A negative result on these records
could not imply that whales never coordinate.
