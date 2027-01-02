# Does a later coda shift a lull in turning later?

[T-931](https://github.com/DenisSergeevitch/whales2human/pull/931)
· @Waland2 with OpenAI Codex · [Plan and decisions](../../experiments/lull-timing/plan.md)
· [Reproduce](../../experiments/README.md#timing-a-lull-in-turning)

**We could not reliably pick the quieter second from when another
voice started.** On six later dates, knowing the timing helped in 62
of 128 forecasts. It met our numerical target when each date got one
vote. But one of those dates had just one call. Leaving it out turned
a gain into a loss. The primary test is **inconclusive** under the
[original rule](https://github.com/Waland2/whales2human/blob/da065c13c6db32d4c5afd054d0eddb0aafb20231/experiments/lull-timing/plan.md).
The separate prediction of a lull centered on the call **failed**.
In a [follow-up](#does-any-clock-setting-pass), we moved the clock
through its entire cycle. Timing made later forecasts worse on average,
even when we kept exactly the same calls.

## What the tag could tell us

[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
reported less turning two to four seconds after another voice started
a coda, a short group of clicks. There was a dip beforehand too.
Perhaps both animals were already in a quiet stretch. If the sound
times a brief lull, shifting its start by a second should help us
locate that lull within the next three seconds.

We used [Assayag et al.'s retagged Dominica calls, S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs et al.'s movement tags, S06 v2](../../SOURCES.md#s06-depth-and-posture).
Imagine looking at the tag every two seconds. At the decision time,
call it **zero**, we know a coda began between 2.5 and 0.5 seconds
ago. How much will the wearer rotate from 0 to 1 s, compared with
2 to 3 s? We use the three-dimensional angle between the two endpoint
postures, including roll.

| Start of the other voice | Example of a lull 2–4 s after onset | Predicted quieter window |
| --- | --- | --- |
| Early, e.g. −2 s | 0 to 2 s | 0 to 1 s |
| Late, e.g. −1 s | 1 to 3 s | 2 to 3 s |

Both forecasts see the first two click gaps and know there was a
start. They also see recent marked activity, depth, pitch, changes
in depth and six one-second turns through zero. Only the second
gets the early/late distinction. It adds five percentage points
to the probability of the first window being quieter for an early
start and subtracts five for a late one. We score squared probability
error (Brier loss). Lower is better. A positive saving favors timing.

## A gain that depends on one call

| Panel | Calls | Motion only | History including gaps | Add timing | Saving, 95% date interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 278 | .277527 | .296417 | .291752 | +.004665 [−.008392, +.019141] |
| Later | 128 | .227909 | .236525 | .234326 | +.002199 [−.007519, +.015358] |

Both savings exceed .002. Neither beats motion alone. A constant
50% forecast scores .25 and beats both development fits. With
each call weighted equally instead, timing costs .001360 and
.003232. The intervals resample whole dates 20,000 times with
forecasts fixed. Dates can share animals. Six scored dates per panel
give little precision. All recordings have been studied before.

| Recording date | Tag | Early + late | Timing helped | History | Add timing | Saving |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 4 + 10 | 9 | .312093 | .290678 | +.021415 |
| 2014-04-24 | 114b | 0 + 0 | — | — | — | — |
| 2014-04-29 | 119a | 5 + 4 | 4 | .279442 | .290752 | −.011310 |
| 2015-03-02 | 061b | 84 + 69 | 80 | .313134 | .315467 | −.002333 |
| 2015-03-19 | 078a | 6 + 4 | 8 | .335640 | .302864 | +.032775 |
| 2015-03-26 | 085a | 28 + 16 | 19 | .276690 | .290615 | −.013925 |
| 2015-03-31 | 090a | 30 + 18 | 27 | .261505 | .260137 | +.001368 |
| **Development** | | **157 + 121** | **147** | | | |
| 2015-04-07 | 097a | 16 + 11 | 12 | .227197 | .235892 | −.008694 |
| 2015-04-10 | 100b | 21 + 21 | 22 | .274744 | .273676 | +.001068 |
| 2016-04-12 | 103a | 1 + 0 | 1 | .124274 | .091522 | +.032753 |
| 2016-04-24 | 115b | 9 + 17 | 11 | .286670 | .294917 | −.008246 |
| 2016-05-12 | 133a | 6 + 11 | 10 | .249639 | .243050 | +.006588 |
| 2016-05-13 | 134a | 9 + 6 | 6 | .256625 | .266900 | −.010275 |
| **Later** | | **62 + 66** | **62** | | | |

Each forecast helped or hurt. There were no ties. Deleting the
largest date in each panel (061b, 100b) leaves savings of .006065
and .002425. But dropping **ten** cases on 078a gives −.000957 in
development. Dropping **one** on 103a gives −.003912 later.

- [S19A](../../SOURCES.md#s19a-retagged-deployment) line **3115**
  (header is line 1) gets one sixth of the later score. At tag second
  3598 this early start correctly favored the first window, 5.45°
  versus 6.00°. The forecast rose from .6475 to .6975. The order
  survives moving the measurement one sample either way. Another
  mark, line 3114, started 2.27 s before this one. Among all 128
  single removals, only removing 3115 makes the saving nonpositive.
  Fifty removals put it below .002.
- On **2829** at second 488 on 097a, an early start favored the
  first window too. The wearer rotated **more** then, 4.69° versus
  3.39°. On **2921** a late start pointed to the second window.
  Again that was the larger turn, 18.77° versus 12.03°.

## Did the timing inside the recording matter?

Move the early/late sequence around a circle within each recording
excerpt (REC), keeping the movement, history predictions and number
of each kind of start fixed. This changes which move gets which
warning while preserving runs up to the wrap. Of 999 independent
draws of these shifts, **219** did at least as well in development
and **697** later. Only 26 of 37 and 14 of 21 excerpts contained
both timings. The 103a prediction stays right on every shift.

**Changing the step size cannot beat the average shift on the later
panel.** This is a post hoc calculation on the frozen forecasts. The
exact mean saving under shifts was .000642 in development and
**.004025** later, greater than the actual .002199 later. Actual
minus shifted stayed negative after removing any one later date
(−.004055 to −.000022). This comparison gives no population bound.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md) it
no longer stays negative. The omissions give −.00328 to +.00077, and
−.00335 to +.00071 with the joined codas cut apart too, and two of the
six lie above zero. With all dates it is −.00117 and −.00124, so the
average shift still does better.

<details>
<summary>Why the result holds for unequal steps too</summary>

Write e = outcome − history probability. An adjustment d saves
2de − d². For early starts take d = a, for late d = −b, with
0 ≤ a,b ≤ .10 so probabilities stay valid. Within a REC rotation,
the sum of d² stays fixed. The difference from the mean rotated
saving therefore equals twice (a + b) times the mean of
(early indicator − REC early fraction) × e. Average by date.
Every nonzero choice scales the observed difference from the
.05/.05 rule by (a + b)/.10. Its sign cannot change.

On the five later dates containing **both** timings, history scored
.258975 and timing .262887 on 127 calls. Even if told the answers,
the best common step in [0,.10] is zero. Allow separate steps.
The early and late signed residual means are +.015050 and −.040865
with weights .478338 and .521662. Maximizing 2dm − d² for each
nonnegative step gives a saving of at most **.000109** after
rounding up. This bound concerns two constant steps on this fixed
baseline. A different model or more precise timing could behave
differently. [Calculation](../../experiments/lull-timing/audit.py).

</details>

## Move the clock, then take it away

We planned a check on odd seconds too. The saving reversed in
development (−.005780 on 271 calls). It stayed positive later
(+.005488 on 127). Post hoc, even **the same 238 development
calls** on both schedules changed from +.004435 to −.006995.
On 123 common later calls the corresponding gains were .002832
and .005676. Moving the clock changes the movement windows too.

[After development and before the later test](https://github.com/Waland2/whales2human/commit/fecf12d),
we also placed the windows directly around each onset. Take the
first qualifying opening and wait at least four seconds for another.
For a lull at 2–4 s, expect less rotation at 2–3 than 4–5 s and at
3–4 than 1–2 s. Each comparison is worth half a point. A steady
rise or fall gives .5. Reflect the windows about the onset to see
whether the same pattern was already there. These cases overlap
the main analysis.

| Panel | Calls | After | Before | Difference, 95% date interval |
| --- | ---: | ---: | ---: | ---: |
| Development | 294 | .534 | .474 | +.059 [−.015, +.139] |
| Later | 126 | .529 | .594 | −.065 [−.181, +.047] |

Both missed .55. Later, the score was **higher before the call**
under every date deletion. Adding up all rotations along the path
instead of comparing endpoints gave .541 vs .460 and .536 vs .539.
Neither reached .55. The failure concerns the timing of a local
minimum. It leaves open a longer quiet stretch around a call.

## Does any clock setting pass?

**On the later dates timing helped at both whole-second settings**
(.002199 saved at even seconds and .005488 at odd seconds).
Across the full cycle it helped 51.9% of the time, but its misses
cost more than its hits saved. Timing **cost .004861 on average**.
No setting passed all the
[original tests](../../experiments/lull-timing/plan.md#fixed-comparison).

We [planned this check after seeing both panels](https://github.com/Waland2/whales2human/blob/6400ff226af2a91cbc9a76275b95b9fce2d9d492/experiments/lull-timing/plan.md#can-the-choice-of-clock-explain-the-gain).
We moved the decision times together on every tag, keeping calls
and sensors aligned. Each time we rebuilt the sample and fit the
same models on development dates. Give each offset weight according
to how much of the cycle it represents. Check exact ties separately.

| Panel | Calls per setting | History | Add timing | Mean saving, 95% date interval |
| --- | ---: | ---: | ---: | ---: |
| Development | 263–287 | .266497 | .264328 | +.002169 [−.002823, +.006741] |
| Later | 125–131 | .260551 | .265412 | −.004861 [−.009490, −.000356] |

Adding timing to **motion alone** saved .001826 in development and
cost .004412 later. The later loss against history persisted without
any one date (.003063 to .006490). The intervals resample the six
date means in each panel with fits fixed. The same calls recur at
many offsets. The extra computations add no encounters.

**How often could the rule look good?** Timing saved at least .002
on both panels over 21.52% of the cycle. Requiring it to beat motion
and a 50% forecast cut that to 5.04%. Also requiring positive savings
after every date deletion left only 16.1 milliseconds out of two
seconds. No setting passed the later rotation test or had a positive
lower endpoint in the later date bootstrap. The highest such
endpoint was −.003443.

**One call still mattered.** Line 3115 was the only scored call on
103a at every offset. Of 7,759 equal intervals where the later saving
reached .002, only 62 still reached it without that date. Even
when this call helps, a within-recording shift cannot take away
its credit.

<details>
<summary>Why a different clock or step size cannot pass the shift test</summary>

At **every** offset at least **16.17%** of all joint rotations of
the later excerpts beat the observed timing. The cutoff was 5%.
We can show this without choosing a random seed. For each excerpt
we calculated how much each possible shift improves on the actual
timing and rounded that contribution **down** to the nearest .00001
of Brier saving. We counted combinations with a strictly positive
sum. Rounding can only hide wins. The [code](../../experiments/lull-timing/origins.py)
keeps counts for each possible sum, so it can combine billions of
shifts without storing them all.

At the weakest bound, offset .59235 s, a [separate calculation](../../experiments/lull-timing/check.py)
using unrounded losses counted 161,402,927,598 better shifts out of
967,620,654,000 (16.68%). The original random check never went below
167 of 999.

The [step-size argument](#did-the-timing-inside-the-recording-matter)
applies to each shift separately. Any nonzero pair of constant steps
in the planned directions up to .10 preserves the ranking. With two
zero steps everything ties. Even choosing the steps with the answers
in hand could meet the loss target and beat both simple controls on
both panels for only 7.96% of the cycle. No such choice passed this
shift check. This is specific to these forecasts and a common grid origin.
Rotating labels may disrupt changes in behavior within an excerpt.

</details>

**What if the calls stay the same?** Changing the grid changes which
calls qualify. We also scored only the 189 development and 110 later
calls that qualified everywhere, keeping the original fits. Every
such call gets exactly one second as early and one as late. The
timing vote picked the quieter second 56.6% of the time in development
and **48.9% later**. On the two windows six seconds *earlier*, it
scored 44.9% and **50.8%**. Average savings were +.002911 and
−.005312, still −.005102 later without 103a. This retrospective
subset uses future eligibility and cannot guide live predictions.

## What could fool this test?

- **Prior movement.** The main timing vote picked the quieter of two
  earlier windows in 136/278 and 68/128 cases. Among wearers whose
  rotation had not slowed in the second ending three seconds before
  issue compared with the preceding second, timing saved .010809
  on 133 development calls and cost .003556 on 65 later calls.
  Without a wearer start marked from the bin opening through issue,
  savings were .000281 and .002207.
- **Attribution.** We require a nonwearer credit on the wearer's tag.
  In a separate four-gap [two-tag check](../../experiments/lull-timing/plan.md#implementation-choices-before-joining-sensors-to-calls),
  14 development forecasts had a matching call credited to the
  other wearer, 13 on 090a. Timing helped 10/14. Another 24 links
  had two nonwearer labels. The other 240 and **all 128 later cases**
  lacked a supported link. Across all roles the audit also found
  37 double wearer credits on 119 and eight on 090. See
  [T-21](role-one.md) and [T-297](../current/pair-range.md).
  A match can be an echo or a chance alignment. Neither source
  identity, direct arrival at the animal nor hearing is established.
- **Measurement.** We used the [orientation convention](../../SOURCES.md#s90m-orientation-methods)
  checked in [#453](https://github.com/DenisSergeevitch/whales2human/pull/453).
  Reconstructing acceleration and magnetic field directions favored
  the planned pitch sign on all 13 tags. This is an internal check.
  Tag motion, smoothing and the animal's own acceleration can alter
  estimated posture. No raw audio or independent clock calibration.
- **Sensitivity.** Artificially cutting the predicted quieter angle
  by 30% every time flipped 61 and 34 votes. Holding predictions
  fixed, the savings became .024796 and .025558. This strong,
  universal change is visible. It says little about rare responses.

The open [listener question](../current/dive-intention.md) needs new
paired deployments with verified arrivals and enough starts in
**both** halves on each date. Freeze the two windows before looking
at movement. Compare nearby starts from the same localized caller
when the recipient's previous rotation and both whales' dive phases
are alike. Record angular velocity independently to check that a
small net angle really means the whale turned less.
