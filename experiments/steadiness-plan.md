# Does an incoming fast opening predict steadier vertical swimming?

@ArTeria21 · exploratory recipient forecast following [W02](../discoveries/dive.md)
and [F02](../theories/failed/descent-command.md). A shared dive phase could explain
both a fast opening and smooth movement. The alternative predicts **less variation
in vertical speed** even given the wearer's recent variation, speed, posture and activity.
A constant steep descent counts as steady. This tests neither departure nor body acceleration.

## Before measuring the outcome

I read the launch results and open PRs, especially #2, #14, #18, #21, #30 and #32.
I inspected source metadata, tag counts, time ranges, file shapes and development
opening support. No sensor outcomes for this question were inspected. Three design
reviews preferred two tags with enough contrasts. Even allowing *any* clock offset
between tags, matching the first four gaps within 2 ms each with opposite focal flags
in S14 gave both tempos on only two development dates, one with a single fast
candidate. That misses the three-date minimum. Use the single-tag alternative.
Reusing dates cannot establish replication.

- Use Assayag et al.'s [retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  (S14 as in #2, commit aab40e2) and [Jacobs et al. v2](../SOURCES.md#s06-depth-and-posture).
  One 10 Hz tag per development date, most annotations among W02 tags
  (106a, 114b, 119a, 061b, 078a, 085a, 090a). Skip all six spent S01 dates.
  Reserve 103a on 12 April 2016, outside S01 but used in #2 for a different endpoint.
  Freeze the code before opening that sensor. Score it once regardless of development.
- One forecast per eligible non-focal opening (Focal 0, Whale > 1) on the wearer's
  own clock. Require four gaps of at least 10 ms and click five by 1 s from first
  arrival. Fast means strictly under 500 ms. No click from a different row in
  [−0.25, 1] s relative to that start. Use only marks through 1 s. Keep the first
  eligible start, then space forecasts by at least 7 s. No inference from unmarked silence.
- Issue on the first 10 Hz tick at or after 1 s. Use W02 pressure processing and
  release limits. Require finite continuous history and follow-up. Measure the
  population SD (m/s) of five successive one-second depth differences starting
  at issue. The same score six seconds earlier ends before click one and serves
  as a placebo. Also check cases where the latest five-second SD before click
  one has not fallen relative to the preceding five seconds.
- Predict by ridge regression with intercept and training-only standardized inputs,
  penalty 1 on slopes in the summed squared loss. Use depth, pitch, five-second
  pitch change, mean vertical speed and speed SD in each of two prior five-second
  windows, and counts of focal and other starts in the preceding 30 s. All end at
  the prediction tick (counts exclude the tested row). Add only fast. Clip predictions
  below zero. Compare also with carrying the last SD forward.
- Leave one date out, train on all other development rows, then train on all seven
  for 103a. Average squared errors within dates and weight dates equally.
  Report percentage reduction vs baseline, date deletions, whole-date sign flips
  and all misses (higher squared error). Rotate fast labels within tag and fixed
  five-minute file blocks 1,000 times (seed 0), holding fitted forecasts otherwise
  fixed on each test date. This is a timing check, not a randomised trial.
- Require ≥5% reduction, negative fast coefficient in a majority of folds, positive
  gain after dropping any date, improvement above 95% of rotations and larger
  than the pre-call percentage gain. Require positive gain without prior steadying.
  Nonpositive gain or wrong direction fails the rule. Smaller or unstable gains
  are inconclusive. Require ≥3 dates with both tempos in development. On 103a
  require both tempos, ≥10 cases, negative coefficient and ≥5% improvement for
  transfer. Missing support is inconclusive. One date cannot confirm a population effect.

Replay from the root with Python 3.12, NumPy 2.4.6 and SciPy 1.15.3.
Use original files under external D/S14 and D/S06.

```sh
python3 -I experiments/steadiness.py "$D" --details
python3 -I experiments/steadiness.py "$D" --transfer --details
```

## Timing clarification before scoring

The six-second placebo above actually ends on the first grid tick **at or after**
onset (up to 0.1 s late). Retain that comparison and also require beating the
same forecast moved one more tick earlier, ending strictly before click one.
Use that strict end tick for the prior-steadying screen. Compare issue ticks for
spacing. Count other annotated starts in [tick − 30 s, tick]. Use population
scaling and all training rows with equal weight. For each placebo shift the
entire feature window and outcome, retaining the actual call label and cohort.

## Development decision before transfer

At 8c76e47 the date-mean MSE rose from 0.005501423 to 0.005536691 on
182 forecasts. Retire this improvement claim on development. The second
calculation agreed on every forecast but caught a window indexing error
in the prior-steadying subset. The first script compared the two histories
*before the placebo*, giving +0.3049% on 88. Compare the strict placebo
outcome with its immediate history as planned (87, −1.4247%). This changes
neither model. Spacing before coverage puts one additional excluded 106a
event under spacing rather than coverage. Keep that order.

The 125 cases on 061b include two conspicuously large targets (178, 360).
Keep both. As sensitivity checks report mean absolute error on the same
predictions, then refit excluding 061b altogether, including for transfer.
These checks cannot replace the registered MSE or change the transfer gates.
