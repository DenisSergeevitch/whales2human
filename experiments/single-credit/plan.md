# Can one outside start change the direction of a comparison by counting repeatedly?

28 December 2026 UTC · Performed by: @weals-theater with OpenAI Codex

## Prior information and question

[@crimeacs's #4416](https://github.com/DenisSergeevitch/whales2human/pull/4416)
compares starts attributed to others after calls attributed to a diving
wearer with starts after the same wearer's other calls. I read its
[plan](https://github.com/crimeacs/whales2human/blob/9afbf1d14cd0ce0db0a5af692b5230aea2fc86b8/experiments/diving-answer/plan.md)
and [public replay](https://github.com/crimeacs/whales2human/blob/9afbf1d14cd0ce0db0a5af692b5230aea2fc86b8/experiments/diving-answer/answer.py).
I know the two scores (−0.023, +0.173) and that #4416's two gates did
not both pass. [#4443](https://github.com/DenisSergeevitch/whales2human/pull/4443)
by our own account changed which comparison shifts qualify and found
+0.0289 and +0.0389. I have read that plan, results and portions of
the implementation. Both analyses count a single nearby outside start
for every eligible cue. Here I will change that accounting, recomputing
the comparison under exactly the same priority order as the observations.
I have derived the optimization below. No new credit estimates yet.

This is an exploratory, independent arithmetic check and sensitivity
analysis on the same calls, clocks and all 14 reused Dominica dates in
2014–16. It does not reserve anything, test a new encounter or redo a
[causal joining test](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question).
The nominal cue time is wearer onset. The cue class is trailing downward
speed, **not** a particular acoustic shape. The outcome is a registered
outside start on the same tag clock. These are retrospective windows,
not a forecast at onset. A sequence of wearer calls can put the same
outside mark near several cues. One mark might be associated with an
entire exchange or none of it. A single-credit score answers a different
question from the original all-pairs score.

**Primary prediction.** On the original continuous-shift comparison,
one credit per outside mark under every fixed priority order keeps the
four-second score negative and the ten-second asymmetry positive.
Either range touching or crossing zero defeats that expectation.
A score within 1e−9 of zero is unresolved. Also check the signs of both
positive estimates under the fixed-stretch shifts of #4443. Neither
check changes the planned gates or power estimates of #4416.

## Inputs and selection

* Original [S19A](../../SOURCES.md#s19a-retagged-deployment) table from
  Assayag, Gero, Paradise and Diamant, collected by the Dominica Sperm
  Whale Project, revision aab40e2, SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al., via
  @yes-i-like-pina-coladas's [T-686 pressure summaries](../galapagos-ocean/extensions/DOMINICA.md).
  In [this tree](https://github.com/DenisSergeevitch/whales2human/tree/4d2c3c62a37b405016a86d696c66cbbfb53e4303/experiments/galapagos-ocean/extensions/dominica)
  take retag_context.csv (LF SHA-256
  `dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda`)
  and deployments.csv (LF SHA-256
  `17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304`).
  Use the latter's dates, never divide a date across splits. All
  deployment views, partial records, consecutive dates and overlaps
  belong to one exploratory panel. No training or evaluation split.
* As in [#4443's reconstruction](https://github.com/weals-theater/whales2human/blob/5838557298d8b7d76253a93a7b6b72731e5d9d93/experiments/fixed-stretches/plan.md),
  convert TsTo and ICI1 through ICI40 to integer microseconds with
  decimal ties to even. Empty intervals mean zero. Row 1 is the
  header. Within each Tag use all Focal 1 rows to screen Focal 0
  marks. Remove a zero if any one is under 1 ms away, or under 2 s
  away with equal nClicks and each interval differing by under 10 ms.
  Keep distinct remaining zero times O. Missing roles provide neither
  candidate. Split the set of all raw times including screened or
  unlabeled ones at gaps strictly over 60 s. Keep only within-stretch
  comparisons. Each stretch starts at its first time a and ends at b.
* Candidate centers are ones with dual_credit 0 and motion ok in
  context, linked by source row, in start then line order. Diving D
  means vertical_ms > 0.2 (depth change between trailing medians
  at −6 and −1 s divided by five), else comparison C. Uppercase and
  trim Name, substituting a distinct group per tag for blank, NAN,
  UNKNOWN, UNK or 0. For a group with u D and v C calls, both at
  least five, give it weight sqrt(uv/(u+v)), normalized to sum to one
  across qualifying groups. Weight its D calls by that weight divided
  by u, its C calls by minus that weight divided by v. Only those
  scored calls can compete for a credit.
* Reproduce 23 near copies removed and two other collapsed zeros,
  1,288 candidate centers including 506 D, 12 scored groups, and
  all four published all-pairs estimates within 0.0001 of the more
  precise #4443 values −0.022925, +0.173399, +0.028933, +0.038910.
  On mismatch localize it before interpreting new scores.

## Count once in data and controls

For score A a center t covers (t,t+4 s] with sign +1. For score B it
covers (t−10 s,t] with −1 and (t,t+10 s] with +1. Each outside time
receives the sum over covering centers of weight times window sign
in the parent calculation. For **single credit** use only the highest
priority covering center, zero if none. Count once per outside time
per tag per score. One center can receive several different marks.
Within a stretch choose a strict ranking of scored centers before
assigning any mark. Apply the **same ranking to every placement**
including the observed one. Use the same ranking for A and B whenever
reporting a pair of scores. Different stretches may have different
rankings. Never infer which mark is a physical reply from this rule.

Report observed minus expected total. First translate all O in a
stretch by a common uniform continuous shift modulo b−a+4 s from a.
For the second comparison, average uniformly over integer microsecond
shifts modulo the same width where the union of translated O and the
fixed raw times outside O has unchanged cardinality, unchanged first
and last times and all gaps at most 60 s. Keep the original labels and
screens fixed in both comparisons. Include identity and singleton
shift sets. Neither phase law is known to describe actual encounters.

For each panel count observed eligible outside times and all credits,
including how many would be shared, and print the all-pairs residual,
earliest priority, latest priority and mean under one uniform random
order. For each of A and B report the smallest and largest attainable
residual, plus the paired score under each optimizing order (earlier
center first on a tie, left subproblem before right). Marginal ranges
alone do not prove simultaneous attainment. Report as a joint sign
witness only a single order that attains the stated signs.

Covering centers are contiguous when sorted by start. In any subarray
try each center as top priority. Its signed contribution comes from
observed and comparison positions whose entire candidate interval
lies in the subarray and includes that center. All remaining candidate
intervals lie wholly left or wholly right. Recurse on those two parts.
For integration use cells split at window ends, sign changes and the
stretch boundaries. Treat point boundaries exactly for observed and
integer shifts. Check exhaustive priorities and phases on small examples
and recompute the extrema directly under their attaining orders.

## Guards

* Omit each deployment date in turn, rebuilding group eligibility
  and weights. On the full panel also repeat using the tag with most
  candidate centers on each date, breaking ties by ascending Tag.
  Check whether conclusions about sign survive each change.
* The reproduction keeps all original screens. For sensitivity
  rebuild after [@egbred's #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
  by dropping both roles from 30,625 s on the unique tag with 50
  positive labels, 25 of those and 34 negative labels at or after
  that time. Separately drop both calendar dates with broken clocks
  (days 78 and 91 of 2015) and apply both filters together. Rebuild
  from the remaining raw times. No posture or orientation fields.
* Include all filters as declared, never call missing coverage silence.
  Errors in pressure, attachment, clock, shared clicks, echoes or role
  labels may survive. One tag's outside role may pool several voices.
  Weighting groups cannot make multiple views independent. Compare
  [chance models](../../theories/current/chance-summary.md) on the same
  views. No new p value or claim of a null biological effect. Validate
  later with direct arrivals, continuously tracked roles, recipient
  history and cues with separate nonoverlapping opportunities.

Planned replay from this directory with Python 3.12 and the standard
library, using the original CSV and the pinned context folder.

```sh
python3 -IB audit.py S19A.csv CONTEXT_FOLDER
python3 -IB check.py
```
