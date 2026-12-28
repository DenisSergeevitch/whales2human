# T-426 · Does allowing a different stroke period recover motion after a late crossing?

2026-12-25 · @SeiOkami with OpenAI Codex · exploratory measurement audit

[#426](https://github.com/DenisSergeevitch/whales2human/pull/426) measured
late upward pitch crossings near the final click of codas marked nonwearer.
[#427](https://github.com/DenisSergeevitch/whales2human/pull/427) checked
crossings in a magnetic projection. [#1800](https://github.com/DenisSergeevitch/whales2human/pull/1800)
let phase vary while fitting the pre-end period in one-cycle windows.
Its four apparent two-sensor losses among eight stable late crossings,
the concentration on 061b and evidence of pre-onset loss in other cases
are known. We test whether weak fits at the old period reflect
continuing, measurable motion at a different period. Both models use
identical windows. No new outcomes were read before this plan. No new
encounters or progress criterion enter.

## Recordings, timing and opportunities

Use the S19A and S06 files and digests in [the original manifest](../stroke-pause.sha256).
Use only the local sensor views listed below. Other S19A rows enter the
duplicate screen if on one of the seven dates. Dates follow
[the encounter register](../../tools/encounters.csv), derived partly
from S01. Other views on a date remain in its group.

| Date | Group | S06 view | Keep file seconds in |
| --- | --- | --- | --- |
| 2014-04-16 | dm106 | sw14_106aprh10.mat | [9925, 30598) |
| 2014-04-24 | dm114 | sw14_114bprh10.mat | [0, 23339) |
| 2014-04-29 | dm119 | sw14_119bprh10.mat | [0, 31572) |
| 2015-03-02 | dm061 | sw15_061bprh10.mat | [0, 26738) |
| 2015-03-19 | dm078 | sw15_078aprh10.mat | [0, 35538) |
| 2015-03-26 | dm085 | sw15_085aprh10.mat | [0, 34153) |
| 2015-03-31 | dm090 | sw15_090bprh10.mat | [0, 32423) |

The attachment bounds come from [T-1632](../behaviour-labels/deployments.csv).
The bounds and finite sensor readings are coverage screens. They
cannot independently verify uninterrupted attachment. Use raw tag-axis
A and M vectors, which are insensitive in norm to a constant axis
reflection. Use p (depth), pitch (radians), and the sample frequency
from each file. Keep all views and overlapping annotations together.
All groups were already used by #426 and #1800. Do not score the later
dates. S06 v2 is CC BY 4.0. Separate S19A table terms are unclear.
Retain only permitted aggregates and citation locators publicly.

A possible sender is the source of a Focal = 0 annotation on B's tag.
B is the measured animal. Cue onset s is TsTo in file seconds. Let t
be s plus the sum of the first nClicks−1 ICIs, including zero values.
An end above 40 clicks is unknown; missing or nonfinite fields also
abstain from assigning a time. Sample zero is zero, and sample index
is floor(time × file Hz), using decimal arithmetic for marking
boundaries. This uses a retrospective cue marker. A local role, the
Focal flag and the annotation do not establish a named sender,
addressee, direct path, clock drift, or audibility. There is no
verified audio coverage, echo screening or synchronization bound.

Reconstruct the original #426 pitch delay with this restricted cohort
and the following rules, based on [#426](../stroke-pause-plan.md)
and its corrected end rule:

1. At t use the 30 s preceding it, including sample k = floor(t fs)
   and excluding sample k − 30 fs. Require the window to be attached
   and p and pitch finite, p[k] ≥ 20 m, and at least four upward marks
   in (t−30 s,t]. From the start of the file, use SciPy order-two
   Butterworth band-pass 0.10–0.35 Hz then forward lfilter starting at
   zero on pitch with nonfinite values replaced by zero. The mark is
   the later sample of a negative to nonnegative crossing. P is the
   median consecutive interval, 3 to 10 s inclusive. Require its
   population SD divided by mean ≤ 0.25 and filtered pitch RMS ≥ 1°.
   The last mark c is no earlier than t−1.5P.
2. Flag both views if a Focal = 1 row matches any row on another tag
   the same date, same click count and corresponding available ICIs
   within 2 ms inclusive. Exclude the cue if marked duplicate and
   any moment with a flagged ongoing row or flagged ending in
   (t−30 s,t]. Treat a flagged row with unknown end as conflicting
   when its start is in (t−30 s,t]. Exclude any unknown end starting
   within that interval. Exclude an ongoing wearer coda or, for cues,
   any wearer coda starting in [s,t]. A finite coda is ongoing after
   or at its start and strictly before its end. Exclude flagged starts
   in (t,t+15 s] as a retrospective cohort screen. Keep passed cues
   in order of t then file row, separated by at least 10 s on each tag.
3. The comparison log uses times 0, 10, 20, ... s with the same
   marker/rhythm rules, no coda ongoing or ending in (t−10 s,t], and
   no cue-specific conditions. A comparison is labelled by annotation
   availability around t, never by acoustic silence. The prediction
   F is the first c + integer P strictly after t. A pitch delay means
   no new mark through floor((F+P/2)fs), inclusive. Require finite p
   and pitch with attachment through that index. Keep phase
   (t−c)/P ≥ 1 as an already-overdue category, separate from the
   main comparison. Count these and any screened out rows.

## Period and motion on the same samples

Use N = round(2P fs) samples (nearest even on ties). Set three
nonoverlapping blocks, each N samples. The two prior blocks are
consecutive and end strictly before s (the sample before ceil(s fs)
ends the second). The post block starts at k+1 after t and extends
about two prior cycles. For a grid anchor use s=t for descriptive
summaries, and use s=t−(cue duration) when evaluating each matched
slot. Require all blocks through the latest sample attached, finite
and below the surface boundary used to define a dive. Reject an
overdue case from the main comparison when c+P ≤ t. The start/end
gap is unused. P is from the original decision at t, so the pre-onset
comparison is retrospective. Subtracting drift here means fitting a
constant and linear time term separately on each sensor axis.

At each fixed frequency f, least-squares fit cos(2πf i/fs) and
sin(2πf i/fs) along with those drift terms, i=0..N−1, for all
three axes of each sensor. Phase and axis coefficients vary freely
in both models. Strength is the Euclidean norm of the six harmonic
coefficients of each sensor. The fixed frequency is 1/P. The free
frequency is shared by A and M and selected from the sorted unique
values {1/P} plus (1/P) × {0.70, 0.75, ..., 1.30}, retaining
[0.10, 0.35] Hz inclusive. This is a bounded alternative, with no
other searched models in the outcome analysis.

To judge whether the alternative fits outside the data used to pick
its frequency, cut a block into four contiguous folds using
endpoints floor(jN/4), j=0..4. For each held-out fold choose a
frequency on the other three folds only, minimizing the mean of the
A and M training residual sums of squares, each divided by the
sensor's residual sum of squares from its training drift-only fit.
Fit harmonic coefficients on the training three folds and predict
held-out samples. Choose smaller frequency on exact ties. Run the
fixed and drift-only models on identical splits. For each sensor
sum its held-out squared residuals across folds, and define
R² = 1 − error / drift-only error. Zero drift-only error is
unavailable for R², never evidence of recovery. For amplitude
descriptions refit on all block samples and select full-block
frequency by the same normalized objective. Report fold frequencies
to expose unstable period estimates. A materially improved free fit
requires held-out free R² ≥ 0.20 and free-minus-fixed R² ≥ 0.05
for each sensor. Improved prediction alone cannot pass recovery.

Measure motion separately as the square root of total vector power:
subtract each axis's full-block drift, multiply by a symmetric Hann
window, pad with zeros to 8N, take the real FFT and sum squared
magnitudes over axes and bins with frequencies in [0.10, 0.35] Hz.
Use the same N and scaling within a comparison. No period is selected
for this measure. It can reflect body motion besides fluking.

For each metric (fixed strength, free strength and vector power
root, on each sensor) divide post by the arithmetic mean of the
two pre-onset values. Require positive pre values and a second/first
ratio in [0.50,2.00] for fixed strength and vector power root on
both sensors. Unstable cases stay in the attrition table. Classify:
- A fixed loss is fixed ratio < 0.50 on both sensors.
- A fixed loss with free strength ratio ≥ 0.50 and power root ratio
  ≥ 0.50 on both sensors, and the held-out improvement above, is
  **period-compatible motion**. Otherwise a better fit alone does
  not rescue it.
- A fixed loss with free strength ratio < 0.50 and power root ratio
  < 0.50 on both sensors is **sustained attenuation** over the measured
  post window. A fixed loss meeting neither classification is ambiguous.
- No fixed loss is a separate category. Show A/M disagreements and
  exact ratios. Earlier decline is reported when the more recent
  pre-onset block is below half the older block on both vector power
  metrics. It precedes the cue and cannot be counted twice as a new
  onset. Any 0.50 threshold uses the full-precision estimates.

## Comparison, verdict and verification

Compare the proportion of stable late cue cases with period-compatible
motion and sustained attenuation, focusing on the subset with fixed
loss. The proposed frequency-drift explanation gains concrete support
for a case only when all recovery screens pass, and the claim that
it explains most fixed losses fails if at most half recover.
Report both numerators over the same fixed-loss denominator, with
exact case/locator/clock, dive and date breakdown. Fewer than five
stable fixed losses or fewer than three dates with them permit a
case-level audit only. Omit each date and 061b in particular. A table
of no-fixed-loss and earlier-weakening cases must remain visible.
No biological effect is ruled out by a sparse result.

For cue versus control, select a unique earlier grid anchor with
the same tag and dive (maximal contiguous finite p ≥10 m during
the attachment bounds) and direction class (10 s depth trend
<−0.30 m/s rising, >+0.30 descending, otherwise level). Require
distance from cue 30–600 s inclusive, depth within 25 m, absolute
difference in phase ≤0.20 cycles, P within 1 s, prior marking
density within 2 ends and no overlap of measurement windows within
the pair. Density counts any other known coda ends in (t−30 s,t].
Require the same baseline stability rules and available attached
windows. These supplant a fit on different dives. Sort cues by tag
then t and choose an unused candidate minimizing squared differences
in depth/25 m, depth trend/0.30 m/s, phase/0.20, period/1 s,
mean previous 10 s pitch/10°, CV/0.10, prior filtered RMS/1°,
density/2 and time/600 s. Ties choose the earlier grid anchor. Do
not use the control's post movement or delay in matching. Test the
descriptive target of joint pitch delay and sustained attenuation
against grid frequency on exactly the resulting pairs. Report
cue-only and control-only events, date-weighted pair differences,
leave-date-out range and missing matches. No matching by a later
wearer reply. The comparison is uninformative about the cue when
coverage removes most dominant-dive opportunities or the contrast
does not survive omitting 061b. A same-dive glide or shared activity
can remain. The baseline is the animal's own earlier motion and
matched no-annotation anchors, with no fitted listener classifier.
Because the outcome is an integrated window, it does not time
the beginning of a physical pause or establish event order.

Recompute classification at −1 and +1 s by shifting the A/M
windows together by round(fs) samples; keep the original opportunities,
periods, timing classifications and matches. Flag unavailable shifted
blocks. Also remove pairs with another marked start on either side from
the anchor strictly afterward through the final sample. These
checks stress clock alignment and call overlap without supplying a
clock bound. Log unresolved and withheld cases by source locator.
Use synthetic blocks for equal amplitude with constant period and
shifted phase, equal amplitude with a 20% period shift, amplitude
halved beyond the decision boundary (ratio 0.25), and flat future.
Test that future sensor edits cannot change prefix features or the
frequency selected from a held-out fold's training set, excluding the
documented coverage and duplicate vetoes. Recount the decisive raw
records and matched denominators with a separate implementation of the
crossing, block and score rules. Differences remain reportable.

Planned replay from repo root:
`python -I experiments/recheck-stroke-period/replay.py DATA`.
DATA holds the original inputs named in the manifest, with a separate
argument for a locally renamed S19A file if needed. No network calls.
## Implementation details fixed before scoring

Local invocation also accepts a directory containing the original MAT
basenames at its root and a separately named S19A file via --retag.
No separate S01 file is needed because the date and tag aliases are
already in the checked-in encounter register. Exact annotation joins
use Fraction. Read every row for the seven date groups. A missing
known interval cannot give a duplicate match at that position. When a
row has no usable start, it is counted as unassignable and cannot
supply a time-based veto. For an exactly zero sensor drift-only
training residual, a free fit is unavailable for that fit rather than
dividing by zero. Exact ties take the smaller frequency. Use the
actual cue duration to define the grid's two earlier blocks, never
to alter grid eligibility or its pitch delay. Pre-onset weakening
counts among eligible cues with covered earlier windows before the
stability or overdue screens, including when the post window is
unavailable. A pair's joint outcome is available when both original
outcomes are available; never rematch using shifted window outcomes.
Power is reported as its square-root amplitude proxy. The post
model's fits are outcome measurements rather than real-time features.
