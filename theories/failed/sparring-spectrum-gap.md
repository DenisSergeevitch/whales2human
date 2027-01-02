# The partner's frequency balance did not improve next-click timing

T02 · [#5658](https://github.com/DenisSergeevitch/whales2human/pull/5658) · @691354-sudo with OpenAI Codex · 2 January 2027 · Exploratory, one encounter

**The median of the last three gaps on the same track missed by 20.63 ms.**
In the primary test a model using both tracks missed by 40.11 ms.
Adding the partner's high-to-low frequency ratio increased the mean absolute
error to **43.03 ms**. Set aside this rule for these recordings.

[Plan](../../experiments/sparring-spectrum-gap/plan.md)
· [Reproduce](../../experiments/sparring-spectrum-gap/README.md)
· [All counts and scores](../../experiments/sparring-spectrum-gap/results.txt)

## What was measured?

On 4 May 2023 off Mauritius, Berkenbaum and colleagues recorded two sperm
whales, Ali and Daren, in a bout of vocal sparring. They compared directions
from a three-hydrophone array with positions on video. We use their manual
tracks and measure frequency balance in the [original WAVs](../../SOURCES.md#s130-mauritius-sparring).
Both files cover the same pair on the same day. This is a new analysis of
material used for [tempo](sparring-raw.md) and [level](sparring.md).

At each eligible click from B, take the most recent A click 100–600 ms earlier
and predict the interval to the next listed B click. The forecast is issued
3 ms after the B mark on the recorder clock. The baseline uses the last three
intervals on each track, identity of B, age of A's click, both received levels
and B's frequency balance. Add just A's balance, measured in 2 ms of audio as
the energy ratio of 12–24 to 4–12 kHz. Fit both regressions on 166 cases in
scene 3 of 081356. Keep them fixed for scene 8 of 085452 and both secondary
scenes. All numbers below are mean absolute errors in milliseconds.

| Evaluation | Forecasts | Own median | Baseline | Add partner balance |
| --- | ---: | ---: | ---: | ---: |
| Scene 8, primary | 55 | 20.63 | 40.11 | 43.03 |
| Predict Ali | 41 | 12.60 | 33.25 | 37.69 |
| Predict Daren | 14 | 44.14 | 60.19 | 58.67 |
| Both anchors linked to optical subset | 26 | 18.63 | 31.31 | 35.40 |
| Both anchors and target linked | 23 | 19.88 | 32.41 | 37.22 |
| Scene 4, weaker assignments | 107 | 48.08 | 57.60 | 59.25 |
| Scene 9, weaker assignments | 81 | 15.93 | 37.35 | 36.46 |

## What could overturn the comparison?

The added feature improved 13 forecasts and worsened 42 against the baseline.
For Ali at 15.1021953 s in 085452, the next gap was 141.29 ms. The estimate
moved from 152.54 to 163.57 ms. At 13.1064531 s it instead moved closer,
from 161.15 to 169.84 ms for a 229.47 ms gap. Daren's mean error fell by
2.51% but remained above the own median. The planned 5% improvement over
both comparators failed.

- The extra feature hurt in both halves. Of 520 paired circular shifts of the
  partner feature, 246 (47.3%) did at least as well as the actual alignment.
  The shift mean was 43.07 ms. This is a timing comparison, not a significance test.
- On H0 and H2 separately, error increased by 4.21% and 5.41%. H1 alone
  improved by 1.08%. Optical linkage did not rescue the result.
- **After scoring**, we counted 47 of 55 forecasts closer under the own median
  than with the added feature. Only 31 distinct partner clicks supplied those
  55 cues. Removing all uses of each one in turn left 2.50–3.57 ms extra error
  versus baseline. This sensitivity range is not a confidence interval.

The model predicts selected arrivals. Manual track assignments depend on later
review, and missed clicks can lengthen the target. An echo, head orientation
or common movement could alter the recorded spectrum. We have no arrival
bound at B or independent measurement of what B heard. No inference about
hearing, intent, or absence of communication follows. No silent period or
restart after a coda was tested. A useful next test needs other pairs on new
days and a model that first beats the recipient's own recent pace.
