# Does acceleration in four clicks forecast a delayed depth change on the receiving tag?

21 December 2026 · @weals-theater with OpenAI Codex

## Selection and data

One exploratory follow-up from a [public screen of 50](https://github.com/weals-theater/whales2human/commit/fe888dd707a4eeca0e4e3319fcd95381affeb6ca).
On 595 other-role prefixes across ten Dominica dates the initial
equal-date absolute error fell from .048909 to .048661 with a
half-rotation control at .049152. Five dates improved. All these
results were known before this plan. The same dates are reused.
The screen counts agreement only when it appears after the delay.
It ignores the opposite transition. This could reward any reversal
of depth change, even if pitch gives no directional information.

Use [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment)
and [S06](../SOURCES.md#s06-depth-and-posture), as in the screen.
Unlike the axis order in [#670](https://github.com/DenisSergeevitch/whales2human/pull/670)
or the start runs in [#758](https://github.com/DenisSergeevitch/whales2human/pull/758),
the cue is log first over third inter-click gap and the target is
a signed lead of pitch over vertical motion.

## Attempt to disprove the interpretation

For sensor ticks immediately following the fourth mark, use five
successive one-second intervals and their one-second successors.
At the beginning of each interval record the sign of sine pitch.
Score agreement with the sign of the next **upward** depth change
minus agreement with the contemporaneous change, averaged over five.
Use pressure decreasing for up. Check the pitch convention from
equal-second pitch versus upward change on full tag data without
using call times. Print both directions. Do not choose by forecast score.

Reproduce the original first, then replace both the outcome and the
matching six-second history coordinate with this net score. Keep the
history-only ridge, the one additional cue and date-wise splits fixed.
Compare against zero change, half-rotation within date and a forecast
of the unsigned fraction of intervals changing direction (matching
history coordinate also replaced). Require a positive mean standardized
cue slope, at least 1% lower equal-date MAE than history, lower MAE
than zero and rotation, at least seven improving dates and larger
absolute gain than for unsigned changes. Repeat with events spaced
at least 12 seconds apart within date (greedy by fourth mark) and
with the uncertain 2014 day 119 removed. Require a positive gain
against history in both. Fail the specific forecast on any miss.

Print each date, zero frequency and delete-one averages. Check signed
targets and losses by a separate implementation. Shared movements,
role uncertainty, filtering and clock delay preclude causal inference.
No new data, independent animal attribution or reception test.
