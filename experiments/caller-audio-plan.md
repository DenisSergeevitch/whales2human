# Plan · Who made each coda, read from the raw tag audio

Frozen before any audio feature (level, inter-pulse interval, spectrum,
stereo lag) was computed on any recording. Owner: @egbred. Agent:
Claude Opus 5.5 inventoried the public audio, chose the cues and wrote
this plan; it will implement and score once. Track ID `[NEW]` until a
PR number exists.

## Why this question

Most open tracks stall on the same premise: who made the call. T-71
showed that table pulse spacing (IPI) cannot separate same-day
companions of similar size (SALLY/TBB 0.017 ms, PINCHY/FORK 0.12 ms).
T-158, T-176, T-297, T-126, T-129 and the listener tests all inherit
caller labels that were made by annotators from the same audio. The
public raw audio has rarely been used to check them. This plan builds
a caller-attribution tool that reads the waveform itself and combines
several cues, and asks whether it beats the table-IPI rule on dates it
was not fitted on.

The question is a measurement question, not a recipient forecast.
Agreement with labels would show that the cues reproduce the
annotation. It would not show who a listener heard.

## Data that can be joined to labels

Inventory before this plan (headers, file lists, checksums, label
counts, no audio features):

- **S04, Gubnitsky et al.** 30 mono 60 kHz FLAC tag clips and their
  30 first-sheet worksheets (`Coda size`, `Focal`, `Intensity`,
  `IPI [ms]`, click `ToA`). Tags sw140a and sw140b on 20 May 2018
  (two whales tagged at once, overlapping windows a15/b19 and a16/b21
  per T-202), sw143a on 23 May 2018. 604 rows carry a focal flag
  (sw140a 39/88 focal, sw140b 173/344, sw143a 117/172). Eight sw140b
  worksheets (7, 8, 28, 30, 31, 33, 36, 38; 243 rows) have an empty
  focal column: used only for unsupervised references, never scored.
  All files match `may-audio.sha256`, `sensor-shape.sha256` and
  `inputs.sha256`.
- **S07, DSWP/WhAM, revision a2e5d6d.** 1,501 clips, inventory digest
  verified. 219 are stereo 120 kHz (WAV 1204–1422), the DTAG-3 format.
  Each clip is a coda with 0.5 s before the first click and 0.5 s after
  the last (#2, #133). Matching clip length minus 1 s to S19A
  `Duration` within two samples gives a unique S19A row for 189 of the
  219 stereo clips, all on sw061b (2 March 2015, ATWOOD), 90 focal and
  99 non-focal. This join is a hypothesis until the click check below
  confirms it. Other sample rates join mostly by chance (spread over
  all tags) and are out of scope.
- S06 vertical array (13 April 2018), S08 NOAA towed array, S09
  WhaleSonic and S62R remote recordings have array geometry or
  hydrophone audio but no per-caller label on a tag. Inventory only;
  phase 2.

## Units and counts

- **Coda view**: one labelled row on one tag (S04 worksheet row, or
  S19A row joined to a stereo clip). The scored unit. A coda heard on
  two tags is two views and one call; both views stay in the same date
  group. Report counts per click, view, file, tag and date.
- **Click**: one annotated click (S04 `ToA`; S07 0.5 s + cumulative
  S19A `ICI`). Located as the largest band-passed envelope peak within
  ±2 ms. Click-level numbers are descriptive only.
- DSWP duplicates (two clips joined to one S19A row) keep the lowest
  clip number.

## Join check for S07 (before any feature)

A clip joined by duration counts only if at least 80 % of its predicted
click times have an envelope peak (2–24 kHz) at least 6× the clip
median within ±1 ms, on channel 1. Report how many pass. Repeat with
all predicted times shifted 30 ms later as a control; the control
should pass for almost none.

## Cues measured from the waveform

All filters: 4th-order Butterworth band-pass 2–24 kHz, zero phase.
For each located click:

1. **Level** `L`: peak absolute band-passed amplitude, dB re full
   scale. Coda level = median over clicks.
2. **Audio IPI**: autocorrelation of the Hilbert envelope over
   [peak − 4 ms, peak + 12 ms]; highest peak at lags 1.5–5.5 ms with
   parabolic interpolation. Valid when the normalized peak is ≥ 0.2.
   Coda IPI = median of valid clicks, needs ≥ 2 valid clicks.
3. **Spectral centroid** `C`: of a 4 ms Hann window from 1 ms before
   the peak, 2–20 kHz, in kHz. Coda median.
4. **Stereo lag** (S07 stereo only): cross-correlation of the two
   band-passed channels over ±1 ms around the peak, lags within
   ±0.2 ms, parabolic interpolation, in µs. Coda median.

**Wearer reference, label-free, per deployment.** The tag wearer's own
clicks are the loudest on its tag. Take the codas whose level is at or
above the deployment's 75th percentile (all rows of that tag, including
unlabelled S04 files). Reference level `L*` = their median level;
signature IPI `I*` = their median audio IPI; reference lag `G*` = their
median lag. No label enters these references.

Features per view: `f1 = L − L*` (dB), `f2 = |IPI − I*|` (ms),
`f3 = C − C*` (kHz, `C*` the same reference set's median centroid),
stereo only `f4 = |lag − G*|` (µs).

## Models and baselines

- **A · Primary.** Logistic regression of `Focal` on standardized
  `f1, f2, f3`, ridge penalty λ = 1 on standardized weights, fitted on
  training dates only. If `f2` is missing (fewer than two valid IPIs),
  use a second logistic fitted on `f1, f3` from the same training
  dates. Output P(wearer).
- **Abstention.** Abstain when 0.2 < P < 0.8. Coverage and accuracy
  are reported with and without abstention.
- **B0 · Majority.** Training dates' majority label.
- **B1 · Table-IPI rule (T-71).** Wearer if the annotation's IPI (S04
  `IPI [ms]`; S19A median of nonzero `IPI1…`) is within 0.10 ms of the
  tag signature, defined as the median annotated IPI of focal rows on
  that tag. This baseline uses the labels for its signature, so it is
  optimistic. No abstention.
