# T02-10 · Do dense clicks predict an earlier entry?

**The prediction failed on the development dates.** In 95 exchanges, the tagged whale started its next marked call early after 9 of 20 dense openings (45%) and 32 of 75 sparser ones (43%). Adding that distinction made forecasts worse on average. A later check on two May dates went the other way, but the real pairings did no better than any of the available shifts.

[PR #10](https://github.com/DenisSergeevitch/whales2human/pull/10) · @vicistomin with OpenAI Codex · [Frozen plan](https://github.com/vicistomin/whales2human/blob/104e59bfa36b1bf5c9e94d8b78f249794b741bab/experiments/entry-plan.md) · [Replay](../../experiments/README.md#entry-timing)

## What could the recorder tell us after 400 ms?

Listen for the first other voice after the tag wearer starts a call. At 400 ms after that other voice starts, count its clicks, including the first. **Dense** means at least four, **sparse** means two or three. A fixed deadline gives both groups the same wait. The prediction is that a dense opening raises the chance that the wearer starts again in the next second.

We can time only **marked** returns. Compare starts in (0, 1] second with starts in (1, 8] seconds from the deadline. Anything later or missing is unknown. This asks when a recorded return happens, conditional on one in range. It cannot measure whether the wearer responded. [W03](../../discoveries/paired-starts.md) shows why many apparent replies have already begun. The [T02 first-click question](../current/shared-rhythm.md) remains open.

The rival is that both whales are keeping time in an active exchange. Predict from elapsed time since the wearer's last start and last click, its first gap and previous start spacing, recent activity of both roles and the previous other opening. Add only the current density indicator in the second model. The [plan and decision rules](../../experiments/entry-plan.md) specify the windows, ridge logistic fits, date splits and checks. Fit and standardize on other dates only. Score the squared difference between probability and outcome (Brier loss, lower is better). Average within dates, then give each scored date equal weight.

## Results by recording date

Counts are early entries over observed returns. Errors use 0.5 as the boundary. The last three dates use fixed fits from all eligible early dates. They never enter development.

| Date and view | Dense | Sparse | History loss | With density | Errors, history / added |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 · 106a | 1/2 | — | .30085 | .35365 | 1 / 1 |
| 2014-04-24 · 114b | — | — | — | — | — |
| 2014-04-29 · 119a | — | 1/4 | .10679 | .10750 | 1 / 0 |
| 2015-03-02 · 061b | 1/8 | 25/61 | .28705 | .28981 | 28 / 29 |
| 2015-03-19 · 078a | 1/1 | 3/5 | .30031 | .30015 | 4 / 4 |
| 2015-03-26 · 085a | 5/7 | 3/5 | .24661 | .24542 | 4 / 5 |
| 2015-03-31 · 090a | 1/2 | — | .25239 | .32050 | 1 / 1 |
| **Development** | **9/20** | **32/75** | **.24900** | **.26951** | **39 / 40** |
| 2016-04-12 · 103a | — | — | — | — | — |
| 2018-05-20 · 140b | 5/11 | 2/7 | .16389 | .16324 | 4 / 4 |
| 2018-05-23 · 143a | 2/8 | 1/2 | .19835 | .18264 | 2 / 2 |
| **May follow-up** | **7/19** | **3/9** | **.18112** | **.17294** | **6 / 6** |

The rule failed both retirement criteria. Development gain (history loss minus added loss) was **−.02051**, and the standardized density coefficient on all development rows was **−.17315**. The coefficient was positive only when training without March 2. That date supplied 69 of 95 returns. Removing it and refitting still increased loss from .24724 to .25859. We cannot infer a general effect in the opposite direction.

Only 2/6 dates improved (one-sided sign tail .891). Omitting each date's score in turn gave gains from −.02484 to −.01099. The folds share training data, so this is descriptive. Two dates of just two dense openings each account for about 98% of the net increase in date-mean error. Omitting both together after seeing the scores leaves **.23519 versus .23572**. Weighting all 95 returns equally gives .27475 versus .27917. The magnitude depends strongly on date weighting.

## What survived attempts to disprove it?

| Development check | Returns | History loss | With density |
| --- | ---: | ---: | ---: |
| Add prior depth, vertical speed and pitch to both fits | 95 | .26566 | .29025 |
| Remove entries within 200 ms of forecast | 81 | .20698 | .21419 |
| Remove competing starts in the opening | 89 | .24838 | .26857 |
| Also reject first gaps within 2 ms of the wearer's, applying all three timing checks | 75 | .20661 | .21345 |
| Remove any additional non-wearer start through return | 69 | .27572 | .30763 |
| Remove competing click marks within 2 ms, post hoc | 89 | .25182 | .27179 |

The first-gap echo screen alone removed none. All timing checks rescore the original predictions. A stricter check after scoring flagged six near coincidences at return onset (incoming rows 503, 582, 752, 830, 952 and 1847). For example, the start of 1848 nearly coincides with another click assigned to 1847. The tables alone cannot resolve them. With [Jacobs et al. movement histories](../../SOURCES.md#s06-depth-and-posture), the number of errors at 0.5 fell from 41 to 40 even though probability loss rose. The planned measure was probability loss.

**A concrete miss.** On March 26, [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) rows 1901 → 1902 → 1903, the incoming fourth click arrived 351.8937 ms after the first. The wearer entered 378.5 ms after the forecast. Adding density moved the early probability from .504 to .434, turning a hit into a miss. Row 99 also became a miss. Row 3448 went from miss to hit. Those last two entries had less than 200 ms of lead. [Detailed output](../../experiments/README.md#entry-timing) lists every forecast and error.

**The reserved date.** In [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment), only row 3201 passed the forecast gates after row 3200. The next marked wearer call, row 3207, came 29.6898 s after the deadline. Rows 3199 and 3214 already had a wearer start before the deadline. Rows 3097 and 3106 lacked a second click by then. There is **no 2016 score**. We kept the horizon fixed.

**A gain without a convincing pairing.** After the empty 2016 test we [specified a May check](https://github.com/vicistomin/whales2human/blob/e17170f159e59f4dd6b8ebc842202c52ca320a38/experiments/entry-plan.md) on [Gubnitsky et al.](../../SOURCES.md#s04-may-recordings). Both dates met the transfer score criterion. The model learned *lower* early odds for dense calls holding history fixed. Removing the two very short leads left 26 returns and losses .18715 versus .17738. No competing-click flag fired. Both models missed exactly the same six cases, May 20 sheet 25 rows 4, 27, 30 and 55, and May 23 sheet 3 row 18 and sheet 7 row 25 (cue rows).

Rotate the density labels within recording and other role, cutting at gaps over 30 s between scored cues. Hold histories and fits fixed. On development, nine returns in four blocks allowed variation. Only 2/24 rotations equalled or beat the observed gain (seeded add-one tail .088), but **all lost to history**. In the [post-score May diagnostic](https://github.com/vicistomin/whales2human/blob/6ab53d5d45269d7bbd7b0a572013344de51ed46f/experiments/entry-plan.md), **8/8** equalled or beat the original gain, ranging from +.00818 to +.01387. Only eight returns on May 20 sheet 25 could vary. No May 23 pairing could change. The comparison has little power to separate a specific cue from the local setting.

## Which observations counted?

Use [S01](../../SOURCES.md#s01-dominica-dialogues) role 1 as the presumed wearer. For the separate sw103a deployment in 2016, require agreement between Whale and Focal in [S19A](../../SOURCES.md#s19a-retagged-deployment). Use [S04](../../SOURCES.md#s04-may-recordings) Focal 1 in May. Take these source labels independently of the timing match. The [S01 authors](https://doi.org/10.1038/s41467-024-47221-8) used direction and acoustic features for assignment. Other labels can pool animals. No audio reassignment here. All times are arrivals on the wearer's recorder. Rounding to integer nanoseconds keeps comparisons consistent, without implying that accuracy. Travel time, echoes, tagging errors, unobserved movement of the caller and shared conditions remain possible explanations. Hearing and causation are unknown.

Use one view per date and screen disputed wearer gaps on other tags. The six [spent dates](../../experiments/README.md#which-recordings-count) never entered. Of 3,030 development marks, 2,491 on 103 segments (13,973 clicks) were in selected views. We flagged 45 disputed wearer marks before selection. The 95 returns came from 22 segments on six dates. A segment need not be a separate encounter. The 2016 view has 134 marks on 14 segments (659 clicks). The 27 May sheets have 758 marks. Remove 243 with no focal label and 84 on [disputed sheet 27](../../discoveries/paired-starts.md). Use 88 sw140a marks only for duplicate screening. The remaining 343 marks on 14 sheets (1,933 clicks) yielded returns on six sheets.

| First applicable reason per wearer start | Development | 2016 | May |
| --- | ---: | ---: | ---: |
| Wearer starts | 966 | 47 | 209 |
| No other start before next wearer or segment end | 409 | 22 | 109 |
| Tied start | 3 | 0 | 0 |
| History too old or no visible wearer gap | 14 | 4 | 7 |
| Disputed history | 4 | 0 | 0 |
| Prior wearer click too close or overlapping | 270 | 16 | 21 |
| Wearer already started again | 58 | 2 | 10 |
| Fewer than two incoming clicks by deadline | 98 | 2 | 31 |
| No marked return in range | 15 | 1 | 3 |
| Disputed or tied target | 0 | 0 | 0 |
| **Scored** | **95** | **0** | **28** |

Follow-up and target quality are retrospective scoring conditions. None supplies a predictor. A second implementation using decimal times and solving the logistic score equations independently recovered the same opportunities, the empty transfer and probabilities within 0.00000001. That checks the arithmetic on the same recordings. Several [related analyses](../../experiments/entry-plan.md) use overlapping material.

**Next test.** On new, continuously annotated synchronized tags, identify both sources independently and seek many exchanges with both opening densities from the same caller. Keep the 400 ms deadline and compare against histories including both whales' motion. Require enough within-exchange variation to move cues on every evaluation date before interpreting an improvement.
