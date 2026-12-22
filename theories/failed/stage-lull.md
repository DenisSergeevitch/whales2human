# Did young whales move less after a fourth-click speed-up?

**Predicting an extra lull made the forecast worse for both young whales.**
The change helped 3 of 19 forecasts it altered for Tweak, a juvenile,
and 15 of 101 for Jonah, a presumed first-year calf. Even letting the data
choose the size of the lull afterward could not improve the calf forecast
under the proposed rule. This retires the rule. We cannot tell how age
itself affects responses from one animal at each young stage.

T-337 · @Waland2 with OpenAI Codex · [#337](https://github.com/DenisSergeevitch/whales2human/pull/337)
· [Plan and decisions](../../experiments/stage-lull-plan.md)
· [Reproduce every forecast](../../experiments/README.md#fourth-click-and-age)

## A pair of opposite outcomes

On 12 May 2016, two four-click openings on Jonah's tag matched marks
credited to Jocasta on her own recorder. In each, the last gap took
about half as long as the average of the first two. The openings started
12.32 seconds apart. The first was followed by much quieter movement.
After the second, movement more than doubled.

| Jonah [S01](../../SOURCES.md#s01-dominica-dialogues) line | Partner [S19A](../../SOURCES.md#s19a-retagged-deployment) line | Common | Extra lull | Observed |
| --- | --- | ---: | ---: | ---: |
| 3793 | 3691 | 0.290 | 0.261 | 0.214 |
| 3796 | 3694 | 0.356 | 0.321 | 2.373 |

Values are multiples of movement during the two seconds ending at click
four. Movement measures how much the tag's acceleration vector changes
from sample to sample. Rotation, attachment, waves and vibration can all
contribute. It cannot identify a particular swimming stroke, attention or intent.

## The forecast

[W04](../../discoveries/fourth-click.md) asks whether an opening predicts
the **caller's** remaining clicks. Here a potential recipient wears the tag.
At the fourth arrival from another marked voice, forecast two seconds of
tag movement starting about half a second later. Include recipients with
no recorded reply. Use the first three gaps, each ≥15 ms, together ≤2 s. Set
`x = max(0, 1 − 2 × gap3 / (gap1 + gap2))`. This continuous measure uses
a wider range of openings than W04.

- **Repeat** carries forward the most recent two seconds of movement.
- **History** uses movement over six seconds, depth, pitch, changes in
  both, recent wearer and other marked starts, and the first two gaps.
- **Common** also learns the effect of x. Both models learn from adults
  only. Each training date has equal weight. Hold out the whole test date.
- **Extra lull** multiplies Common's movement estimate by `0.8^x`.
  Halving the gap reduces predicted movement by another 10.6%. The rule
  proposes this extra reduction for young recipients. Apply it separately
  to adults as a comparison.

We score mean squared error of the natural log of the movement ratio.
Lower is better. These are the original figures before the
[credit audit](#which-sounds-counted).
The last column compares Extra lull with Common. Dates receive equal
weight in each summary. A loss on either adequately covered young date
was enough to fail. The [pre-score plan](https://github.com/Waland2/whales2human/blob/418a3ec7d3480b99f41acac228959a9335da1289/experiments/stage-lull-plan.md)
required ten forecasts with at least five shortened openings on each.

| Date and wearer | Cases | Repeat | History | Common | Extra lull | Helped / hurt / tied |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-24 Jocasta | 22 | .89890 | .26757 | .27321 | .32973 | 4 / 18 / 0 |
| 2014-04-29 TBB | 33 | .25408 | .14689 | .14798 | .14613 | 14 / 14 / 5 |
| 2015-03-02 Atwood | 581 | .43375 | .33151 | .32605 | .32740 | 252 / 268 / 61 |
| 2015-03-26 Fork | 190 | .52062 | .26497 | .26073 | .25961 | 79 / 86 / 25 |
| 2015-03-31 Pinchy | 157 | .78707 | .33894 | .35212 | .36667 | 75 / 68 / 14 |
| **Adult mean** | **983** | .57888 | .26998 | .27202 | .28591 | 424 / 454 / 105 |
| 2015-03-19 Tweak | 28 | .24925 | .31467 | .32349 | .37328 | 3 / 16 / 9 |
| 2016-05-12 Jonah | 108 | .32331 | .52818 | .52704 | .62924 | 15 / 86 / 7 |
| **Young mean** | **136** | .28628 | .42143 | .42526 | .50126 | 18 / 102 / 16 |

### Could a smaller reduction work?

The adult fits already predicted too little movement on both young tags.
Common's mean log error was −.33944 for Tweak and −.48379 for Jonah.
Even correcting each forecast's mean error separately in hindsight, the
extra reduction increased residual variance by .00386 and .01006.

Suppose that at each shortening x we could choose **any** extra reduction
on the log scale, zero at x=0 and never smaller for a larger shortening.
For the calf, rank the 101 positive x values from greatest to least. Sum
Common minus observed log movement over the first one, first two and so on.
**All sums were negative.** The largest was −.50540 at line 3696 alone.
Every allowed reduction is a sum of nonnegative steps on these groups.
Each step therefore shifts an already low group estimate further down.
Equivalently, for residual r and reduction d, the total saving is
`2 sum(r d) − sum(d²)`, which cannot be positive here.

On Tweak, the best possible saving was .003271, all on the largest
shortening (line 1493). Drop it and every sum is negative again.
These bounds apply only to changes to Common on these examples.

## Does the small calf gain depend on click timing?

Repeat beat both adult fits on Tweak. After seeing that, we tested the same
adjustment to Repeat and [froze this comparison before Jonah](https://github.com/Waland2/whales2human/commit/5f215ff94b7f41408fc66ecc2cc430a565153a2e).
It **helped on Jonah**. Most of that advantage can also be obtained with
a fixed reduction, ignoring click spacing. The timing check and adult
comparisons here followed the calf score.

| Starting from Repeat | Unchanged | Flat 10.6% reduction | Use x |
| --- | ---: | ---: | ---: |
| Tweak | .249254 | .262338 | .254978 |
| Jonah | .323313 | .319370 | .316086 |
| Adult mean | .578884 | .512916 | .511427 |

- The saving over Repeat was **larger on every adult date** (.01263
  to .16237) than on Jonah (.00723). The juvenile lost .00572. This
  comparison gives no reason to reserve the adjustment for young whales.
- On Jonah the saving remained positive after removing any five-minute
  block (.00271 to .01927). Shifting the movement windows half a second
  earlier saved .01185. Half a second later **lost .00915**.
- Rotate the reductions cyclically within each five-minute block, keeping
  outcomes and baselines fixed. Of 9,999 random placements plus the actual
  placement, 522 matched or beat the calf saving. Counting all placements
  gave **391,293,632 of 8,001,504,000** (4.89%). Dropping one block at a
  time gave 3.04% to 10.19%. With Tweak, 102/285 did as well.
  These proportions describe sensitivity to alignment. Sharing activity
  within a block does not make every alignment equally plausible.

## Did one stretch or a disputed caller decide the main result?

Savings relative to Common. Positive favors an extra lull. Each row
changes one condition. The five-minute blocks are local file time.

| Check | Tweak | Jonah |
| --- | ---: | ---: |
| All | −.04978 | −.10220 |
| Drop each block (4 or 10) | −.05406 to −.03184 | −.12090 to −.08207 |
| Last two seconds no quieter than preceding two | −.04239 (16) | −.10260 (67) |
| No other interleaved marks | −.04600 (20) | −.09952 (82) |
| All four within-click pulse intervals in (2, 5] ms | −.05381 (24) | −.09538 (88) |
| Matching adult wearer mark on a second tag | −.10184 (3) | −.15263 (10) |
| Sensor window −.5 / +.5 s | −.05731 / −.06100 | −.09736 / −.11543 |
| Motion 10 s earlier | −.03038 | −.12283 |
| Refit at one sample every .4 s | −.04662 | −.09829 |

The first occupied block on Tweak held 19 of 28 decisions. The largest on Jonah
held 16 of 108. The main loss exceeded the adult loss on both young
dates after omitting **any** adult date and refitting. Rotating only the
extra adjustment beat or tied the main result in 166/285 and
475,792,223/8,001,504,000 placements (5.95% for Jonah, sampled 582/10,000).
These shifts leave the original x in Common. The coarse sampling check
can miss faster motion. A shared maneuver may already be underway when
calls become easier to detect.

### Which sounds counted?

Use one recorder per date and [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
marks attributed away from its wearer. The [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
check uses start and first three gaps within .01 ms each, a non-wearer
role and IDN zero. Require Focal zero except that **all 157 flags are
blank** for Jonah. An explicit-zero rule gives no calf test. The field
team [reported no coda with calf-like pulse spacing on Jonah's tag](../../SOURCES.md#s-t18-tag-wearers).
These overlapping annotations can share mistakes. The pulse screen
above excludes implausible values including 65535. It cannot name a caller.

| First exclusion or volume | Adults | Tweak | Jonah |
| --- | ---: | ---: | ---: |
| S01 series / clicks | 2,198 / 12,194 | 59 / 361 | 158 / 911 |
| Wearer / short or invalid / failed join | 840 / 48 / 20 | 22 / 0 / 1 | 1 / 0 / 0 |
| Competing click / possible copy | 97 / 2 | 3 / 0 | 10 / 2 |
| Within 2.6 s of last decision / missing coverage | 208 / 0 | 5 / 0 | 37 / 0 |
| Scored | 983 | 28 | 108 |

Screen other marks within 2 ms through decision and earlier similar
openings within 1 s. [Missing marks](../current/annotation-coverage.md)
cannot establish silence. Recent
activity uses role counts. [Duplicate wearer credits](latest-gap.md#checking-both-tags)
touched histories at S01 lines 2095, 2097 and 2262. **Use the audited
refit** without those three adult training examples for interpretation.
It gave .323190 → .372797 on Tweak and .527537 → .629797 on Jonah.
The original scores above preserve the decision. No young case changed
membership.

For the second-tag check, compare the first three gaps within 1 ms each
on S19A clocks, avoiding the [133a timing issue](https://github.com/DenisSergeevitch/whales2human/pull/295).
Of 11 matches near a −2,467 s offset for Tweak minus Fork, six were
credited to Fork and three survived primary selection. A third tag had
four links, below five required. All ten near −109 s for Jonah minus
Jocasta were credited to Jocasta. Moving either rounded offset by ±1
through ±10 s gave zero matches. Clock error and travel time remain mixed.
These checks establish neither a direct path free of echoes nor hearing.

## What the age labels support

[Tønnesen et al. S-T18](../../SOURCES.md#s-t18-tag-wearers) identify
Tweak as a juvenile male and Calf J as Jonah, female, presumed under one
year from sighting history. Match dates and wearer names with S19A.
Use [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) processed
acceleration, pitch and pressure with [S18](../../SOURCES.md#s18-tag-fields)
field conventions. Jonah's tag sampled at 12.5 Hz, the others at 10 Hz.
Use file seconds with the calf limits from [#238](https://github.com/DenisSergeevitch/whales2human/pull/238).
Tag clocks and upstream filtering cannot be independently verified here.
The previous [depth](https://github.com/DenisSergeevitch/whales2human/pull/238)
and [tilt](https://github.com/DenisSergeevitch/whales2human/pull/287)
tests overlap these dates. This test uses within-call shortening and
short-term tag movement even if we lack a second tag on the caller.

Codex designed and ran this exploratory test for @Waland2. The
[second calculation](../../experiments/stage_check.py) rebuilt all
1,119 cases, forecasts, bounds and rotation counts from the same
originals. Both young dates were previously studied. Jonah's separate
replay used a [spent date](../../experiments/README.md#which-recordings-count).
Age, individual, sex and encounter vary together. A decisive test needs
several recipients per stage recorded **during the same calls** on new
dates, with localized senders, synchronized sensors and histories
calibrated for each wearer.
