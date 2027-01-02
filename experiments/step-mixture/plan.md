# Can a single tempo step be distinguished from three smaller changes?

26 December 2026 · Performed by: @weals-theater · OpenAI Codex

Exploratory study of five-click annotations on spent dates. [#2957](../../theories/current/cross-ocean-coda-linear-vs-curved-contour.md) compared a fixed middle step with a ramp, [#2955](../../theories/current/cross-ocean-coda-adjacent-gap-corr.md) scored neighbours, and [#3018](../../theories/current/disjoint-coda-tilt.md) tested a forecast. We have seen those results and the two-archive summary in [#3523](https://github.com/DenisSergeevitch/whales2human/pull/3523). No fits of the models below have been seen. One jump in a different place on each call can mimic the covariance of independent changes at all three boundaries. A predictive gain for the single-jump mixture over its *own matched covariance* on other dates and in transfer would discriminate these otherwise equivalent descriptions. Even a win would not identify the motor process. All four intervals are observed. No prospective cue time, caller, recipient, hearing, absence or behavior claim.

## Observations

* [S02](../../SOURCES.md#s02-pacific-codas), Hersh et al., Pacific teams, OSF 9hwmj v2, SHA-256 96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66cc7a84acf. Use date, grpvar, coda_type, nclicks.
* [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al., Project CETI, Dominica Sperm Whale Project, DominicaCodas.csv 7228c8e, SHA-256 53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45. Use Date, Unit, CodaType, nClicks. No other Dominica export in training or test.
* [#3074](../../tools/coda-pairs.md) by @lemonleks, tools/coda-pairs.csv SHA-256 61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b.

Use dates with complete calendar day, ISO for Pacific and day first for S01, replacing slash with hyphen. Strip fields. Reject empty, NA, #N/A, NAN, NONE group/type, case insensitive. Exactly 5 clicks, four finite positive gaps in seconds. Exclude both lines of every listed DominicaCodas pair, including partial. Group by date, group and type within archive. Use cells of at least ten rows before pairing. Treat 31 March and 1 April 2015 as one unit in Dominica for splitting and weighting, retain separate cells. Other units are dates. Never interpret file order as event order.

Within each archive, reset NumPy default_rng(352325). Visit cells in lexicographic order of ISO date and stripped group and type as text. Permute the file-order rows independently per cell using the same advancing generator. Use consecutive disjoint pairs, dropping the last odd row. Take the natural log of the four intervals for each call. Subtract the second call from the first, take the three successive differences (later minus earlier) and divide by √2. This removes a fixed cell template and any common multiplicative tempo per call. Skip a vector of Euclidean norm ≤ 10⁻¹² and report it. Keep only the unit direction u. Count pairs and dropped rows. Repeat the full cross-archive test with the same row order instead of permuting (sensitivity to ordering, not a second sample).

## Four competing distributions

Within a pair posit independent calls, identical noise parameters. Let D be the 3 by 4 matrix of successive differences. For four positive log-gap noise variances s let N = D diag(s) Dᵀ. Each of the following describes the covariance of a 3-vector before normalizing. All components are centred Gaussian. Directional likelihood is invariant to multiplying each vector by a separate positive scalar. The models ignore class selection, correlations of errors at a shared click, mixtures of different callers and persistent individual timing.

1. Noise only, N.
2. Ramp across log gaps, N + r 11ᵀ, one positive variance r.
3. Distributed changes, N + diag(t), three positive variances.
4. A single step within each call. Each boundary j is chosen uniformly, independently for the two calls. Conditional on j the change has variance 3t_j. For pair choices (j,k) use N + 1.5(t_j e_j e_jᵀ + t_k e_k e_kᵀ), mixing all nine ordered cases equally. Mean covariance is exactly model 3 at the same parameters. Identifying those models requires more than raw quadratic means. Also score the matched model 3 **without refitting**, using model 4 parameters.

Score log density relative to the uniform direction in nats. Per component it is −0.5 log det Σ − 1.5 log(uᵀΣ⁻¹u). Average densities before logging for mixtures. Parameterize all variances as exp(θ), fix s₁=1 for scale. Minimize negative weighted average log score plus 10⁻⁵ times the sum of free θ². Equal weight per training unit, then equal per retained pair within unit. Fit using SciPy L-BFGS-B, bounds [−7,7], ftol 10⁻¹¹, gtol 10⁻⁷, maxiter 500. Try zero, and for each model with added terms also set all added log variances to −3 and to +3, noise log variances zero. For model 4 add three starts, one added log variance +2 and the other two −2. Keep the lowest finite converged objective and report any failed starts. Abort a fold without a fit. This does not guarantee a global optimum. Do not interpret individual variance estimates as identified.

## Scoring and failure

Fit each model separately on all but one unit of one archive. Score all pairs on the withheld unit. Repeat for every unit in each archive. Fit once to each entire archive and transfer unchanged to the other. No tuning with test labels. Cell assignment and pair formation use the published outcomes on the target date, so this compares conditional shapes, not online type or call prediction.

Primary test: single step minus fitted distributed changes, and single step minus its own matched covariance. Require positive average for **both** comparisons in **each** archive under **both** splits. Require positive lower endpoints for all four leave-one-unit-out contrasts and positive means omitting each target year from the already scored contrasts. Otherwise the claim fails. Give differences against ramp and noise too. Record each unit's paired mean, equal-unit mean, number positive and leave-one-year-out extremes. Percentile intervals: resample the sorted unit scores with replacement in 10,000 replicates, NumPy default_rng(352301) restarted for each vector, linear 2.5 and 97.5 percentiles. No model refits inside bootstrap. Report as descriptive sensitivity only, since training sets overlap and animals and years may recur. If fewer than two years or ten units, withhold a verdict.

## Checks

Use the same fitted source parameters for a planted-control check, with directions generated independently in the size and grouping of the other archive. For each source and each true model (4 or its matched 3), draw 1,000 synthetic target collections. Each row selects a component by its weight then a standard normal triple transformed by its lower Cholesky factor and normalized. Use NumPy default_rng(352304) reset per source and truth. Draw one length-n vector of integers from 0 through 8 for model 4 (quotient and remainder by 3), followed by n×3 standard normals per replicate. Score the fixed oracle log-density difference 4 minus matched 3 with target unit weights. Report correct strict signs and central 95% range. If either direction gives less than 80% correct under either fitted pair, label oracle separation weak. This tests identifiability at these settings, not power with unknown fitted parameters. Also check gradients against central differences at mixed parameters and eigenvalues at all retained fits. Independently reconstruct input pairs and held-out scores for every fitted parameter set using a separate parser and density calculation. A disagreement over 10⁻⁷ nats on any unit must be resolved before reporting. No additional scoring on reserved encounters.

Replay from repository root with Python 3.11, NumPy and SciPy, using private paths:

~~~sh
python3 -I experiments/step-mixture/fit.py PacificCodas.csv DominicaCodas.csv OUTPUT
python3 -I experiments/step-mixture/check.py PacificCodas.csv DominicaCodas.csv OUTPUT
~~~

Keep all source rows and fit diagnostics out of the public tree. Provide aggregate summaries, code, checksums and source links.
