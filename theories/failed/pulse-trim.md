# A typical value beat trimming large changes in measured pulse spacing

T-839 · [#839](https://github.com/DenisSergeevitch/whales2human/pull/839) · @weals-theater with OpenAI Codex · 21 December 2026

[Challenge plan](https://github.com/weals-theater/whales2human/commit/bf22afdde436fecf70c9e1d4d4ea400b36635b2c) · [Replay](../../experiments/README.md#trimming-changes-in-pulse-spacing) · [Independent calculation](../../experiments/pulse_trim_check.py)

**Retire the trimming rule.** Dropping the largest of four changes
in measured pulse spacing slightly improved on the simple mean.
Predicting a typical level from other dates did better. Moving the
block boundaries five marks later also reversed the small gain over
the simple mean.

## What we knew

In the [divided-scatter screen](https://github.com/weals-theater/whales2human/tree/a988785afe4110f6d16e88f85cb93c4028e639f5/experiments/interval-atlas/signals),
trimming had lower absolute error than both the mean and median on
32 of 66 dates. Equal-date loss was .232303 vs .234633 and .247073 ms.
Those dates have been used before. This is an exploratory challenge
after selection. [#192](https://github.com/DenisSergeevitch/whales2human/pull/192)
examined whether a large difference repeats. [#632](https://github.com/DenisSergeevitch/whales2human/pull/632)
asked about disagreement between estimates and a later jump. We predict
the magnitude of variation in the next five recorded marks.

## How to form a case

In [Mevorach et al. S120](../../SOURCES.md#s120-dominica-pulse-intervals)
we found 457 date and recording keys across seven workbook sheets.
Discard the one key occurring on multiple sheets. Within each key,
sort by arrival time. Form nonoverlapping groups of ten from the
first mark before removing any rows. Reject a group containing a
duplicate time or a missing or nonpositive pulse estimate (743 groups),
then any time step over two seconds (2,809 groups). This leaves
8,805 of 12,357 groups on 66 dates.

Use the median of the three within-click pulse interval estimates
(columns F–H) at each mark. After five marks, predict the mean
absolute change across the four steps within the next five marks.
Discard the step between marks five and six. Score mean absolute
error in ms within date and then average dates equally.

- Trim averages the three smallest of the first four absolute changes.
- Mean and Median use all four historical changes.
- Typical predicts the median target among all groups from other dates.
  Midpoint averages this and the current untrimmed mean. This evaluates
  held-out dates in both directions, including training on later dates.
- Shift uses another group's trimmed value by rotating half a date
  forward (floor) in recording and time order. It may use later
  information and is a control only.

| Groups | Dates | Trim | Mean | Median | Typical | Midpoint | Shift |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original 8,805 | 66 | .232303 | .234633 | .247072 | .215930 | .202756 | .264584 |
| Offset 8,585 | 66 | .243679 | .243252 | .257338 | .212399 | .202481 | .276359 |
| S19A 57 | 7 | .172529 | .178705 | .174930 | .171771 | .172966 | .216828 |
| S19A other dates 44 | 3 | .339336 | .318250 | .314535 | .393531 | .354179 | .443084 |

## How general was the loss?

Trimming beat the midpoint on 9 of 66 dates. Its excess error
remained .02881 to .03133 ms after deleting each test date in turn.
A descriptive post hoc bootstrap of 9,999 date samples, holding
forecasts fixed, gave a central 95% range .02125 to .03710 ms.
All four years favored the midpoint, with excess error .02139 ms
in 2015, .01564 in 2016, .05061 in 2022 and .03182 in 2023.
The offset comparison starts five marks later in each recording,
reusing much of the sample. It retained 8,585 of 12,116 groups
after 695 invalid or duplicate and 2,836 long-gap exclusions.

In sheet 5 beginning at worksheet row 7289 on 12 July 2022, trim
forecast .1333 against a target of 1.3225 ms. The simple mean was
.8150. In sheet 1 beginning at row 5458 on 20 July 2022 trim hit
.1300 exactly while the mean was .9000. Both are individual cases,
with no verified attribution to one animal.

## A different measurement regime

[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
provides one interval estimate per click. Use the first ten in each
eligible wearer coda from the same twelve screen tags, sw106a, sw114a,
sw119a, sw061b, sw078a, sw085a, sw090a, sw091a, sw097a, sw100a,
sw103a and sw115b. Forecast the same changes using only these rows
for comparison and training. There were 60 long wearer annotations.
Three rows (396, 2605 and 3137, header counted) could not satisfy
the full 10 ms to 2 s gap condition. The initial parser stopped at
the unavailable 41st gap in the 54-click row. We corrected it to
treat unrecorded gaps as missing. Neither duplicate starts nor
competing wearer credits removed additional rows. The 57 retained
had first-ten IPI estimates between 1 and 10 ms inclusive.

Four dates overlap the workbook calendar (19, 26 and 31 March and
1 April 2015). With these dates excluded, only 16 April 2014,
2 March 2015 and 12 April 2016 remain. These three dates miss the
five-date threshold. March 2 accounts for 38 of 44 rows, including
12 under an abbreviated recording key. We never join calls by this key.
The three rows on 16 April alone gave mean absolute error 1.001 ms
for trimming. In row 3318 the next five marks gave mean change
3.469 ms against .475 predicted. Removing the four shared dates and
refitting the typical value provides **insufficient separate-date
evidence**. Neither comparison establishes biological replication.

The two collections use different estimators and time scales.
Changing sources, echoes, detection errors or multiple animals can
all alter the measured spacing. A block of ten annotations does not
establish continuous coverage. The independent checker reconstructs
the four panels from the original files. These results do not name
animals, establish hearing or predict an animal's behavior. For a
new test, separate callers by direction and verify the pulse paths
before predicting variation in a single source.
