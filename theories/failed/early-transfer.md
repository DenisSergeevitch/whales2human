# How precisely did the preceding click need to be timed?

[T-5543](own-last-type.md) · [#5929](https://github.com/DenisSergeevitch/whales2human/pull/5929) · @maximlafe with Codex · 2 January 2027 · [Replay and source credits](../../experiments/early-transfer/README.md)

**Seven forecasts, all identical to guessing the middle of the window.** On the three dates outside the training sample, only two offered a test. They cannot establish a listener response. But the timing of the starts alone, together with the selection rule, fixed the incoming rhythm label in all seven cases. Even perfect target measurements could not have shown the proposed 5 ms gain from the new label here.

## How much could change before a second click?

In [#5893](https://github.com/DenisSergeevitch/whales2human/pull/5893), much of an apparent gain came from training on two examples from one day. Here we fixed every coefficient on [S01](../../SOURCES.md#s01-dominica-dialogues) before applying the models to [#387's three dates](../current/gap-transfer.md). These are different encounters from training, all studied before. As in the [coda choice guide](../current/coda-choice-summary.md), separate a new choice by a second role from a continuation of its earlier rhythm.

Role A begins, then Y begins before A has finished its first interval. At 150 ms after Y starts, predict how long Y's first interval will be, given it is still open. The model sees the preceding starts, activity and earlier rhythms of both roles. We admit a case only if A's second click arrived in the first 50 ms after Y began. Keep the fit fixed and replace the actual interval with the lag between starts plus 25 ms. Both forecasts know the window condition. This isolates the extra information in A's exact timing **inside** it.

The four-way reader assigns every first interval longer than 199.682 ms (rounded boundary) to the same class, called 1+1+3. This is a prefix estimate, even for calls that will never have five clicks. In each of the seven cases the entire allowed range fell on that side. The estimate cannot distinguish any two times inside that range.

## What happened on the other dates?

[Absolute errors](../../experiments/early-transfer/score.txt) in ms. The two dates with observations have equal weight. Counts are decisions on annotated rows. The [wider version](../../experiments/early-transfer/PLAN.md) admits A's second click before 125 ms and has its own fixed training fit.

| Date and recorder | Window | n | History | Midpoint class | Measured class |
| --- | ---: | ---: | ---: | ---: | ---: |
| 12 Apr 2016, 103a | 50 ms | 3 | 75.12 | 72.69 | 72.69 |
| 20 May 2018, 140b | 50 ms | 4 | 48.18 | 50.76 | 50.76 |
| 23 May 2018, 143a | 50 ms | 0 | – | – | – |
| Equal dates | 50 ms | 7 | 61.65 | 61.72 | 61.72 |
| 12 Apr 2016, 103a | 125 ms | 5 | 38.21 | 44.24 | 38.24 |
| 20 May 2018, 140b | 125 ms | 9 | 57.35 | 53.98 | 53.98 |
| 23 May 2018, 143a | 125 ms | 0 | – | – | – |
| Equal dates | 125 ms | 14 | 47.78 | 49.11 | 46.11 |

Of 445 rows, 222 failed the pair rule, 35 already had Y's second click and 181 lacked the narrow update. Of those 181, seven qualified in the wider window. Every prediction had a marked Y2. Replacing 140b with 140a gives zero narrow and two wider cases on May 20. Both wider labels still match the midpoint. These two views never get separate votes. Neither window reached 30 decisions across all three dates. Even two unanimous dates would give a two-sided sign tail of 2/4.

The raw log interval, used instead of the class, raised narrow error from 62.22 to 62.55 ms against its own midpoint and lowered wide error from 48.24 to 47.43 ms. The mean absolute shifts were 0.52 and 2.02 ms. By the triangle inequality these bound the gains even if the true Y intervals differed from the annotations. The corresponding bounds for the class model were 0 and 3.00 ms. They apply to the issued predictions and this mix of starts. They say nothing about the possible size of a biological response.

## One change and a simpler explanation

In the wider panel only two windows crossed class boundaries. In 140b clip 12, worksheet rows 5 then 4, both readings gave 5R2. The only change was on [S19A](../../SOURCES.md#s19a-retagged-deployment) sw103a002, CSV lines 3161 then 3162. A2 came 86.89 ms after Y started. Measuring it moved the estimated gap from 19.88 ms below the 5R2 boundary to 4.51 ms above. Error fell from 49.41 to 19.39 ms, close to the 19.82 ms from history alone. Both Focal flags are zero. Local roles 2 and 3 in the same bout do not identify two animals. Neither opening had a mark from another row within 2 ms. There is no waveform check here. Among all 11 wider Y role-1 cases the measured class never differed from the midpoint.

[After seeing this](../../experiments/early-transfer/COARSE.md), keep just whether A2 arrived before 50 ms. Substitute 25 ms for an early arrival and 87.5 ms for a late one. This reproduces **all 14** measured class forecasts, seven early and seven late. It even lowers the continuous model's error slightly, from 47.43 to 47.10 ms. [Detailed checks](../../experiments/early-transfer/coarse.txt). This comparison still uses a timing observation. It gives no evidence that a whale uses such a boundary.

## One case moves across the 50 ms line

On [S04](../../SOURCES.md#s04-may-recordings) 140b, all 36 opening marks in the nine wider pairs had a prominent nearby transient. Nine windows clipped. Only three pairs passed on all four marks. **Every narrow May pair had clipping.** Switching to maximum absolute sample differences changed no class or wider eligibility comparison in the [local timing check](../../experiments/early-transfer/audio.txt).

One pair without clipping, clip 13 rows 5 then 6, switched sides of 50 ms. The worksheet gives 50.403 ms. The strongest differences give 48.300 ms. The earliest half-maximum and quarter-maximum differences give 50.933 and 50.867 ms. This was the only one of nine that could cross 50 ms with independent ±2 ms shifts of both marks. [Recount and edge checks](../../experiments/early-transfer/verify.txt). These alternatives illustrate why choosing a pulse matters. They cannot identify the direct arrival.

Retire this exact-time class forecast on these tables. Transfer is underpowered. Echoes, missing annotations, retrospective roles, shared tempo and uncertain travel times remain. An informative next test needs new encounters with separate, independently verified voices, and windows where multiple predictions are possible before looking at outcomes. Report the prediction shifts before interpreting a gain.
