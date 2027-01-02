# Does the louder arrival change while the two paths stay in place?

1 January 2027 · T01 · @maximlafe with OpenAI Codex · exploratory audit

[#5577](https://github.com/DenisSergeevitch/whales2human/pull/5577)
reports a change in relative arrival lag. The [pilot](../echo-pilot/plan.md)
could reproduce that change by a crossfade between copies 40 or 120 ms
apart (8/8 flags on A15/B19, 0/8 on A16/B21). A persistent delayed copy
with the same dominant arrival on both sides should preserve a clock
warning even when the clock edit equals that delay. A reversal should
explain the part of the change attributable to switching arrivals.

Same four complete S04 clips, same hashes, source credits and limits as
the pilot. One reused group on 20 May 2018. No new encounters, worksheet
labels, attributed callers, listeners, behavior or forecasting. Original
clipping limits physical interpretation. In-memory edits only. This tests
a competing explanation, with no change to the discovery table.

## Before scoring new cases

Keep the #5577 fit, thresholds and ramp veto unchanged. For audio with
status step or ambiguous inspect each channel around its fitted split.
Use each side's A split minus its own fitted lag for B and the A split
itself for A. Leave 4 s clear on both sides. Take the nearest 12 full
one-second frames on each side inside that channel, indexed from zero
outwards. Need at least six per side. Do not pass reference lag, true
cut, channel, echo delay or edit to this test.

For each frame first-difference the waveform and take linear autocorrelation
divided by energy at zero lag. Silence gives zeros. In each channel pool
even frames on both sides by mean signed correlation. Choose the largest
absolute peak at integer sample lags from 18 through 200 ms, earliest on
ties. Fix its sign. Require at least 0.035 in that direction on average
in each of the four side × parity groups. Require common support on
at least half the odd frames per side with signed correlation ≥0.025.
On odd frames only, for x and y the earlier and later differences at
the chosen lag, take sign times sum(x*y*(x²−y²)) / sum(abs(x*y)*(x²+y²)).
Zero for zero denominator. Median per side ≥0.15 means early dominates,
≤−0.15 late. With weaker orientation or one-sided support, report
uncertainty if either side's odd mean absolute signed-frame-average
reaches 0.035. No echo evidence if neither side does. Keep diagnostics.

Count early-to-late as +delay and the reverse as −delay. Contribution
to B relative to A is B switch minus A switch. Subtract this from the
apparent change. Same dominance on both sides contributes zero. Treat
a residual within ±12 ms of zero with a verified net switch as
echo_switch. For a #5577 step with a verified net switch and residual
magnitude at least 20 ms, return step_with_echo and the rounded residual.
In between, or for conflicting evidence, mark ambiguous and retain
the original fit for inspection. Never upgrade an ambiguous step to a
clock warning. Retain the original when no switch or conflict. An echo
check with too few frames is unavailable. A pure echo explanation
has no clock time or size. A size refers only to the fitted relative
jump, never to UTC. The point estimate refers to the observed change.
Timestamp-only mode cannot check waveform copies.

## Cases and comparisons

Replay the prior pilot (including stationary mixes and originals) and
the 36 #5577 sample edits including mutes. Next, on both pairs use
B crossfades at 35% and 65% of nominal overlap with 55 and 155 ms delays,
weak/strong amplitudes 0.15 and 0.4, both directions, 1 s at 35% and
4 s at 65%. Repeat with additive independent Gaussian noise at 0.3
times the original RMS (NumPy default_rng 5577+i for A clip i, one
noise vector per B). For each clean switch also apply a simultaneous
+250 ms insertion or −250 ms deletion in the mixed B stream, same
sign as the switch. In stationary early-dominant mixes use positive
and negative edits equal to the echo delay. Use the same in-memory
mix and splice conventions as the pilot and waveform-plan.md. In
addition switch A instead of B at 50%, both directions, 2 s, 0.2
and the two new delays. For A use the corresponding A time of the
nominal B cut. Report regression results separately.

Primary comparison with #5577 is the number of step warnings on clean
B switches explained by echo_switch (target ≥75% of prior flags)
and prior correct stationary-echo clock warnings retained (target ≥90%).
No prior flags means unassessable. Count explicit echo explanations,
remaining warnings, all abstentions and size errors by pair including
the full denominator. For combined edits require the correct signed
residual within 12 ms for a size hit, also report points within 5 s
of the original cut. No intervals count as points. Compare with
suppressing every warning in the presence of a verified copy. No
population rates or automatic correction. Keep failures even when
coverage is very different across pairs.

Implementation note before scoring · 1 January. Use the first differences
within each 60,000-sample frame. Polarity is fixed from the pooled training
peak. Test strength uses the absolute value of each side's signed odd-frame
mean. For fewer than six frames on either side of either channel return
ambiguous with the original lag contrast. Opposite orientations within one
channel identify a swap. Subtract the net swap in samples before rounding.
Use #5577 unchanged for CSV, explicitly note that echoes require audio.

Generation note before scoring · 1 January. Standard normal draws use
float32. Add noise after mixing with no requantization. Positive clock
edits insert digital zeros, negative edits delete samples starting at
the cut. All tests run on floating-point data. On B, nominal cut is
floor of the specified fraction of overlap added to the overlap start.
The naive comparator suppresses a prior flag if either channel has a
verified stable or switching echo. For A-only swaps the net sign is
opposite the direction of the A swap.
