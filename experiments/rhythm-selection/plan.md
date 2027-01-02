# Can a detector select a rhythm before we study the listener?

29 December 2026 · @eugeneasib with OpenAI Codex · Synthetic methods check

[The closest detector study](https://github.com/DenisSergeevitch/whales2human/pull/4446)
tested repeated misses at fixed signal strength. We share no recordings or
encounters. Here the distinguishing observation is whether reversing the
same four gaps changes recovery on the same background more for a detector
with a short-period template than for one without that template.

The two orders W2+ (35, 45, 55, 65 ms) and W2− (65, 55, 45, 35 ms)
come from [the artificial contrast in #4801](https://github.com/eugeneasib/whales2human/blob/d871d184829b209f3a163b6bc38cba0194ede2e9/experiments/one-outcome-rhythm/plan.md).
That experiment assigned known signals. We ask about selecting signals before
any behavior comparison. There are no whales, calls from an archive, receiver
labels, movements, clocks to reconcile, biological split or missing follow-up.
No change to the hearing or listener stage is at stake. See also the
[start guide](../../theories/current/start-detection-guide.md),
[synthetic dropouts](../../theories/current/ocean-replay.md)
and [loss of cues](../../theories/failed/content-loss.md).

## What we already saw

Training and exploratory scenes were developed locally. On seed 72061229
the combined classifier U found just the forward form on 105 backgrounds
and just the reverse on 453 of 4,000. For spatial S the counts were 102
and 118. We also saw the other templates, error rates and an adversarial
outcome construction on these backgrounds. These results motivated the new
contrast and its direction. All are exploratory. The new evaluation seed
91341702 is untouched at this commit. No tuning on it. If the replay of
the original counts or the feature checksum fails, stop and document why.

## Frozen comparison

The unit is one independent generated background. Each window has four
synchronous channels, 4,096 samples at 16 kHz. Score the entire window
once it is complete. Class 1 means an inserted train from the designated
direction. A hit means predicted probability at least 0.5 on an insertion.
No abstention or exclusion. A detection need not recover the five times.
A noise-only window has no target. The two forms share onset, duration,
direction, five pulse parameters by ordinal position, amplitude, any reflection
and noise. Only the gap order changes. A similar preference in both detectors
would point to common scene or spatial features.

Use [replay.py](replay.py) in this commit as the exact generator, including
the order of PCG64 draws, clipping, finite windows and floating-point casts.
For training, seeds [11291226, 84, mode, i], modes 0–8 in order (ordinary,
weak, impulsive, reflected, interfering train, dropout, motion, drift, mix),
i = 0…1499. Each gives a negative and a positive, gaps independently uniform
on integers 506…518 samples. Fit once. Both models use spatial energy and
two noise features from the first 512 samples. Steer channel k by k samples,
sum and divide by two. Average the four strongest 16-sample frame energies
relative to the first 32 frames. U adds two envelope scores, unsteered and
steered. For each, search periods of 63, 64 or 65 eight-sample frames with
initial frame 77…181 and ±1 frame tolerance. Drop the weakest of five slots.
Use the best four-slot average. Clip at 2 before steering and 3 for the steered
score. Both use scikit-learn histogram gradient boosting, 75 iterations,
learning rate 0.08, nine leaves, minimum 65 rows per leaf, L2 of 1, no early
stopping and seed 20261229. S is a previously selected comparator.
No selection among new models here.

Test seeds [panel, mode, i], modes 0–3, i = 0…999. The eight strata of
500 are mode crossed with parity of i (two strength ranges). Keep each
scene intact. Start on sample 620…850, shifted earlier only as needed
to fit a reflection. No clipping of a pulse. For each scene let D be the
reverse hit minus forward hit for U, minus the same difference for S.
The only primary estimate is 100 times the mean D on the new panel.

A five-point excess corresponds to 200 additional net order-dependent
decisions over 4,000 paired backgrounds. This is a practical tolerance for
the toy benchmark chosen after the first panel, with no biological meaning.
For 5,000 replicates resample whole backgrounds within each stratum.
Use PCG64(29122931) per panel, ascending mode then parity, multinomial draws
over joint hit masks 0…15 with probabilities count/500. Bits from least
significant are S+, S−, U+, U−. Compute linear percentiles of mean D in
percentage points. Support requires the one-sided 5th percentile strictly
above five. A 95th percentile at or below five argues against exceeding
the tolerance. Otherwise or if degenerate, report inconclusive. Show each
mode omitted in turn and the central 95% range. This covers variation of
synthetic backgrounds only, conditional on the fitted detectors.

Secondary checks on both panels use the same test scenes and insertions
with gaps all 32 ms, all 50 ms, or 42, 48, 52, 58 ms (P5+) and reverse.
Report false alarms, misses, errors out of 8,000 and errors among the
6,400 largest absolute distances from 0.5 separately per model and form.
Break ties by increasing paired lottery from the generator. This ranking
is retrospective. Never pool repeated backgrounds across forms.
No claim of a null listener response. An independent field test would need
selection-blind reference labels for all windows, including dual misses.

From the repository root, use `python3 -IB experiments/rhythm-selection/replay.py`
with CPython 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0,
joblib 1.5.3 and threadpoolctl 3.6.0 on Linux x86-64.
The script checks its training feature digest before scoring. A different
numerical stack may change floating-point results.
