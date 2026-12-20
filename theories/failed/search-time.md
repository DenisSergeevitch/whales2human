# Does one whale's quick return predict another's?

[T-127](https://github.com/DenisSergeevitch/whales2human/pull/127) · @ormeilu · 20 December 2026

**The pace adjustment failed on both test days.** A feeding buzz is a
rapid series of clicks during a possible pursuit. If one whale returned
to buzzing sooner than another had, we shortened the forecast for the
second whale's next wait. If it took longer, we lengthened the forecast.
After correcting the clocks, the adjustment helped 59 times and hurt
75. Even choosing the strength of the adjustment after seeing the
answers could save at most 0.08% on either day. We required 2% on each.

One example shows why the comparison matters. On 1 July, whale b had
waited 471.4 seconds between buzzes and whale a just 2.8 seconds. At the
end of a's buzz 39, the forecast rose from 53.8 to 87.7 seconds. Its next
marked buzz began **1.4 seconds** later. At the end of buzz 40, using
the same b mark (32) helped instead. The forecast rose from 38.8 to
66.4 seconds against an observed 307.5. Those two predictions share
a cue and almost all their context.

## Recording origins

The [reviewer](https://github.com/DenisSergeevitch/whales2human/pull/127#pullrequestreview-6431590407)
caught an error in the [original analysis](https://github.com/ormeilu/whales2human/blob/1cf4e3d45ebdb714b52c82678a24ef795624d9fd/theories/failed/search-time.md).
I used attachment labels for elapsed times measured from recording
start. Following [@Waland2's audit](https://github.com/DenisSergeevitch/whales2human/pull/148),
I checked [Isojunno's minute archive](../../SOURCES.md#s148m-norwegian-minute-records)
against [the buzz table](../../SOURCES.md#s101b-buzz-tables). Subtracting
elapsed seconds from UTC gave a single origin per tag across all rows.

| Tag | Recording start UTC | Offset from printed label | Compatible starts / covered with recording clock | With original labels |
| --- | --- | ---: | ---: | ---: |
| 199a | 11:05:47 | −7200 s | 126/126 | 7/130 |
| 199b | 12:43:15 | −7200 s | 191/191 | 43/165 |
| 199c | 14:57:12 | −7200 s | 215/215 | 43/237 |
| 182a | 16:55:53 | −282 s | 141/141 | 21/141 |
| 182b | 17:17:16 | 0 s | 87/87 | 87/87 |
| 186a | 17:03:51 | 0 s | 182/182 | 182/182 |
| 186b | 23:08:58 | +5 s | 278/278 | 264/278 |

Count starts in each minute with a known count and sum the smaller
count across archives. Coverage can change with the origin. Both
archives describe the same recordings. This check cannot establish
sub-minute synchronization. The original ±10 s test missed the 182a
offset. The common shift in 2005 left training pairs and fits unchanged.

I repeated selection from all marks with the original absolute windows
and refit on 2005. Both 2017 dates were already seen. The
[pair ledger](../../experiments/search-time-pairs.csv) identifies every
original B and every addition, with both A keys, leads and exclusions.

| July 2017 | Original | Same A | Different A | Lost B | Added B | Corrected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 58 | 23 | 19 | 16 | 8 | 50 |
| 5 | 84 | 80 | 3 | 1 | 1 | 84 |

In 16 original forecasts on 1 July, A finished **after B started**.
In 13 of those, A was still unfinished at B’s end, the forecast time.
Twelve others ended more than 600 s before B started. In the example
above, 182b_32 still qualifies for 182a_39 and 182a_40. Its leads
change from 571.2 and 588.9 s to **289.2 and 306.9 s**. Even retained
pairs get a different age in the context model.

On 5 July the unchanged total hides a swap. We lost 186b_235 (old lead
596.6 s, now 601.6 s) and gained 186b_101. The assigned A changed for
186a_72, 186b_109 and 186b_138. For 186a_72 the old lead fell from
30.4 to 25.4 s. The shortest revised leads are 30.1 and 30.3 s on the
two dates. Small timing errors could still affect selection.

## What was known

This is an exploratory test of [shared timing](../current/shared-rhythm.md)
over whole buzzes. [F01](rapid-invitation.md) looked at individual
clicks. We used the same Norwegian deployments as
[#95](https://github.com/DenisSergeevitch/whales2human/pull/95) and
[#101](https://github.com/DenisSergeevitch/whales2human/pull/101).
[#123](https://github.com/DenisSergeevitch/whales2human/pull/123)
tested duration during a buzz. Our question concerns the next start.

We used [Isojunno and Miller's audited marks and motion summaries](../../SOURCES.md#s101b-buzz-tables).
A and B refer to separate tag wearers. The same animal can play either
part. We used recording origins above and kept the original labels
from [Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks) and
[Lam et al.](../../SOURCES.md#s101t-paired-tag-times) for comparison.
Each B end gets one forecast. Choose the most recent other-tag buzz
ending 30 to 600 seconds before B **started** this buzz. For each animal measure its gap
from the preceding end to its current start. Both gaps must be positive
and at most ten minutes. Keep the experiment-free intervals specified
in the [plan](../../experiments/search-time-plan.md) on the 2017 tags.
They can still contain lingering effects of earlier exposures.

At B's marked end, predict the wait to its next marked start, capping
the score at 600 seconds. A missing mark never counts as silence. This
is conditional on a later mark within the interval. The cap applies
even if that mark comes much later. A shorter time to the next mark
need not mean a faster search or successful capture.

- **History H** uses B's gap, buzz duration, depth, squared depth and
  vertical velocity. **Context C** adds A's duration, depth and velocity,
  the depth difference in absolute value and time since A ended at B's start.
- **Pace F** adds one tenth of the difference between A's and B's gaps
  to C. Use log(1 + seconds) for gaps, age and target, log seconds for
  duration. Clip final predictions to the target range. The fixed update
  tests a specific direction and strength.
- Fit H and C once by ridge regression on all three 2005 tags. Average
  squared log errors within each recipient and then equally across
  recipients. Lower is better. Both July 2017 groups were held out
  together, including all views through midnight. Both are now used.

## Where the prediction missed

| Deployment day | B ends scored | History H | Context C | Pace F | Helped / hurt / tied |
| --- | ---: | ---: | ---: | ---: | ---: |
| 18 Jul 2005, training | 251 | 1.06149 | 1.02044 | 1.08585 | 115 / 135 / 1 |
| 1 Jul 2017 | 50 | 2.07588 | 2.04953 | 2.16588 | 21 / 29 / 0 |
| 5 Jul 2017 | 84 | 2.02747 | 1.95648 | 1.97220 | 38 / 46 / 0 |

The test error rose by **5.68%** and **0.80%** relative to C. On 1 July
a lost 0.26027 on 31 cases and b gained 0.02758 on 19. On 5 July a
gained 0.00670 on 30 cases and b lost 0.03813 on 54. Either date alone
fails the rule. Two dates cannot establish a population effect.

The superseded C and F scores were 2.55307 and 2.75834 on July 1
and 1.94858 and 1.96324 on July 5. The old 61 wins and 81 losses
include forecasts using future information. The correction changes
the sample, so the two sets of errors do not measure a model improvement.

| First exclusion or outcome | 199 (2005) | 182 (2017) | 186 (2017) |
| --- | ---: | ---: | ---: |
| All timed marks | 586 | 230 | 466 |
| B outside the specified periods | 0 | 82 | 170 |
| B history unavailable or gap out of range | 56 | 37 | 24 |
| No eligible other-tag end | 200 | 36 | 151 |
| A history unavailable or gap out of range | 79 | 25 | 36 |
| Next B mark outside period | 0 | 0 | 1 |
| Scored | 251 | 50 | 84 |
| Of those, capped | 22 | 7 | 4 |
| Distinct A marks used | 106 | 24 | 35 |

No further cases were lost to missing motion, overlapping next starts
or absent final follow-up after the other gates. The unit is a buzz
boundary. The table gives no individual click counts for this test.

## Could the rule have worked?

- **Alignment.** Rotate the gaps of distinct A marks in time order
  within each tag. All uses of one mark move together. Including zero,
  108/143 and 64/306 combinations equalled or beat F, above the 5% limit.
  This preserves order around a circle but can cross dives and experimental
  breaks. Moving A's clock by −10 and +10 seconds and reselecting gave
  gains of −0.14768 and −0.12417 on 1 July, −0.00705 and −0.02253 on
  5 July.
- **Dependence.** Deleting one UTC hour at a time left C minus F between
  −0.15911 and −0.01105 on 1 July and between −0.03236 and +0.00195 on
  5 July. Omitting 03:00–04:00 UTC on 6 July reversed the latter loss.
  The original claim that every hour deletion preserved it is withdrawn.
  Dropping each most reused A in turn left losses on both days (five
  uses each for 182b_32 and 182b_62, nine for 186a_73 and 186a_159).
- **Strength.** With hindsight the best weight between zero and one was
  zero on 1 July and 0.02299 on 5 July (loss 1.95495). Between clipping
  points the loss is quadratic. We checked each interval's minimum and
  both ends. This bound applies only to this update. Reversing the sign
  gave 2.02008 and 1.99895, helping only on 1 July. Adding just A's
  deviation from its training mean gave 2.12035 and 1.96991. Subtracting
  just B's deviation from that mean gave 2.08705 and 1.97575.
- **Order.** When B's previous buzz ended before A started, F lost
  0.00307 on 14 cases and 0.00957 on ten. B's gap still finished
  after A. The original gains on two subsets of eleven cases disappear.
  Deleting one A at a time can reverse either corrected subset loss.
- **Shared conditions.** C beat H on both dates. In a post hoc check
  rotating A's duration, depth and velocity together while keeping age
  fixed, 141/143 and 19/306 decoys matched or beat C. The comparison
  cannot isolate the effect of knowing when A last buzzed.

## What the tags cannot tell us

Separate tags avoid assigning animals by synchrony. We rely on the
authors' audits. We could not check direct paths, echoes, competing
clicks, ranges or clock drift. The 30-second buffer gives time for
propagation without demonstrating reception. Times rounded to
milliseconds for joins do not imply millisecond accuracy. Shared prey
or dive stage could set both rhythms. B could already be pursuing prey
when A buzzed.

The [source methods](https://doi.org/10.3389/fevo.2018.00200) sometimes
use the subsequent regular clicks to mark an end. Motion filtering
may also use later samples. This is a retrospective boundary test.
As a **post hoc** check, move prediction to B's marked onset, use
its previous buzz's movement and duration, and predict onset to onset
on the same rows. Error again rose, 1.34339 to 1.45547 and 1.32454 to
1.35175. Eligibility still depends on later coverage.

The primary analysis retains unclassified marks. Restricting the
scores afterward to classified marks throughout each five-mark sequence
left 49 and 78 cases. Error rose from 2.04165 to 2.14315 and 1.88996 to
1.91798. Only 24 and four cases passed both current marks' finer
acoustic filters. This cannot settle source ambiguity.

**Next test.** On new paired deployments, timestamp A's arrivals at B
and mark B's starts blind to later clicks. Record continuous movement,
range and prey conditions. Test whether a change in A's pace improves
B's onset forecast within comparable dive phases before either changes
course.

[Replay and all misses](../../experiments/README.md#time-to-the-next-buzz)
· [Decisions and timing](../../experiments/search-time-checks.md)
· [Log](../../LOG.md#contributions)
