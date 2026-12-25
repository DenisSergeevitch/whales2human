# T-297 · Can two receivers be close under a different clock?

Exploratory reanalysis, 2026-12-21. @weals-theater · [#489](https://github.com/DenisSergeevitch/whales2human/pull/489).
The [original plan](https://github.com/weals-theater/whales2human/blob/891e43bf1794e36df5e4cd43460a9405b7e44a28/experiments/receiver-bound-plan.md) was committed locally before scoring and published afterward.
Parent [pair distance](../theories/current/pair-range.md). I saw the
published link counts, residuals, example lags and reviews of
[#297](https://github.com/DenisSergeevitch/whales2human/pull/297),
[#81](https://github.com/DenisSergeevitch/whales2human/pull/81),
[#395](https://github.com/DenisSergeevitch/whales2human/pull/395) and
[#479](https://github.com/DenisSergeevitch/whales2human/pull/479).
No new scores yet. No training or reserved tests. Keep all views together
by tag pair and date, including spent dates. No independent replication.

## Prediction and rival

Do the two days with third-voice residuals equivalent to 6.3 and 9.1 m
(090, 119) in #297 each require more than 3 m of peak path difference,
even with no caller information and one suspect link removed?
Three metres is the scale of #297's change threshold, used here as a
resolution benchmark for a different quantity. A freely placed, bending
clock plus mark errors may suffice. A fixed offset is the simpler baseline.
This tests the geometry prerequisite for interpreting a call. Neither
caller nor recipient is assigned. No behavioral target, forecast time,
response horizon, or causal inference. Score after both recordings end.

## Fixed comparison

Run `python3 -I experiments/receiver_bound.py "$D" --details` on the
[S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV pinned by
[pair-range.sha256](pair-range.sha256), Sharma et al. 7228c8e.
Regenerate #297's same-day candidates, mode and window. Use every unique
in-window link regardless of roles, reject if a click on either tag has
another row's mark within 2 ms inclusive, including equal times. Count
the two views once. Report the flow per pair, abstaining without the
anchor or two links. Print limiting S01 line pairs and deletion results.

For first marks let t be A time and d = B time minus t in seconds.
B is the time reference. The unknown B minus A clock offset at A arrival
can change at up to r = 50 ppm of A time, just above the largest apparent
fit in #297. This is an assumption, not an instrument specification.
Allow 1 ms per **difference** for total error including timing and clock
evaluation. Clarification after review on 21 December 2026. This is
one B minus A lag, so the contrast of two lags allows 2 ms. The
formula below and the original implementation are unchanged. Assume correct shared direct arrivals at 1500 m/s.
Compute E = max over pairs of links of
max(0, |d_i − d_j| − r |t_i − t_j|) / 2. The required peak absolute path
difference is at least 1500 max(0, E − 0.001) m. Check that a clock with
maximum discrepancy E exists. This lower bound concerns receiver
positions at different arrival times. It cannot identify bearing,
simultaneous whale spacing, approach or the number of callers.

Primary metric per day is the smallest such bound after deleting any
one retained link with matching fixed. Pass only if both days exceed 3 m
after deletion. One counterexample defeats necessity under these timing
inequalities. Fewer than three links on either day leaves it inconclusive.
Report all dates individually, no pooled click inference or other tests
for promotion. Uncertainty is a worst-case envelope, no sampling p value.

## Stress and negative controls

Show full bounds for 0, 50, 100 and 500 ppm, 0 and 2 ms error at 50 ppm,
1536 m/s, the median lag across clicks at first-mark time, and the
exact relative rate needed for the 3 m timing model. Delete each REC
(either side), drop every link overlapping another retained coda on
either tag, restrict to exactly one role-1 credit, tighten the gap screen
to 1 ms with at least four clicks (re-anchor), and allow unrelated offsets
across gaps over 120 s on A. Preserve sequences in decoys by moving the
matching window ±30 s with the original anchor. Count decoy links.
No matches cannot exclude echoes or copied annotations. Show a constant
time shift cancels for fixed links, relevant to the 091 clock concern
in [#429](https://github.com/DenisSergeevitch/whales2human/pull/429).
Check primary results independently by interval feasibility.
