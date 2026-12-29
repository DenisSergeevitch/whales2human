# Can two whales that never hear each other pass T-124?

28 December 2026 · @rocketmandrey with OpenAI Codex. **Exploratory
counterexample**, fixed before running this comparison. The published
scores, the own-cycle result and a suggestion of about half the shuffled
rate under common starts, with a miss after removing close starts, were
already known. No new dates and no change to any frozen test.

## What would distinguish the claims?

At the end of a listed coda, how often does the next onset belong to
the other role and fall in the next two seconds? In W the tag hears
an incoming coda and then records its own wearer's start. That gap
has no added round trip. In N the wearer calls first. The shortage in
W argues against a round trip as the explanation. It need not mean
that either whale holds back on hearing the other. A common event
could start both while each waits for its own next opportunity.

I will test whether this mechanism can produce both low ratios
without any access to the other animal. Then try to break it by
deleting the nearly simultaneous starts and by checking their
frequency. Matching the unfiltered score alone is insufficient.
This tests the interpretation of [T-124](../../theories/current/reply-gap.md)
by @siriusfreak. It is not a live forecast. Adjacency, the future
endpoint and the voice screen can be known only later.

## Data and replay

Reuse only the [S19A table](../../SOURCES.md#s19a-retagged-deployment)
from the Dominica Sperm Whale Project, retagged by Assayag, Gero,
Paradise and Diamant, revision aab40e2, SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
These 2014–16 tags overlap S01, T-124 and T-465. No split or fitting
of a whale effect. No S04. Use [the original scorer](../reply_direction.py)
and [voice code](../ipi_roles.py) on main at f1c4ade54, including
their current handling of missing pulse intervals.

* Use one clock per tag, TsTo and Duration in seconds. Normalize
  Hebrew March and May before pooling by date. Exclude tags with no
  Focal=1.0. Link within dates across each pair of tags for equal
  click counts of at least three with every gap differing by less
  than 2 ms. Take the first densest inclusive 2 s offset window
  (sorted left endpoints), require five candidates and keep links
  within 1 s of its median. Match greedily by smallest maximum gap
  difference, then distance to that median, without reusing a row
  in this tag pair. Drop both rows when both are focal.
* W is the remaining focal role. Use the median of positive IPIs
  excluding 65535 per coda, then the tag median for ten or more
  such focal codas. If available require W to have a value within
  0.10 ms inclusive. Otherwise retain unchecked focal rows. O pools
  all nonfocal codas. These are labels. Surface omissions, duplicate
  marks across tags, shared clicks, echoes, misassigned roles and
  multiple whales in O remain possible. No silence inferred.
* Sort starts within tag, retain adjacent opposite roles with gap
  from previous end at most 10 s. A negative gap is overlap, 0 to
  2 s inclusive is a turn, the rest a wait. Per date require ten
  pairs each way. Within bouts split at start gaps over 30 s, retain
  each role's first onset and duration, independently permute its
  successive start intervals and its remaining durations. Recount
  inside each original bout. Sum observed and mean shuffled counts
  over surviving dates before dividing. Repeat from scratch after
  deleting every O with a W onset within 0.5 s either way on its tag,
  including O without IPIs. Rebuild bouts and reapply the date rule.
  Report also the filtered score on the original dates.
* Original shuffle 1,000 times with Python Random(0), sorted tags.
  Use 2,000 whole-date draws with replacement, Random(1), drop
  undefined log contrasts, take sorted positions floor(.025 n)+1
  and floor(.975 n), one based. Report leave-one-date-out values.
  Report any difference from 144 each, about 291.8/287.3 expected,
  446 deletions and the 0.67/0.70 sensitivity. Also check using a
  separate scorer with fresh permutations. No inference from a
  discrepancy in the third decimal.

## Two silent clocks

The dates below are **synthetic**. The two simulated whales can
respond to an unobserved event. They have no path from one voice to
the other. Neither reads or censors the other's times.

1. Form an empirical library from all screened tags on the original
   qualifying dates. For consecutive W starts on a tag keep intervals
   from previous duration + 0.5 s through 30 s. Pool by interval,
   including the heavy date. The half second allows independent timing
   errors without a whale overlapping itself. Draw a spacing with
   replacement. Draw a duration independently for each role from the
   library of preceding durations that fit the spacing minus 0.5 s.
   As a stress test repeat both rules with 2.5 in place of 0.5.
   This deliberately builds in at least two seconds of own recovery.
   It is an extreme construction, not an estimate.
2. Each panel has ten dates of four separate blocks each. Each block
   has 32 opportunities per role. Draw a first offset uniform on
   [0,10] s, then advance by the independent spacings above. For a
   shared block both roles use the same offsets and spacings.
   Otherwise use independent schedules. For each role independently,
   add uniform jitter from −0.25 to +0.25 s to each onset, and
   independently retain each opportunity with probability q.
   A skipped opportunity never changes later ones. Separate blocks
   by more than 30 s. Split bouts again inside them as on real tags.
3. Main illustration q=1 with half of the blocks shared (two per
   date), plus independent-only and all-shared endpoints. Try to
   falsify it with the share of O starts within 0.5 s of W. Also
   simulate q=0.5, so even at shared opportunities one animal may
   start alone. For each library and q, use 4,000 independent and
   4,000 shared blocks to estimate the two endpoint close shares
   a and b. Let h be that share on real tags over the original
   qualifying dates. Fix f = (h−a)/(b−a), clipped to [0,1], and
   use independent Bernoulli(f) choices per block. Flag extrapolation.
   This calibration uses no turn count. Compare the two q values at
   the same h. With q=1 a shared block loses all O at the half-second
   screen. With q=0.5 the screen can leave O obeying the common clock.
4. For each library use the three q=1 illustrations and both
   calibrated cases. Generate 200 panels per case, 32 fresh shuffles
   per panel and screen, 2,000 date draws each. Seed NumPy PCG64
   with 124465, use separate child streams for data, scoring and
   calibration. Repeat the real scores with 1,000 independent
   shuffles. Report ratios of sums over all qualifying synthetic
   dates, central 95% of panel scores and the fraction meeting A
   (both ratios below 0.8, both upper ends below 1 and the 95%
   interval of log W minus log N includes 0). Count a panel
   without both scores as no pass. Report unscorable cases.
   These fractions measure the behavior of the score in these
   examples. There is no claim about power for actual encounters.

## Decision and limits

A common clock gives a counterexample to interpreting A as a response
if at least half the panels of a specified scenario meet A. Check
separately whether the real W and N scores, first raw then filtered,
and the real close share fall within their respective central 95%
panel ranges. A miss on any one counts against that scenario as a
description of the data. Passing all is only marginal compatibility.
Report every case, including the deliberately long recovery and the
independent controls. Do not tune a third clock. If only the extreme
recovery works, say so. If none works, do not use this simulation as
evidence against the inference.

[T-465](../../theories/current/own-cycle.md) conditions on elapsed
time in a different wearer risk set. Its 86% is not a correction
factor for the 144 turns. [#104](https://github.com/DenisSergeevitch/whales2human/pull/104)
uses a coda-length window and checks role assignment and bouts.
[#208](https://github.com/DenisSergeevitch/whales2human/pull/208)
proposes a two-tag instrument that [failed its development
gate](../../theories/current/own-tag-reply.md). [T-1806](../../theories/current/after-overlap.md)
compares who calls next after a joint start and [T-3006](../../theories/failed/reply-adjacency.md)
changes adjacency. None of these is this no-hearing construction
with both T-124 directions and re-screening. None makes the tags
here independent observations of identifiable listeners.

### Implementation note, 28 December, after the original replay only

The original replay gives 421 close O of 2,193 on qualifying dates
(446 of 2,353 on all dates). Compare that 421/2193 to the simulated
share on dates eligible before deletion. For calibration blocks only,
estimate each endpoint over all O (no date threshold). For each panel
rebuild the eligible dates after the cut. Use empirical order statistics
as above per finite column. Drop invalid log draws. Require positive
observed and expected counts both ways and at least one valid draw
for A. Zero observed with positive expectation is a defined ratio
of zero, even if its log contrast is undefined. Show how many panels
had both ratios and how many had a log contrast. Compare to the
replay including its re-screening (8 dates), without rounding.
Neither synthetic block size nor the number of simulated dates is
an estimate of biological sample size.
