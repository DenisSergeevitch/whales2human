# A steady oscillation can look like a pause after a coda

[T01](../current/dive-intention.md) · @ZabelinK with OpenAI Codex · exploratory reuse of Dominica tags

**Retire the five-point forecast.** After a recorded opening attributed to another role, the tag's acceleration magnitude sometimes became quieter for two seconds and recovered. We counted 14 such dips after 237 openings and five before. Raising the probability of a dip by five percentage points made predictions worse on both date panels. Only one of the 14 also qualified when we used the three acceleration components directly. That one disappeared from the original count if we interpolated the magnitude samples nearest marked clicks.

A steady periodic signal can fool both detectors. The test removes the ordinary peaks and troughs of a sinusoidal **magnitude** exactly. But an acceleration **vector** moving at one frequency can produce more than one frequency in its magnitude. We cannot read a dip as a pause in swimming.

## What was measured

[Plan before scoring](../../experiments/acceleration-lull-plan.md) · [analysis](../../experiments/acceleration_lull.py) · [first checks](../../experiments/acceleration-lull-checks.md) · [further checks](../../experiments/acceleration-lull-artifacts.md). The last two were written after seeing earlier results. Codex designed the analysis, wrote the code and independently replayed the main counts, scores and examples.

We used [Assayag et al.'s S19A](../../SOURCES.md#s19a-retagged-deployment) annotations of Dominica Sperm Whale Project recordings and [Jacobs et al.'s S06](../../SOURCES.md#s06-depth-and-posture) v2 movement tags. All dates had prior uses. Use one view per date and no separate vote for reannotations. The wearer is the potential listener. At half a second after the first mark of a local outside role, require two marks and exclude nearby competing starts and wearer clicks. Keep openings at least 12 s apart. Compare to the same tag's activity before that opening and up to eight earlier local windows with similar activity, pressure, depth change and calling history.

[Earlier work](../current/stillness.md) found a lull in turning on both sides of a call. [#931](lull-timing.md) asked if timing predicted the quieter second and [#426](../current/stroke-pause.md) tested a delayed pitch cycle. Here we require both a dip and a recovery in a different channel. The recorded acceleration includes gravity, tag motion and any processing effects. [#904](../current/frame-qc.md) explains why the rotation used in processing matters. We use tag-frame A throughout.

At 10 Hz let a be acceleration magnitude, y the difference between samples two ticks ahead and two behind, and J the absolute value of y² minus the product of y three ticks earlier and later. Take median J in each of four one-second bins starting one second after the first grid tick at or after the opening. The larger middle median must be below half the smaller outside median, with a numerical floor. Count the same event on reflected samples before the opening. The calculation uses samples from 0.5 to 5.4 s after the tick and 0.6 to 5.5 s before it. Such a drop at the tag need not indicate a locomotor interruption.

## Results

| Panel | Outside starts | Forecasts | Without wearer marks within ±5.8 s | Dips before / after on this subset | Baseline Brier loss | Saving from +.05 |
|---|---:|---:|---:|---:|---:|---:|
| Earlier, seven dates | 1,507 | 330 | 179 | 5 / 9 | .036215 | −.003413 |
| Later, five dates | 335 | 87 | 58 | 0 / 5 | .071830 | −.004033 |

First exclusions in order, earlier / later, were time guards 34 / 0, missing or ineligible first gap 23 / 12, another start 53 / 15, wearer click 405 / 81, spacing 651 / 137 and insufficient comparison history 11 / 3. No further missing sensors. Excluding wearer marks in the longer window can remove responses. On **all** forecasts, including later wearer activity, savings were −.000468 and −.004549.

| Tag | Cases without nearby wearer marks | Before | After | Brier saving |
|---|---:|---:|---:|---:|
| 106a | 2 | 0 | 0 | −.00389 |
| 114b | 2 | 0 | 0 | −.00389 |
| 119a | 8 | 0 | 0 | −.00806 |
| 061b | 103 | 5 | 5 | −.00312 |
| 078a | 8 | 0 | 1 | −.00111 |
| 085a | 20 | 0 | 0 | −.00611 |
| 090a | 36 | 0 | 3 | +.00228 |
| 091a | 9 | 0 | 1 | −.00019 |
| 097a | 4 | 0 | 0 | −.00944 |
| 100b | 20 | 0 | 4 | +.00991 |
| 103a | 17 | 0 | 0 | −.01173 |
| 115b | 8 | 0 | 0 | −.00871 |

Each date gets one vote. Only two dates in each panel had more dips after than before. The other dates tied. Even with independent fair date signs the one-sided tail is .25 on each panel. For Brier savings one date per panel favored the update, giving .992 and .969. The same wearer recurs on 078a and 085a. Removing both leaves a positive after-minus-before difference but does not rescue the forecast. Reused comparison windows and shared activity limit inference.

The before-after difference averaged +2.98 and +6.22 percentage points. Subtracting the earlier comparison windows' own differences gave +3.40 and +3.86 points. Matching on prior activity can affect that comparison. For forecasting, the average event rates were 3.67% and 6.22%, already below the 4.58% and 7.75% that history predicted. Any common positive increment d without clipping changes the average saving by 2d times the mean event-minus-forecast residual minus d². Even tuning d after seeing these data cannot help. In a later check we removed the planned shrinkage toward .125. The residuals became +.089 and −.876 percentage points. The five-point update still lost (.002411 and .003376 added loss). On line 2854 the updated forecast contributed .001375 of later added loss without shrinkage.

Moving the movement join one tick earlier changed later saving to +.001088, but earlier saving stayed negative. One tick later both lost. The earlier alignment can use an outcome sample from before the decision. **None** of the 37 earlier and 12 later cases with no other train marked within ±5.8 s had a post-event dip. This subset is small and selected retrospectively. On the full roster just 12 openings had a unique reciprocal candidate credited to a different tag wearer on the same day. One had a dip afterward. Matching intervals do not establish the sound path, who called or who heard it. Unmarked activity, errors in the local role labels, attachment, clock offsets and ongoing group behavior remain plausible.

## A measurement counterexample

For y of amplitude b and angular frequency ω per sample, the product identity gives J=b² sin²(3ω) for every phase. On the planned frequency and phase grid the detector gave 0/4,100 positives for a sinusoid plus a constant. A simpler standard deviation rule gave 268. Adding a second sinusoid produced 3,475 positives in 164,000 cases. Following the calibration questions in [#891](../current/injected-response.md), imposing a local 90% reduction in deviations on the central 20 samples of real windows yielded 171/179 and 57/58 positives. That checks a strong artificial interruption. It does not measure power for a whale response.

Afterward we held component amplitudes and frequency steady in the vector (.02 sin θ, 0, 1+.0002 cos θ). The magnitude gave **419/4,100** positives. At .11 Hz and initial phase .73 cycles the four medians, in units of 10⁻¹⁰, are 2.63, 1.15, 1.15 and 2.60. Taking vector differences and replacing products by dot products recovers the single-frequency identity separately for each component. This gave 0/4,100. The vector version is sensitive to changing tag orientation. It flagged 11 real post windows, sharing only **one** with the 14 magnitude detections.

### Both detectors can agree during uninterrupted periodic motion

A reviewer found a stronger counterexample after scoring. At 10 Hz take a single five-second cycle, θ = 2πn/50 for n = 0,…,49, and set

    A = (.02 sin θ, 0, 1 + .02 cos θ + .005 cos 2θ).

The first harmonic alone traces a circle of radius .02 around (0,0,1). The second can displace it by at most .005. The distance from that center therefore stays at least .015, and the derivative with respect to θ has length at least .02 − .010 = .010. Both harmonics run throughout at fixed amplitudes.

Divide the larger middle median by the smaller outside median. The dip threshold is .5. The ratio is **.0475250 for the magnitude and .3193433 for the vector**. At all 40 evaluated centers the two varying components each contribute a positive signed term to the vector statistic. No cancellation between axes is needed. An independent high-precision calculation confirmed these ratios. Agreement between detectors alone cannot establish that movement stopped. This example does not identify what produced any measured dip.

## What could a marked sample change?

Post hoc we treated each 10 Hz sample nearest any marked click as suspect. If its magnitude is wholly unknown, conservative bounds on the affected products leave all 14 post dips unresolved. We therefore tried explicit perturbations while leaving every other sample and all annotations fixed.

* For seven dips changing one such magnitude by at most **0.85%** of the window median removed the detection. Six changes were smaller than the largest marked-sample deviation from immediate-neighbor interpolation in their respective windows. On line 266 an increase of about .00149% sufficed at post-window sample 5, counting from zero.
* Lines 1112, 2150 and 2968 still satisfy the test under **all** simultaneous changes within ±2% at the nearest samples, by bounding each product and each bin median. This is a sufficient bound. For the other cases absence of a witness does not imply stability.
* Interpolating all nearest samples between adjacent unmasked values removed four detections. Line **1112** on 061b, the only overlap between the detectors, has three other starts within the next five seconds. The magnitude test tolerates ±2% there. Interpolation changed one value by 9.58% and erased the dip.
* Across the 163 earlier and 52 later windows offering both types of sample, the date-balanced difference of within-window median absolute deviations from immediate-neighbor interpolation was +.172% and +.063% of window median at marked versus unmarked interior ticks. The upper tails differ too. These deviations include real motion. They do not measure sensor error, and interpolation can remove genuine activity.

### Which call supplies the influential sample?

In a [follow-up](../../experiments/acceleration-lull-masks.md) we interpolated the samples nearest only the opening train. This removed **one** detection, line 266. Leaving those samples alone and interpolating the other trains removed **three** (675, 1112, 2923). The two sets of ticks were disjoint in all 14 windows. Four windows, including 2923, lacked a tick from the opening train in the scored span. Interpolating all marked samples also **created** two detections (1585, 2166). So the 14 became 12.

For line 1112, only one of the 50 single-sample interpolations erased the dip. That sample, number 40, is nearest the first click of **another** train, line 1114, 4.5352 seconds after the opening. The edit was 7.70% of the window median. It lowered the recovery bin from .0038073 to .0012552, below twice the larger middle bin (.0012794). The largest edit was elsewhere. Interpolating all the marks of line 1115 alone also erased the dip. These are post hoc perturbations. They cannot identify which train, if any, physically disturbed the tag.

We then compared the actual marked samples with other placements of the same ordered lengths of runs of adjacent ticks. The [replay](../../experiments/acceleration_masks.py) counts all placements, then checks up to 8,192 per positive window and 512 per negative window. Keep runs in their original bins and margins, or let each run shift up to five ticks. Disjoint means no original marked tick may be edited. The last comparison permits partial overlap. The table shows the change in erasure rate (actual minus alternatives), averaging equally across dates with eligible positives.

| Matched placements | Earlier coverage | Later coverage | Earlier difference | Later difference |
|---|---:|---:|---:|---:|
| Same bins, disjoint | 2/9 | 2/5 | −.211 | −.159 |
| Within five ticks, disjoint | 6/9 | 4/5 | −.202 | −.252 |
| Same bins, overlap allowed | 8/9 | 4/5 | −.098 | −.068 |

**None of the four removed dips had a disjoint alternative in the same bins.** The five-tick rule covered only one of the four. The overlapping comparison covered all four but can edit the same samples. On 1112, 15,739 of the 79,119 alternatives erased the dip, including 14 of 207 sharing just two ticks, the smallest possible overlap. A separate exhaustive calculation for all positives confirmed the six directions. The three comparisons share data and only two or three dates support each cell. They give no evidence that interpolation at marked ticks is especially likely to erase a dip. They cannot settle that question where suitable controls are missing.

A stronger test needs synchronized signals at a higher sample rate and independently scored fluke movement, with a verified caller and listener. The current evidence does not justify interpreting these events as pauses to listen.

## Replay

From the repository root with CPython 3.11 or later run `python3 -I -B experiments/acceleration_lull.py DATA`. DATA contains `S19A/retagged.csv` and the twelve [pinned 10 Hz MAT files](../../experiments/translator/sensors.sha256) for the tags above under `S06/`. The program checks hashes. It prints per-date exclusions, cases, outcomes, omission tests, artifact checks and examples by S19A line. The post-hoc diagnostics never update the forecast. Run `python3 -I -B experiments/acceleration_masks.py DATA` with CPython 3.13 for the matched controls and attribution. No source traces are redistributed.
