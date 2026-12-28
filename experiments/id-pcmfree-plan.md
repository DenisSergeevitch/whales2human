# Does one unfitted pulse-profile similarity order two anonymous clips per day?

Exploratory @alitsvin / Codex after pcmswaptype 760339547. #2114
tested this profile among several scores with labelled median galleries
for 5560/5561. #1754 and #1802 combined distances. Here freeze a single
similarity on all eight date pairs in the two-by-two assignment,
cancelling additive clip effects without either fitting or supplying
named reference groups to the scoring function. The earlier verifier
tests on these same examples were already seen.

Use only x9 through x38 in #1754 id-pooledlag-features.csv. These
are #1399 maxima in 30 successive 0.1 ms bins at 2–5 ms (lags
89–220 at 44100 Hz), after averaging absolute energy-normalized
autocorrelations of the matched click windows. Center each 30-vector
by its own mean and divide by its own Euclidean norm (zero vector for
flat input). Score the dot product, as in #2114. No other acoustic
score or tuning. Inter-pulse delays motivate the band but earlier
specificity checks did not rule out channel effects.

Keep [pcmswaptype's exact panels and controls](id-pcmswaptype-plan.md).
All eight A<B pairs, ten shared-name cells. Distinct original #2141
components per date. Uniform ordered component pairs then uniform clips
within component and label, independently on each day. Condition on
unrestricted, all four equal #2144 mark counts or also exactly equal
nonblank non-NOISE type. Repeat after excluding mixed components.
Correct diagonal sum minus crossed sum, half credit within 1e-10
of zero. Compare duration (negative absolute difference in first to
last anchor samples), valid type equality and count equality. Report
equal name-pair means and equal date-pair means, individual cells,
drop each evaluated date, name pair and individual name. Stable
advantage requires above half and above duration for both means after
every supported omission and mixed exclusion on strict type. Flag
lost support. No independent draws, emitter or behavioral claim.
