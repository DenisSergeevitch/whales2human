# Does a feeding buzz predict another whale staying at that depth?

T-481 · [#481](https://github.com/DenisSergeevitch/whales2human/pull/481)
· @storozhukkk with OpenAI Codex · exploratory, **inconclusive**

The raw numbers looked promising. In four Norwegian tag pairs, the
second whale was still near the first whale's depth at both checks
in **93 of 173** forecasts after a marked buzz start (54%), against
**63 of 186** without one (34%). But once we used both whales'
recent movements and activity, giving the buzz extra weight made the
average forecast a little worse. It also hurt on all three earlier
deployments. Only two groups in each test had enough examples to
meet the [planned minimum](../../experiments/layer-stay-plan.md).
When we added a third whale from one of those dates, [three overlapping
forecasts](#one-ascent-three-forecasts) accounted for 94.5% of the net
gain on 255b/d. With equal weight per episode, the buzz adjustment
increased average loss on both extra pairs.

## What was predictable?

A buzz is a rapid series of feeding clicks. If it marks a prey patch
worth staying in, a whale already at a similar depth might stay there.
Both whales might also be following prey or going through similar dive
phases independently. [T01](dive-intention.md) asks about movement
beyond that already underway. [#100](../failed/buzz-depth.md) predicted
depth and [#347](https://github.com/DenisSergeevitch/whales2human/pull/347)
tested turning back. Here the second whale starts **inside** the band.

At a minute boundary on B, freeze a reference depth. Average the two
edge depths of A's most recent minute that ended at least 60 seconds
earlier. Both this average and B's present depth must be at least
100 m, and within 75 m of each other. A stay means B is within 75 m
of that fixed average one and two minutes later. B can leave and
return between checks. This is a depth proxy for the whole minute.
We cannot locate the exact buzz or measure horizontal separation.

Use five completed minutes per tag. Predict the stay from depth, depth
changes, strokes, relative position, lag, a straight projection of B,
B's recent buzzes and A's four earlier buzz flags. Estimate the chance
of a new buzz start in A's final minute from the same inputs. Add
log(1.5) × (observed flag − expected probability) to the forecast log
odds. This raises the forecast after a start and lowers it after an
explicit zero. The zero allows ongoing clicks. B's history extends
past the cue, so an immediate response may already be in the baseline.

## One score per deployment

[Wensveen et al., S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
supplied the 2019 tag minutes. Fit on three experiments and hold out the
fourth, keeping both directions and overnight records together. After
this test, we recorded a [separate plan](https://github.com/storozhukkk/whales2human/commit/22a0dbd6c2fac131fd265221c3ef2cee41ef8ced)
and [froze the transfer code](https://github.com/storozhukkk/whales2human/commit/5cef9be0a962f2c73c2c782e8ad5270d695e826b).
We fitted on all 2019 cases and applied the same rule to
[Isojunno and colleagues, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
without refitting. All encounters have appeared in other analyses.
These are dates of scored minutes on the archive clocks.

| Deployment and tags | No start, stays / trials | Start, stays / trials | History loss | With buzz | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 · Aug 29–30 2019 · 241a/b | 47/106 | 75/120 | .749759 | .741604 | +.008154 |
| 3 · Sep 2–3 · 244a/245a | 8/24 | 0/2 | .449711 | .468089 | −.018378 |
| 8 · Sep 12 · 255b/c | 0/15 | 2/8 | .415995 | .406190 | +.009805 |
| 9 · Sep 16 · 259a/b | 8/41 | 16/43 | .452633 | .464217 | −.011584 |
| **2019 equal groups** | **63/186** | **93/173** | **.517024** | **.520025** | **−.003001** |
| 199 · Jul 18–19 2005 · 199a/b/c | 68/89 | 11/13 | .527280 | .531917 | −.004638 |
| 182 · Jul 1 2017 · 182a/b | 27/35 | 6/11 | .695791 | .710537 | −.014746 |
| 186 · Jul 5–6 2017 · 186a/b | 3/15 | 0/3 | .319297 | .340748 | −.021451 |
| **Earlier equal groups** | **98/139** | **17/27** | **.514122** | **.527734** | **−.013612** |

Loss is the mean negative natural log probability of what happened.
Lower is better. Counts are unweighted. The plan required at least
eight starts, eight zeros, eight stays and eight misses of the band
in each of at least three groups. Group 3 had two starts, group 8
two stays and group 186 three of each. Each group's forecasts share
animals and often minutes. The 525 forecasts do not give 525 encounters.

**Why keep the group weights?** In a post hoc count giving every minute
equal weight, 2019 loss fell from .637122 to .635402. Group 1 supplied
226/359 forecasts. Removing it from the planned average left a loss
increase of .006719. Omitting each group in turn gave gains from
−.007269 to +.002125, positive only without group 3. Earlier gains
ranged from −.018099 to −.009692. These omissions hold predictions fixed.

**Could a smaller boost work?** For weight k multiplying the centered
flag r, the log loss slope at zero is the equally grouped mean of
(history probability − outcome) × r. It was +.000786 in 2019 and
+.027826 earlier. Each row's second derivative is r² times the
updated probability times its complement. Thus **no positive common
weight improves either average** on these fixed forecasts. This covers
the two-sided adjustment only. Splitting the gain afterwards, start
rows contributed −.000611 and zeros −.002390 in 2019. Earlier, start
rows contributed +.000238 and zeros −.013850. The earlier loss arose
from lowering probabilities after zeros.

## Try to break the result

| Challenge | 2019 cases and gain | Earlier cases and gain |
| --- | ---: | ---: |
| Exclude B already inside at both pre-cue samples | 247 · −.000157 | 63 · −.003606 |
| Earliest nonoverlapping two-minute outcomes per B | 219 · −.003439 | 102 · −.004301 |
| Reflect the center about B's current depth | 359 · +.003408 | 166 · −.002378 |
| Shift A's clock −20 s | 359 · −.006164 | 167 · −.013849 |
| Shift A's clock +20 s | 361 · +.002036 | 170 · −.008190 |

The pre-cue samples are the last two B boundaries at or before A's
minute started. Reflection puts the band equally far the other way,
keeping the same rows even if that center is shallower than 100 m.
The bands can overlap. The decoy gained more in 2019. Clock shifts
perturb the caller in each direction separately and can select a
different minute. They do not estimate a physical clock correction.
Rebuild the models for these last three checks. Neither the sign nor
the location of a small 2019 gain is reliable.

Circularly rotate the centered flags within recipient and archive
hour, keeping eligible order. **415/999** rotations did at least as
well in 2019 and **874/999** earlier. Central 95% ranges of shifted
gains were [−.008450, +.001565] and [−.016689, −.002350]. These are
timing controls, not population intervals. Gaps compress time and
only 317/359 and 98/166 rows fell in hours with both flags.

### Individual forecasts after a buzz

R row names locate the cue minute and B's forecast boundary. Positive
offsets mean deeper than the fixed center.

| A row → B row | Stay probability | B offsets at 1 and 2 min | Outcome |
| --- | ---: | ---: | --- |
| 241a 27862 → 241b 29202 | .496 → .528 | +52.7, +43.5 m | Both inside |
| 241a 28335 → 241b 29675 | .739 → .792 | −12.0, −111.9 m | Outside at two minutes |
| 259a 43661 → 259b 43964 | .316 → .385 | −122.4, −241.2 m | Outside at both checks |
| 182b 21737 → 182a 20511 | .516 → .601 | +97.5, +101.1 m | Outside at both checks |

## Coverage and credit

| First exclusion in order | 2019 | Earlier |
| --- | ---: | ---: |
| Starting B minutes | 8,774 | 6,895 |
| B history or mask | 1,796 | 2,505 |
| A clock, history or mask | 3,052 | 1,089 |
| Shallow | 1,908 | 2,433 |
| Outside band | 1,653 | 702 |
| B follow-up outside mask or missing | 6 | 0 |
| **Scored** | **359** | **166** |

Use the teams' tag assignments and wearer annotations independent
of synchrony. Exclude the [double deployments](../failed/two-tags.md).
Use both directions for pairs. In the [2005 trio](../../SOURCES.md#s95t-norway-deployment-clocks)
use 199a → b → c → a as in [#179](../failed/repeated-buzz.md), one
caller per recipient. A common clock shift cancels within the trio.
Use recording clocks throughout, including the [2017 pairs](../../SOURCES.md#s101t-paired-tag-times).
The 2019 baseline mask admits some post-exposure periods. Earlier
minutes require Session = Baseline. The cue bins ended 66.2–113.8 s
and 67–117 s before prediction respectively. The summaries cannot
resolve individual clicks, echoes, competing callers or direct arrivals.
We cannot establish that B heard A.

Codex chose the test and implemented it. A second implementation
starting at A matched all 525 cases and outcomes on the same recordings.
[Commands, versions and all misses](../../experiments/README.md#staying-near-a-feeding-depth).
The next test needs new pairs with measured arrivals, prey depth and
continuous tracks. Compare similar approaches to the same prey layer
with and without received buzzes before B has settled.

## Two more pairs on the same date

On 12 September 2019 a third whale, 255d, carried a tag alongside
255b and 255c. The [3S field report](../../SOURCES.md#s164f-double-deployments)
lists three animals with four tags in CEE09. The focal whale carried
both 255a and b. The Figure 3.12 caption repeats c, but its map and
the deployment table distinguish c and d. We excluded 254a, which
overlapped in time but belonged to a different experiment. See also
[#333](https://github.com/DenisSergeevitch/whales2human/pull/333)
and [#401](https://github.com/DenisSergeevitch/whales2human/pull/401).

[Wensveen et al., Table 1](../../SOURCES.md#s160w-norway-2019-paired-tags)
report a pressure sensor failure during baseline on 255d. The archive
retains 235 consecutive baseline minutes with all required fields,
09:00–12:54 UTC. We used those boundaries, then repeated the test
without the last 30 or 60 minutes, including any affected follow-up.
The precise onset of the problem is unknown.

[Before scoring](../../experiments/layer-stay-plan.md#additional-tag-on-12-september-2019)
we kept the same forecast and held out all of experiment 8. Only
336 opportunities from experiments 1, 3 and 9 trained the two models.
The two extra pairs share a whale and a date. We report them separately
and leave the original averages unchanged.

| Pair | No start, stays / trials | Start, stays / trials | History loss | With buzz | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 255b/d | 3/10 | 7/19 | .644151 | .634701 | +.009451 |
| 255c/d | 2/8 | 2/8 | .483814 | .500066 | −.016251 |

**Only one direction improved with equal weight per forecast.**
Predicting b from d helped on average
(+.030929 over 19 forecasts). Predicting d from b hurt (−.031359 over
10). Both c → d and d → c lost (−.023950 over 10 and −.003419 over 6).
At 255d row 43284, the start on 255c row 42820 raised the forecast
from .490 to .538. The second sample was 88 m above the center.

| Challenge | b/d cases and gain | c/d cases and gain |
| --- | ---: | ---: |
| Drop 255d's last 30 minutes | 20 · +.009109 | 14 · −.019807 |
| Drop its last 60 minutes | 12 · +.001513 | 13 · −.023800 |
| Drop shared recipient boundaries | 28 · +.009008 | 15 · −.016333 |
| Exclude B already inside at both pre-cue checks | 25 · +.009791 | 14 · −.002427 |
| Nonoverlapping outcomes | 17 · +.003092 | 12 · −.014980 |
| Reflected center | 29 · −.016775 | 16 · −.013366 |
| Every caller −20 s, refit | 22 · −.012124 | 16 · −.023485 |
| Every caller +20 s, refit | 30 · −.004298 | 20 · −.024931 |

Of 999 hourly rotations, 37 matched or beat b/d and 771 matched or
beat c/d. Only 25/29 and 12/16 rows fell in recipient hours with both
flags. Each new pair shared one recipient boundary with b/c and none
with the other new pair. From 1,319 and 752 starting B minutes, the
ordered exclusions were 255 and 54 for B history, 604 and 238 for A
history or timing, 163 and 169 shallow, 268 and 275 outside the band
and zero for follow-up.

**Post hoc checks.** Removing each uninterrupted run of eligible
minutes on one recipient left gains of +.000575 to +.016599 across
12 runs for b/d and −.020606 to −.008843 across 11 for c/d. Three
consecutive stays on b (rows 42006–42008) account for most of the
b/d gain. Without them it fell below the planned .002 target.

Moving only 255d's clock 20 s earlier, in both roles, kept training
fixed and turned the b/d gain into −.020472 on 23 cases. The original
lags of 76.8 and 103.2 s moved outside the 60 to under 120 s window
in opposite directions. **None of the original cue and recipient
row pairs survived.** Moving it 20 s later preserved all 29 and
gave +.011999. For c/d both shifts lost (−.023658 on 20 and −.013638
on 16). These shifts test dependence on bin assignment. There is no
measurement here of clock error or of which buzz reached another whale.

## One ascent, three forecasts

**The ascent was already under way.** On 12 September 2019, 255b rose
from 1,902 m at 12:27:43 to 1,667 m at 12:31:43 UTC, a rise of 235 m
before six consecutive minutes with at least one buzz start each on
255d (12:32–12:38, [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
rows 43471–43476). Both animals had earlier marks. The 255b tag recorded
buzz starts in each minute beginning at 12:28:43 through 12:33:43,
and 255d had starts at 12:29 and 12:30. We can time the climb relative
to this sequence only.

Why three forecasts? At the six corresponding prediction times, b was
208, 124, **54, 17, 51** and 76 m deeper than the respective centers.
Only the three bold offsets passed the 75 m screen. Each forecast came
103.2 s after the marked minute ended. Times below are rounded to seconds.

| Minute on d (row) | Forecast on b (row) | Center | Stay probability | Two later b rows |
| --- | --- | ---: | ---: | --- |
| 12:34 (43473) | 12:36:43 (42006) | 1,301 m | .173 → .201 | 42007, **42008** |
| 12:35 (43474) | 12:37:43 (42007) | 1,269 m | .438 → .462 | **42008**, **42009** |
| 12:36 (43475) | 12:38:43 (42008) | 1,228 m | .496 → .526 | **42009**, 42010 |

The slowdown came later in the climb. In successive minutes ending
at 12:36:43 through 12:40:43, b rose 106.2, 69.4, 6.5, 20.4 and 90.7 m.
The second and third forecasts already included some slowing in b's
history. The six checks used **four distinct depths**. Each forecast
held its own center fixed, but d was also ascending. The last depth
(1,168 m) was inside the third band and outside the first.
The record supports one ascent with a brief slowdown. It cannot
establish three separate reactions, or even that b heard d.

## Equal weight per episode

This [exploratory check](../../experiments/layer-stay-plan.md#episode-weighting-after-inspecting-the-ascent)
followed inspection of b/d. The three gains summed to .259115 nats
out of .274068 **net across both directions**. Removing them left
+.000575 per forecast. Replacing just these three by their mean and
keeping the other 26 at full weight still gave **+.003753**.

Apply one rule to every forecast within each pair. An episode is a
maximal run of eligible minutes on the same recipient. A skipped
minute or a change of recipient starts a new run. Include singletons.
Average each model's log losses within each run, then average those
means equally. No forecasts, training rows or outcomes change.

| Pair | Forecasts → runs | History loss | With buzz | Gain | Gain using first only | Last only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 255b/d | 29 → 12 | .593666 | .603914 | **−.010249** | +.014009 | −.012982 |
| 255c/d | 16 → 11 | .451737 | .467013 | **−.015276** | −.016510 | −.014769 |

**Why did b/d change sign?** Predicting b from d still helped (+.021432),
but its share fell from 19/29 minutes to 6/12 runs. Predicting d from b
lost more (−.041929 over six runs). One costly singleton was d row
43398. A zero on b lowered the probability from .538 to .444 and d
stayed. Dropping that run alone restored a positive gain (+.006156).
Omitting each run in turn gave −.019032 to +.006156 on b/d and
−.020014 to −.004066 on c/d under equal run weights.

The [second implementation](../../experiments/README.md#third-tag-on-12-september-2019)
matched all 45 forecasts and both episode averages. Episodes can share
a dive. Neither weighting gives reliable evidence of a response on
this single reused date. The planned verdict remains **inconclusive**.
Test new paired encounters with measured buzz arrivals, prey depth
and movement before arrival. Specify episode boundaries before scoring.
