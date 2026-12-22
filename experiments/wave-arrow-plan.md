# Which way round was the fifth waveform recorded?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Can the first four peaks identify the recorded orientation of a
fifth 4 ms excerpt against its exact time reversal? Each option
has identical total energy and Fourier magnitudes. A consistent
arrival shape could resolve the ambiguity. But asymmetric decay
may be generic across unrelated calls in one file. A control
swaps the history. Retrospective test of waveform information
after the fifth peak, with no caller or behaviour inferred.
Earlier T-991 and T-1009 S04 outcomes known. No reversal scores
seen. New endpoint on reused recordings.

Reuse T-991 first-five eligibility and 40 ms rule on the 27
pinned May 2018 sheets and mono files. Require Focal 0 or 1.
Use 240 samples from -120 through +119 relative to each energy
maximum. The differenced detector centres on a sample boundary.
Drop flat windows. Within file and flag sort by first peak then
row. Pair consecutive rows, skipping leftovers and pairs with
any cross-row peak distance under 4 ms. Score both directions.
Sensitivity excludes pairs containing any 16-bit rail sample.

Mean-centre each excerpt x. For each descriptor normalize
to unit Euclidean norm (leave zeros zero). Choose the orientation
with larger dot product against the mean descriptor of the first
four. Ties within 1e-12 score half. Compare with 0.5, the
fourth alone, four peaks of the paired row, and the generic
rule that more squared voltage follows the centre than precedes
it (half for ties). Keep the detector fixed under reversal.

1. Absolute first differences (primary).
2. Squared first differences.
3. Absolute second differences.
4. Squared second differences.
5. Signed voltage.
6. Absolute voltage.
7. Squared voltage.
8. Voltage sign, zero at exact zero.
9. Positive part.
10. Negative part as a magnitude.
11. Square root of absolute voltage.
12. Cubed absolute voltage.
13. Squared voltage summed in consecutive blocks of 4 samples.
14. As 13 with blocks of 12.
15. As 13 with blocks of 60.
16. Squared voltage of the 2 to below 8 kHz Fourier projection.
17. As 16 with 8 to below 18 kHz.

Average decisions within file, then files within date. Require
20 pairs and two files on each date. A supported rule loses if
any gain is nonpositive on either date. Advance only if gains
stay positive omitting any file, excluding rail pairs, and at
the .05/136 quantile from 19,999 paired file bootstrap draws
per day (seed 49017). Else open. Show errors and verify with
a second calculation. No independent encounter claim.
