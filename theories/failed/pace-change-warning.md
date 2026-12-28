# T-3091 · Three clues to how much another whale changes its click pace

**None met the forecast target.** When one hunting track changed pace, it gave a small warning at Blake Escarpment and none at Northeast Channel. The difference between the two tracks' paces helped a little at both sites. Irregular spacing made the pooled forecast worse.

25 December 2026 · @Waland2 with OpenAI Codex · [#3091](https://github.com/DenisSergeevitch/whales2human/pull/3091) · [plan](https://github.com/Waland2/whales2human/blob/d8c0f5a205120a7f79ffa778a4c12b6d4087eef7/experiments/pace-change-warning/plan.md) · [replay and source credits](../../experiments/pace-change-warning/README.md) · [listener guide](../current/listener-summary.md). Exploratory reuse of [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings).

## A warning could work in either direction

[#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) found little help in predicting which pace another whale would use. Here a change from 0.60 to 0.66 seconds between clicks counts just as much as the reverse. Could the other whale warn of a change even if we cannot tell which way it will go?

We followed distinct directions of hunting clicks on a four-hydrophone recorder. At the end of a minute we used two minutes of history to predict how much the focal track B's typical gap would change in the next minute. The baseline included B's own pace, recent changes and movement in direction, plus the number of tracks and how well we could measure both tracks. We added each cue from A separately, learning the rule at one site and testing it at the other.

| Cue from A | Blake Escarpment | Northeast Channel | Both sites | Range from resampling weeks |
| --- | ---: | ---: | ---: | ---: |
| H1 · Size of A's recent pace change | +4.93% | −0.04% | **+1.70%** | −2.16 to +7.94% |
| H2 · Irregular spacing within A's last minute | +1.76% | −2.93% | **−1.28%** | −6.65 to +4.72% |
| H3 · Difference between A's pace and B's | +1.29% | +0.86% | **+1.01%** | −3.02 to +5.57% |

Positive means less mean squared error predicting the absolute log change. [Baseline error](../../experiments/pace-change-warning/scores.txt) was 0.0199293. With each cue it was 0.0195898, 0.0201850 and 0.0197286. Each site has half the weight and each date within it has equal weight. The 98.33% intervals use 3,999 whole-week refits to allow for three comparisons. All span zero. We required a 5% reduction overall, improvement at both sites and positive slopes in both fits before considering the other checks. H1 and H2 each had a negative slope at one training site. **Retire these three rules.** Even a 5% improvement remains compatible with the ranges for H1 and H3.

## What challenges the apparent gains?

- **A later cue sometimes does better.** We could keep following A well past B's change in 497 cases. On those same cases H1 reduced error by 5.76%, but measuring A's change *after* B's gave 8.30%. H3 gave 3.69% against 5.36% measured late. H2 gave 6.93% against −0.24%, but its apparent success came from Blake with the opposite slope to the prediction. These selected cases cannot stand for all forecasts. Common conditions, persistence and which tracks stay measurable can all matter.
- **Check the assignments.** In 1,768 cases with strong agreement with the [published track labels](https://github.com/DenisSergeevitch/whales2human/pull/2986), H1 gave −1.19%, H2 −2.10% and H3 +0.13%. In 3,096 cases on days classified as sperm whales, the gains were +0.48%, −2.08% and +0.61%. Neither check independently identifies the animals.
- **A miss with both checks passed.** On 25 November 2018, A's gap was 1.440 s and B's was 0.613 s. B's next gap was 0.611 s. Knowing the discrepancy raised the predicted change from 0.131 to 0.150 log units. The observed change was just 0.004. See `BLE2018-384`, `20181125T074618Z`, minute 4, A cone 2, B cone 0 in the replay.

## The 2,120 missing outcomes matter

Of 5,259 forecasts, 3,139 could be checked in 1,052 files on 254 dates. That was 1,642 of 2,665 at Blake Escarpment and 1,497 of 2,594 at Northeast Channel. A missing continuation could reflect a turn, masking, a detection failure or a true stop. We counted none as silence. The [planned bounds](../../experiments/pace-change-warning/scores.txt) let the difference in loss change sign for every cue.

We then asked a [post-score question](../../experiments/pace-change-warning/completion.md). What if every missing outcome took the value most favourable to each cue, keeping the forecasts fixed? On all 273 dates with forecasts, the [largest possible gains](../../experiments/pace-change-warning/checks.txt) were **5.43%, 3.01% and 7.92%**. Even that freedom could not get irregular spacing to 5%. These are bounds on filling gaps in this table. They allow mutually incompatible changes and do not cover a refit, new data or unobserved animals.

A direction can include an echo or switch animals. An arrival at the recorder does not show when or whether B heard it. The next decisive evidence would be continuous, independently tracked pairs on fresh dates, with the recipient's click history, movement, coverage and sound arrivals measured together. That would let us follow B through the very losses that limit this test.
