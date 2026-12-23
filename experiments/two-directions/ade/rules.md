03:00 UTC. Before paired scores. Each linked A B C is ordered,
B the target. The pair-only diagnostic uses B and its nearest peer
when no C qualifies. Use S without C and its mean-change feature
(25 inputs) then only the X(A) update. Check all triples against
delayed X(A) on windows with an available earlier bin, holding the
current X(C), covariance and existing S fixed, retraining offsets
on that common support. For the >=30° sensitivity retain originally
chosen triples whose A–B separation in both windows >=30.
By recorder, site and day report subsets of leave-event-out
predictions. Also refit all folds with the largest event removed
and estimate uncertainty by resampling whole encounters 9999 times
(seed 1857, one mean signed gain per event). If SAV lacks support
do not extrapolate. A common recent observation of B inside the target
change and feature change can induce mean reversion. S controls B's
recent level and change. Report winner using angular separation
against carry-forward, own, and scene baselines with explicit denominators.
Use a common exchange sign per recording or per encounter in all folds,
random signs from rng.choice([-1,1],(999,groups)). If the past A-C
contrast is zero on all training cases, keep prediction unchanged.
Evaluate probability of missing future marks by linear scores against
indicator missing, using MSE/Brier without clipping outputs, no calibration claim.

Before paired scoring. For sensitivity on fixed windows use the held-out
S point forecast plus error magnitudes of that fold, multiplied by
independent symmetric signs by file (or encounter), and add .1 times
the A minus C contrast. Also run the null of no added effect. For each
of 2000 replicates per scenario seeded 1857 (fresh per grouping,
same signs for both effects) refit S and offset with original folds.
Report fraction improving S and L, having positive slope and with
positive S improvement after deleting any single event. Also count how
often a 95% one-sided encounter-level sign randomization beats zero
using 999 sign patterns seeded 1857. Include the latter as a separate
diagnostic. Clustered residuals around held-out forecasts may retain
signal, break physical consistency, and ignore selection. No forecast
of missing clicks in this simulation.
