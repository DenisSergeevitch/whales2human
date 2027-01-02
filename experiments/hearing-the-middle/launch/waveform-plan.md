# Additional experiment on spent clips, 29 December 2026 UTC

The original inter-collection fit fires 338 times in May, only 7 in
Remote at .90. At .50 Remote precision is 27/33 and May emits 1,489
times. We have seen original forecast results. Absolute dB over local
median is very high on the 195/197 May true successes with weakest
≥40 dB, suggesting the classifier rewards prominent tagged pulses.
This extension asks whether waveform coherence and local competitors
help transfer. Keep the two original folds and as separate stronger
adaptation use all three other periods (both other-system periods plus
the one same-system period from the other day or year). Keep the
classifier hyperparameters and all original features. No transfer or
development of a new timing clock. These are exploratory fits.

At each candidate peak use first differences over 4 ms centered at
the millisecond frame center, DC removed, unit L2. Use maximum
absolute normalized full-window cross-correlation over integer lags
up to ±1 ms (zero extension). Give the classifier xy, xz, yz scores.
Also find the previous local peak with energy closest in dB to x
in [x−500,x−25], and the interior local peak closest in dB to x
outside the ±10 ms neighborhoods of any member. Earlier wins ties.
For each competitor add best correlation to x and absolute dB
difference. With no competitor, use 0 and 200 dB respectively. All
operations causal, no test-panel threshold. Two fixed operating
points .90 and .50 plus .50 token cap as before, and .50 at 450/h
(all issues) as a diagnostic closer to a feasible budget to hit
25% on Remote. Retain the same retrospective envelopes and controls,
compare with the earlier features. No additional modification of
the detector after these attempts. Include prefix and independent
direct-sum checks.
