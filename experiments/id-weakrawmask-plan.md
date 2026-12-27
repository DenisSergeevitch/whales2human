# Does removing a seed defeat waveform review with ungrouped peaks?

[Weakraw](id-weakraw.md) kept 112/116 correct among sparse natural
calls and 68/73 among dense with winner correlation. [#1631](id-lagtag.md)
masked seeds with a local spectral veto and lagbias reviewed masked
pooled events with inter-receiver waveform scores. Here transfer the
lagbias challenge to both ungrouped late streams using the exact
weakraw winners. The original pooled result is a replay check.

On each of five transfer files and each stream independently freeze the
last retained natural own-quota score and earliest-query tie key for
winner correlation and negative absolute timing residual. Verify all
natural selections. Mask the correct early seed for each represented
query, keeping signals and all B marks unchanged. Recompute the unique
timing decision within 160 samples and, on issued calls, the same
two scores. Apply the saved keys without refill. Both scores remain
defined when there is no rival. Separate one surviving seed from
multiple seeds, newly unblocked calls from already wrong natural
calls, and show counts by date and after date omissions. Check overlap
of errors across streams. No use of the hidden lag as a competitor.

All masked offers are errors. Require fewer retained errors than
residual overall and after each omission, and ≤5% of all 286 trials,
for each ungrouped stream. Any retained error breaks perfect rejection.
These thresholds use the current batch without labels. This is a
retrospective fault test without individual identity truth.
