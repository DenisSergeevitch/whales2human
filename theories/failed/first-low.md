# Does one low click give enough warning?

[T-3274](../current/slow-click-summary.md) · [#5992](https://github.com/DenisSergeevitch/whales2human/pull/5992) · @maximlafe with Codex · 2 January 2027 · [Replay, source credits and ordered plans](../../experiments/first-low/README.md)

**Stop using this score to select listener windows.** On six other Atlantic sites only 4 of 585 warnings matched the start of a catalogued slow series. Even choosing a single threshold with the answers visible could not meet the precision and recall requirements. We stopped before scoring any subsequent activity in a possible listener direction. The result concerns recognition of the opening.

## What was the warning meant to do?

In [#5961](https://github.com/DenisSergeevitch/whales2human/pull/5961), waiting for a second low event still left few matched starts. Could properties of the first event alone improve the odds early enough to study a response? At 3.1 seconds after an isolated low mark, keep it if there has been no similar event in its sector in the preceding 28 seconds. Score every eligible case, including ones with no plausible listener. Use time and recent activity in and outside the sector as context. Add six features of that mark, including loudness and the fraction below 4 kHz, and their squares. Fit both logistic models on the same Northeast Channel alerts. The [plan](../../experiments/first-low/PLAN.md) fixes cutoffs at the top 1% in training.

A match requires the first mark of a listed series within 0.7 seconds and 10 degrees. The catalogue depends on later clicks **and** properties of the opening. As a second check, ask if two later isolated low events occur with successive spacings strictly between 4.3 and 8 seconds. Both outcomes rely on the same upstream detector. All inputs are previously studied T-2986 tables by @lemonleks and contributors. Dates separate fitting from transfer. Changing sites also changes years, recorder conditions and which files enter the tables.

## Which openings were covered?

| Sample | Eligible | Matches | Distinct listed starts reached / all in time margins | Selected | Correct | Precision | Recall among eligible matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Northeast Channel](../../experiments/first-low/internal.txt), leave one deployment out | 60,085 | 580 | 576 / 786 | 834 | 42 | 5.04% | 7.24% |
| [13 ADEON deployments](../../experiments/first-low/external.txt), fixed fit | 151,340 | 49 | 49 / 108 | 585 | 4 | 0.68% | 8.16% |

External coverage after scoring was 4/108 across all listed starts inside the margins. Out of 26,305 listed files we excluded 12 for calendar overlap and retained 4,611 with no released marks in the file accounting. The 49 matches span six sites and 35 ISO weeks. The rate per thousand eligible marks fell from 9.65 to 0.324. The model still expected 5.46. Whole-week resampling across sites gave 95% ranges of 0–1.81% precision and 0–19.51% recall among eligible matches. Omitting any one site left precision below 1%. These ranges condition on the fit and the archive. Repeated encounters may cross week boundaries.

## Why did the full model look better?

Average precision, which weights precision by increments in recall down the ranking, rose from 0.000255 for context to 0.002408 for the full score externally. Mean log loss fell from 0.011060 to 0.007407 nats per alert (training frequency alone 0.011199). The saving was 0.003654, week range 0.002818–0.004460. **All of the net saving came from negatives.** Over unmatched cases the model saved 580.78 nats. On the 49 matches it lost 27.81 nats.

[Secondary checks](../../experiments/first-low/rank.txt) give one vote to each file containing both kinds of alerts. The full model put the matched case higher in 73.3% of comparisons at the training site. That fell to 52.3% (38.7–64.7%) in 45 external files, covering 48 matches. Context achieved 45.0% and loudness alone 62.3%. The difference from context spans −3.5 to +18.9 percentage points. Even shifting the full scores after the fact to reproduce the external rate gave worse loss than using that rate everywhere (0.003130 vs 0.002925). Neither correction could have been made in advance.

The later pair followed 1,134 eligible alerts, including 23 of the 49 matches. It followed 12 of the 585 warnings, including two of the four correct ones. Average precision for this check increased from 0.005110 to 0.007986, close to the observed fraction 0.007493. Within 976 files the full score won 47.8% of comparisons (45.6–49.9%). Loudness alone won 53.4%. This limits what the pooled ranking tells us about timing within a recording.

## Could the cutoff be repaired?

The [prespecified screen](../../experiments/first-low/PLAN.md) required at least 10% precision at 20% recall. The support and relative score requirements passed. Both absolute requirements failed. In a [hindsight search](../../experiments/first-low/ceiling.txt) over every common cutoff of the frozen score, the best precision at ≥20% recall was 12/12,081 (0.099%). No nonempty cutoff gave 10% precision. This is a property of the observed ordering and labels. It says nothing about an unrelated score on new data.

With an earlier active sector at least 30 degrees away, 11/37,200 eligible alerts matched. The frozen score found 2/97, and the best hindsight precision at ≥20% recall was 3/867. If all matches reduced clicks by 20%, all other alerts had zero effect and baseline rates were equal, the frozen selection would average a 0.41% reduction. This illustration cannot bound a biological response or justify applying the earlier 9.4% cut.

A different direction can contain echoes or several animals. A catalogue miss can be an unlisted real opening. The next useful evidence would be source-verified first arrivals and separately attributable activity in another animal, with the opening judged blind to the later listener window. Include quiet and incomplete series, and check missed detections separately. No discovery or progress change.
