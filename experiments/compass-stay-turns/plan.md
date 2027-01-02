# T-1613 · Ten-second turns after both S06 repairs

29 December 2026 · @SeiOkami with Codex

Does replacing the drifting posture frame change which ten-second turns exceed 10° after repairing the mirrored compass? [#1613](https://github.com/DenisSergeevitch/whales2human/pull/1613) found smaller turns with the compass fixed. [#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647) recovered fixed frames for tag stays and compared companions' courses. Here we test threshold stability for the combined repairs without using companion agreement or assigning sounds, callers, or recipients. This is a retrospective measurement audit. The stays may use later observations, so the result cannot serve as a live forecast.

## Inputs and comparisons

Use Jacobs et al., S06 [version 2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. Use only sw14_106b (16 April 2014) and sw14_114b (24 April 2014), both reused in #1613 and #2647. No new test encounters. Check SHA-256 against the base revision's experiments/nose-axis/inputs.sha256 before parsing. The required files and hashes are:

| File | SHA-256 |
| --- | --- |
| sw14_106bprh10.mat | 88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae |
| sw14_114bprh10.mat | f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6 |

Pin tools/s06.py and experiments/nose-axis/stays.csv at base 17a427defdd6b1d084c02b253203027dbef7eb91. Check the stored sampling rate is 10 Hz. Use the reader with explicit faults and end repairs in every variant, adding compass only, posture only, both, or neither. For compass variants run both sensor attributions, with the accelerometer convention primary. The reader applies the fixed frame to native A and M before the compass repair. Use the reported head alone.

At file times t = 0, 10, 20, … s, compare endpoint headings at t and t + 10 s. Both must lie within one half-open repaired stay. For 106b the stays are [0,16754) and [19904,32117) s, for 114b [0,3784), [4309,21962) and [22396,23339) s. This excludes uncertain attachment gaps, frame jumps, the unresolved 106b dive and the later surface portion by the depth rule. Require both endpoints deeper than 100 m after the pressure correction, absolute published pitch strictly below 60° at both, and finite headings in every variant at both. Hold these windows fixed across variants. Count each screened-out window under the first failing condition (stay, depth, pitch, finite heading). Magnitude is the absolute shortest circular difference between endpoints. A large turn is strictly greater than 10°.

## Score and stop

Report eligible windows, median magnitudes and large-turn counts by date in each variant. The primary score is the fraction whose large-turn class switches from compass-only to both repairs. Report removals and additions separately and give the published-to-compass-only switch rate for scale. At least 5% switches on both dates means sensitivity recurs at the planned tolerance. Below 5% on both means stability within that tolerance. One above and one below means the dates differ. Show both dates individually, so omitting either exposes its influence. Repeat using the 10 Hz start grid of #1613, keeping the same window screens and comparing both sensor attributions. Overlapping windows and the two dates supply no population inference or uncertainty interval.

Run python -I experiments/compass-stay-turns/score.py S06_DIR and the analogous check.py. Independently reconstruct eligible turns and compare paired counts, median magnitudes and screening totals. Stop after both checks, or report an input or reproducibility failure. Neither repair supplies independently observed body heading.
