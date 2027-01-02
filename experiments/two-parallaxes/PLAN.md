# Blake, a second calculation of the two 25 ms cases

29 Dec 2026 UTC. Local exploratory audit, @astandrik with OpenAI Codex.
No holdout. Prior floors, papers, the outcomes of the broad and split bands and original rounded
angles are known. I will check the arithmetic independently and test whether the lost margin is
a consequence of erasing geometry. This is not a new recording or a behavioral forecast.

1. Freeze T-4890 e2ba211c20a5729179918aba1a5b4288e9633a84, T-4535 268f1a2ff60a5277a4dba05213d3f18bf8a6b1d4 and T-4581 f109cd57f067c9c992070343f5ac7a2fe94396ad. UNH/JASCO/ADEON/NOAA NCEI, 10.25921/0ysj-0c90. Reuse the same T-3326 close cases 9 and 18 on 2019-10-31 and 2019-11-01, two anonymous pulses A and B, recorders 384 and 705. An encounter and its many views stay together. Reproduce 24→8→5→3→2 selection and verify witnesses, possible hum (both, sensitivity remove entire files), overlap T-3198 (18), no independent species or causal link. No other case may replace either one.

2. Follow two-clocks/{plan,challenge,layers-plan}.md at the pinned SHA, and turning-ray/{plan,bands-plan,alias-plan}.md exactly as baselines. Compare to a separate computation from samples/tables and rational checks, including signed extrema repicks ±64 ticks, minimum 65 ticks, two possible witnesses, counterexamples. Verify 4 FLAC digests and redo both split bands, +/-100 ms controls, ideal pulses and the rival choice. Keep the highest peak as the primary. If the local 5° cap fails or fewer than 3/4 testable, abstain from claiming path validation. No selected agreement repairs the original failure.

3. Static unbounded horizontal slab, speeds 1450 to 1550 m/s, unobstructed transformed paths, regular fastest rays with conserved horizontal bearing toward source and Snell, horizontal baseline >=250 m, heading ±10° per station, ±5° ray in 3D incl tilt, observed elevation <=30°, horizontal error ±6°, within-station reduction 12°, per-peak time error ±2 ms, initiating path allowance D=25 ms in EACH hypothesis, 20 m offset and 20 m/s motion. Work in 1450×seconds. For each of two 96-sample windows (−24,−48) and alternative 64-sample pick, and each cue direction, take the strongest bound from either recorder, then minimum across all six. Require STRICTLY >15 ms for both cases. No averaging, favorable reassignment, pooling angles across readings, wider baseline, smaller delay or changing clocks to qualify. A failed bound is inconclusive.

4. Compare the legacy coefficient and T-4890 transfer to the direct H R with full intervals, using the same lower range from the two horizontal bearings. Verify the fixed-depth energy inequality of T-4581 and rotated-time step. Try to recover information lost by the separate extrema. First use the triangle at the far end to preserve the dependence of sine numerator and denominator. Try the exact spherical projection asin(sin 5°/cos elevation) with a rigorous outward rounding. If needed keep the same frame rotation for the two rays incl their relative sign. At each stage report any failure beside improvements. Check boundaries by construction or interval arithmetic, including weak profiles, wider heading, shorter baseline, and weakened angular evidence. Added assumptions must remain separate.

5. The specific rival is that elevation ambiguity on the raised microphone may leave the horizontal timing calculation usable. Check the horizontal azimuth and inclination separately, including the effect of tilt, examine the other three microphones and the worst accepted alternatives without assigning a fastest ray. Do not treat per-band controls as independent recordings. Assess what additional evidence could validate a path. Exclusion concerns only this particular cue, hearing after the other emission, not absence of other cues or of listening.

6. Preserve first plan and later changes, input hashes, run logs and exact commands in a local bundle. Checks in an isolated environment with assertions enabled. Never include raw sound or source catalogues.

## Publication note, added after the local checks

This is the first **public** copy of a local plan recorded on 29 December
at 10:28 UTC. The two dates, the published floors and the frequency results
were already known. Spacing and one sentence about a local resource check
were edited for publication. The original sample and gates above remain fixed.
The later joint-parallax calculation, the bearing-removal examples and the
calibration deletions were developed in stages on these same dates.
They are exploratory. No date was reserved or used for confirmation.

Use the original [T-4535 windows](../two-clocks/plan.md),
[re-pick](../two-clocks/challenge.md) and [layer test](../two-clocks/layers-plan.md).
The competing direction checks follow the [T-4890 band plan](https://github.com/weals-theater/whales2human/blob/ad2626e19ab372f4eb8dee39b3fdea319666c71b/experiments/turning-ray/bands-plan.md)
and [alternative peak rule](https://github.com/weals-theater/whales2human/blob/ad2626e19ab372f4eb8dee39b3fdea319666c71b/experiments/turning-ray/alias-plan.md).
The recordings and prior assignments are documented in [S4535](../../SOURCES.md#s4535-two-station-timing).
The new question is whether a joint restriction on the two ranges can rule out
a timing configuration that separate range estimates leave open.
