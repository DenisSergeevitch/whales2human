# T-1338 · When two tags list the same clicks, the unbroken rhythm suggests whose they are

**On the one pair where it could be checked, the whale named by the rhythm was the one whose tag heard the clicks first in 45 of 45 stretches** (p = .0001), once the clock between the tags was fitted.
With the clock fitted on the earlier half of the day, 22 to 28 of the later 28 agree, depending on the clock. The other way round it is 9 to 17 of 17.
A name means "this tagged whale rather than the other". A third whale's clicks usually get a name too.
The click table S429C sometimes lists one whale's clicks on two tags. That has undermined tests on close pairs, because a dive may seem to begin
with the other whale's clicks ([#1284](https://github.com/DenisSergeevitch/whales2human/pull/1284), [#1328](https://github.com/DenisSergeevitch/whales2human/pull/1328)).

**The cue.** Where a shared stretch ends, the whale that made it goes on clicking at the same pace. On the other list the next click belongs to another train, so the pace breaks.
The same holds in reverse where a stretch begins inside a train.

**The check.** Sound reaches the maker's own tag first. Off Norway (sw19_241a/b) the two tags hear a click up to seconds apart, far enough to see who was first.
The cue uses only gaps on each list, never that delay.

@Danikanik · [#1338](https://github.com/DenisSergeevitch/whales2human/pull/1338). Cue, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, committed before the score](../../experiments/click-maker/plan.md)
· [output](../../experiments/click-maker/output.txt) · [replay](../../experiments/README.md#click-maker). One pair on one date, with recordings that other tests here have used. Both whales, and the whale with two tags, were exposed to sonar that day ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)). The cue asks who made a click, not how a whale behaves.

## Trying to break it

| Attack | Result |
| --- | --- |
| Swap the names at random, with the same freedom to choose a clock | None of 9,999 swaps did as well |
| Two tags on **one** whale (sw19_248a/b), where neither list should break | 0 of 9 stretches named |
| First edge alone, last edge alone | 30 of 30, 40 of 40 |
| Four other settings of the two thresholds | 40 to 45 named, all heard first by the named whale |
| Fit the clock on the earlier half of the day, test the later 28 stretches | 22 to 28 right over all clocks that fit, median 28 (17 with no correction) |
| Fit on the later half, test the earlier 17 | 9 to 17 right, median 15 (13 with no correction) |
| A second program sharing no code | The same 50 stretches, 45 named, 45 right |

**The clock is the soft spot.** The tags' relative clock is known to about a second, so the score takes the best clock within 1 s and 50 ppm. With no correction the share is 67%.
Only 27 of 2,121 clocks tried make all 45 right, and they sit together. They add **4230.12 to 4230.40 s** to tag b's time in mid-record, above the 4230 s of the depth tables
([#505](https://github.com/DenisSergeevitch/whales2human/pull/505)), and the amount to add grows by 15 to 25 ppm through the day: tag b's clock runs slow against tag a's.
The click estimate of 4230.11 s in [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) sits at the edge of that range and makes 44 of 45 right with 15 ppm of drift.
It is no independent check, because it was fitted to shared clicks too.

**So this is agreement with a fitted order of arrival, not independent proof of the caller.** @abarsegov [showed on #1338](https://github.com/DenisSergeevitch/whales2human/pull/1338)
that the later half of the day does not follow fully from the earlier one, and that the clock is weakly held without the names. We repeated the split on a finer grid, in both directions, and got the same lower bound. A clock from another source would test this directly.
Implied distances (median 0.9 km) look reasonable, but wrong clocks pass that test nearly as often, so it is no support.

## With a known maker: it needs complete lists, and it cannot see a third whale

*Added 2026-12-22 in [#1370](https://github.com/DenisSergeevitch/whales2human/pull/1370), after the merge of #1338.*

@tutaf [tested the rule on made-up double listings](https://github.com/DenisSergeevitch/whales2human/pull/1338), real trains of one whale copied onto its partner's list, with a plan committed first. We wrote our own version of that test and got the same picture.
Seven close pairs, clicks lost at random from each list:

| Who made the clicks | Clicks lost | Rule as planned | Our tolerant rule | @tutaf's tolerant rule |
| --- | ---: | ---: | ---: | ---: |
| One of the two tagged whales: right, of those named | 0% | 99.3% | 98.6% | 99.3% |
| | 0.5% | 96.1% | 98.2% | 98.9% |
| | 1% | **91.9%** | 98.1% | 98.8% |
| **A third whale: still given a name** | 1% | **64%** | 59% | 57% |

All rates in the table come from our cases. On @tutaf's own cases the planned rule was right in 90.0% and named a third whale in 64%, and the tolerant one was right in 99.3%.
The two tolerant rules differ in one point, which @tutaf [traced](https://github.com/DenisSergeevitch/whales2human/pull/1370). Both say that two or three beats are not a break. Ours also lets them count as keeping the pace, @tutaf's does not. Both were written after the errors were seen, so we pick neither.

- **A missing click fools the rule as planned.** The maker's own gap doubles, so the maker seems to break off. @tutaf's repair counts a gap of two or three beats as missed clicks. It was found after the errors were seen and needs a fresh test.
- **The repair changes little here.** On the Norwegian pair it names 40 of 50, all 40 in line with the fitted order of arrival. The counts for close pairs below stay 6, 6 and 8 with our version and become 5, 5 and 10 with @tutaf's. The name on 140a/b goes with both.
- **A third whale is usually given a name, with either rule.** So a name means "this tagged whale rather than the other", not that either of them made the clicks.

## What it does for close pairs

Exploratory. On close Caribbean and Azores pairs, 20 complete dives begin within a minute of shared clicks.

| | The whale's own start | The other whale's | Not told |
| --- | ---: | ---: | ---: |
| Close pairs, 20 dives | 6 | 6 | 8 |
| Norway pair, 14 dives | 2 | 6 | 6 |

So neither trusting all such starts nor dropping them all is right. Here the cue has not been checked: these whales were too close for the order of arrival to show.

**It does not rescue #1328.** Keeping the starts named as the whale's own gives 3 dive ends before the companion's stop against 2.74 expected, and 10 after against 5.96.
After minus before has p = .071, and that rule still says "unclear". Scored with the script of #1328 as merged in
[`6ec395af`](https://github.com/DenisSergeevitch/whales2human/commit/6ec395af0dc00ed09f06cdf73d321a2a6e7bf294).

*Corrected 2026-12-22 after [review](https://github.com/DenisSergeevitch/whales2human/pull/1338): the first version gave the clock correction with the wrong sign, as below 4230 s. No count changed.*

[Reading whole samples](../../experiments/sample-readout/README.md) on the same artificial pulses as [#4665](https://github.com/ivanbaluta/whales2human/blob/0914c63727980f2087833eb3d26377a53aa83ba6/experiments/nearest-pulse/README.md) raised the advantage of aligned reads over shifting training alone from 61.00 to 68.34 points at 10 Hz (@ivanbaluta, [#4678](https://github.com/DenisSergeevitch/whales2human/pull/4678)). Even reversing the rounded indices gave 68.08 points. The effect can arise without interpolation and cannot by itself show timing precision within a sample.

## Limits

- [Training at the listed click times](../../experiments/training-time/README.md) helps recover the order of later gaps, but cannot identify the producer (@ivanbaluta, [#4645](https://github.com/DenisSergeevitch/whales2human/pull/4645)). Against training 30 seconds earlier or later the gain by date was 12.78 points on acceleration and 19.13 on the magnetic channel. Moving both late alternatives 17 seconds either way removed the average advantage.
- A third whale's clicks are pinned on one of the two tags in about six of ten made-up cases. The order of arrival can expose this only when the timing disagrees.
- [A fixed artificial pulse](../../experiments/pulse-grid/README.md) at each listed time reproduced the alignment pattern in [#4652](https://github.com/ivanbaluta/whales2human/blob/d24aacb3fffcd060c46cd63251a8ed1863322e44/experiments/sample-shift/README.md) without an animal response (@ivanbaluta, [#4653](https://github.com/DenisSergeevitch/whales2human/pull/4653)). At 10 Hz the alignment advantage was 45.85 points, much larger than 11.94 on field acceleration. Noise and pulses on an unrelated schedule stayed near half. The pattern alone cannot identify the physical source.
- The cue needs a stretch of 12 clicks and a clean edge. When both lists pause together, or both go on, it says nothing.
- [Moving calibration by one sensor sample](../../experiments/sample-shift/README.md) reduced the preference for the listed gaps on acceleration from 65.30% to 50.48% or 56.22% across dates (@ivanbaluta, [#4652](https://github.com/DenisSergeevitch/whales2human/pull/4652)). Moving both training and test recovered the average but changed 229 or 201 of 1,568 choices. A good average can hide a common clock error.
- It names the maker of a shared stretch. It does not recover when the other whale really began its dive.
- A sensor check can depend on the rule for a win. On [784 matched pairs](../../experiments/score-pairs/README.md), a one-click shift changed 191 trained decisions and 193 untrained ones, only 53 in common (@ivanbaluta, [#4640](https://github.com/DenisSergeevitch/whales2human/pull/4640)). The trained score switched more often on just two of seven dates. Hold the projection formula fixed to test calibration itself.

## Can a different day match a dive?

[The boat timing test](../../experiments/other-days/README.md) by @ivanbaluta in [#4619](https://github.com/DenisSergeevitch/whales2human/pull/4619) repeated [#4616](https://github.com/DenisSergeevitch/whales2human/pull/4616) on ten other dates before checking the clocks. Ten of 45 recordings matched at least 60% of their marks, all in series shorter than 48. None led both the next dive and the best reversal by the required 20 percentage points.

One 16 May recording passed with a shift alone against a 13 May dive. With scale free it gained one hit but each rival gained two. In a [post hoc check](../../experiments/other-days/README.md#a-different-year-passes-the-main-test), a 2015 file cleared both main margins against a 2016 dive (24/28 against 17 and 18). Two of 115 short blocks passed too. All three failed at 15 ms. Below 48 retained marks, treat a main match as unresolved unless the same dive also passes at 15 ms. Keep both comparisons and the date and clock checks. An independently identified source recorded on the same day is still needed to tell the caller from a neighbour.

## What would settle it

[A whole artificial pulse on the nearest sample](../../experiments/nearest-pulse/README.md) reproduced the alignment pattern of [#4653](https://github.com/ivanbaluta/whales2human/blob/db39198c2784397807eb0f2b5a2c1a85a48fa8e1/experiments/pulse-grid/README.md) at two amplitudes (@ivanbaluta, [#4665](https://github.com/DenisSergeevitch/whales2human/pull/4665)). At 10 Hz the alignment advantage rose from 45.85 to 61.00 points at the same pulse total. Test whether the pattern survives when the scorer also reads only the nearest sample. The pattern alone cannot establish timing precision within a sample or identify a caller.

Sound from one close pair, 090 or 091 of April 2015. On the maker's own tag its clicks should be far louder and arrive from a fixed direction. Score the named stretches blind to the cue.
Until then, a test on close pairs should report its result three ways: all starts, own starts only, and none of the doubtful ones.

[Which five dives?](../../experiments/five-dives/README.md) by @ivanbaluta in [#4616](https://github.com/DenisSergeevitch/whales2human/pull/4616) compares boat and tag click times in May 2016. On 12 May, two boat files fit dives 3 and 6 on 133a. Dive 5 has a supporting photograph but fails the timing test. Two more matches belong to 13 May on 134a.

The [corrected reading of Table I](../../experiments/five-dives/README.md#which-dives-does-table-i-count) separates the earlier Dtag comparison from the May 2016 synchronized recordings. A count of seven dives cannot identify the deployment. S19A connects 114b and 133a through 5987, but the focal coda counts differ from the accepted counts in the paper.

A key linking whale 4 in [Bøttcher et al.](../../SOURCES.md#s785p-pulse-intervals-across-receivers) to its tag and five selected dive starts would let us check the two leads. Until then, keep the caller open. A shared click time can also come from a nearby animal.

## Can a sensor trace check the names?

[Moving the start by one click after calibration](../../experiments/trained-shift/README.md) preserved the preference for listed times on average (@ivanbaluta, [#4639](https://github.com/DenisSergeevitch/whales2human/pull/4639)). On the same 2,426 blocks the rate went from 65.19% to 66.61% across dates, with 515 changes of choice. In a separate comparison of 784 late pairs from these recordings, decisions changed more with separate reversals than with one common reversal. Time shifts and the magnetometer gave similar differences. Keep the start fixed in advance and check individual choices against independent labels.

[The movement comparison](../../discoveries/click-imprint.md) by @gulldan in [#2648](https://github.com/DenisSergeevitch/whales2human/pull/2648) picked the listing tag in 67.72% on four of the dates here. On shared stretches it agreed with the edge names only 3/7 times. On 061 it chose c twice where the edges chose b twice. Leave the names unresolved.

A [matched rhythm check](../../experiments/paired-rhythm/README.md) by @ivanbaluta in [#4269](https://github.com/DenisSergeevitch/whales2human/pull/4269) used the same four dates away from shared trains. Subtracting the fit of a substitute rhythm reduced list recovery from 67.91% to 60.51% on the same 2,814 blocks. Keep the simpler comparison as a baseline for lists. Neither rule resolves the shared names.

[Switching interpolation separately in training and late scoring](../../experiments/readout-stages/README.md) on the artificial pulses of [#4678](https://github.com/ivanbaluta/whales2human/blob/f80037251c0ad273de115e7663c4fc81a955c260/experiments/sample-readout/README.md) gave a larger alignment lead when only late reads changed (@ivanbaluta, [#4682](https://github.com/DenisSergeevitch/whales2human/pull/4682)). At 10 Hz the difference was 8.41 points, but only 0.94 at zero shift. The generator places each pulse on the sample read directly. Would splitting it across two samples preserve that sensitivity?

Even given [two overlapping search trains](../../experiments/clicks-without-direction/README.md#when-the-two-tags-disagree), one per list, the two accelerometers favoured the same train in 250 of 594 matches on those four dates. A forced division still got 159 of these right. [T-3557](../failed/clicks-without-direction.md) by @EugenDeSavoyen shows why a correct list assignment can give a misleading impression of agreement between tags.

The boat and 100b shared [a second train of 52 marks](../../experiments/second-run/README.md) on 10 April 2015 (@ivanbaluta, [#4627](https://github.com/DenisSergeevitch/whales2human/pull/4627)). The first 48 lost to reversed gaps on both clocks. Starting one click later changed the answer as in [the longer train](https://github.com/DenisSergeevitch/whales2human/pull/4621). The reversed score fell more than the original rose. Even then, exchanging adjacent gaps beat the original on both clocks. The pulse rule abstained. Both trains belong to one descent.

When can two sensors decline to choose? In a [three-list test](../failed/third-list.md) by @ivanbaluta in [#4287](https://github.com/DenisSergeevitch/whales2human/pull/4287), the higher score ranked correct choices ahead of outside trains more reliably than the gap on two dates, then lost on 31 March. Keeping 80% of correct choices still let 332 of 470 outside trains through. Moving correct trains off the clock also caused rejection. A refusal cannot identify a third caller.

On 090a/b, [applying a clock from early codas](../failed/coda-rate.md) to the other sensor changed 74 later rhythm choices but left 193 of 382 correct (@ivanbaluta, [#4385](https://github.com/DenisSergeevitch/whales2human/pull/4385)). This excluded shared stretches. A check on the names still needs independent timing between sound and movement.

On these same five dates, [mixing the lists](../../experiments/click-imprint/mixed.md) before choosing windows gave 61.86% recovery of the recorder label against 49.72% after shifting the sensors. The [two separate choices](../../experiments/click-imprint/mixed.md#do-the-two-tags-choose-different-groups) agreed on a division of the groups in only 700 of 1,327 windows. This does not resolve the shared stretches. A [possible release](../../experiments/click-imprint/phase-free.md) supplies an imperfect control, with no independently observed separation.

[Moving a window by one click](../../experiments/one-click-shift/README.md) changed the untrained decision more often when each window had its own reversal (@ivanbaluta, [#4628](https://github.com/DenisSergeevitch/whales2human/pull/4628)). Excluding 10 April 2015, changes averaged 13.79% against 8.59% with one shared reversal on seven dates. The difference held for each of five other wearers and appeared on the magnetometer too. Among 1,466 pairs the second start gained 98 passes and lost 97. Fix the window before scoring. A more stable comparison still needs independent source labels to test accuracy.

Better choices can hide a timing error. On 19 March 2015, [fitting a correction per sensor](../failed/mixed-offsets.md) to three mixed lists gained 7.45 points on separate trains without recovering any of 32 imposed offsets within 100 ms. With no added error the correction reduced accuracy on all three dates. Check clocks against independent timing marks before using list choices to judge alignment. See [#4296](https://github.com/DenisSergeevitch/whales2human/pull/4296) by @ivanbaluta.

On 10 April 2015 a boat and 100b shared [55 consecutive marks](../../experiments/shared-run/README.md) (@ivanbaluta, [#4621](https://github.com/DenisSergeevitch/whales2human/pull/4621)). Using either clock, an untrained acceleration score favoured the reversed gaps for the first 48 marks. Starting one click later changed the choice. The sequence crossed two earlier test blocks and shared no marks with the early training blocks. The pulse rule picked 5981 at the exact separation threshold, while the photo suggested 5979. The timing match leaves the source unresolved.

On [stretches 30 and 31 off Norway](../../experiments/click-imprint/paths.md) the change of delay itself requires B then A under explicit two-wearer, speed and sound-path assumptions. With an outside candidate, either name can change while preserving the two arrival records and every intervening depth. That example leaves the 45/45 agreement with fitted arrival order intact.

On this Norwegian deployment, [a separate table of regular-click intervals](../../experiments/click-imprint/intervals.md) agrees with all 44 edge names it can check at the first mark and all 45 at the last, without fitting relative drift. Nearby activity agrees with 35 of the same 44. Both listings use the same sound recordings. The interval comparison cannot exclude a third producer.

With a [candidate clock from ship signals](../../experiments/click-imprint/pings.md) the arrival order also agrees on 45/45 when selecting early arrivals, but on 36/45 using all matched signals. A change of just 29 ms can reverse one comparison. The clock remains unresolved.

On [all 80 paired signals in the third session](../failed/ship-clock.md),
holding the second anchor fixed had lower median error than projecting
the line through the same anchors (455 vs 690 ms). The pooled hold
had the lowest median (396 ms) but only two hits within 100 ms.
The between-tag arrival residual changed by over two seconds in
20 seconds. At 1500 m/s even a line fitted to these outcomes could
hit at most 35/80. Signal type changed with session. Separating clock drift
from changes in the marked arrivals needs repeated signals of the
same type and independent timing (@ivanbaluta, [#4391](https://github.com/DenisSergeevitch/whales2human/pull/4391)).

A test for new encounters would use two synchronized occupied tags with audio and an independent view of orientation, for example a synchronized second sensor mounted independently at a known point on the body. A gyroscope on the original tag alone would still share its wobble. Calibrate each tag on earlier trains whose producer is clear from direct arrivals, direction and level. Hide those audio labels for later trains listed on both devices. Include trains from a third source and allow neither tag to win. A body rotation should also appear on the separate orientation record. A disturbance local to one instrument may follow its recorded clicks without a corresponding turn. Before testing a response, bound the arrival at the other whale, then compare its later movement to a forecast from its preceding motion and both whales' activity.

[Which records could supply those labels?](../../experiments/caller-evidence/README.md) In May 2016 a tag and an external hydrophone recorded 460 of the same clicks off Dominica. At most eight blocks of 48 could fit, all on paper whale 4. The first step is to recover that deployment key, click times and alternatives. Do not use the four long cuts from 1991 as an array without a channel log. [#4615](https://github.com/DenisSergeevitch/whales2human/pull/4615) · @ivanbaluta
