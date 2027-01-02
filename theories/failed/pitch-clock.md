# T-3797 · Does the start of a coda predict a break in a pitch cycle?

27 December 2026 · Exploratory · [#3797](https://github.com/DenisSergeevitch/whales2human/pull/3797)

Performed by: @weals-theater with OpenAI Codex

**Both forecasts missed their targets.** Using the phase of a rhythm
fitted before a call made the signed movement forecast worse across
1,789 starts. Restricting both learning and scoring to apparently
isolated calls reversed that comparison on the original mixture of
angles, but its deletion check is sensitive to posture calibration. On the same 940 cases with
full time controls, 304 of 1,200 displaced alignments matched or beat
the phase gain. The extra help from knowing *which gap was longer*
is small and sensitive to half a second. There is a useful timing
control here, but no reliable recognition of a signal by a listener.

[Original plan](../../experiments/pitch-clock/plan.md) ·
[Replay and sources](../../experiments/pitch-clock/README.md) ·
[Listener guide](../current/listener-summary.md)

## What was different

In hunting, [T-1793](../current/click-stroke.md) related click spacing
to stroke phase. Around social calls, [T-429](../current/stillness.md)
found turning already changing before the start.
[T-2033](../current/paired-evenness.md) measured movement evenness.
[#3595](https://github.com/DenisSergeevitch/whales2human/pull/3595)
warns that tag posture correction matters. This asks if the *position
in a fitted cycle*, separately from its strength, predicts the **sign
and size** of what the tag records next. The acoustic contrast at the
third click can change that forecast, including its phase dependence.

Take the Dominica S19A starts attributed to another animal on one
tag per date and the S06 movement traces. The posture option of
[the repair](../../tools/s06.md) replaces pitch in selected intervals.
It **keeps the published angles between them**. That distinction
matters to the isolation screen. At the third click
predict nose angle four seconds later minus nose angle two seconds
later, in degrees. We grant the role, start and first two gaps as
recorded. We do not know who heard the clicks, or even whether
a given label puts them on the right animal.

* **H**, history. Elapsed duration to click three, depth, changes in
  pitch and depth, pitch spread and roughness, recent start counts.
* **A**, cycle quality. Add frequency, amplitude, linear drift and fit
  error of one sinusoid with trend on the preceding 12 seconds.
* **F**, phase. Add the sinusoid's own predicted change and that of a
  copy a quarter cycle ahead. No motion at or after onset goes into
  the fitted predictors.
* **G**, acoustic detail. Add the log ratio of gap two to gap one
  and its two interactions with phase. Given elapsed duration, this
  describes both gap order and imbalance. Compare a decoy using the
  preceding eligible ratio on that tag, wrapping the last to the first.

Every prediction holds out the entire group of dates connected by
modal focal labels, including links via other views. Six groups, 13
dates, unequal and partly overlapping windows. Weight groups equally,
then dates within group, then starts on a date. Refit ridge regression
inside every split. No event-level significance tests. Grouping cannot
rule out all shared individuals or recording conditions.

## The two misses

Mean squared errors in square degrees are 18.510 for H, 18.841 for A,
19.366 for F, 19.015 for G and 19.629 for the decoy. G does not even
beat H overall. Positive numbers below are percent reductions in
error relative to the second model. All rows after the first were
planned sensitivities. The openings are the same material throughout.

| Selection or clock | Cases | F vs H | F vs A | G vs F | G vs decoy |
| --- | ---: | ---: | ---: | ---: | ---: |
| All eligible | 1,789 | −4.63 | −2.79 | 1.81 | 3.13 |
| Space starts by 18 s or more | 425 | −6.45 | −2.71 | 1.31 | 11.37 |
| No other start within 1 s either way | 878 | 8.43 | 6.22 | 4.23 | 5.56 |
| Wearer label instead | 1,134 | −1.83 | −2.40 | −0.03 | 1.77 |
| Read movement 0.5 s earlier | 1,789 | 0.57 | 0.83 | −0.18 | 2.84 |
| Read movement 0.5 s later | 1,788 | −3.08 | −1.61 | −1.54 | −1.32 |
| Fixed 0.19 Hz | 1,789 | −1.24 | 0.01 | −0.97 | −1.06 |

F needed 5% against each baseline, G needed 2% vs F and to beat
the decoy. Each contrast also had to win a strict majority of groups
and survive each group deletion. F beat H and G beat F on only three
of six groups each. Omitting group 106 (20 cases) takes F vs H from
−4.63 to +4.32%, still short. G's smallest gain over F after a deletion
is 0.46%. The worst absolute G error is 23.21° on source CSV line 1955.
All five models have their largest error there.
[Counts, day scores, deletions](../../experiments/pitch-clock/results.txt).

## Why did isolation change the answer?

A one-second screen on both sides was the only planned sensitivity
meeting the phase rule on that mixed series. Even there G vs F falls to −0.019% after
a group deletion. Is that phase result just a peek into the future?
We made a [new plan](../../experiments/pitch-clock/selection-plan.md)
after seeing the score. We count *all* other listed starts on the same
tag, including simultaneous ones. Use the same filter in training and
testing first.

| Required absence of neighbours | Cases | F vs H | F vs A | G vs F |
| --- | ---: | ---: | ---: | ---: |
| Previous second through onset | 1,312 | 0.95 | −0.04 | 1.08 |
| Onset through next second | 1,310 | −4.53 | −1.50 | 3.98 |
| Previous second through click three, capped at +1 s | 993 | 7.41 | 5.54 | 1.11 |
| Both full seconds | 878 | 8.43 | 6.22 | 4.23 |
| At least one neighbour in either | 911 | −7.88 | −5.87 | 0.22 |

Screening through click three removes 319 more cases than looking
back alone. Looking farther ahead removes 115 more. For 864 of the 878
two-sided survivors that full decision needs a later observation.
On the mixed series a phase gain appears by click three, given the
listed labels. Its lowest F vs H gain after refitting without a group is
0.39%. With fixed fitted models no single held-out deletion closes
the 1.535 square-degree margin. With absolute instead of squared
loss the gain is 3.74%. Train on **all** cases and test on the same
993 and it falls to 1.07% under squared loss and 0.06% under absolute
loss. The change in training matters [as well as the cases being
scored](../../experiments/pitch-clock/selection.txt).

## A moving rhythm need not belong to this call

We then [fixed the cases and displaced the motion](../../experiments/pitch-clock/shift-plan.md).
Of the 993, 940 have coverage from 72 seconds before onset through
64 seconds after click three. At each offset refit all four models,
moving both sensor history and outcome together. Keep acoustic
features and membership fixed. A positive displacement can use motion
after the real call. This is a timing diagnostic only.

| Sensor displacement | F vs H | F vs A | G vs F |
| --- | ---: | ---: | ---: |
| −0.5 s | 11.37 | 9.71 | 0.02 |
| 0 | 4.55 | 3.23 | 1.31 |
| +0.5 s | −0.70 | −0.18 | −4.37 |
| Equal or better among 1,200 nonzero displacements | 304 | 481 | 53 |
| Among 962 at least 12 s away | 221 | 350 | 46 |
| Among 2,000 draws separately shifting each linked group by at least 12 s | 480 | 816 | 80 |

The nominal G gain is less common among displaced values than the F
gain. It misses the original margin, can reverse with a half-second
offset and comes from a subset investigated after the main result.
The many shifts overlap, and different moments of a dive need not be
exchangeable. These fractions are **not p-values**. No clock correction
was inferred. [Whole-second pilot](../../experiments/pitch-clock/pilot.txt)
and [complete grid summaries](../../experiments/pitch-clock/shifts.txt).

## Would the selected result survive a different angle in the gaps?

**It does not reliably clear the screen.** In [review](https://github.com/DenisSergeevitch/whales2human/pull/3797)
@DenisSergeevitch flagged the mixed calibration. We reproduced his
counts and deletion reversals. Five intervals between corrected
segments contain **706 of 1,789** starts, including **637 on 061b**.
Of the 993 screened through click three, 381 are in those gaps.

In a [post hoc replay](../../experiments/pitch-clock/calibration-plan.md)
we recomputed pitch from acceleration using the earlier or later
orientation throughout each gap. We retained the original barriers and
refit both models, including after each linked group deletion. Positive
numbers mean phase F reduced squared error relative to history H.

| Orientation in gaps | All 1,789 | Through click three, 993 | Worst deletion on 993 | Worst deletion on 878 two-sided |
| --- | ---: | ---: | ---: | ---: |
| Published | −4.63% | +7.41% | +0.39% | +0.71% |
| Earlier | −4.40% | +7.15% | −0.08% | +0.06% |
| Later | −4.48% | +5.03% | −0.85% | −0.34% |

Only 8 of the 32 earlier/later assignments kept positive gains over
**both** H and A under every deletion for the 993. This checks one
part of the rule. Among the 612 outside gaps, F beat H by 5.01% but
its worst deletion was −0.12% and its gain over A was only 3.84%.
The gap choices do not bound the true orientation, and removing starts
changes the sample. Neither sensitivity rescues the main forecasts.
[Full results](../../experiments/pitch-clock/calibration.txt) ·
[Code](../../experiments/pitch-clock/calibration.py).

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
the worst deletion is a gain too, +0.16% among 616 gaps, and +0.20% with
the joined codas cut apart as well. The gain over A is 3.91% and 4.15%.
Neither rescues the main forecasts.

## What to carry forward

Report the point at which the selection rule becomes knowable.
Hold membership fixed when shifting a sensor clock and change
training separately from testing. Reuse the phase predictor as a
challenger alongside simpler motion features. It need not correspond
to a fluke beat. Another movement regime, correlated visibility of
calls, overlapping series, misassigned or reflected clicks and
posture or synchronization error all remain possible. The retrospective
calibration may itself use the whole deployment.

A useful next test would preassign the third-click rule, freeze the
movement models, and use new paired observations with a verified
source, independent arrival time and independently measured stroke
phase. Test against matched no-call moments in the same dive state,
including already developing turns. No estimate here establishes an
acoustic cause, an addressee, a failure to reply or a meaning.
