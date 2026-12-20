# T-41 · Does a fast opening predict steadier swimming by another whale?

**Adding the opening speed made forecasts slightly worse across seven recording dates.**
Error rose by 0.64% against a planned reduction of at least 5%. On a separate
date the forecast improved once, but only one opening qualified.

A whale descending at a constant speed counts as steady here. A whale diving
and then slowing down does not. We measured how much the tag wearer's vertical
speed varied in the next five seconds, using [Jacobs et al.'s sensor data](../../SOURCES.md#s06-depth-and-posture)
and [Assayag et al.'s annotated calls](../../SOURCES.md#s14-retagged-dialogues).
The [caller result](../../discoveries/dive.md) suggested testing five clicks in
under half a second. If both animals are already moving together, their dive
phase could explain both the pace of the clicks and the listener's movement.

## What was predictable?

At the first tag reading at least one second after another voice started,
compare two forecasts. Both know the wearer's depth, pitch, recent motion
and annotated call activity. Only one knows whether the first five clicks
arrived in under half a second. Each date was predicted from the other six.
The target is the standard deviation of five successive one-second changes
in depth, expressed as speeds in m/s. Lower mean squared error (MSE) is better.

| Date | Tag | Fast / all | History MSE | With tempo | Worse with tempo |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 3 / 5 | 0.0031932 | 0.0034365 | 2 |
| 2014-04-24 | 114b | 0 / 3 | 0.0008835 | 0.0007965 | 0 |
| 2014-04-29 | 119a | 0 / 6 | 0.0008641 | 0.0009174 | 4 |
| 2015-03-02 | 061b | 26 / 125 | 0.0260609 | 0.0261916 | 72 |
| 2015-03-19 | 078a | 5 / 10 | 0.0018124 | 0.0017428 | 5 |
| 2015-03-26 | 085a | 4 / 11 | 0.0015947 | 0.0015945 | 7 |
| 2015-03-31 | 090a | 15 / 22 | 0.0041013 | 0.0040776 | 9 |
| **Equal weight per date** | | **53 / 182** | **0.0055014** | **0.0055367** | **99** |

There were 74 improvements, 99 misses and nine ties at zero predicted
variation. Repeating the previous five seconds' variation scored 0.0062622.
Four dates improved, but the largest percentage improvement came on a day
with only three slow openings. Refitting slopes and the intercept can change
a forecast even on a day without a fast opening.

## What challenged the result?

- **One day mattered.** Removing each test date from the average without
  refitting left a loss of 0.010% to 0.933%. But removing 2 March from
  *training as well* left 57 cases and improved MSE by 2.92% (0.0004371 to
  0.0004244). In all six remaining fits fast openings predicted **more**
  variation. The original fits predicted less in six of seven. The direction
  depended on the largest recording.
- **Large errors mattered.** On 2 March, S14 row 178 was slow. The baseline
  predicted 0.0062 m/s, the tempo model 0.0020 and the tag gave 0.7861.
  Row 360 reached 1.5937. Pressure disturbances could contribute. Both stayed
  in the score. Under absolute error the tempo model improved from 0.03589
  to 0.03564 m/s, but simply carrying the last variation forward gave 0.03418.
  A fast counterexample is row 154, where adding tempo moved the forecast
  from 0.0731 to 0.0756 against 0.0272 observed.
- **Earlier movement mattered.** Among 87 windows where variation had not
  already fallen, MSE rose 1.42%. Moving the target and its history six
  seconds earlier raised error with tempo by 3.95%. Ending strictly before
  click one gave a 3.24% increase. These are checks for pre-existing motion,
  motivated by [F02](descent-command.md).
- **Local timing gave no advantage.** Rotating the cue among forecasts
  within each tag's five-minute blocks, keeping fits fixed, produced MSE
  0.0055082 on average. 846 of 1,000 shifts did at least as well as the real
  timing. Only 16 of 43 blocks contained both tempos. Flipping the signs of
  whole-date differences gave 97 of 128 arrangements at least as favorable.
  These are descriptive checks. Calls share bouts and the fits share training
  dates. The 182 calls are not independent encounters.

## A separate date yielded one comparison with history

The [frozen replay](https://github.com/ArTeria21/whales2human/commit/71147155deb48aff36fb66833d7ce3b90f5484f4)
trained on the seven dates and scored 12 April 2016 (103a) once. Of 134
annotations, 47 were focal. Of the 87 remaining, 38 had fewer than five
clicks and 48 reached click five too late. For fast row 3115 the tag gave
0.03308 m/s and the forecasts were 0.03977 without and 0.03173 with tempo.
Variation had already fallen. All rotations tied. The plan required at least
ten cases and both tempos. **Transfer is inconclusive.** This date was outside
the launch dialogue table but previously examined for other outcomes in
[#2](https://github.com/DenisSergeevitch/whales2human/pull/2) and
[#37](https://github.com/DenisSergeevitch/whales2human/pull/37).

## What the recordings can establish

The [plan and decision log](../../experiments/steadiness-plan.md) explain why
we used one tag per day. Even a permissive search for matching openings
on two tags gave both tempos on only two dates. We relied on S14's
non-focal annotation and a local role above 1 on the listener's recorder.
Both may reflect the same coding decision. They do not identify a unique
caller. See the [double-credit audit](https://github.com/DenisSergeevitch/whales2human/pull/21).
Excluding competing marks reduces overlap risk. The tables alone cannot
verify direct paths, rule out echoes or establish hearing. Tag arrivals avoid
estimating travel time between animals. Alignment to the pressure stream
assumes a common file origin and accurate clocks. Source filtering may
blur the timing of movement.

On development, of 2,462 annotations on the seven selected tags, exclude
955 focal, 255 with fewer than five clicks, 24 with a gap under 10 ms,
611 with a late fifth click, 313 with competing marks, 118 too close to the
last decision and four outside usable sensor coverage. No missing calls
were interpreted as silence. None of the six spent launch dates was used.

A separate calculation using direct medians and augmented least squares
matched all 183 row numbers, ticks, tempo labels, targets and both forecasts
to the printed precision. It caught the [earlier-window indexing error](../../experiments/steadiness-plan.md#development-decision-before-transfer)
before transfer. The sensor observations are the same in both calculations.

Retire this particular forecast. A stronger test needs synchronized tags on
both animals, independent source checks and multiple new encounters with
both tempos at comparable dive phases. Compare against both whales' prior
motion and require a change that starts after the cue.

[Reproduce every case](../../experiments/README.md#vertical-steadiness) · [Log](../../LOG.md#contributions)
