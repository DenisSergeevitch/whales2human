# Is there information even between two successive waits?

25 December 2026 · @weals-theater with OpenAI Codex · Exploratory

A marked start by another role A helps pick out a wearer start B among
many comparison times on one tag ([#737](../../theories/current/wearer-join.md)).
Is that because A identifies a busy episode, or is the cue precise enough
to pick the shorter of two adjacent B waits **in that episode**? In the
latter case adding A should improve the conditional choice within those
pairs on both panels. We partition the original log gain without moving
clicks, changing sets, or fitting to a selected set of close pairs.

The [joining guide](../../theories/current/joining-summary.md) retires
another test of one-second joining as evidence for hearing. This is an
audit of what the existing score distinguishes. [#740](../../theories/current/onset-direction.md)
changed comparison sets. [#865](../../theories/current/lead-placebo.md)
used later onsets as a challenge. The two-second shifts in #737 preserve
local activity but move cues. Our [#2914](https://github.com/DenisSergeevitch/whales2human/pull/2914)
split count from placement at fixed deadlines. Here each event has its own
comparison set and each candidate its own clock. The unit of local evidence
is an adjacent pair of waits. No independent receiver, new reservation,
causal interpretation, or progress check. We saw previous results, cohort
counts, #1062, related PRs and these recordings in earlier audits. We have
not measured this decomposition or adjacent accuracy.

## Rebuild the original comparisons

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2, Assayag,
Gero, Paradise and Diamant, [S01](../../SOURCES.md#s01-dominica-dialogues)
DominicaCodas.csv from Sharma et al. for dates, and [S04](../../SOURCES.md#s04-may-recordings)
launch worksheets, Gubnitsky et al. Dominica Sperm Whale Project fieldwork.
All dates spent. Adopt the [#737 plan](../wearer-join-plan.md) as rebuilt
in [#865](../lead_placebo.py) and its [May code](../lead_placebo_may.py).
Use the latter readers, flags and intervals as frozen here. No mixing of clocks.

* S19A. One unit per Tag. Read TsTo and sequential ICI up to min(nClicks−1,40),
  stopping before a blank or nonpositive gap, exact 10⁻²² s ticks. Complete
  means nClicks≤40 and that count reached. An incomplete A blocks from its
  last known mark through 7 s later. Use the modal S01 date per tag via
  codaNUM2018 (strip trailing .0, normalize / to -, first observed on ties).
  Keep all views together on each date. Focal=1 marks B, 0 marks A, blank
  neither. A can pool several animals.
* S04. Take all 27 [launch files](../inputs.sha256), excluding overlapping
  views sw140b_Coda_19, _21 and _26 from the larger collection. Each sheet
  is a separate unit. After the header of the first tab, column A supplies
  count and B role, numeric cells from E onward supply seconds (exact
  binary, ticks 2⁻⁶⁴ s). Skip blank count or no marks. If any remaining
  role is outside {0,1}, clear all roles in the sheet. Complete means
  stated count reached exactly with ≥2 marks. An incomplete row blocks
  from first mark to last plus 7 s. First six filename characters give tag.
  140a and 140b share 20 May 2018, 143a is 23 May 2018.
* In each panel, flag both rows on different tags on one day when at
  least one is B and stated count and available gap count match, every
  gap within 2 ms inclusive. Within a unit sort by start then source line,
  header 1. A new cluster begins when the next start lies more than 30 s
  after the running last known click, using all rows.
* Take each complete B end E. Exclude when flagged or a flagged span
  intersects [E−60,E], next B starts by E, or E is blocked. Follow to
  min(E+60, last mark of cluster, next block start, next flagged start).
  The next B is an event if in that cluster, unflagged and starting by the
  limit, then stop at its start. Drop nonpositive follow-up. Keep censored
  waits as alternatives. Use seconds throughout.
* For every event at elapsed time u, take every retained wait on that tag
  with follow-up ≥u, including itself. Evaluate each at its own t=E+u,
  in its own unit. Use Breslow ties, one set per event. Baseline H has
  an indicator of a complete A end in (t−2,t] and natural log one plus
  counts of complete A ends in (t−60,t−2], A starts in (t−60,t−1] and
  unflagged complete B ends in (t−60,t]. Include flagged A. H+A adds
  any A start in (t−1,t]. These are retrospective marked events.
  The one-second flag includes ties.
* Fit each model separately, maximizing summed natural log probability of
  the observed member under softmax of raw linear scores within each set
  minus half the squared slopes. No intercept or standardization. For
  each S19A date fit on all other dates, score all events on that date.
  Freeze full-panel S19A fits to score May without retraining. Weight
  events equally within each panel. Require 1,002 waits / 959 events,
  262 exposed events, sum of exposed fractions 135.90 ±0.01 and held-out
  gain 0.06543 ±0.00002 nats per event in S19A. Require 258 / 248, 53
  exposed and 28.14 ±0.01 in May. Stop on disagreement before interpreting.

## Partition before scoring

Order retained waits within cluster by origin B time. Two successive waits
link only if the first ended in an event whose complete B end is exactly
the next origin E. Break chains at any failure. Within each chain pair
positions (1,2), (3,4), ... and repeat with (2,3), (4,5), ... . Leave
unpaired waits as singletons. Use both partitions equally. Fix these
groups before restricting to members still under observation at elapsed u.

For each model sum exp(score) over all members S, the case's cluster C,
its pair P (intersect both with S), and the case itself i. Factor the
case probability as mass(C)/mass(S) × mass(P)/mass(C) × mass(i)/mass(P).
Subtract H log probabilities from H+A at each level, average the two
partitions, then average over all events. An empty alternative contributes
zero local gain. Verify the sum against the original score event by event.
Report singleton frequency and the local contribution also per contest
(each partition-event with two survivors counts once). A tie can yield
two contests. A censored competitor still observed at u can enter.
Report strictly unequal pairs of two observed returns separately, including
case wins and losses by the A flag alone when exactly one side has A.
For example, waits of 3 and 5 s compete at elapsed 3 s on both clocks.
We do not use the winning time as an advance forecast horizon or interpret
this as an absolute start probability.

## Falsification and follow-up

One primary comparison, the local H+A gain per contest. To count as a
local predictive lead require ≥0.01 nat per contest in **each** panel
(about a 1% geometric probability improvement), ≥50 contests in each,
positive gain on both May dates and a majority of S19A dates with ≥10
contests, positive after omitting each S19A date from training and evaluation
and redoing held-out fits, and positive for strictly unequal observed
returns alone on both panels. Require positive local gains on both panels
for the following two challenges individually.

1. Remove other rows with any mark within 1 ms inclusive of any B mark
   in the same unit from the cue list alone. All other inputs unchanged.
2. Exclude very close starts from the cue by using (t−1,t−0.2] instead.
   Evaluate all four H features at t−0.2 for this comparison. Use exact
   decimal endpoints in S19A and floor tick counts for fractions in May.
   A shortened past window cannot certify a response time.

A nonpositive primary gain on either adequately supported panel fails
the prediction. Anything missing a gate is inconclusive. No separate
discovery claims, significance tests or choice among windows. No
unlisted call is interpreted as silence. A positive result would show
local predictive resolution only. Alarm, common tempo, a third source,
collisions and incomplete annotation could still generate it.

## Diagnostics fixed before new scores

* Report dates, tagging units, cluster counts, largest local win and
  loss, full losses and all components. Compare the two pairing offsets,
  earlier and later winners and restrict to pairs whose origin ends
  differ by ≤10 s. Repeat scoring with equal weights over contributing
  dates. Include the trivial control of a constant added to every
  member in each cluster (unit slope on cluster index modulo two).
  Both finer contributions must be zero for that artificial change.
* Test the [lead challenge](../lead-placebo-plan.md) with the same H and
  a separate fit for A in (t,t+1]. Also fit H with both directions and
  score adding past to future and future to past. These are offline
  diagnostics. As in #740, a later flag can overlap another B start's
  earlier flag. Keep eligibility fixed. For the buffered past comparison
  use an equal-width older flag (t−2,t−1.2] and a mirrored future flag
  [t+0.2,t+1) separately with the same shifted H.
* Compare the original pair gains to the result from replacing H by
  equiprobable choices and multiplying the odds of an exposed option by
  two, without fitting. Check the direction on strictly discordant pairs.
  Report exact best and worst possible local gains if one must choose a
  **disjoint** collection of adjacent contests of maximum cardinality
  within each chain of comparable edges. An edge qualifies if both returns
  are observed and lengths differ. Weight each chosen edge once, preserve
  the fits, optimize over matchings by path dynamic programming. This
  range concerns thinning at fixed predictions, not a sampling interval.
* Check transfer excluding the two contested sheets sw140b_Coda_27 and
  sw143a_Coda_8 before flags, and separately include the three overlapping
  May views for duplicate screening only as in #865. Do not change the
  primary panel. Report deletion of each scored May sheet from the set
  of contests at fixed predictions.
* At fixed local comparison rows test the scoring instrument under a
  binary choice with probability given by H and under a planted doubling
  of the exposed option's odds over H. Use the original orientation
  (the observed member first), strict two-event edges, no refitting.
  Evaluate both fixed models on both possible choices and compute expected
  local gain exactly. This checks score sensitivity only. The pairs share
  histories, so no animal-level power or false-positive claim.
