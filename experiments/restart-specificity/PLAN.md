# Does a regular-click restart select better moments to use movement?

T01 · @maximlafe with Codex · exploratory audit · 2 January 2027

In [#5368](../../theories/current/paired-search-restart.md) seven
restarts and four continuing pauses in a close pair gave 0.024421
Brier gain without one binary disagreement. [#5652](../norway-clock-decomp/results.md)
located the +20 s reversal mainly inside retained windows. Both
results, the small counts and nominal clock gains are known. Same
spent groups. A gain could come from reweighting movement at
arbitrary moments with the same directions of travel. Does the
observed restart mask beat those allocations on the very same rows?
An informative restart should consistently select more useful moments
than schedule changes preserving both motion signs.

## Frozen reconstruction

Adopt the complete [eligibility and fitting specification](../recheck-paired-search-restart/plan.md)
and [#5652 implementation](../norway-clock-decomp/analyze.py) at
e3b64d961dabcf7c701f77f16fee811e87a53b3b. Inputs and code pinned in
input.sha256. S2648R, Alec Burslem, Patrick Miller and Saana Isojunno
(CC BY 4.0, OSF g698z v1), #3107 RC extract and #3847 minute extract.
S160W, Paul J. Wensveen and colleagues, Supplementary_data.Rdata at
0a36e4c7cccc514bf19796b3ae5f087bda9d4904, SHA-256
aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
No R execution, external file and case records stay local. Credit
3S field and acoustic audit teams. [Source ledger](../../SOURCES.md#s2648r-norwegian-sound-intervals).
No new encounters or reservation.

Use all scored windows for 241a/b, 29–30 August 2019. Keep both
directions of this single encounter together. Training on 182a/b,
186a/b (July 2017) and 259a/b (September 2019) at recorded times
only. A has a wearer-assigned regular-click annotation. B's outcome
is whether pressure depth increases between native t and t+60 s.
At t use B motion through t and A motion only through the last
available point at or before q=t−80 s. Use native timestamps,
never align minute indices. The qualifying prior A span ended in
[q−60 s,q], with no span ongoing from before q. Compare restarts
in [q,t−20 s) after gaps of 20–120 s to continued pauses. Both
wearers must be deep for the three observed points. Use the parent
common coverage, exposure fields, Baseline plus sonar screens and
censor, including its 20 s guard. No compass, stroke, model state,
BUZZ_pres, blackfish flags or 255d depth used. The calibration tags
have full-minute least depth, available at minute end. The close
tags have point depth. Partial coverage is not silence. No forecast
identifies arrival, reception, behavioral onset or causation.

Use the same C history probability from standardized ridge (slope
penalty 10, unpenalized intercept, clipped .05 to .95). Compare
Brier loss C to F multiplying odds by 2 for positive earlier A
step, 1/2 for negative, 1 for flat, only at restarts. U does this
on every issue. Mean over rows within B then equally over B.
Require reproduction of 11, 7, 0 binary disagreements, +0.024421
to six decimals and −0.011429 when shifting 241b alone by +20 s.

## Allocation test

For every scored row let g be loss C minus loss U. Fix all rows,
predictions, outcomes, sample weights and movement. A placebo mask
selects rows on which to apply U, preserving the number of restarts
in each stratum exactly. Enumerate all subsets and their Cartesian
product with uniform weight. Compute the share of gains ≥ actual
minus 1e-12, including the actual allocation, plus min, mean and
max, and number of rows where both assignments are possible.
This is a finite specificity check. Masks may not be realizable
as sound trains. They are not independent encounters or a biological
null distribution. Keep the same full model C throughout.

* Main strata are B identity, sign of A's prior step and sign of B's
  last step through t. This last sign can already reflect the cue.
  The question is whether timing adds to available movement at issue.
* Report coarser controls by B alone and B plus A sign. Also restrict
  to B plus both signs and whether B was searching at q. Do not select
  the most favorable result. For the main strata delete each nonempty
  30-minute UTC block separately at recorded times, recomputing the
  direction weights and quotas. Report lost directions.
* Candidate specificity requires ≥20 possible main masks, ≥5 mutable
  rows, actual gain >0 and actual upper fraction ≤.05, strictly
  above mask mean after every block deletion with both B retained.
  If fewer than 20 masks the test cannot pass even in principle.
  Retire this evidence for timing specificity if the rule fails.
  Do not lower #5368's own support requirements or interpret failure
  as absence of response. A positive diagnostic alone cannot pass a
  listener check. For a fresh test first count available allocations
  and independent encounters blind to outcomes.

## Time uncertainty and verification

Move 241b as a whole by each integer multiple of 0.1 s from −20 to
+20 s inclusive. Rebuild windows and scores using training fixed
at zero shift. Report the first tested shift in each direction
changing membership, restart assignment on a common row, A motion
sign on a common row, and sign of the gain. At ±20, ±1, ±0.1 and
zero repeat the main allocation test. Summarize gain ranges and
number of nonpositive settings at |shift|≤1 and ≤20 s. The inner
range probes subsecond sensitivity motivated by [#505](../../theories/current/pressure-time.md)
and the [ship comparison](../click-imprint/pings.md). Neither range
is a measured error bar. No treatment of settings as independent.
Do not optimize clocks using outcomes.

Test a single forced mask and a two-choice mask synthetically.
Recompute the original score and mask counts separately, using
independent combinations or a full binary scan. Check truncated
forecast histories through t and compare at the parent anchors.
Report probability score, action conflicts and support separately.
