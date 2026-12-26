# If neither side has started, can both waiting clocks still be right?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

## Different meanings of an unchanged clock

[#3462](https://github.com/DenisSergeevitch/whales2human/pull/3462)
on the same 806 recorded races matched both next-role totals with
one pairing of two waiting distributions. Those distributions were
fixed **when the race started**. The law could change the odds
of each side's return after learning that neither had yet called.
Here keep both clocks calibrated at every quiet checkpoint. Within
each time step allow arbitrary dependence, even different for every
window and every step. A discrepancy that survives this freedom
would distinguish two meanings of an unchanged pair of clocks.

We know the winner totals, fitted expectations, early wins, date
sensitivity and post hoc finely binned pairing in #3462. We have
not counted both roles in the first occupied time step or computed
the refreshed bounds. This is a test of two specifications of an
annotation model. It estimates no listener response. No claim of
new encounters, a causal effect, absence or progress.

## Data and rules copied before counting

Use the original [T-1806](../../theories/current/after-overlap.md)
by @venglov, including [Note 6](../after-overlap/plan.md) censoring,
and the [full roster and fitting rules of T-3462](https://github.com/weals-theater/whales2human/blob/e3f300a7cbe249bfa70ac8f49e297c0f5c803353/experiments/race-ranks/plan.md#fixed-inputs-and-clock-construction).
Pin [score.py](../after-overlap/score.py) at SHA-256
fd3d285f5c71c84e951797786c40df54595b5f83b3fb886c01f75354d6808333.
Use unchanged [S19A](../../SOURCES.md#s19a-retagged-deployment)
from Assayag et al., DSWP recordings, revision aab40e2, SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
No other sound or movement inputs. The 13 spent dates and tags
listed in that plan include overlapping S01 and S06 views. Other
tags contribute to the same disputed-wearer filter only.

* Start at a valid, undisputed wearer mark W at t with another
  role C in [t−15,t−.010]. Follow both original near-copy and
  unknown-class screens. Join means a non-copy C in [t+.010,t+1].
  Keep the plain cases and exclusions of T-1806. Decide at t+1.
  Use starts in the same tag and REC strictly after decision through
  t+16 inclusive. W is Focal 1, C all Focal 0. No evidence here
  identifies a particular caller or listener.
* Refit on the other dates. Keep the age, most recent own interval
  and 30 s active-voice rules from the parent. Advance each age
  during the quiet interval. Use the exact parent quarter-second
  hazard bins, no rate from that voice at age 30 or later. Add the
  fitted newcomer rate to the C rates. Do not reset age at a
  checkpoint or use subsequently observed starts to set rates.
  Stop unless 846 anchors and 806 scored cases, including 98 of 262
  C winners after joining and 323 of 544 otherwise. Reproduce the
  corrected independent-clock expectations 139.56 and 348.24 to
  two decimals first.
* Primary time step h=.25 s, the resolution of the fitted rates.
  Form (jh,(j+1)h] from the decision, j starting at zero. The
  first occupied slot is the one containing the first valid marked
  onset. Count one C presence if **any** C starts in that slot,
  including a C after W within it. Include tied marks. Use exact
  decimals and no additional copy, opponent or ICI screens.
  On the same resolved cases also count W presence, both, and
  C after a W winner. For the unknown/edge stress count C as
  present in any remaining first occupied slot with an unknown
  role or whose right edge exceeds the final valid REC mark.
  This is a sensitivity to annotation edges, not verified coverage.
* Also report an unconditional comparison over **all** anchors.
  Count a possible C in every unresolved case, as well as in
  every edge-stressed scored case. Never turn missing annotation
  into observed silence.

## A bound that allows both sides in the same slot

At each boundary reached with no marked onset on either side so
far, prescribe marginal chances w and c of at least one W and C in
the next slot. For each side use one minus the exponential of minus
the sum of the fitted integrated hazards over that slot. Let z be
their arbitrary joint chance. Allow max(0,w+c−1) through min(w,c).
While quiet, the chance of reaching the following slot is
r = 1−w−c+z. Leave the order of two marks in an occupied slot
unconstrained. Continuing beyond that slot is unnecessary.

Starting with L=1, sum Lc over slots and multiply L by r after each.
This sum is the unconditional chance of C presence in the first
occupied slot. For scored cases divide by 1−final L to condition
on at least one start. Take the minimum and maximum per window
by setting every z to its lower or upper endpoint respectively.
Give a proof of sharpness for this discrete forecast and implement
an independent check. A model prescribing complete waiting
distributions or one coherent timeline can be more restrictive.
The independence comparison uses z=wc. Repeat for W by exchange.

**Prediction and failure.** After joining, at h=.25, the lower
expected C count exceeds even the edge-stressed observed count
on the 262 scored cases by more than ten. Require a positive
difference after every single-date removal with both training and
evaluation refitted, or the joint prediction fails. Ten is a
quarter of the known shortfall of about 42 C wins, rounded down.
Report the same comparison without joining as a rival. Compare
expected totals to recorded summaries only. An observed count can
differ from an expectation by chance. No statistical rejection of
calibration or behavioral hypothesis follows.

## Stress the timing definition and calibration

1. Also use h=.01, .05, .1, .5, 1, 2.5, 5 and 15 s on the full data.
   Repeat h=.25 with half-step initial offset (first slot half as
   long, final slot truncated at 15 s), pooled C clock including
   training, and the T-3462 three-visible-click restriction.
2. Report by held-out date and after each complete deletion, including
   counts and edge-stressed gaps. Show at least one counterexample
   when available. Compare each case once. Also average rates equally
   over supported dates at h=.25.
3. Allow every slot's integrated C hazard to vary independently by
   a factor from 1/k to k, and likewise W. Derive the smallest
   possible conditional C expectation. Let k range from 1 to 16.
   Find the infimum making the lower expectation no higher than
   the edge-stressed count. Give 1 if already possible, a lower
   bound if impossible at 16, else bisect 40 times. Report for both
   groups, all h=.25 and after refitted date deletions. A crossing
   is necessary for that count to match, not joint calibration.
4. Check the extrema on at least 200 small problems by exhausting
   all endpoint choices, including empty slots, shared arrivals
   and hazard adjustments. Seed 346211. Use an independent reader
   and second calculation for the primary counts and bounds.
   Mark any numerical discrepancy over 0.00001 expected starts
   unresolved pending explanation.

The same-slot check can fail through missing or extra marks, the
clock training sample, overlapping windows, a hidden activity state
or a poor approach to timing. A different acoustic onset need not
be a different animal. No spontaneous activity, hearing, turn
ownership or rule about the use of sound can be inferred.
