# Which opening owns which fifth peak on the same recorder?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Given two marked openings from one file with the same nonblank
Focal flag, assign two unordered fifth peaks. Can local acoustic
shape beat log energy, matching by the fourth peak alone and
chance? A stable level, common path, changing noise or clipping
could explain a match. This is a retrospective assignment of sound,
after both peaks. No animal or behaviour inferred. T-517 linked
two recorders, T-694 used later interval pairs and T-991 predicted
delayed sound. Here we hide both fifth timestamps from the decision.
Earlier S04 results known. No new assignment scores seen.

Reuse T-991 S04 eligibility through the first five peaks on 27
sheets and 60 kHz recordings, including the 40 ms requirement.
Take 240 samples beginning 120 samples before each picked peak.
Exclude flat windows. Group by file and flag (0 or 1), sort by
first peak then row. Pair consecutive rows without replacement.
Discard pairs with any inter-row peak separation below 4 ms.
Check sensitivity removing pairs touching either PCM rail.

From centred samples x obtain fractions p of total power in
unsigned frequency bins 2 to below 18 kHz by periodic Hann,
240-point real Fourier transform and normalization. Exclude
zero-total cases. Use coordinates f=2,2.25,...,17.75 kHz.
For each history use its mean feature vector over four clicks.
Pick the matching with lower sum of squared Euclidean distances.
Ties within 1e-12 in cost difference score half. Compare with
the corresponding fourth-only match and a four-click mean of
natural log total band power. No predictors use time or file ID.

1. Square roots of p (primary).
2. Raw shares p.
3. Cumulative shares.
4. First differences of shares.
5. Magnitudes of first differences.
6. Sums over consecutive 1 kHz bands.
7. Sums over consecutive 2 kHz bands.
8. Shares on 2 to below 6 kHz.
9. Shares on 6 to below 10 kHz.
10. Shares on 10 to below 18 kHz.
11. Mean frequency.
12. Frequency variance.
13. Third central frequency moment.
14. Largest share.
15. Shannon entropy in nats.
16. Sum of squared shares.
17. Sum of products of adjacent shares.

Equal pairs within each file and equal files per date. Require
20 pairs and two files each on May 20 and 23, 2018. If supported,
retire a rule at any tie or loss against any of the three controls
on either day. Advance only if all gains stay positive after each
single file omission, without rail pairs, and at the .05/102
quantile of 19,999 paired file bootstrap draws per date (seed
48017). Otherwise open. Report disagreements and independent
arithmetic checks. No independent date or population claim.
