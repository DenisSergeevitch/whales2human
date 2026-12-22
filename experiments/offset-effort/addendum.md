# After replay, before any simulations

21 December 2026. [Original local plan](plan.md), e1795a5. Both replays give
mean |forecast difference| of 3.55486 ms on equal dates and 3.46672 ms
on equal focal units. By the reverse triangle inequality 5 ms is impossible
for that fixed mix. Keep 5 ms unchanged and keep all planned simulations.
The Gaussian 5 and 7.5 ms cells are hypothetical changed-forecast settings
only. The 95% interval is a test of average forecast error. A victory over
the context ridge alone does not establish utility over the B-only lookup.

1. Fit the two #50 models on all seven development days. Use leave-query-date
   A projection in training. At prediction use the full training donor pool.
   Compute only their separation on old features (in-sample geometry),
   never validation accuracy. Future pilot can measure this blind to labels.
2. Add a bounded stress test: sample |forecast difference| per episode
   from historical held-out cases with equal Unit, date within Unit and
   case within date. Assign +/- the sampled magnitude with positive
   probability (1+delta/mean magnitude)/2. This deliberately places the
   outcome on one side of both forecasts. It is a feasible score envelope,
   not a reconstruction of future outcomes. At 0, 1, 2.5 ms the marginal
   mean is exactly delta. No 5 ms cell in this generator. Optimistic:
   independent signs. Conservative: each episode uses an encounter sign
   with probability .70, otherwise an independent sign. Each encounter
   sign uses a common group sign with probability sqrt(.5), otherwise
   independent. Magnitudes are independent. Between SD therefore differs
   from Gaussian. Keep observation regimes, group inference and error
   checks. Separately ask for 80% to detect **2.5 versus 0** and rule
   out 5 at zero with the same Wilson gates. This is a smaller diagnostic
   contrast, never a replacement worthwhile effect. Grid 24,48,72,96,120,
   144,192,240,288,384,480,576,768 hours up to first passing and at least
   96. Verify with 40,000 new draws. Report 1 ms at 96 h. Use common
   uniforms for shifts.
3. Gaussian sensitivity at 96 h: vary tau alone, rate or settling alone,
   t5 residuals scaled to unit variance, and a selective loss check (keep
   .2 of negative latent encounter means vs .8 of nonnegative ones in
   place of whole loss). No outcome-peeking recommendation. Conditional
   two-sided null error also reported. Record original grid through first
   passing and at least 96 h. Use fresh seeds for rechecks, do not move a
   cutoff on a miss. Validate counts and conditional variance analytically.

Counterexample specified before simulation: repeat both Gaussian regimes
at 96 h with constant encounter intensity (CV=0, still Poisson counts).
This tests whether the assumed variation in yield drives the ranking.
Also repeat with the moment tau, and compare a naive pooled known-variance
z test (all scored episodes independent). For undistorted null cells
report conditional and unconditional errors. No control family is mined
for a new effect.
