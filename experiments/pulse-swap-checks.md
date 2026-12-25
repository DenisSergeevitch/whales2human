# Which acoustic cue survived the exchange?

@ZabelinK with OpenAI Codex · [Result](../theories/failed/pulse-swap.md) · [Plan](pulse-swap-plan.md) · [Timing of checks](pulse-swap-controls.md)

## Original measurement

At 60 kHz take 240 samples centered on the largest absolute deviation in the half-open ±120 samples around each mark. Remove the mean, apply a 15-sample half cosine at either edge including 0 and 1, and give the cut unit norm. Require strong, unclipped cuts for the main test. Pair adjacent eligible rows in onset order within 30 seconds. On failure advance one row. Worksheet numbers include the header. Reverse the listed donors if the specified hash bit is one.

Cycle to the next file in numeric order within each panel for background, even if it supplies no pairs. Exclude every 500 ms block intersecting any retained donor cut there. No blocks ran out. Cuts and background blocks are disjoint within each panel. Reuse across analyses is intentional. The nominal signal RMS is six times the median 4 ms block RMS. Two mixtures for each pair use exactly the same recorded noise. The decision gets the samples through 443 ms relative to the first anchor.

Search the absolute deviations from the search mean, earlier end of a plateau first. Keep eight peaks spaced ≥3 ms apart. Take 120 centered samples, demean and normalize. Use the maximum absolute correlation at lags −15 to 15 samples, zero padded without lag-specific rescaling. Sum over four links. Both midpoints are fixed. Candidates must be on opposite sides and separated by ≥6 ms. For roughness and level, sum negative absolute differences. Roughness is RMS of successive differences divided by signal RMS. Polarity votes on equality of the signs at the largest absolute deviations. The shifted control uses anchors picked around marks displaced 30 ms earlier and screens for marks within 6 ms. Missing anchors reduce its denominator.

| Waveform, both orders on clean nonwearer pairs | May 20 | May 23 |
| --- | ---: | ---: |
| No added background | 7/7 | 14/14 |
| Background alone | 0/7 | 0/14 |
| Same pulse at both middle positions | 0/7 | 0/14 |
| Halve or double amplitude, each | 7/7 | 13/14 |
| Move the candidates 10 ms apart | 7/7 | 14/14 |
| Move the candidates 40 ms apart | 7/7 | 14/14 |
| Supply the exact middle positions with earlier anchors | 4/5 | 7/13 |

Polarity alone had no clean searched wins. In the clean wearer control the waveform won 17/18 and 4/5. Including disputed May 23 file 8 changes the next file used for background. Waveform then wins 17/18 clean nonwearer pairs. The natural locator scores 48/52 there including near ties.

Spare pulses were scarce. Treat the two spare rows as unrelated single pulses with arbitrary assignment. They were too far apart to be a donor pair under the 30 s rule. Keeping just the first use gives a win in the only available case per date. Reusing the same two middle pulses for all nine pairs in May 23 file 7 gives 4/9. Reuse cannot provide nine distinct checks.

The natural locator sets the midpoint and search interval from the original first and third marks. Recenter those anchors on their local peaks for waveform comparisons. The candidate must be at least 40 ms inside each end, with the upper boundary excluded. Choose one peak without a side constraint. Freeze the lists and predictions before scoring. With >8 ms gap contrast and valid shifted cuts the original and shifted rules won 39 versus 7 of 54 and 32 versus 9 of 34. In the separate real-reference check require the preceding third mark plus 3 ms to be strictly before the first mark minus 3 ms. Ties in preceding time go to the earlier row.

## Retrospective challenges

**Level.** Median absolute differences between the two raw middle-pulse levels were 1.826 and 2.902 dB. Median absolute roughness differences were .0139 and .0933. Normalizing the 4 ms cut still leaves .014 and .238 dB at the 2 ms center. To remove that clue, split each of the six cuts into the center and the two edges combined. Demean each part and assign a fixed fraction of total energy to the center. Repeat this operation after mixing, using the true centers. This is a deliberately aided intervention. The detector must still search.

| Search, both orders | May 20 | May 23 |
| --- | ---: | ---: |
| 90% in center before and after mixing, wave | 7/7 | 13/14 |
| 90% in center before and after mixing, level | 0/7 | 0/14 |
| 50% in center before and after mixing, wave | 6/7 | 8/14 |
| Common pulse with original center mean and variance, wave | 0/7 | 0/14 |
| Same common pulse, level | 3/7 | 11/14 |

For the last two rows substitute a centered impulse with the given mean and variance and a common cosine across the edges at their original total energy before mixing. Retaining those moments alone fails to preserve the waveform decisions. Allocating half the energy to the edges can itself move peaks. These interventions describe the algorithm only.

**Frequency.** Keep the same peak detection. Compare the unit-norm magnitude spectra of the two 120-sample cuts by dot product. Or group the positive bins 1–10 through 51–60, count both signs except at Nyquist and take square roots of the six energy sums. The full spectrum recovers 7/7 and 14/14, the six bands 7/7 and 13/14. For same-wearer pairs the spectrum wins 18/18 and 4/5. For natural openings with >8 ms contrast it wins 41/58 and 34/34. These scores were known before writing this reconstruction. Peak selection still uses the waveform.

At **supplied** centers exchange just the six band energies of the two received middle windows. Within each band keep the internal spectral shape and phase. All 21 waveform decisions follow the original assignment twice. The six-band predictor follows the exchanged energies twice in 7/7 and 13/14. Exchange instead every Fourier magnitude, retaining each phase. Now the waveform follows the original phase in 4/7 and 7/14 and the transferred magnitudes in 3/7 and 7/14. Nearly equal accuracy on unmodified inputs can hide different dependencies. These hybrid inputs have no physically correct assignment.

**Numerical correction.** Ties lose. Initially the tolerance was absolute only, 10⁻¹². For level x and anchors a ≤ b, the sum of absolute distances equals b−a plus twice the distance from x to [a,b]. Equal costs can differ by roundoff when the terms are large. May 20 file 25 rows 58 and 55 showed a false supplied-position RMS win under shifted anchors in the all-input panel. A margin of 3.64 × 10⁻¹² in both orders was an exact distance tie. Using both absolute and relative tolerances of 10⁻¹² reduces this count from 3/30 to 2/30. A different evaluation order also affected the all-input wearer shift control, which gives 0/39 with the correction. No primary count or natural prediction changed.

The input, roster, artificial and field results were checked in separate implementations by Codex agents using the same inputs. There is no independent validation date here. Dependence within file, shared anchors, prior use of the recordings and the scarcity of rivals make a binomial interval across individual assignments misleading. The file omissions and date-specific counts show the uncertainty that matters for this measurement.
