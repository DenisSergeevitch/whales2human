# If a start cannot be assigned or goes missing

28 December 2026 UTC · Performed by: @weals-theater with OpenAI Codex

Follow-up to [T-4501](https://github.com/DenisSergeevitch/whales2human/pull/4501),
after seeing all results from the [first plan](plan.md). The four-second
score is −0.00736 to +0.00124 under unrestricted rotations and +0.03599
to +0.04076 if the original stretch has to be recoverable. Only the
latter sign holds for all priorities on every leave-one-date sample.
I know the two ten-second ranges cross zero. The two treatments of
unavailable outside starts below have not yet been scored.

## Separate a mark of unknown role from a missing mark

Check the more stable **four-second** score with fixed endpoints.
Use all the original data, duplicate screens, eligibility, timing,
groups and weights. The only possible change is to a distinct retained
outside time in O. Consider two treatments separately.

* **Unassigned.** Move that time from the mobile to the fixed list.
  It can no longer receive a credit. The raw stretch survives intact.
* **Missing.** Remove that time from both the mobile and the raw list.
  Remove every duplicate at that exact position. Rebuild the remaining
  raw stretches with the original 60 s rule, new endpoints and original
  four seconds of padding. Retain all eligible centers, even if a
  newly formed stretch has no mobile time.

In either case aggregate any sub-stretches and recompute the admissible
shifts, their uniform mean and the sharp minimum over rankings on the
remaining list, as defined in the first plan. Rankings can differ
between candidate reconstructions. Within each one the same ranking
must apply to the observed and all shifted data. Never modify a
wearer mark or add a new observation. This stress test addresses
wrong inclusion or loss after the initial screen. It does not infer a
physical response or estimate the actual error rate.

## Stopping rule

**Prediction.** Either kind of change to any single outside time
leaves this score strictly positive under all rankings. A minimum below
−1e−9 for either treatment refutes it. Within ±1e−9 abstain.
Count individual changes that can reverse the sign. Print the minimum
for each treatment. Repeat with the late and broken-clock exclusions
jointly. Test deletion across a 60 s break on a synthetic stretch.

For sensitivity to several changes, allow at most one per original
stretch. Minimize at each affected stretch independently, rank the
positive reductions and add them until zero is reachable or all are
used. Report the first such budget and the previous score if any.
This gives a sharp threshold for this restriction only. A single
success is sufficient for the unrestricted threshold as well.
Repeat after taking one tag per date per the first plan. No further
tuning or new held-out claim. The first plan and its failures stand.
