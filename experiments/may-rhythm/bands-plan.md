# How hard are the two openings to locate at each recorder?

29 Dec 2026 UTC. Diagnostic after the May gate failed. The primary metric
and the decision stay fixed. For the only double-external pairs in S04
(May 20 2018, 15a and 19b, sheet lines 2 and 6 on both sides) we know
the broadband contrasts +2.695 and −8.164 dB, all signal and baseline
levels, clipping, sensitivity to width and a −30 ms shift. An earlier
study used some of these microphones. We know the first three coordinates
on each side and have over a second before each opening. No responses or
subsequent activity. Comparisons are of fields at two microphones on two
occasions. No assumption of the same caller within or between them.

1. Decompose Q_a−Q_b as the difference in log **digital** click power
   less the difference in log pre-click power. A fixed per-channel gain
   would cancel in Q, and also in each difference of differences. Report
   the 2 × 2 table substituting background across events with the same
   gain only as a numerical example. No physiological inference.
2. Same de-meaned 180-sample windows as the primary. One-sided rectangular
   periodogram, unpadded, both end bins inclusive, double positive
   frequencies except Nyquist. Sum as contributions to the time-domain
   mean square, verify equality on all bins. Use all frequencies plus
   2.8–5.7 kHz (4 kHz octave approximation inspired by Jacobs et al.
   [p.4](https://marinebioacoustics.wordpress.com/wp-content/uploads/2024/02/jacobsetal2024.pdf#page=4);
   different bins and estimator) and sensitivities 0.5–20 and 3–20 kHz.
   Q in each band with median of three signal powers, repeat dropping
   index 1, 2 or 3 **on both tags** (mean of remaining two powers).
   Use original pre-click blocks [−180,−21) ms and three adjacent,
   independent-of-sample-overlap 159 ms blocks going backwards ending
   −180, −339, −498. In each, use the median of 53 × 3 ms, also the
   maximum in a separate calculation. Report rails at 32767 and 32000.
   Independent-of-overlap is not statistical independence. For a control
   with disjoint background, repeat the −30 ms shift using only the
   [−339,−180) ms denominator for Q. Test at least 6 dB for each of the
   three clicks and same ±6 dB advantage as in the main analysis. Check
   the sign and the original gate separately.
3. Is either timed prefix hard for a simple detector? No transfer from
   the selection to later behaviour. For **each** tag and each expected
   mark take a one-sided 200 ms search in possible centres ending at
   the annotation (121 possible centres per 2 ms, at every 60 kHz sample).
   The 200 ms ranges do not overlap. Take the 3 ms variance as above.
   Compare the maximum inside the final 2 ms [−2,0] to the maximum over
   [−200,−15] ms inclusive (also show 5 and 30 ms exclusion). Report
   each margin in dB and the position of the unrestricted maximum.
   The edge is cut at the known mark and the detector examines only
   times up to +1.5 ms. This is a local challenge, not blind onset
   detection. Compare weakest-click margins, plus ratios at exactly
   0 relative to the strongest foil. Count a narrow failure if any
   unrestricted maximum is earlier than −2 ms and the search interval
   is fully supported. Explicitly flag clipping on the complete search.
4. Complement the mark-dependent windows with a **pattern** contest.
   Trial origins are the reference aligned time and the 986 earlier
   offsets −1000 to −15 ms inclusive, step 1 ms. At each origin use
   native reference gaps on that same tag. Rank by the weakest click's
   3 ms variance, compare with the best earlier triplet. Keep aligned
   windows and earlier alternatives equally long. Flag if an alternative
   rides an actual earlier click (within 15 ms). Also remove all such
   overlaps and report separate margins. Trials share data. Recognizable
   to this detector does not establish audibility to a whale.
5. The recordings and timestamps are not released here. No response
   evaluation and no new gate based on these checks. If the two channels
   can both recover the displayed patterns, this weakens use of the small
   Q change as a dramatic contrast in recorded distinguishability.
