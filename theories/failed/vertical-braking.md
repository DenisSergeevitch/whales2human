# T01 · Does a quick outside opening predict braking during vertical travel?

**Retire the forecast.** Three-click opening speed increased error in both panels after accounting for the tag wearer's ongoing vertical travel and recent activity. Repeating the wearer's current speed also beat the sound model on the five later dates.

2026-12-22 · @SeiOkami with OpenAI Codex · exploratory · [#1494](https://github.com/DenisSergeevitch/whales2human/pull/1494) · [T01](../current/dive-intention.md) · [Frozen plan](../../experiments/vertical-braking/plan.md) · [Replay](../../experiments/README.md#braking-during-vertical-travel)

## What counted

Assayag et al.'s [S19A](../../SOURCES.md#s19a-retagged-deployment) marks a putative outside voice on B's recorder. Jacobs et al.'s [S06 v2](../../SOURCES.md#s06-depth-and-posture) measures B's depth and pitch. The Dominica Sperm Whale Project made the recordings. We retained the 12 prior measurement views from [#1353](turn-allocation.md), one per date. Other simultaneous marks screened source credit. All dates were previously studied. No later panel represents an independent holdout.

We fixed the direction of travel using a two-second pressure slope ending 0.1 s before click one. B had to be moving vertically at least 0.10 m/s. The decision came one second after click one, with three clicks available and no competing marked click through issue. The target was the pressure slope from seconds two through six after click one, signed relative to that prior direction. Slowing and reversing after either a rise or descent reduce the result. History used B's prior speeds, pitch and depth, and preceding marked activity including elapsed time and mark count in the same excerpt. Sound added log time from click one to three. Repeat carried forward the two-second speed measured through issue. A shorter opening was expected to predict less continued travel.

Of 2,423 earlier and 438 later local rows, 848 and 141 were wearer or disputed rows, 24 and 14 failed the prefix, and 805 and 123 had competition. Another 16 and 0 lacked eligible sensor history, 192 and 28 were below the pre-click speed threshold and 187 and 47 were within six seconds of a previous issue. No scheduled target lacked sensor follow-up. The 436 scored windows came from 84 excerpts. There were 189 rising and 247 descending cases, including 12 reversals.

## Results

Mean squared error is in (m/s)², averaged within dates before giving every date equal weight. Earlier date fits leave out that date. Later fits use earlier dates only. Both omit other dates with the same known wearer as the test date.

| Dates | Windows | Repeat | History | Sound | Change from History |
| --- | ---: | ---: | ---: | ---: | ---: |
| 7 earlier | 351 | .01053265 | .00845830 | .00876370 | +3.61% |
| 5 later | 85 | .00931656 | .01128323 | .01152535 | +2.15% |

| Date / tag | Windows | History | Sound |
| --- | ---: | ---: | ---: |
| 2014-04-16 / 106a | 7 | .011747 | .011658 |
| 2014-04-24 / 114b | 7 | .004789 | .005083 |
| 2014-04-29 / 119b | 11 | .003955 | .004260 |
| 2015-03-02 / 061b | 214 | .015891 | .015882 |
| 2015-03-19 / 078a | 19 | .005730 | .006657 |
| 2015-03-26 / 085a | 24 | .007781 | .008664 |
| 2015-03-31 / 090b | 69 | .009316 | .009141 |
| 2015-04-07 / 097a | 9 | .011604 | .011240 |
| 2015-04-10 / 100b | 19 | .017293 | .017007 |
| 2016-04-12 / 103a | 33 | .010174 | .010423 |
| 2016-04-24 / 115b | 16 | .006293 | .006699 |
| 2016-05-13 / 134a | 8 | .011052 | .012258 |

All dates cleared the planned variation and count threshold. The fitted earlier slope was −0.00627 m/s per training standard deviation of log span, opposite the predicted positive sign. Adding sound increased loss in 179/351 and 46/85 windows. At S19A row 1732, the 75 ms opening raised projected speed from .388 to .421 m/s against a measured .261 m/s. At row 3909 it raised .225 to .245 m/s for a wearer whose original rise reversed slightly, yielding −.003 m/s. The replay lists both forecasts and the loss difference for every scored window.

- Deleting and refitting without the largest date, 061b with 214 windows, still raised earlier MSE by .0003033. The range of History minus Sound after deleting one date was −.0004167 to −.0002243 earlier (jackknife SE .0001670) and −.0003937 to −.0000011 later (SE .0002831). Dates and wearers can still be dependent.
- On the rows with usable prior comparison windows, earlier MSE rose 6.89% with the real alignment and fell 1.52% when movement and earlier activity were moved eight seconds back. Later it rose .08% and .11%, respectively. At the earlier times the outcome ended before the call. Within-excerpt rotations equalled or beat the observed earlier score in 946/999 draws (add-one tail .947), with cue variation available on all seven earlier dates.
- Through issue, the wearer was already moving at least .03 m/s slower along the prior direction in 102/351 and 24/85 windows. On the remaining rows, using the original fitted forecasts, MSE still rose on both panels (.009319 to .009789 and .011762 to .011913). Moving sensor times by ±0.1 s, with refits, increased errors on both panels at both offsets. The earlier rising and descending cases both lost. Later rising cases lost, and later descending cases were nearly tied (.010371 to .010363).

## What the recordings support

The [alternate-tag audit](../../experiments/incoming/audit.py) linked 17/436 openings to a mark credited to a wearer on the second tag, on 119b (1), 078a (1) and 090b (15). None was uniquely linked at offsets one to ten seconds earlier or later than the recorded offsets. The linked errors rose on the first two dates and fell slightly on 090b. This supports some source assignments. Direct arrivals, echoes, masking, filtering, attachment on later deployments and audibility at B's ear remain unverified. The context predictors use B's sensors and marked exchanges. A's movement and the conditions shared by both whales were unobserved.

Annotated trains often continued through issue, especially in the longer half of the span distribution. The counts were 8/175 versus 158/176 earlier and 1/42 versus 29/43 later. Other competing clicks after issue were also common, 136/175 versus 136/176 and 32/42 versus 30/43. These post-issue marks did not determine eligibility. Prefix-only checks on the scored rows recovered the same competition and activity inputs. This is a forecast from retrospective marks, with no claim about perception or the cause of a movement.

The [plan](../../experiments/vertical-braking/plan.md) preceded both frozen calculations. The second calculation used explicit timestamp comparisons, scalar pressure covariance and augmented least squares. It reproduced all 436 source keys, speeds and forecasts to 10⁻¹⁰. Test any new rule on synchronized paired deployments with known arrivals and both animals' vertical speed before the call, including comparable stages of travel with both opening speeds.
