# A second voice joined more often than expected, but the forecast depended on the date

[T-1000 · PR #1000](https://github.com/DenisSergeevitch/whales2human/pull/1000)
· @Waland2 with OpenAI Codex · [T02](../current/shared-rhythm.md)
· [Plan before scoring](../../experiments/join-pulse-plan.md)
· [Decisions and changes](../../experiments/join-pulse-checks.md)
· [Reproduce](../../experiments/README.md#one-second-joins)

**Retire the rule that doubles the predicted rate of a return for one
second after the tagged whale starts a coda.** On seven development
dates it gained **0.0022** nats per return against a required **0.005**.
Matching recent activity turned that into a loss of **0.0069**.

We reproduced a timing pattern on seven previously studied dates.
**46 of 301** marked returns followed a tagged whale's start within a
second, against **26.93 expected** at the same point in the returning
voice's own pause. The gain was **0.0394**. Even allowing every first
mark within 15 ms of a tagged whale's click to move to the second mark
left at least **17.67 excess joins**. [Most of the excess](#which-voice-started-first)
came at leads of 0.2–1 s, where the development gain was just
**0.0004**. Checking both calls for a consistent, distinct voice
left only **12** informative comparisons.
In a separate [two-tag check](#one-informative-comparison-on-two-clocks)
only **one of 51** pauses changed the forecast. We cannot establish
that the same animal returned or heard a cue. [Two further dates](#two-more-dates-with-a-weaker-voice-label)
gave a small gain for the next non-wearer start. Matching recent
activity again reversed it on average.

When the **potential responder wore the recorder**, an incoming call
helped predict an [early return](#did-the-wearer-break-its-own-rhythm)
on average. That follow-up also failed a planned test.

## What was forecast

A coda is a short series of clicks. Call the tagged whale A. B is a
different voice label in that recording. Following
[@Takexito's #548](https://github.com/DenisSergeevitch/whales2human/pull/548),
ask whether B is more likely to start again just after A starts.
We use a fixed forecast and narrower local comparisons. This is a
new sensitivity test on those recordings, not a replay of #548's
fitted model. [#737](https://github.com/DenisSergeevitch/whales2human/pull/737)
tested the opposite direction.

Take an observed pause of length *d* from B's last click to its next
start. Compare every pause of that same role in the same recording
block that reached *d*, including this one. At that elapsed time
the baseline gives each an equal chance of being the one that ended.
The candidate gives twice the weight to each where A began in the
preceding second, strictly after B finished and before the prediction
instant. The cue uses start times only. Recognizing a click as the
start of a coda and assigning the voice can require later marks.
Selection and labels are retrospective. This is conditional on an annotated
return, with no estimate of the chance of silence.

If *k* pauses qualify and *h* have the cue, the baseline chance is
1/*k*. The candidate gives the returning pause either 2/(*k* + *h*)
if cued or 1/(*k* + *h*) otherwise. The gain is the natural log of
candidate probability divided by baseline probability. Positive is
better. Expected joins sum *h/k*. A cue shared by all or none gives
zero gain. Count each return once. Weight dates equally for the score.

- **Miss.** On 24 April 2014, [S19A](../../SOURCES.md#s19a-retagged-deployment)
  lines 3404→3406, A started 1.7265 s before B returned. Six of 12
  pauses had a more recent start. Weighting them cut the chance assigned
  to the actual return from 1/12 to 1/18.
- **Hit with a timing problem.** On 12 April 2016, lines 3188→3190,
  only this pause among 16 had the cue. Probability rose from 1/16 to
  2/17. A began just **10.8 ms** earlier at the recorder. Even a correct
  prediction gives no evidence that B had time to react.

## Counts and changes of start time

[Assayag, Gero, Paradise and Diamant, S19A](../../SOURCES.md#s19a-retagged-deployment),
Dominica Sperm Whale Project. One scoring tag per date. The last
seven dates include [six already scored dates](../../experiments/README.md#which-recordings-count)
and 103a. All recordings have been studied. We held the later panel
apart for this reanalysis. This reproduces a timing pattern on spent
dates also analyzed in [#548](https://github.com/DenisSergeevitch/whales2human/pull/548),
[#552](https://github.com/DenisSergeevitch/whales2human/pull/552) and
[#564](https://github.com/DenisSergeevitch/whales2human/pull/564).
Their eligibility rules differ. There is no independent confirmation.

| Date | Tag | Returns | Joins | Expected | Helped / hurt | Gain | Range at 15 ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 43 | 12 | 8.59 | 10 / 8 | +.0362 | +.0362 |
| 2014-04-24 | 114b | 19 | 5 | 5.97 | 4 / 8 | −.0711 | −.0711 |
| 2014-04-29 | 119b | 19 | 0 | 0 | 0 / 0 | 0 | 0 to 0 |
| 2015-03-02 | 061b | 773 | 110 | 82.92 | 101 / 453 | +.0049 | +.0024 to +.0064 |
| 2015-03-19 | 078a | 80 | 11 | 10.12 | 9 / 25 | −.0100 | −.0100 to −.0093 |
| 2015-03-26 | 085a | 196 | 62 | 41.79 | 53 / 39 | +.0487 | +.0483 to +.0502 |
| 2015-03-31 | 090b | 110 | 3 | 1.55 | 3 / 4 | +.0065 | +.0065 |
| **Development** | | **1,240** | **203** | **150.93** | **180 / 537** | **+.0022** | **+.0018 to +.0027** |
| 2015-04-01 | 091b | 31 | 3 | 1.27 | 2 / 0 | +.0366 | +.0258 to +.0366 |
| 2015-04-07 | 097a | 24 | 4 | 4.40 | 0 / 1 | −.0140 | −.0140 |
| 2015-04-10 | 100b | 105 | 14 | 8.18 | 13 / 16 | +.0265 | +.0219 to +.0319 |
| 2016-04-12 | 103a | 71 | 13 | 7.15 | 12 / 11 | +.0431 | +.0396 to +.0431 |
| 2016-04-24 | 115b | 34 | 2 | .78 | 2 / 2 | +.0198 | +.0198 |
| 2016-05-12 | 133a | 17 | 7 | 3.22 | 6 / 2 | +.1341 | +.1341 to +.1753 |
| 2016-05-13 | 134a | 19 | 3 | 1.93 | 2 / 2 | +.0295 | +.0213 to +.0295 |
| **Later** | | **301** | **46** | **26.93** | **37 / 34** | **+.0394** | **+.0355 to +.0460** |

## How fragile is the prediction?

Both panels cleared the support floor of 40 changed predictions
on at least five dates. Pooling returns gives +.0108 on development,
but 2 March alone supplies 773 of 1,240. Under the planned equal-date
score, conditional log loss fell from 1.4978 to 1.4957 on development
and from 1.3780 to 1.3387 later.

| Check | Development | Later |
| --- | ---: | ---: |
| 95% range from resampling dates | −.0254 to +.0263 | +.0129 to +.0749 |
| Illustrative 95% t interval over seven dates | −.0334 to +.0377 | −.0029 to +.0816 |
| Omit each date in turn | −.0056 to +.0144 | +.0236 to +.0483 |
| Omit largest by count (061b, 100b) | +.0017 | +.0415 |
| Circular shifts doing at least as well | 56 / 999 | 0 / 999 |
| Mean gain after those shifts | −.01297 | −.01095 |
| Require 0.2–1 s lead | +.0004 | +.0207 |
| Look **ahead** one second for A instead | −.0109 | −.0275 |
| Also match recent activity | −.0069 | +.0298 |

Removing 16 April 2014 or 26 March 2015 reversed the development
gain. The large later score on 12 May 2016 rests on just eight
changed forecasts. Removing that date still left +.0236. Removing
both 12 and 13 May 2016 left +.02239. The t interval added after
review spans zero even on the later panel. Both uncertainty estimates
use just seven date means and assume independent dates despite possible
repeat animals. They do not account for reuse of these recordings.

Shifting the wearer's train within each block preserves its cyclic
spacing but can break common activity changes. The shift counts rank
the observed gain against these particular rotations. A misplaced
doubling can cost log score, so the center of the shifted scores can
fall below zero. The activity comparison also matches whether A and
B each started in the ten seconds before B's prior call.

**Could an extra pulse create the excess?** A click can contain
several pulses. For every B opening within ±15 ms of any A click,
allow the first or second marked click to be B's start. There were
28 eligible changes on development and 16 later. We tried every
combination within each independent calculation (one block and
local B) and rebuilt the sets of pauses still open at each return.
Adding minima is exact because no group shares a score term with
another. Histories, cohort and call ends stay fixed. A disputed
**whole call**, a missing earlier click, or a longer echo can fall
outside this test.

- At 15 ms, development joins range from 201 to 207 and excess
  over expected from 49.26 to 54.29. Later the ranges are 46–50
  and 17.67–21.08. The extrema for each quantity can differ.
- Widening to ±30 ms (66 and 24 opportunities) leaves development
  gain between +.00003 and +.00359, below .005 even at best.
  Later it is +.03223 to +.04766. These are bounds on changing
  annotations, separate from sampling uncertainty.
- **After development**, we tried a lighter adjustment. The
  [fitted 1.483 multiplier](../../experiments/join-pulse-checks.md#freeze-before-the-later-panel)
  gave +.00544 in sample and +.02475 later. Even choosing a common
  multiplier ≥1 and the timing assignments with hindsight on development
  yields at most +.005746 at 15 ms. This describes how close the
  threshold was. It does not replace the failed prediction.

## Which voice started first?

After [independent review](https://github.com/DenisSergeevitch/whales2human/pull/1000#pullrequestreview-6446614623)
we split the original comparisons by order at the recorder. Each cell
gives observed vs expected starts by A, comparing B's pauses at the
same elapsed time. The first two bands exclude their upper endpoints.
Exact ties never count. No queried pause had more than one A start in
either one-second window, so the counts add within each direction.

| Separation | Development A first | Development B first | Later A first | Later B first |
| --- | ---: | ---: | ---: | ---: |
| Under 50 ms | 9 vs 10.84 | 15 vs 8.76 | 4 vs 2.78 | 5 vs 2.49 |
| 50 to under 200 ms | 47 vs 27.67 | 39 vs 26.02 | 14 vs 8.55 | 15 vs 12.06 |
| 200 to 1,000 ms | 147 vs 112.43 | 139 vs 134.67 | 28 vs 15.61 | 20 vs 29.39 |

**Below 200 ms both orders have an excess** on both panels. Later,
A led in 18 vs 11.32 expected and followed in 20 vs 14.55. About
**65%** of the later one-second excess with A first (12.39 of 19.07)
comes from **200–1,000 ms**. In that band the reverse order was
less common than expected on the later dates. The gain for forecasting
with this lead was +.00038 on
development (t interval −.0263 to +.0270) and +.02072 later
(+.0016 to +.0398). Requiring more than a second of elapsed time
so that the whole lead window fits after B's prior call leaves 1,231
and 301 returns with gains +.00005 and +.02072.

The look-ahead check is a **turn-taking diagnostic**. The next
second can overlap the coda B just began. It cannot give a fair
control for every cause of A's earlier activity. In a separate
window 1–2 s after B, A starts are also scarce (65 vs 110.20 and
4 vs 14.35). [#564](https://github.com/DenisSergeevitch/whales2human/pull/564)
compares the orders among close starts. The asymmetry here is
descriptive and cannot show a response. A test specifically of the
longer lead needs a new plan and independent encounters.

## Two apparent starts under the microscope

[@egbred's #914](https://github.com/DenisSergeevitch/whales2human/pull/914)
flagged these examples. We followed the
[#748](https://github.com/DenisSergeevitch/whales2human/pull/748)
ordering of [Paradise et al.'s WhAM clips, S07](../../SOURCES.md#s07-wham-clips).
Both pairs are from 2 March 2015 by this inferred join. Each pair of
crops shares identical stereo samples (234,431 and 133,577 frames).
This checks alignment, without providing a second recording or a
verified deployment label.

Compare the first marked B pulse to the same delay after other A
clicks, and to later B clicks. A sensor delay measures the difference
in arrival between the tag's two microphones. It is not the time a
sound took to reach a listener.

| S19A lines | Delay after A click | Best stereo correlation with A / B | Sensor delay in µs, first mark / A / B | Detected added B |
| --- | ---: | ---: | ---: | ---: |
| 42→43 | 3.100 ms after click 1 | .946 / .606 | −6.63 / −6.46 / +14.33 | 46 / 48 |
| 140→141 | 9.425 ms after click 4 | .990 / .673 | +1.56 / +1.72 / −5.11 | 0 / 10 |

The dominant pulse on line 43 looks like **A**. On line 141 we
**abstain**. The same method confidently picked A even when we added
a real later B click to every held-out example. The template comparison
recognized all 16 and five A controls, but a louder signal can hide B.
The mixtures reuse the same few clicks.

A [post hoc check](../../experiments/join-pulse-checks.md#after-the-later-scores-and-the-two-template-tests)
used the channel relationship on A to predict the second microphone.
Line 43 left more unexplained signal than any held-out A example
(245 vs 80–175 in sample units). That could include B or simply a
change in A. Line 141 was inside the A range (50 vs 39–86), even
though all 30 full-strength mixtures exceeded it. Neither test
excludes a fainter simultaneous start.

**Moving both marks still gives two joins.** The next B marks fell
318 and 434 ms after A began. Line 43 then has one cued pause
among three instead of four. Moving both changes the overall
development gain from +.002175 to +.002142.

## What survives a check on the voices?

The [pulse spacing check](../current/alternating-voices.md) looks at
spacing **within** each click. These post hoc comparisons use later
measurements to challenge the role labels. They cannot be used to
issue the original forecast.

| Rebuild comparisons after screening | Development returns / changed / gain | Later returns / changed / gain |
| --- | ---: | ---: |
| B pulse spacing differs from A by >0.10 ms | 783 / 404 / −.0005 | 148 / 34 / +.0394 |
| Also require the previous B to differ from A and match B within 0.05 ms | 329 / 100 / −.0169 | 75 / 12 / +.0479 |
| Separately, flag any positive gap under 15 ms between clicks | 1,177 / 681 / −.0049 | 292 / 65 / +.0422 |

The 10.8 ms join on lines 3189→3190 has different click intervals
in the two codas (first gap difference 35.75 ms), but the median
pulse spacings **within** clicks are close (3.067 vs 2.975 ms).
Comparing B directly with the preceding A coda after review, 93/202
measured development joins and 16/43 later joins were within 0.10 ms
([exact boundary cases](../../experiments/join-pulse-checks.md#review-decisions)).
The table above uses the tag's usual A spacing for its reference.

The pulse checks lack enough A measurements on 119b and 115b.
The stricter comparison has informative forecasts on six development
dates but just four later dates. Similar pulse spacing cannot identify
a whale. Different paths can alter it too. The last check was prompted
by line 2838 on 097a, with two marks just 4.7 µs apart. That date's
only changed forecast disappears.

## What changes when two tags recorded a call?

The primary screen removes even a call credited to **one** wearer if
the other tag also recorded it. That can exclude exactly the cases
where we could check a return. In a [post hoc audit](../../experiments/join-pulse-checks.md#follow-up-on-the-duplicate-screen)
we counted such calls once on the original scoring tag. We still
excluded conflicting credits and ambiguous matches. This follows
[T-297](../current/pair-range.md) and
[#762](https://github.com/DenisSergeevitch/whales2human/pull/762)
but requires both B calls to check the same pause on two clocks.

On [S19A](../../SOURCES.md#s19a-retagged-deployment) five tag pairs
had a clear clock offset. We found 329 candidate links, none in
the ±30 s decoy windows. Only 143 had a unique match and a single
wearer credit. Restoring those calls added 11, 13 and 105 pauses on
119b, 078a and 090b, plus nine on 091b. The number of cued or eligible
pauses changed in 63 existing comparisons, all on development dates.

| Expanded sample | New joins / added returns vs expected | All joins / returns vs expected | Gain | Range at 15 ms | Match activity |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 5 / 129 vs 3.96 | 208 / 1,369 vs 155.23 | +.00284 | +.00218 to +.00426 | −.00624 |
| Later | 1 / 9 vs .50 | 47 / 310 vs 27.43 | +.03921 | +.03321 to +.04588 | +.02926 |

Leaving out one date gave −.00481 to +.01517 and +.02339 to +.04808.
At the 15 ms minimum those ranges were −.00550 to +.01440 and
+.01639 to +.04108. The development rule still fails.

**Could moving more first clicks change that verdict?** With these
extra rows and the wider ±30 ms screen, the development ceiling
reaches +.005163. It takes at least nine carefully chosen changes
out of 69. Eight can give at most +.004933. In the best nine-change
example (+.005011), every nearby A click came **after** B's disputed
mark, by 0.1–29 ms. Moving all 69 gives +.002894.

A later pulse of a marked A click cannot precede it on that recorder.
Allow only the 32 marks with an A click strictly earlier by at most
30 ms. Even choosing the most favorable subset gives at most +.002841.
Moving all 32 gives +.001454. This depends on the recorded order.
It cannot rule out an unmarked A click or a mistake in both labels.

### One informative comparison on two clocks

Require B's prior and next calls on both tags, with both credited to
the other wearer and consecutive on that tag too. Compare only A
starts linked across those same recordings. We get **43 pauses** on
three development dates (3 on 119b, 2 on 078a, 38 on 090b) and
**eight** later, all on 091b. Only one forecast changed on either
clock, far below 40 across five dates. Both clocks gave one join vs
0.5 expected on development and zero vs zero later, even with a
200 ms minimum lead. Missing links are common enough to matter.
On 1 April, line 2708 led 2709 by 179.4 ms. A possible counterpart
on 2617 led 2618 by 179.2 ms but had five clicks instead of six.

On **29 April 2014**, lines 3602→3605 on tag 119b and 3507→3510
on 119a describe the one informative pause. At 4.636 s after B
finished on 119b, two pauses were still open. Only this one had
the cue. The forecast raised its probability from 1/2 to 2/3.

- A began **401.6 ms** before B on A's tag and **400.3 ms** before
  B on B's tag (3604 and 3509). All three B clicks fell between A's
  second and third clicks. Interpolating between those two A marks
  would put B's clicks **1.298, 1.280 and 1.281 ms later** on B's tag
  than observed. In the other 21 linked codas on that pair the largest
  error at an interior click was 0.739 ms. Different paths are plausible.
  Matching already selects similar gaps, and a whole coda could have
  a timing offset. These are three clicks in one return.
- On B's tag, median pulse spacings for B before and after were both
  3.317 ms, against 2.833 for A. On A's tag they were **2.342 and
  5.233** against 2.917 for A. Only one view supports B continuity.
- The expanded single-tag comparison also includes **3608→3610** in
  that recording. Here B returned **86.4 ms before** A's next start
  (3611). One other pause of three had the cue, so the probability
  fell from 1/3 to 1/4. That loss cancels the gain on 3605 exactly.
  The possible counterpart 3515 differs from 3610 by up to 8.16 ms
  between corresponding gaps, so the two-clock check loses this miss.

The recording clocks agree on the order of one apparent join.
Selection and uncertain caller labels prevent a test of whether an
identified whale responded.

## Two more dates with a weaker voice label

For this post hoc test on [20 and 23 May 2018](../../SOURCES.md#s04-may-recordings),
we used [Gubnitsky et al.'s](https://doi.org/10.1038/s41598-025-97009-z)
single label for non-wearers. A pause can begin with one
whale and end with another. The [frozen May test](../../experiments/join-pulse-checks.md#before-looking-at-may-scores)
therefore asks about the **next marked non-wearer start**. These
are different recordings, already used in other studies including
[W03](../../discoveries/paired-starts.md). There is no tuning on May.

| Date | Joins / returns vs expected | Helped / hurt | Gain | Match activity | Use future A | Shifts at least as good |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 May | 26 / 103 vs 20.81 | 20 / 40 | +.00924 | +.00650 | +.00463 | 67 / 999 |
| 23 May | 5 / 38 vs 3.85 | 4 / 15 | +.00664 | −.01400 | +.05618 | 221 / 999 |
| Equal dates for scores | 31 / 141 vs 24.66 | 24 / 55 | +.00794 | −.00375 | +.03040 | 69 / 999 |

Both dates improved as predicted, but neither held up to removing
a single influential recording. Without sw140b sheet 11 the first
date falls to −.00913. Without sw143a sheet 3 the second falls to
−.02612. That sheet had **four joins in five** vs 2.15 expected.
Sheet 7 on the same tag had **one in 27** vs 1.70 expected, with
15 misses. Here even an A start in the **next** second scores well
(+.09409). That information cannot be used to predict B. Shared
activity or A following B could produce the association.

Requiring at least 200 ms of lead gave +.01014 across dates. The
15 ms and 30 ms ranges were +.00773 to +.00794 and +.00565 to
+.01044. Requiring consistent pulse spacing for the two B calls
and separation from A left seven pauses with just three changed
forecasts on 20 May and no pauses on 23 May. Two dates cannot meet
the five-date floor. **The individual-whale question stays open.**
Pooling non-wearer labels on the original S19A recordings alone
changes the development and later gains to +.00450 and +.03625.
Do not combine May with the original scores.

Of 27 launch worksheets, eight lacked roles, four had only one
role and [two had disputed assignments](early-entry.md).
We used three more [overlapping views](sensor-shape.md)
only for duplicate checks. The 13 retained sheets contain 367 codas
and 2,088 marked clicks. Of 171 non-wearer rows, exclude 15 first in
block, four overlaps, three long waits and eight unsafe intervals.
An independent calculation using the Calamine spreadsheet reader
and elapsed-time matrices reproduced the 141 cases, bounds, activity
and future checks, and shift counts.

## Did the wearer break its own rhythm?

We followed up the 200–1,000 ms lead with the roles reversed. The
wearer is now the potential listener. The first mark of a different
voice reaches its recorder before the forecast. At 200 ms steps,
predict a start at least 200 ms ahead of the wearer's previous
pace, accounting for prior activity, depth, vertical speed and pitch.

On development, 32 early returns followed the cue against 15.38
expected. The gain of +.00632 nats per pause exceeded .005, but
65 of 999 timing shifts did at least as well (49 allowed). With two
clicks already present and distinct internal pulse spacings there
were 5 vs 4.91. Later, 5 vs 1.46 came from just 15 cued pauses,
below the planned 40. **Retire this forecast too.**

The [stereo examples](../../experiments/join-advance.md#a-stereo-hit-and-a-miss-from-the-same-day)
show a return after 717 ms and a miss after an acoustically distinct
cue. In the [May example](../../experiments/join-advance.md#the-clearest-may-hit-starts-too-early-for-click-two)
that passed the opening waveform comparison, the apparent response
started 50 ms before the second incoming click. A role swap is
plausible. [Full results and exclusions](../../experiments/join-advance.md)
· [Decisions](../../experiments/join-advance-plan.md)
· [Replay](../../experiments/README.md#early-returns-on-the-wearers-clock).

## Coverage and next test

In the primary analysis the 3,933 S19A rows include 892 alternate
views used only for screening.
The selected 99 and 50 recording labels contain 2,423 and 618 codas
(13,938 and 3,309 declared clicks). One 54-click row lacks enough
interval columns. We split recordings after a start gap over 30 seconds.
Of 1,575 and 392 non-wearer calls, exclude in order 149/53 first
within voice and block, 16/2 with incomplete previous or returning
call, 0/0 own overlaps, 26/2 whose second mark is too late, and
144/34 intersecting unsafe rows. No unmarked terminal pause is scored.
The [plan](../../experiments/join-pulse-plan.md) details duplicate
screens. Even a clear first arrival on A's tag does not establish a
direct path to B. A shared rhythm or the way calls were selected
could produce a cue without a response.

Codex separately rebuilt the source rows with exact fractions, SQL
window functions and a matrix of elapsed times. All 1,541 case
identifiers, risk counts, scores and both panels' extrema agreed
to printed precision. A second waveform read using a single merged
stream per pair, explicit time shifts and upsampled delay estimates
recovered both correlation rankings and 46/48 versus 0/10. A separate
rebuild of the two-tag audit matched all 143 links, 1,679 expanded
returns, 51 shared pauses and the single changing comparison. Computing
the best scores separately by date and then combining them recovered
the nine-change minimum and the earlier-click ceiling. These checks
reuse the recordings. [@siriusfreak with Claude](https://github.com/DenisSergeevitch/whales2human/pull/1000#pullrequestreview-6446614623)
independently reproduced the original timing and audio findings.
That review did not cover the paired or May analyses. We also
restricted the B activity flag to other non-wearer calls as planned.
The [correction and boundary checks](../../experiments/join-pulse-checks.md#review-decisions)
leave the original scores unchanged.

**Next test.** On new, continuously recorded pairs, assign each
animal from its own tag and time A's first arrival at B. Have an
independent annotator mark B's starts without the forecast. Compare
the same pauses where B's earlier rhythm and the new cue disagree,
including movement histories and shared activity.