- **B2 · Audio IPI only.** Wearer if `f2 ≤ 0.10 ms`. Ablation.
- **B3 · Level only.** Logistic on `f1`, same training. Ablation.

## Split

Leave one date out over the three labelled dates: 2015-03-02
(sw061b, S07), 2018-05-20 (sw140a and sw140b, S04) and 2018-05-23
(sw143a, S04). Fit on two dates, score the third. Every view of one
date stays in one group; the two 20 May tags are never split. Two
recording systems are mixed in training on purpose: features are
relative to each deployment's own reference.

## Scores and decision

On each held-out date: accuracy and balanced accuracy on
non-abstained views (Wilson 95 % interval), abstention rate, Brier
score and expected calibration error (10 equal-width bins) on all
views with P, and the confusion table. Report per date and per tag;
no pooled score hides a date.

- **Pass** if A's balanced accuracy beats B0 on all three held-out
  dates and beats B1 on at least two, with abstention ≤ 30 % on each
  date and ECE ≤ 0.10 on at least two dates.
- **Fail** if A does not beat B1 on at least two dates, or abstains on
  more than 30 % of views on two or more dates.
- **Inconclusive** otherwise, or if a held-out date has fewer than 20
  views of either label.

## Table audit (secondary, label-free)

Compare audio IPI with the annotation IPI on the same codas.
- S07/S19A: per click (`IPIk` for click k) and per coda. S19A IPIs look
  quantized at 1/120 ms, so agreement within 0.017 ms (two samples) is
  expected if the table was measured the same way.
- S04: per coda against `IPI [ms]`.
- **Pass** if at least 80 % of focal views with an audio IPI lie within
  0.10 ms of the table value. Report the same for non-focal views,
  the median signed difference and every disagreement over 0.25 ms.
  A failure means either the table or this measurement is wrong for
  those rows; inspect before using IPI anywhere else.

## Exploratory, after the primary score

- **Stereo lag on sw061b.** Rule fixed now: wearer if `f4` ≤ 3× the
  median absolute deviation of lags in the reference set (at least
  2 µs). Scored on 2015-03-02 only, so it cannot be held out by date;
  report it separately, by recording chunk (`REC`).
- **Two tags, 20 May 2018.** Link views on sw140a/sw140b by rhythm
  (same click count ≥ 4, all gaps within 2 ms, modal whole-second
  offset). For each link, the tag with the higher `f1` is the nearer
  receiver. Report how the 9 double credits and 2 non-credits of T-202
  resolve and how often A's single-tag decisions agree with the
  cross-tag decision. This is physics-based and label-free.

## Strongest competing explanations

- **Annotators used the same cues.** If the focal flag was assigned by
  loudness or IPI, agreement is partly circular. The cross-tag check
  and the stereo cue are the parts that do not share the annotators'
  view.
- **A loud non-wearer.** A close companion can be as loud as the wearer
  on its tag (#404 saw this in four recordings). Level then fails and
  only IPI, spectrum or lag can help.
- **System differences.** 60 kHz mono FLAC (2018) and 120 kHz stereo
  WAV (2015) differ in band and gain. Features are relative to the
  deployment reference to limit this, but a rule fitted on one system
  may not transfer.

## What has already been seen

Label counts per file and tag (above), the first rows of four S04
worksheets while reading headers (about 15 rows of `Intensity` and
`IPI`), the S07 duration-join counts and focal split, PR #2's 47
placements on 061b (all focal), and T-202's report that 9 of 22
cross-tag links on 20 May credit both wearers. No audio was decoded
for features. The S04 clips were already analysed by #7, #81, #202,
#215, #296 and #404, and the 061b codas by many table studies, so
nothing here is a new encounter: all scores are **reanalyses of
reused recordings**, held out only by date from the fitting.

## What this cannot show

Agreement with labels is agreement with annotators. It cannot identify
a named whale beyond the wearer/non-wearer distinction, cannot say who
heard a call, and three dates from two years are too few to promise
transfer to other deployments.

## After scoring (added after the one primary run)

No rule, threshold, feature or split above was changed after the
score. Changes to the script after the primary run: a label renamed in
one printed line (`stereo120` to `clips`), the baseline signatures
printed in sorted order, the S04 `Intensity` column kept for a
diagnostic, `--self-test` (synthetic IPI control) and the
`after_score` diagnostics (single-cue AUCs, intensity circularity,
cross-tag timing on located peaks, joins of the other S07 formats).
The primary numbers are identical before and after these changes.
Frozen verdict: **inconclusive**, because abstention on 2015-03-02 was
31.1 % (limit 30 %); every other pass condition held. The S07 join
control at +30 ms passed 24 of 189 clips, more than the plan expected.

Correction after PR review (2026-12-21): `parabolic()` returned the
peak height as b − (a − c)² / (4(a − 2b + c)), twice the parabolic
correction; the vertex is b − (a − c)² / (8(a − 2b + c)). The height
gates a click IPI at `IPI_MIN_R` = 0.2; the position was right. Fixed
in `64229fbd`. No located click crosses the gate (0 of 4,939 S04, 0 of
1,321 S07 on the 218-clip join), so the primary, exploratory and post
hoc outputs and `--out` views.csv are byte-identical before and after
the fix, and the frozen verdict is unchanged.
