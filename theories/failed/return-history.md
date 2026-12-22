# T02 · What helps predict the next start?

**Knowing when the returning voice was due helped. Adding the other
voice's continuing clicks made the forecast slightly worse.** On the
three later dates the model using pace, current activity and recent
starts cost 3.12073 nats per interval. The older forecast cost 3.17631.
Adding the other voice's clicks after the first cost 3.12307.

Retire the last update. Keep the improved timing model as an
**exploratory comparator**. We noticed its ten wins over the old
forecast after examining a series of models. These recordings have
all been studied before. We predict annotation times and have no
independent evidence of hearing or a particular animal's response.

[T02](../current/shared-rhythm.md) · [#413](https://github.com/DenisSergeevitch/whales2human/pull/413)
· @khakhulin with OpenAI Codex, which designed the study, wrote and
ran both implementations and checked the results.
[Plan and decision rules](../../experiments/return-history-plan.md)
· [Commands](../../experiments/README.md#return-history)

## What was missing?

In [#359](https://github.com/DenisSergeevitch/whales2human/pull/359),
the last gap shifted the odds at every time by the same factor. If B
normally starts every three seconds, its next start might instead be
especially likely *around three seconds*. We also needed to know if
B was still clicking when we issued the forecast.

| Evidence we used | Change here |
| --- | --- |
| [#69](https://github.com/DenisSergeevitch/whales2human/pull/69) reported 1.38 s mean error using B's rhythm against 2.47 s copying a delay across voices on 56 May returns. [#398](https://github.com/DenisSergeevitch/whales2human/pull/398) saw 21/61 early starts when B was due or overdue against 21/341 when due later. A further split [shrank after screening](https://github.com/DenisSergeevitch/whales2human/pull/405). | Allow a peak tied to B's last period and another tied to its recent median, with an adjustment for irregularity. Keep every eligible interval, including first ones with no pace estimate. |
| The [corrected #19](../current/return-clock.md#two-tag-correction) gained just .00005 bits per return on development and .02724 on transfer when it added recency to counts. It targeted role 1 returns already known to occur in (0.5, 6] s. | Separate B's clicks, A's starts and A's later clicks. Use all roles on #359's ten-second task, including returns beyond the horizon. Compare onset times against counts alone as a follow-up. |
| [#343](https://github.com/DenisSergeevitch/whales2human/pull/343) traced apparent gains to missing history. [#294](https://github.com/DenisSergeevitch/whales2human/pull/294) kept starts fixed and showed the influence of March 2. | Flag missing history, examine terminal intervals, remove March 2 from fitting and rotate entire click trains while preserving onsets. |

Those are other studies' comparisons on overlapping material with
different targets. We did not combine their scores or import their code.

## What we forecast

B is one local label and A pools all other labels in the recording.
Starting at B's first click in each marked series, predict another B
start in the next quarter second. Update every quarter second until
that return or ten seconds, whichever comes first. The primary sample
requires a later B mark in the recording, even beyond ten seconds.
No crossing recordings or selecting on an A entry. Use the full role
timeline before each forecast. Starts are assumed identifiable
immediately. Allow 100 ms to recognize noninitial clicks. The model counts
clicks that have arrived and never looks up the eventual series length.
Only the old ending comparison assumes a last click can be identified
at least 2.375 s later.

- **Development** used Sharma et al. (2024), Project CETI and the
  Dominica Sperm Whale Project [S01](../../SOURCES.md#s01-dominica-dialogues).
  One tag per date, leaving out each date in turn. Fit on the other six.
- **Later** used Assayag et al. (2026), DSWP [S19A](../../SOURCES.md#s19a-retagged-deployment)
  sw103a and Gubnitsky et al. (2025) [S04](../../SOURCES.md#s04-may-recordings)
  May annotations. Fit on all seven earlier dates and freeze.
  Use 27 launch sheets with three overlapping views already omitted.
  Reject 12 sheets (275 series) without exactly labels 0 and 1.
- Across inputs discard five short series and 64 recordings (323 series)
  without two roles or 28 seconds of annotated span. Keep 68 recordings,
  2,780 series, 15,549 click marks. Omit 180 terminal anchors from the
  primary comparison. Of 2,600 intervals, 2,299 return within ten
  seconds and 301 return later. All 54,425 eligible steps receive
  forecasts. Dates are the comparison groups. Neither steps nor
  recording counts measure independent encounters.

Each logistic fit uses the same penalty and no tuning. Add the negative
log probabilities of survival and any return within an interval. Average
intervals within date, then dates equally. Lower is better. The Brier
score averages squared probability error per step, also with equal date
weights. See the [plan](../../experiments/return-history-plan.md) for
exact lag bands, penalty, controls and timing.

| Model | Earlier nats | Later nats | Earlier Brier | Later Brier |
| --- | ---: | ---: | ---: | ---: |
| History from #359 | 2.96009 | 3.18135 | .039620 | .035662 |
| Fixed · history and a delayed window from A starts | 2.96341 | 3.17631 | .039678 | .035641 |
| Ending · fixed plus actual A endings, old comparison only | 2.96024 | 3.18354 | .039654 | .035703 |
| Pace · fixed plus B's expected timing | 2.84105 | 3.14943 | .038324 | .035296 |
| Own · pace plus B's continuing clicks | 2.82830 | 3.14537 | .038233 | .035242 |
| Starts · own plus recent A starts, count since B began and history flag | **2.81741** | **3.12073** | **.038143** | .035028 |
| Clicks · starts plus continuing A clicks and interaction with B's expected peak | 2.82684 | 3.12307 | .038232 | **.035019** |

## Two planned decisions

Positive numbers below mean nats saved per interval. The first two
comparisons were specified in [6180af5](https://github.com/khakhulin/whales2human/commit/6180af5610afd3b6054b037bfd9dde0546bb43f5).
The last compares the best average stage to fixed after seeing scores.

| Date | Returns / intervals | Steps | Fixed → own | Starts → clicks | Fixed → starts |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 72/80 | 1825 | .07812 | −.03624 | .11290 |
| 2014-04-24 | 25/26 | 465 | .18103 | −.04474 | .13880 |
| 2014-04-29 | 38/38 | 662 | .21695 | .00941 | .23785 |
| 2015-03-02 | 1043/1204 | 25001 | .10320 | −.01042 | .09267 |
| 2015-03-19 | 121/140 | 3016 | .08652 | .00963 | .10492 |
| 2015-03-26 | 305/330 | 6663 | .13231 | .00130 | .17046 |
| 2015-03-31 | 221/239 | 5185 | .14759 | .00502 | .16436 |
| 2016-04-12 | 77/94 | 2286 | −.01548 | −.02096 | .01216 |
| 2018-05-20 | 283/315 | 6207 | .06384 | −.00131 | .09658 |
| 2018-05-23 | 114/134 | 3115 | .04447 | .01524 | .05802 |
| earlier | 1825/2057 | 42817 | .13510 | −.00943 | .14599 |
| later | 474/543 | 11608 | .03094 | −.00234 | .05559 |

**Continuing A clicks failed.** Both means were negative, meeting
the retirement rule. Gains occurred on 4/7 earlier dates and 1/3
later. Omit each evaluation date and the earlier mean ranges from
−.01261 to −.00355, the later from −.01114 to +.00696. Brier error
improved slightly later, but the primary score worsened. The fitted
direction alone was tempting. At B's expected peak, a recent A click
in the first band reduced fitted log odds by .08592 against none,
all other inputs held fixed. Yet 25 of 199 rotations matched or beat
the observed gain, missing the planned 95% cutoff. Keep starts,
targets and fit fixed and shift whole relative A click trains among
the same role's starts in each recording. The median gain was −.00557
(range −.01208 to +.00124). Only 3,245–3,860 of 11,608 steps changed
inputs per draw, median 3,608. The rotations can produce overlaps and
provide a diagnostic with no exact null distribution.

**B's pace and clicks together were inconclusive.** Fixed → own
cleared .005 nats in both panels and won 7/7 earlier but only 2/3
later. April 12 failed the all-three requirement. Mean gains omitting
each date were .12146–.14460 earlier and .01450–.05416 later.
The pace step alone saved .12235 and .02688 respectively.

| Later check | Intervals represented | Steps | Returns in steps | Fixed → own | Starts → clicks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Refit without March 2 | 543 | 11608 | 474 | .00848 | .00834 |
| Skip two disputed May sheets | 431 | 9416 | 376 | .02914 | −.00314 |
| Delay noninitial clicks by 250 ms | 543 | 11608 | 474 | .03176 | −.00071 |
| Include terminal anchors, complete bins to last click | 588 | 12416 | 474 | .02825 | −.00285 |
| Only steps with 30 s history | 383 | 7930 | 332 | .06457 | .00178 |
| Only steps at least 2 s from B start | 507 | 7378 | 438 | .04164 | −.00008 |

The busiest training date supplied 1,204 of 2,057 intervals. Removing
it changed the sign of the click result. In the last two rows only
the retained part of each interval is scored. A final annotation
bounds a sensitivity analysis and cannot certify continuous coverage.

**Calibration on later recordings.** Summing predicted probabilities
over the observed steps gave 515.1 returns for fixed, 501.9 for starts
and 500.4 for clicks against 474 observed. In 1,876 steps with recent A
clicks the last two forecasts gave 56.5 and 56.2 against 70. In 2,462
with recent B clicks they gave 9.1 and 9.1 against 19. Recent means
noninitial, in the last half second before the recognition cutoff.
A slightly better average score can coexist with serious errors here.

## Why did starts beat fixed?

[Follow-up plan](https://github.com/khakhulin/whales2human/commit/b10b2ed0b5f02da030a244ef9b38b42b90920a25)
after primary scores, before these diagnostics. There was no test
set reserved for choosing the best stage.

| Refit on the original split | Earlier | Later |
| --- | ---: | ---: |
| Fixed | 2.96341 | 3.17631 |
| Fixed plus just the A start block and coverage flag | 2.95219 | 3.15503 |
| Own plus A count since B started and coverage flag | 2.82685 | 3.14120 |
| Full starts | 2.81741 | 3.12073 |

Knowing **when** A began beyond those counts saved .00944 earlier
(5/7 dates) and .02048 later (3/3). It lost on April 24 and March 2.
The gain over counts after deleting a single recording from evaluation
ranged from .00677 to .01915 earlier and .01230 to .02612 later.
Against fixed, the corresponding ranges were .13262–.15254 and
.04301–.07152. Omitting a whole date instead gave .13069–.15488
and .03509–.07730 against fixed. Deleting the sole recording on a
date also removes that date. These ranges measure sensitivity, with
no adjustment for model selection.

The onset gain over counts was concentrated near A entries in
development. On steps **without** a start by A in the last 0.5 s,
including issue time, counts → starts cost .130697 → .131006 nats
per step earlier (38,617 steps) and .138069 → .137322 later (10,811).
Those steps contribute −.00460 and +.01640 nats saved per original
interval respectively, keeping the full denominators. There is no
single consistent short-delay explanation across the panels.

### Assignment and individual errors

| Later subset | Returns / intervals | Fixed | Own | Starts | Clicks |
| --- | ---: | ---: | ---: | ---: | ---: |
| B label 1 | 223/252 | 3.07468 | 3.02555 | 2.99515 | 2.99763 |
| All other B labels | 251/291 | 3.19926 | 3.16788 | 3.15278 | 3.16114 |
| Label 1 after both screens | 175/200 | 3.11447 | 3.07941 | 3.04717 | 3.05164 |

Remove [S04](../../SOURCES.md#s04-may-recordings) sw140b_Coda_27
and sw143a_Coda_8 (44 label-1 intervals), then eight more where
either B series has a mark within 2 ms of a different series on the
same recorder. Use the full timeline and filter only at evaluation.
This uses future information. It leaves 23, 110 and 67 intervals.
Starts beat fixed on each. Adding continuing A clicks helped on both
May dates but cost .04830 in April.

Largest later gains and misses in interval loss, using the original
[S04](../../SOURCES.md#s04-may-recordings) first-sheet row numbers.
All four returned within ten seconds.

| Comparison | Sheet | B label | Rows | Before → after |
| --- | --- | ---: | --- | ---: |
| Fixed → starts, miss | sw140b_Coda_25 | 1 | 13 → 15 | 4.859 → 6.914 |
| Fixed → starts, gain | sw140b_Coda_27, disputed | 0 | 78 → 81 | 4.763 → 2.686 |
| Starts → clicks, miss | sw140b_Coda_25 | 1 | 29 → 31 | 2.118 → 2.829 |
| Starts → clicks, gain | sw143a_Coda_7 | 1 | 24 → 26 | 5.153 → 4.114 |

For rows 29 → 31, the extra clicks more than halved the predicted
chance in the actual return bin (3.25, 3.50] s, from 16.37% to
7.76%. The strongest gain over fixed came from a disputed recording.

### Six previously studied dates

As a separate check, apply the same seven frozen fits to the six
[spent F04 dates](dive-state.md) in [S01](../../SOURCES.md#s01-dominica-dialogues).
No refitting or model selection on these dates. The main view uses
the tag with more marked series when there is a choice. Swap replaces
the three rows with alternatives, retaining the three single views.
No pooling. All dates had support.

| Tag · date | Returns / intervals | History | Fixed | Ending | Pace | Own | Starts | Clicks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 091b · 2015-04-01 | 75/77 | 3.0147 | 3.0161 | 3.0657 | 2.9501 | 3.0184 | 2.9635 | 3.0089 |
| 097a · 2015-04-07 | 21/21 | 2.8600 | 2.8819 | 2.8777 | 2.6347 | 2.6761 | 2.6279 | 2.6354 |
| 100b · 2015-04-10 | 135/145 | 2.9287 | 2.9279 | 2.9237 | 2.8267 | 2.8427 | 2.7926 | 2.7789 |
| 115b · 2016-04-24 | 38/40 | 3.3732 | 3.3771 | 3.3817 | 3.2543 | 3.2796 | 3.2614 | 3.2559 |
| 133b · 2016-05-12 | 96/100 | 3.4214 | 3.4247 | 3.4383 | 3.1757 | 3.2198 | 3.1377 | 3.1480 |
| 134a · 2016-05-13 | 28/28 | 2.8437 | 2.8588 | 2.9132 | 2.8204 | 2.8868 | 2.8285 | 2.8517 |
| main | 393/411 | 3.0736 | 3.0811 | 3.1000 | 2.9436 | 2.9872 | 2.9353 | 2.9465 |
| 091a · 2015-04-01 | 69/71 | 2.8687 | 2.8650 | 2.9064 | 2.8425 | 2.8800 | 2.8370 | 2.8854 |
| 100a · 2015-04-10 | 33/34 | 2.7240 | 2.7417 | 2.7345 | 2.6269 | 2.6069 | 2.5186 | 2.5059 |
| 133a · 2016-05-12 | 28/30 | 2.7524 | 2.7479 | 2.8488 | 2.5723 | 2.6442 | 2.5267 | 2.5617 |
| swap | 217/224 | 2.9037 | 2.9120 | 2.9437 | 2.7919 | 2.8289 | 2.7667 | 2.7827 |

On these dates alone, the main view drops one short series and 21
recordings (137 series). It retains 19 recordings, 454 series, 2,547
click marks and 8,700 steps after excluding 43 terminal anchors. Swap
drops no short series and 21 recordings (92 series). It retains 15
recordings, 257 series, 1,486 click marks and 4,476 steps after
excluding 33 terminal anchors. The program prints exclusions for the
combined inputs before isolating these dates.

Starts beat fixed on all six dates in both views, saving
.14583 and .14535 nats per interval. **Pace alone** beat fixed on
all six too. Adding B's clicks to pace lost on all six main views.
On 10 April the same comparison went the other way on tag 100a.
Starts beat pace on just three of six main dates. Continuing A clicks
cost .01123 on average, or .01597 using the alternate views. Do
not count the views as independent evidence or reselect a model here.

### Reproduction

The three old forecasts agreed with [#359 at 44c3028](https://github.com/khakhulin/whales2human/tree/44c3028ad7c2b78efd951f4cee408b4994dcef9c)
on all 54,425 keys and probabilities to ten printed decimals. A
[second implementation](../../experiments/return_history_audit.py)
reads the original marks again, counts events directly and fits all
seven models with Newton steps. The largest probability discrepancy
was .00000154. It also agreed on counts and mean losses within
.00001 for all nine F04 views. This checks the arithmetic on the
same records. It cannot validate their labels.

## What the data can settle

A recorder captures arrivals. Role marks may pool animals, miss
another caller, include echoes or split a continuous sequence.
Neither the collision screen nor swapping tags verifies identity,
a direct path or arrival at B. The nanosecond arithmetic fixes bin
edges and says nothing about measurement precision. Shared activity,
selection on later marks and how annotators mark a new start could
all account for a timing gain. We have no movement baseline here.
There is no test of a change in call type or of the
[paired-start finding](../../discoveries/paired-starts.md).

For a decisive test, use new continuously recorded pairs with
independent localization and recipient motion. Time A's arrival at B,
exclude returns already in progress and forecast the next start
against B's own pace, motion and A's prior entries. Check whether
recent A timing helps on each new date with the rule frozen, including
cases where B has not yet been heard again.
