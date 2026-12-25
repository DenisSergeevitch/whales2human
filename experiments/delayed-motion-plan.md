# Does a coda mark a delayed burst of movement in another whale?

@9yocat-rgb with OpenAI Codex · exploratory · frozen before computing outcomes
on branch `w2h/persistent-00008`, starting at `754aeb7`.

[PR #286](https://github.com/DenisSergeevitch/whales2human/pull/286)
reported a spike in the tag's acceleration changes after 43.5% of
391 non-wearer codas at 4–6 s, versus 36.1% just before onset. Its
primary 0–2 s test failed. I read its
[method](https://github.com/Takexito/whales2human/blob/dc8bb202eb689d9435f0f69fae44dd5284de63bf/experiments/sudden_move.py)
and summaries, [T-18](../theories/failed/acceleration.md),
[T-37](../theories/current/entry-motion.md) and related PRs. I checked
source metadata, column names, deployment counts and hashes. No sensor
outcomes examined here yet. The delay comes from that exploratory profile.
All recordings have seen other uses. The six [spent S01 dates](README.md#which-recordings-count)
stay out throughout.

## What should transfer?

Four seconds after the last marked click of a different voice A on
wearer B's tag, raise the probability of a sharp acceleration change
in B's next two seconds by **.05**, capped at one. This asks for
roughly two thirds of the earlier unadjusted difference. Require a
gain over B's history and a gain specific to the delay. The strongest
rival is a quiet interval favorable for marking a call, followed by
ordinary movement during shared activity. That could lift several
later windows or also follow B's own calls.

- Reconstruct the descriptive pre / 0–2 / 4–6 s counts of #286
  on its four development dates, all nine views, then apply those
  definitions to three S01 dates it lacked and separately to S19A
  103a. Use its tag-wide 95th percentile in the annotation span ±600 s,
  release buffers, disputed-credit and spacing rules for this audit
  only. Count overlapping windows and show date effects. Its views
  can share calls. No pooled inference or prospective claim from this.
- For the **forecast**, fix one view per day as in T-37. Fit on
  2014-04-16 (106a), 04-29 (119b), 2015-03-19 (078a), 03-31 (090b).
  Reserve 2014-04-24 (114b), 2015-03-02 (061b), 03-26 (085a)
  and 2016-04-12 (103a). These are different encounters from
  #286's development set, possibly repeated animals. Score once
  after locking code. No fitting or tuning on the reserve.
- Use [S01](../SOURCES.md#s01-dominica-dialogues) role >1, wearer 1.
  Use [S19A](../SOURCES.md#s19a-retagged-deployment) Focal 0 vs 1 on
  103a. Infer neither a continuous identity for A nor silence from
  missing marks. Use TsTo plus the recorded gaps, sample zero at
  file start. These are annotated arrivals, conditional on the
  published classifications. No proof of a direct path or hearing.
- Order by end time. At end +2 s require ≥3 clicks, all gaps ≥15 ms,
  no cue click within 2 ms of another row's click on B's clock so far
  and no equal-count copy (all gaps within 2 ms, starts within 1 s)
  completed by then. Screen history for disputed wearer credits
  (same date across tags, equal count, all gaps within 2 ms, both
  sides) by omitting those rows from activity counts. Audit the
  cue's focal label against S19A and check results requiring
  corroboration. Space retained ends ≥6 s so scored windows do not
  reuse outcomes. Do not select by later motion, calls or labels.
  Count missing follow-up separately and score only complete triples.
- On [S06 v2](../SOURCES.md#s06-depth-and-posture) use 10 Hz A, p,
  pitch, [S18](../SOURCES.md#s18-tag-fields) and T-37's release buffers.
  Jerk proxy J at sample i is 10 times the Euclidean length of the
  three-axis change from i−1. Set a threshold per call at the 95th
  percentile of 1,200 consecutive J values ending at or just before
  its first click. Require finite coverage. This uses B's past
  to define a spike, unlike the retrospective audit. At each of
  +2, +4 and +6 s from the same end, predict any J above that
  threshold in the next 20 samples after floor(10 × decision).
  Update history at each decision, never beyond that sample.
- Baseline is one pooled ridge logistic regression, no delay label.
  Use log mean and log maximum J relative to threshold over 0.5,
  2 and 10 s, current depth and pitch and their 2 s changes,
  plus counts of marked A and B ends in the last 2 and 10 s
  excluding the anchor. Standardize on training rows, intercept
  unpenalized, minimize summed log loss plus 5 times squared slope
  norm. No parameter search. This predicts during a known exchange.
  Fit an additional movement-only comparison without the counts.
- Score the **reduction in Brier loss** (mean squared probability
  error) in the 4–6 s window. Also move the same raise to 2–4 or
  6–8 s on the same triples. Each gain is per adjusted window,
  equivalent to comparing sums over three windows. Average calls
  within date then dates equally. Show positives, false alarms
  and misses at .5, individual forecasts by CSV row, and gains
  after deleting each date and the busiest recording.
- At ≥3 test dates with ≥10 triples each and ≥15 triples with
  unequal outcomes overall, retire the specific rule if the gain
  is nonpositive or no better than either displaced gain.
  Otherwise require ≥.001 gain, positive on at least three dates,
  positive margin over zero and both shifts on every date deletion,
  and a one-sided rotation tail ≤.05 for a candidate. Rotate the
  three placement labels as a block per REC for 9,999 draws (seed
  286), comparing central gain minus the mean of the two neighboring
  gains. Report the date bootstrap interval and raw date scores.
  Correlated recordings and time trends limit both diagnostics.
  Insufficient support or mixed guards give an inconclusive result.
- Challenge with B's own codas, ±0.5 s sensor offsets, emission
  conflicts, no preceding spike in the last 2 s at issue, and
  removal of the largest training date with refitting. Report
  whether a smaller positive adjustment could help. A similar
  own-coda gain or reversal on the pre-spike or attribution screen
  precludes a recipient interpretation. No rescue by threshold search.

## Verification

Run `python -I experiments/delayed_motion.py D --development` then
`python -I experiments/delayed_motion.py D --all --details` with
NumPy 2.4.6 and SciPy 1.15.3. D is external. Use
[inputs.sha256](inputs.sha256) for S01 dialogues and all 12 S06
tags, [103a](recipient/inputs.sha256) and the retagged table
under [S19A/sw103a.csv](lead-runs/inputs.tsv). Check hashes before
parsing. Verify decisive counts and forecast gains independently
from source locators. A new experiment would require untouched
encounters with assigned sources and synchronized movement and audio.

## Implementation decisions before any scores

[T-391](https://github.com/DenisSergeevitch/whales2human/pull/391).
Use signed current pitch, raw pressure depth, changes since 20 samples
ago and counts on (decision − width, decision]. Floor all sample times.
Reject disputed wearer anchors for the own-call check. For other
calls, mark a conflict with *any* other row on the same tag, even
across recording IDs. No inspection of a potential copy's as yet
unfinished suffix to reject an issued forecast. Audit near-duplicate
starts with both endings known separately if needed.

Check S01–S19A agreement with a unique same-REC, equal-count match
within 1 ms in start and 2 ms in every gap. The credited focal
flag must agree. On 103a only one annotation source exists.
Following [#71](https://github.com/DenisSergeevitch/whales2human/pull/71)
and [#192](../theories/failed/pulse-repeat.md), also check A's
within-click pulse signature. Use the median of at least two 1–7 ms
values in the first nClicks fields. Require >0.10 ms separation
from the median of at least three earlier non-disputed, linked
wearer-call medians on B's tag. This screen can discard real partners.
It cannot validate identity by itself. Neither screen changes the
forecast or fit. The no-prior-spike and clock checks apply to
evaluation, with the original fit. At each lag use the corresponding
two seconds of past motion for the no-prior-spike screen.

Use the four reserved dates as the outer units. Resample whole dates
with replacement, enumerating all ordered draws. For a lower limit on
specificity, compare central gain with the **larger** neighboring
gain and zero. The rotation tail uses the **mean** neighbor as
planned. Check each single-date deletion and omit the single REC
with most triples (breaking ties by name). Give ties to the baseline.
Use unrounded scores. The recount keeps #286's published windows.
Missing annotations never count as silence.

The first development run at `9dea44e` stopped at S19A row 3313
before loading any sensor file. Thirteen cross-check rows have a
zero gap within the stated count or exceed the available columns
(row 396 reports 54 clicks). Treat those as unavailable for matching,
never repair the gaps. S01 and 103a have no such invalid sequences.
The primary call inventory, timing and scores are unchanged in design.

## Development checkpoint before opening the four other dates

At `1a73102`, the nine views gave 158 / 141 / 136 / 170 spikes
in the four #286 windows on 391 calls. Of these, 230 late windows
shared a sample with another retained call's pre window. Among
184 single-view triples, leaving out each training day in turn
gave 4–6 s gains of −.000962, −.006294, −.013533 and −.010214
in the order above. Keep the preset .05 increase, delays and
decision guards unchanged despite these losses. Synthetic future
replacements switched all three targets without altering any feature
at or before its issue time.

For the planned smaller-increase check, compute the **upper bound**
on observed gain over the entire interval [0, .05], allowing clipping.
Between successive clip points the optimum is the weighted mean
residual of the still adjustable cases, constrained to that interval.
The bound uses outcomes and cannot yield a new forecast. For context
also report how many middle spikes follow two spike-free seconds
and how many isolated middle spikes occur (neither neighbor positive).
These describe the same outcomes and do not change the test.

The separate checker initially tried to parse the column header as
a call. Skipping that header, it recovered the 391 historical profiles
and 552 development probabilities and gains within .000001. A dense
grid check on 120 synthetic examples agreed with the clipped bound
within .00001. No reserve outcomes used for these checks.

## Result at `0f3efd7` and scope of the final audit

The four dates are now **used**. The first scoring pass gave
524 triples, 174 with unequal outcomes, and a gain of −.020770.
All four dates lost. This retires the positive warning. The
checker agreed on all 1,003 historical profiles and 2,124 forecasts
including development. No fitted quantity or decision rule changes.

The baseline overpredicted the middle window on every test date.
As a descriptive check **after seeing the result**, compare the
already printed middle outcomes to the mean of their two neighbors
without using any probabilities. Show the difference by date and
leave out the smallest date as well as the largest. Break down the
middle events by whether the first window also had a spike. Audit
unmatched and conflicting source labels separately and list errors.
These summaries ask whether the raw counts show a timing peak that
the baseline hid. They cannot establish a second, negative forecast.
