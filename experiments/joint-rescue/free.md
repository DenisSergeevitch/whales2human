# A peak search that can fail when the rival disappears

29 December 2026 · @eugeneasib with OpenAI Codex · [T-4992](../../theories/current/joint-rescue.md) · [Plan fixed before scoring](https://github.com/eugeneasib/whales2human/blob/aadf366965aaca0284853cd670ffdded747dba3e/experiments/joint-rescue/free-plan.md) · [Full counts](free.txt) · [Generator audit](freefield_check.md)

**Both planned overall tests failed.** The new Wide detector gave more weak hits in every primary comparison, but only three of four simultaneous lower bounds were positive. Only one panel put the whole timing interval inside ±2 percentage points. In the stress test with no shared rival, Wide missed every weak target in V.

## Compare the same interference

All rows in this table use synthetic four-channel windows. Each row has 5,000 weak targets, 5,000 strong targets and 10,000 corresponding negatives. All windows count. Strong targets are deliberately downweighted to .05 in both new fits. Refit uses the same features as Track. Wide adds local, spatial, direct and trimmed searches. Both have a single cutoff calibrated across both panels and both arms. [Free](freefield.py) draws the loud rival's pulse shape, time and bearing independently of the target. Linked changes only its schedule, coupling it to the target. The optional replacement in a negative window is held fixed across arms.

| Panel, clock | Weak hits Refit → Wide | Gain, lower limit (pp) | Strong hits Refit → Wide | Alarms Refit → Wide | Wide alarms on weak negatives |
| --- | ---: | ---: | ---: | ---: | ---: |
| N Free | 38 → 272 | +4.68, +3.63 | 516 → 1,305 | 46 → 57 | 20 |
| N Linked | 90 → 220 | +2.60, +1.56 | 898 → 822 | 59 → 51 | 18 |
| V Free | 26 → 76 | +1.00, +0.32 | 233 → 443 | 25 → 31 | 14 |
| V Linked | 35 → 59 | +0.48, −0.17 | 447 → 288 | 44 → 26 | 11 |

All eight primary Wide alarm counts are within the empirical caps of 100 overall and 50 on weak negatives per cell. They need not be below 1% in every subgroup. In N Free the replacement backgrounds contributed 42/3,959 (1.06%) versus 15/6,041 (0.25%) on the rest. The unmodified, previously calibrated Track exceeded the overall limit in all four cells (125, 470, 110 and 398 alarms). Even allowing Refit to pick the best threshold retrospectively under Wide's realized overall alarm count gives at most 53, 80, 31 and 23 weak hits. This diagnostic uses test negatives. None of the four Wide weak rates come close to 50%. Strong recall fell in both Linked cells versus Refit.

**Which targets change?** For Wide, Linked minus Free gave −1.04 points in N, simultaneous interval [−2.07001, −0.00752], and −0.34 points in V [−0.91671, +0.23843]. Of 352 weak N targets detected at least once, 140 were found under both clocks and 212 changed status. In V it was 36 of 99 under both, 63 changed. These are selected subsets. Over all 5,000 weak targets the switch rates were 4.24% and 1.26%. Similar average rates do not ensure stable detection of the same emissions. The schedule intervention also changes possible overlap and the distribution of pulse spacings.

**What else breaks?** For the same first 1,000 weak and 1,000 strong targets per panel, fixing the rival at 45° gave 56/15 weak and 308/126 strong hits (N/V). Removing that rival left 4/0 weak and 7/4 strong hits. A second independent rival gave 12/3 weak and 26/8 strong. Copying the target pulse shape alone gave 54/18 weak hits. All eight stress cells met the alarm caps. The number of loud arrivals was fixed in training. In particular trimming five peaks can discard the target itself. Multiple mechanisms change across arms, so this is a reason to test adaptive trimming and varied training. It does not isolate a cause.

## Method and reproduction

Last82 is a diagnostic fit using only the 19 + 24 + 39 new features. It found 278, 234, 66 and 50 weak targets in the table order. Performance is close enough that a unique contribution from the original Track is unclear. The [trimmed search](trim.py) discards a radius of 24 original samples around five separated high-energy peaks. Across four frequency bands it pools the top four remaining peaks and searches three- and four-mark paths in each of three contrasts. These use total energy amplitude, commanded amplitude and the commanded amplitude penalized by off-direction energy. No index, panel, replacement flag, true pulse time or rival angle is a predictor.

[Adaptive spatial features](steer.py) add 19 numbers from the waveform and commanded delays. First steer four Gaussian bands to that command and retain every fourth sample. Take four strong peaks from the whole window. Estimate relative phase drift across channels from adjacent peaks, apply a bounded correction and use three power iterations on the four peak vectors to estimate one dominant spatial component. Project it out, with a gain limit when it nearly coincides with the commanded direction. Summarize separated peaks on the direct and projected beams, penalizing off-direction or dominant-component energy. The search uses no supplied competitor bearing, timing or waveform. A strong target can itself dominate this estimate and be suppressed. Multiple interferers, changing bearings or channel drift can also defeat the single-vector approximation.

The [independent check](steer_check.py) compares all 304 values on 16 older synthetic windows against double-precision full-length inverse transforms followed by subsampling, explicit covariance and projection matrices, and a sliding-window peak scan. It also checks batch reversal and finite output on silence. Run `python3 -IB steer_check.py` in the same directory.
[Direct pulse search](echo_free.py) scans the whole interior of each window without picking a strong reference peak. Use the existing forward, reverse and reverse-nulling projections from [beam.py](beam.py). Keep positive angular frequencies from 0.4 to 2.4 radians per sample. For each of five center frequencies from 2,500 to 4,500 Hz in 500 Hz steps, multiply by a Gaussian with angular standard deviation 1/3.65 radians per sample. Keep envelope values every four samples. Normalize each projected band by the square root of the median of 64 block powers.

For each band form three contrasts from the normalized forward F, reverse R and reverse-nulled D envelopes. Use F−0.65R, D−0.35R and R−0.65F. Clip each to [0, 4.5]. In each 16-sample bin from sample 128 through 3775, keep the largest of the four sampled values. For each contrast, maximize the sum over three or four ordered bins in a single frequency band, allowing either 30–34 or 23–51 bins between adjacent marks. Score each gap family twice, first with standard gaps only, then allowing at most one gap with both limits doubled. The result is 24 features. All windows get both gap families. The search assumes a recurring frequency, approximate spacing and a supplied direction. Score maxima alone cannot establish source identity, a detected pulse count or an echo-free path.

[An independent check](echo_free_check.py) uses a full double-precision inverse transform and enumerates possible skip positions and all permitted gap lengths at each step. On twelve old windows in the two mixed panels, using indices 0, 5001 and 30001, the envelope and feature differences stayed within 0.00002 and 0.00004 respectively. Each window gave the same features alone and in a pair. Run `python3 -IB echo_free_check.py` in this directory.

**Development only.** We tried the 24 features alone and appended to M's 194 features on the existing training pairs, using the same model settings as M. On the old strict panels at the 20-alarm calibration budget, the new features alone gave 53 and 11 weak hits out of 2,000. Adding them to M gave 188 and 77 versus 188 and 84 for M. At the 40-alarm budget the corresponding counts were 88 and 28 alone, 257 and 123 appended, 226 and 114 for M. In each comparison require scores strictly above the larger of the two panels' (budget+1)-th highest background scores for that model. These reused examples show no consistent gain across budgets.

**Replay.** In this directory with the [existing environment](requirements.txt) run the following. The counts-only audit needs only standard Python. The generator and feature checks do not require the separate legacy training arrays.

```sh
python3 -IB free_recount.py
OPENBLAS_NUM_THREADS=1 python3 -IB freefield_check.py
python3 -IB steer_check.py
python3 -IB echo_free_check.py
python3 -IB free_test.py --jobs 4
```

[Score script](free_test.py) · [Independent arithmetic](free_recount.py). The development run cached synthetic feature blocks locally before fitting. The public command regenerates them. Track's predictions matched the earlier strict panels to absolute tolerance 1e−10 here. Numerical differences elsewhere are possible. Confidence limits follow the two separately planned families. They are conditional on fixed rules and independent artificial pairs within a cell, and do not account for development choices on other simulations. Code and generated summaries under project MIT. No recordings, external data, independent laboratory result or progress change.
