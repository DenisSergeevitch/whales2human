# Which unit differences survive a change of coda representation?

T-1016 · [#1016](https://github.com/DenisSergeevitch/whales2human/pull/1016) · @weals-theater with OpenAI Codex · exploratory · 2026-12-21

**At the fixed scales, duration with click count matched 264/272 full
timing decisions. Count alone already matched 209/272.** On the 63
decisions where count and timing disagreed, duration with count matched
timing on 58 and relative spacing with count on 29. Halving only the
spacing scale in a post hoc check reduced duration agreement to 246/272.
These are agreements between classifiers on the same held unit-days.

In six of 24 pairs meeting the four-block minimum, type and timing both
cleared the planned improvement over click count. At the original scales,
duration with count and timing agreed on every decision for A–T and A–F,
the two candidates left by the unadjusted block challenge. Neither is
confirmed. The question left open is whether relative spacing helps on
new days at a fixed count and similar duration.

[Initial plan](https://github.com/weals-theater/whales2human/blob/81cdc9553c2f9a365626bc983ac3ac17bf5a7b76/experiments/unit-pairs-plan.md) · [Scorer](../../experiments/unit_pairs.py)
· [Commands](../../experiments/README.md#complete-codas-by-social-unit)
· [All 36 pairs](../../experiments/unit-pairs/pairs.csv)
· [Additional plan](https://github.com/weals-theater/whales2human/blob/e6ad72c90dbbdeb73b6364aa64c46834b444ffbe/experiments/unit-pairs-challenge.md)

The original local plan (0ba80de) preceded scoring. The additional plan
(e9b3f2c) followed the first scores. The GitHub copies preserve each local
file tree. The commit messages identify the local revisions.

## What is being checked

[Gero, Whitehead & Rendell (2016), §3.1, table 1](https://doi.org/10.1098/rsos.150372)
reported more similar repertoires for the same social unit across days
than for different units. Both absolute intervals and categorical types
showed the association. The groups were defined using associations among
animals. We ask which individual pairs can be distinguished on held dates
with a common sample, classifier and click-count baseline. We do not
recompute their Mantel tests or the four-click discriminant analysis.

The Dominica Sperm Whale Project collected these observations. We use
the nine [S358G](../../SOURCES.md#s358g-unit-labels) units off Dominica,
2005–10. [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
supply the archived **CodaType**, click counts and ordered intervals.
[Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers) supply
the recording names and secondary labels for the same calls. We verify all
4,930 historical keys, dates, units, individual codes, counts and gaps,
omit the 814 K/P rows outside this question and use no later tag data.

- The 4,116 calls (21,887 clicks) match the paper's sampling totals of
  164 recordings, 78 dates and 87 unit-days. All active gaps were finite
  and positive with zero padding and the expected sum. No reconstruction.
- The paper reports 21 types, 243 noise and 3,876 typed. The latter two
  counts sum to 4,119. The S01 release gives **24 types, 271 NOISE and
  3,845 typed** (20,461 clicks), retaining every date and recording.
  All main views exclude the same NOISE rows. The original Dryad workbook
  was unavailable without authentication. We cannot establish identical
  row labels or resolve the paper's arithmetic from this release.
  The original continuous analysis included noise. We isolate the effect
  of coding on a common typed subset.
- [Exclusions](../../experiments/unit-pairs/support.csv) vary from 0/382
  in T to 32/273 in A. There are 2,315 rows with IDN zero. We assign
  no individual caller or recipient and cannot exclude alternate views
  acoustically. The only two repeated full gap vectors on a date are
  within recordings. Dropping later copies does not change the main
  categories. No recording ID spans dates or units. A day is a blocking
  proxy for an encounter, and consecutive dates may be related.

## What the classifier sees

A decision uses the complete recorded sample of one unit on one calendar
date. For each pair [match days](../../experiments/unit-pairs/matches.csv)
within the same year, first locking common dates, then maximizing the number
of pairs and minimizing total day separation. Use each day once per pair.
Hold the entire matched block out, including all files of both unit-days.
Train only on the remaining blocks, with each training unit-day equally
weighted. Dates can recur across distinct comparisons. No use of names,
dates, recording metadata or IDN as predictors. This is a retrospective
test. The released clustering could have used all dates.

For each representation the classifier compares distances to the two mean
training repertoires. The inner product of two daily repertoires is the
average of similarities over all cross-day coda pairs. Different lengths
have similarity zero. For equal lengths, use 1 for count, exact type
agreement for labels, or a Gaussian on normalized gaps (scale 0.10 in
Euclidean norm) and total duration (scale 0.20 s) for timing. Both scales
were fixed before scoring. Balanced accuracy averages the two group
success rates. A tie earns half. With B matched blocks the denominator is
2B. No hyperparameter search.

All 36 have raw leave-date-out estimates. **24 have at least four matched
blocks**. Those use 3,491 distinct typed calls, 144 recordings, 71 unit-days,
62 dates. The 272 decisions reuse those unit-days. Matched dates can be
69 days apart. Source and broad region are common to all units. File,
caller mix, exact location and behavior cannot be disentangled from unit
by this design. There are no common years for N–R, R–T or R–V. A–R has
only one paired block despite 90% raw label and timing accuracy. J–R,
J–T, J–V, N–T, N–V, R–U, T–U and U–V have two or three blocks. No
classification verdict is assigned to these twelve.

## Frozen screen

Require at least 70% accuracy and at least ten percentage points above
count. The planned prediction of at least one dual pass holds descriptively.
The table includes every passing pair. All cells except tails are hits
out of the same number of decisions. Two tails are shown in type, timing
order. They count assignments at least as accurate as observed.

| Pair | Decisions | Count | Types | Timing | Shape with count | Duration with count | Tails |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| A–N | 8 | 2 | 6 | 7 | 6 | 7 | 4/16, 2/16 |
| A–T | 12 | 9 | 12 | 12 | 9 | 12 | 2/64, 2/64 |
| A–V | 10 | 3 | 10 | 10 | 7 | 8 | 4/32, 4/32 |
| F–N | 8 | 6 | 8 | 8 | 7 | 6 | 2/16, 2/16 |
| F–T | 14 | 12 | 14 | 14 | 13 | 14 | 16/128, 12/128 |
| T–V | 12 | 8 | 11 | 11 | 9 | 10 | 8/64, 8/64 |
| F–V, types only | 12 | 8 | 10 | 9 | 9 | 9 | 21/64, 60/64 |
| A–F, timing only | 16 | 4 | 11 | 13 | 8 | 13 | 29/256, 11/256 |

Neither passed on A–D, A–J, A–U, D–F, D–J, D–N, D–R, D–T, D–U,
D–V, F–J, F–R, F–U, J–N, J–U or N–U. For example J–U scored 12/12
both ways, but count gave 11/12. A–U gave 9/10 under every coding.
The screen tests an increment. A category difference is not a direct
test that two encodings differ. Mean BA with equal weight on the 24
pairs is 67.36% count, 78.27% types, 79.95% timing, 72.88% shape with
count and 78.42% duration with count. Across single-unit omissions the
number of dual passes ranges from three to six.

## The conditional challenge

Within each block and click count, take as many codas on each side as
the smaller number available, at evenly spaced positions in catalogue
key order. One switch exchanges all those whole observations together
or leaves them in place. Each pattern carries its label and duration.
Excess stays fixed. The two slots retain their groups, sample sizes,
file sizes and full click-count histograms. Nothing crosses a test fold,
year or pair. Enumerate every switch vector including identity and refit.
This is a restricted stress test. Only 4,452/14,000 repeated coda uses
could move. Unmatched structure can survive, and exchangeability within
a season is an assumption. A–D, D–N, D–V and T–V each have one block
with no shared length. Its two switch positions are identical. The
controls need not average 50%.

- **A–T.** 188/354 swappable. Null mean 63.93% by type and 62.76% by
  timing, observed 100% for both. Dropping and refitting without each
  block leaves both gains between +20 and +40 points.
- **A–F.** 254/829 swappable. Timing 81.25% vs 57.86% conditional mean,
  deletion gain +28.57 to +64.29 points. Types 68.75% vs 53.71%.
  For A on 4 March 2005 and F on 12 February 2010 timing succeeded where
  labels missed. For F on 4 March 2010 both failed on a 253-coda day.
- **F–V.** The only difference between the type and timing decisions
  was V on 4 February 2010, four calls. Halving both kernel widths
  removes the difference. Only 328/1,094 calls can move. The type
  control averages 76.69% against 83.33% observed. Using just the
  aligned calls yields 8/12 type and 7/12 timing. For A–F the same
  restriction gives 13/16 by either method. Both exclusive categories
  are fragile. See [sensitivity](../../experiments/unit-pairs/sensitivity.csv).

Only A–T in both views and A–F in timing also pass the unadjusted
tail ≤0.05 and positive deletion criterion. All 72 Holm-adjusted
values are 1. With at most ten blocks even 1/1,024 exceeds 0.05/72.
No pair could meet that family threshold in this design. The low
resolution is a limitation of the evidence, not evidence of equivalence.

## How much agreement comes from count and the chosen scales?

[Post hoc check](../../experiments/unit-pairs-challenge.md#retrospective-scale-check-on-22-december-2026)
· [Counts for each pair](../../experiments/unit-pairs/agreement.csv).
The maintainer proposed the comparison and supplied the headline numbers
before our rerun. Count each of the 272 held classifications once here.
The same 71 unit-days recur. None of the decisions below tied.

| Representation | Same label as original timing | Same label where count and timing differed | Correct unit |
|---|---:|---:|---:|
| Click count | 209/272 | 0/63 | 186/272 |
| Count and normalized spacing | 233/272 | 29/63 | 200/272 |
| Count and duration | 264/272 | 58/63 | 215/272 |
| Full timing at the fixed scales | 272/272 | 63/63 | 219/272 |

The middle column selects disagreements with count by construction.
It describes which simpler view follows timing. Even at the original
scales, agreement can hide errors. Of the eight timing and duration
disagreements, timing was correct six times and duration twice. For F–N,
timing got all eight decisions right. Duration repeated both errors
made by count alone.

The timing kernel multiplies two similarities within each click count.
Across 3,619,795 unordered pairs of distinct typed rows of the same
length, median similarity was **0.710 for spacing and 0.160 for duration**.
This descriptive calculation includes within-day pairs and repeated
sequences. Common lengths contribute many more pairs. The two medians
describe the chosen scales and cannot apportion biological information.

Keep the duration scale at 0.20 s and change only normalized spacing from
0.10 to 0.05. The earlier `narrow` check halved both. The median spacing
similarity falls to 0.254. The revised timing rule agrees with duration
on **246/272** and gets **223/272** correct. Of 20 changed decisions, 12
become correct and eight become wrong. A–F drops from 13/16 to 12/16
while A–T stays at 12/12. A separate calculation using the archived
folds, unordered coda pairs and explicit centroid distances reproduced
all 24 rows of counts. These results depend on how strongly the kernel
penalizes spacing differences. This post hoc alternative leaves the
original screen in force.

## Additional checks after seeing the primary result

[Fixed after the main replay](../../experiments/unit-pairs-challenge.md)
· [All extra scores](../../experiments/unit-pairs/challenge.csv).
No change to the primary classification.

- Hold out entire years on the same matched sample. Seven pairs have
  just one common year. Across the other 17, duration with count gives
  158/202, full timing 155/202. A–T falls to 7/12 types, 8/12 timing,
  10/12 duration with count. For 2010 only one 2005 block was available
  to train on. A–F drops to 9/16 types and 11/16 timing. Calendar
  transfer changes the amount of training material as well as the dates.
- Match complete calls within each block by count and 50 ms duration
  bin, retaining 1,996 of 14,000 coda uses across 107/136 blocks. The
  mean absolute remaining duration difference is 15.3 ms, maximum 48.2.
  Types score 107/214 with 184 ties. Timing gets 128, shape with count
  126 and duration with count 114. For the 18 pairs still having four
  blocks, the corresponding results are 90, 107, 109 and 97 out of 180.
  A–F (42 calls, five blocks) and A–T (26 calls, three blocks) give
  50% throughout. All 16 type decisions tie. Full timing assigns the
  same unit to both samples in each block. Across all 107 retained
  blocks, 86/214 timing decisions differ from duration with count.
  Matching removes much of the sample and can remove
  the distinction itself. The residual shape advantage elsewhere merits
  new data. D–T, for instance, jumps from 5/10 shape to 8/8 in just
  four retained blocks. It was found after inspecting the outcomes.
- Of 3,793 jointly typed calls, only 1,368 of 7,191,528 unordered
  equality comparisons change between label releases. The two label
  fields give identical balanced accuracies on that intersection for
  all 32 scorable pairs. This checks largely overlapping partitions.
  Restoring untyped calls to the count and continuous models changes
  seven of 272 timing decisions. A–F timing becomes 12/16 and A–T
  stays 12/12.

A second implementation using a separate join and explicit squared
distances reproduced 1,012 primary quantities, all 160 date matches
and all 318 held decisions across seven views. It also matched 469
additional quantities and 416 year or duration-matched decisions
across five views. Same recordings throughout.

## What would settle more

Use fresh encounters in a later season. Preselect A–T and A–F before
collection, identify units independently, cross recording teams and
equipment within days, document activity and balance individual callers.
Fix the type assignment on old data, with an explicit unknown class.
Use the same held samples for count, duration with count, normalized
spacing with count and full timing. Give priority to the improvement over
duration on count- and duration-matched calls. Plan enough independent
blocks for the intended correction and measure coverage before interpreting
the sign. No listener, meaning or translation claim.
