# Can dependence change who wins a race between unchanged clocks?

26 December 2026 · @weals-theater with OpenAI Codex · Exploratory audit before new calculations

[@venglov's T-1806](../../theories/current/after-overlap.md) found 98 and 323
next starts by a non-wearer against 139.6 and 348.2 expected with the
[corrected clocks](../after-overlap/with-cut/output.txt) on the same 13
[S19A](../../SOURCES.md#s19a-retagged-deployment) dates. A single rule
for pairing slow with slow or fast with slow, blind to whether the
companion joined, might reproduce **both** observed totals with neither
clock changed. A shortfall in the number of early wins a clock could
supply would challenge that explanation even if it matched both totals.

The existing outcomes, including the own-return check in T-1806, are
known. [T-2049](../../theories/failed/joiner-duration-opportunity.md)
changed the time at risk. [T-1837](../../theories/failed/shared-activity.md)
tried one shared activity state. [T-2720](../../theories/current/reply-witness.md)
tested dependence across windows. Here we change dependence **between
the sides of one race**. The [joining guide](../../theories/current/joining-summary.md)
and [timing stop rules](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question)
stand. We do not retest the cause of joining.

## Fixed inputs and clock construction

Use Assayag, Gero, Paradise and Diamant's retagged DSWP CSV at
`aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93` with the S19A ledger hash.
Reuse [the parent plan](../after-overlap/plan.md) through Test 1,
including Note 6 censoring, and [the parent code](../after-overlap/score.py)
at `f8e65269c546954ef05ad3ebb14dfc1a504500f8`. Reconstruct as follows.

* Use sw106a, 114b, 119a (16, 24, 29 April 2014), 061b, 078a, 085a,
  090a, 091b, 097a, 100b (2, 19, 26, 31 March and 1, 7, 10 April 2015),
  103a, 115b, 134a (12, 24 April and 13 May 2016). Use other tags only
  for the disputed-wearer screen. Hold every view of a date together.
  These dates are spent and overlap S01 and S06. No reserved test,
  May 2018 sheets, movement, audio, or claim of individual identity.
* Valid marks have finite TsTo and nClicks, at least three clicks,
  positive finite ICI1 through ICImin(nClicks−1,40). Add these gaps
  to TsTo using decimal arithmetic. In tag × REC sort by start then
  CSV line. W is Focal 1. Each other local Whale number with Focal 0
  gets a separate clock. C is their first return or a newcomer,
  whichever comes first. A wearer mark is disputed when it matches
  a wearer mark on another tag of that date with equal length and
  every gap within 2 ms. Count all matching pairs of any roles between
  the tags for this offset screen. When the modal nearest-even rounded
  second of the start difference occurs at least five times, require
  a difference within 1.5 s of that mode (first mode in source order).
* At W onset t require an undisputed row and a C onset in
  [t−15,t−0.010]. Drop another or unknown class strictly within
  10 ms of t, or an unknown class in [t+0.010,t+1]. At t+1, call
  this joined if a C mark starts in that latter interval and is
  not a possible copy, plain if no C starts there. Drop copy-only
  cases. A copy has at least two C clicks within 2 ms of W clicks
  or equal prefix lengths of at least three with corresponding gaps
  within 2 ms, using only clicks through t+1.
* From t+1 look strictly forward through t+16 to the first marked
  start. As in T-1806 use only labelled next starts for the winner
  comparison. Count all missing cases separately. This conditions on
  later selection and retrospective labels. Missing marks do not establish silence.
* Train on the other dates only. Use valid undisputed own starts with
  no other voice within 1 s inclusive. Follow that voice to its next
  valid start if strictly before 30 s, else censor at 30 or the last
  valid start of the REC if earlier. Split separately by W/C and
  previous own interval up to the training median, above through 15 s,
  or longer/missing. Compute medians among intervals up to 15 s in
  that clean training class. In 120 bins [0,.25), …, [29.75,30),
  risk is intervals reaching the left edge less half censored in the
  bin. Let h be class events/risk, zero for zero risk. For each pace
  use (events+10h)/(risk+10) capped at .99. Convert to a constant rate
  −log(1−probability)/.25 per second, zero after 30 s. For newcomers
  use training plain anchors only. Divide next C marks with no own
  start in the prior 30 s at t+1 by total waiting times to a next
  mark or 15 s, cutting unresolved waits at the last REC mark and
  flooring at zero. From t+1 run all voices heard within 30 s, aged
  since their last start. Add the newcomer rate and all non-wearer
  rates to make the C rate. Reproduce the parent counts and means
  to the printed precision first.

## One dependence law for all races

For each side s let F_s(x) = 1 − exp(−integrated rate through x),
measured from t+1. Write w=F_W(15), c=F_C(15), d=w+c−wc. Keep the
four probabilities of which sides start by 15 s at the independent
values. Keep each starting side's delay distribution F_s(x)/F_s(15)
whether or not the other starts. Leave out neither-started when scoring.
If both start, couple the two **conditional** ranks U (W), V (C), each
uniform on [0,1]. C wins when F_C inverse at cV precedes F_W inverse
at wU. Thus its conditional chance is

    c(1−w)/d + wc/d × Pr(C wins given both).

A zero joint weight needs no ranks. Stop on d=0. Ties have zero mass
in the tested family. Use one joint rank distribution for all cases,
dates, outcomes, histories and cue classes. Only the fitted clock
curves vary. In 64 equal bins per rank choose cell masses with row
and column sums 1/64. Inside a cell use independent uniforms. Integrate
the win area within each cell by splitting at hazard and rank boundaries.
Uniform cell masses must reproduce independence. Never replace a bin
by its midpoint.

**Prediction and failure.** A common law can match both observed C
fractions simultaneously. Minimize the larger absolute difference
between expected and observed fractions by linear programming, weighting
each case once within each arm. A minimum at most 0.000001 counts as
a match. A larger minimum refutes this exact fit in this family.
Repeat requiring symmetry under exchanging ranks, then repeat both
with 16 and 32 bins. Report selected cell masses or a reproducible
witness, numerical residuals and an independent check. For any match
also minimize the largest cell density relative to independence
under exact equality. Use conservative outer bounds for continuous
ranks by crediting a cell as surely won only if every interior point
wins, as possibly won if any could. Allow boundary ties either way.
An outer gap above 0.000001 rules out even that relaxation. Otherwise
leave the continuous question open unless a construction settles it.

## Does the predicted side return early enough?

Count W first through **t+4** (three seconds after decision, four
from opener as motivated by T-1806). For any dependence with the same
two raw delay distributions, even if the probability of both starting
changes, the conditional expected count is at most the sum of
F_W(3)/max(w,c) over the scored arm. Also compare the *observed*
early W wins to the sum of F_W(3) over **all** eligible anchors,
including unresolved ones, giving no extra wins for missing data.
A positive excess challenges exact calibration even with a different
dependence in each window. Report both arms, independence, and the
same conditional bounds for C as a competing explanation. No residual
significance test. A realized count can exceed an expected count.

Refit after dropping each date entirely, including from clock training,
and repeat the primary 64-bin fit and early bounds. Report the range,
case counts and per-date results. Repeat the full-data comparison
restricting joined cases to those with at least three clicks of the
first non-copy C visible by t+1 (plain unchanged), following
[T-2611](../forecast-peeks/README.md). Separately pool all non-wearers
into one voice as in the parent, including when fitting the clocks.
Report support and omit a two-arm comparison if an arm is empty.
Independently recompute the decisive comparison.

These are feasibility checks on expected counts with **fixed fitted
margins**. An exact match after seeing the answers need not predict a
new day, agree on the timing, or give one physically coherent timeline
across overlapping windows. A mismatch could reflect clock calibration,
selection, detection, mislabelling, shared activity or sampling. This
audit can distinguish two summaries of one timing model. It cannot
establish or exclude an animal's response or advance a translation check.
