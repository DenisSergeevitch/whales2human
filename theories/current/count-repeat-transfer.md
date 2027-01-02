# T-1741 · Does a larger mismatch predict repetition?

**Inconclusive.** The model with mismatch scored better on both 2018
dates. But on the later recordings with movement data, shifting the
cue to another turn worked just as well. Within the same recording
after the same prior count, the larger mismatch picked the repeating
call in 0/1 comparisons with movement data and 8/19 in 2018.

[PR #1741](https://github.com/DenisSergeevitch/whales2human/pull/1741) ·
@sotnik000 with Codex · [Frozen transfer plan](https://github.com/sotnik000/whales2human/blob/029fd95cabba1f4c79b76fd242335cdcc0477a9f/experiments/count-surprise/transfer-plan.md)
· [Replay](../../experiments/README.md#count-repetition-on-later-recordings)

A [follow-up on the S01 dates](count-conflicts.md) checks whether the first answer can decide which forecasts disagree.

## What was independent?

The [original seven dates](count-surprise.md) suggested the reverse
direction. They supplied all 116 training returns and no test returns.
Simply scoring repetition instead of change on those same dates would
give the same squared error. We froze two fits before scoring other
dates. The full model uses history, both opening intervals, activity,
depth and pitch. The second drops movement throughout because the
2018 clips lack aligned sensors. Their standardized mismatch slopes
for repetition were +.172 and +.217 respectively.

These are date-disjoint tests on reused Dominica archives. Some animals
may recur. Other studies used these dates, and [#684](../failed/opening-memory.md)
inspected some of the same exchanges. This is exploratory evidence,
with no blind reserve or independent population. We scored one tag
per date. Sibling views, alternate clocks and different annotations
never count as additional dates.

## Forecast at A's second click

After B calls and A starts, predict that B will repeat its count,
conditional on B being the next marked start 0.1–5 s after A's second
click. Mismatch is the absolute log ratio of opening intervals. Compare
models with both intervals separately vs also including their mismatch.
Lower Brier loss is better. Each scoring date has equal weight within
its sample. The final column compares all repeat/change pairs in the
same recording with the same preceding B count. A win means the repeat
followed the larger mismatch. Pairs can reuse calls.

| Test date and tag | Repeats / returns | Separate gaps | With mismatch | Pair wins |
|---|---:|---:|---:|---:|
| 2015-04-01 091a | 17/18 | .034513 | .036251 | — |
| 2015-04-07 097a | 4/5 | .086003 | .084713 | — |
| 2015-04-10 100b | 8/9 | .113287 | .112442 | 0/1 |
| 2016-04-12 103a | 0/0 | — | — | — |
| 2016-04-24 115b | 3/3 | .053620 | .044012 | — |
| 2016-05-13 134a | 6/6 | .004891 | .004305 | — |
| **With movement** | **38/41** | **.058463** | **.056345** | **0/1** |
| 2018-05-20 140b | 13/19 | .215343 | .195594 | 4/7 |
| 2018-05-23 143a | 18/23 | .182664 | .172513 | 4/12 |
| **Sound only** | **31/42** | **.199003** | **.184053** | **8/19** |

At the descriptive 1.25 ratio split, larger vs smaller mismatches
preceded **20/22 vs 18/19** repeats with movement and **14/18 vs 17/24**
in 2018. These raw rates can reflect prior count and activity. The 2018
pair win fraction averaged .452 across dates. In S01 sw100b003, the
opening ratio was 2.44 before a repeat (lines 3114–3116) and 2.59
before a change (3116–3118). The two turns share a call.

## Attempts to disprove the warning in reverse

All gains below are separate-gap loss minus mismatch loss. The two
models stayed fixed, including training scale and intercept.

| Comparison | With movement | Sound only |
|---|---:|---:|
| Actual gain | +.002118 | +.014950 |
| Previous A gap substituted within recording | +.002151 | +.001764 |
| Minimum lead 500 ms | +.002174 (27) | +.018173 (33) |
| Return after A's last marked click | +.001748 (28) | +.021480 (30) |
| Alternative tag views | +.002826 (30) | +.020559 (27) |
| Outside the dates of the #684 paired audit | +.005449 (8) | +.010151 (23) |
| Omit one scoring date | +.000246 to +.003082 | +.010151 to +.019749 |

The primary gain missed .005. Only three dates had both outcomes,
below four required, and 41 returns fell short of 50. Rotation moved
37/41 positions. Removing April 24, 2016 left only .000246 gain.
Shifting both motion bins by −1 or +0.5 s gave .002005 and .002196.
Stopping 30 s earlier or adding the adjusted-clock 133a date left the
same cases. Always repeat, training prevalence and context alone scored
.073333, .072128 and .057181. On S01 lines 2641–2643 B repeated 15,
but adding mismatch lowered repeat probability from .276 to .248.

In 2018, rotation moved 41/42 positions. Always repeat, training
prevalence and context alone scored .266590, .212073 and .197153.
The two dates met the planned check for improvement on each date.
They cannot satisfy the full study's sample or movement requirements.

### How much does placing each return correctly matter?

[After scoring](../../experiments/count-surprise/transfer-plan.md#post-hoc-challenge-after-both-primary-scores)
we held all probabilities fixed and reassigned the observed repeats
within each recording and prior count. Only two rows were movable
in the movement sample. Both assignments improved loss, one as much
as observed. In 2018, 22 rows could move. **All 1,944 assignments
improved loss** (.002720 to .019068, mean .011400). Of these, **632**
matched or exceeded the actual gain. The gain can therefore survive
wrong pairings. This stress test preserves group totals and can break
serial dependence. The assignments are not independent encounters.

Replacing only the mismatch feature with its training mean gave
loss .058180 with movement and .199897 in 2018. Thus the feature helped
relative to that fixed value. Dropping each scored segment gave gains
.000246–.002576 and .009169–.017725, respectively. Removing sw115b001_45
also removed its whole date. No 2018 omission removed a date.

### Could very short intervals or weak marks explain the result?

On sw143a clip 7 rows 24–26, B opened at 476.8 ms and A at 12.8 ms.
The estimated repeat probability rose from .933 to .981, but B changed
from five clicks to six. After seeing this miss we [specified two checks](../../experiments/count-surprise/transfer-plan.md#post-hoc-acoustic-challenge).
Removing four turns with either opening below 30 ms left gain .006012.

In nine [S04 audio clips](../../SOURCES.md#s04-may-recordings), 170/210
tested mark positions had a local peak at least five times background
RMS, versus 0/210 when shifted 30 ms later. Positions can recur across
turns and 81 reached 99% full scale. Requiring all four opening marks
and the return start to pass left 20 turns. Loss **rose** from .493481
to .494995 on May 20 (only two returns) and .208101 to .211866 on May
23 (18 returns), mean gain −.002640. Combining both filters gave
−.000054 on 19 turns. This selected subset may favor louder signals.
Peak support cannot verify either caller, a direct path or every click
in the count. The reversal is a sensitivity result.

### What changes when we subtract the local mean?

[Follow-up #4970](https://github.com/DenisSergeevitch/whales2human/pull/4970) ·
[Plan before rescoring](https://github.com/vivogf/whales2human/blob/9dc1dc148d1680ae9c224cd73cbf42c43150999d/experiments/count-surprise/offset-plan.md) ·
[Replay](../../experiments/README.md#local-mean-check)

**The acoustic screen changes which forecasts we score.** The original
screen kept only two of 19 turns on 20 May. Subtracting the local
background mean kept 18. The same forecasts then gave a positive gain
on both dates. We kept the parent recordings and chose centering after a
[check on 140b clip 25](https://github.com/DenisSergeevitch/whales2human/pull/4325#issuecomment-8184543119).
The acoustic check uses the return itself, so it cannot select turns
at forecast time.

For each position subtract the mean from 20 to 5 ms before the mark
from both that background and the ±1 ms search window. Keep the same
positive absolute peak requirement at five times background RMS.
A steady offset contributes to raw RMS even when fluctuations are small.
The change added 39 passing positions and lost none. In 37 of those 39
the squared background mean exceeded 99% of the background mean square.
That describes these short windows. It does not establish a recording fault.

| Screen | May 20 repeats / turns | Separate → mismatch loss | May 23 repeats / turns | Separate → mismatch loss | Mean gain |
|---|---:|---:|---:|---:|---:|
| All | 13/19 | .215343 → .195594 | 18/23 | .182664 → .172513 | +.014950 |
| Raw | 1/2 | .493481 → .494995 | 13/18 | .208101 → .211866 | −.002640 |
| Centered | 12/18 | .226498 → .205434 | 18/23 | .182664 → .172513 | +.015607 |

The two dates get equal weight. The 210 positions cover 188 distinct
recording samples. Twenty-two occur twice. All windows fit. Of 210, raw and centered passed
170 and 209. At +30 ms the counts were 0 and 3, at −30 ms 0 and 16.
No shifted turn passed at all five positions. Nearby times can include
other pulses. The original 81 near-limit flags remain. The only centered
miss is the first prior B mark in 140b clip 25, rows 54, 55, 56.

Omitting one of nine clips at a time gave centered gains of +.009720
to +.018769, including +.015941 without clip 25. Also requiring both
opening gaps ≥30 ms kept 37 turns and gave +.006447, versus −.000054
on 19 under both original checks. With that extra rule the centered
gain fell to −.003292 without 140b clip 12.

**Why a positive gain was unavoidable at 41 turns.** After scoring,
we sorted individual gains within each date. Keeping the smallest
or largest gives the exact limits at any fixed sizes. For 18 and 23
turns the limits are +.010512 and +.018002. For 19 and 22 they are
+.008404 and +.017265. Thus *every* way of retaining 41 turns gives a
positive mean, though 23 May alone can turn negative. At the original
sizes of 2 and 18, the limits are −.036895 and +.067863. This is a
selection effect on fixed scores. It adds no independent support for
repetition or for either detector.

A separate implementation rebuilt eligibility, solved the logistic
score equations and evaluated the five windows independently. All 42
turns, outcomes and pass decisions agreed. Probabilities differed by
less than 1e−8. Enumerating subsets within each date confirmed the
limits. Neither analysis separates echoes, verifies callers or resolves
the weak within-count comparison above. The forecast remains inconclusive.

## Coverage and credit

[Sharma et al., CETI and DSWP, S01](../../SOURCES.md#s01-dominica-dialogues)
provided role annotations. [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
supplied only 103a. [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture)
supplied pressure and pitch. The six primary later tags contributed
557 marked calls (3,166 clicks) in 42 segments. Of 290 role-2 starts,
three failed cue checks, 173 lacked the prior B, 40 had short or active
B and nine had competition. Sixty-five forecasts yielded 41 scores in
15 segments. On 103a the four forecasts had no eligible next start.

[Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings) supplied
the separate 2018 annotation pipeline and waveforms. The 13 primary
sheets contained 311 calls (1,774 clicks). Of 122 nonfocal starts,
33 lacked prior B, 16 had short or active B and 11 had competition.
Sixty-two forecasts yielded 42 scores in nine clips. The [inventory](../../experiments/count-surprise/transfer-plan.md#prior-exposure-and-fixed-samples)
excludes uncertain roles, disputed sheets and duplicate views. Focal
zero pools other voices, unlike role 2 in S01.

| After issue | Motion, closer / larger | 2018, closer / larger |
|---|---:|---:|
| Issued | 36 / 29 | 34 / 28 |
| Missing | 2 / 1 | 1 / 0 |
| Intervening or tie | 5 / 4 | 8 / 6 |
| Early | 7 / 2 | 1 / 0 |
| Late | 1 / 0 | 0 / 1 |
| Prior B continued | 0 / 0 | 0 / 3 |
| Disputed credit | 2 / 0 | 0 / 0 |
| Scored | 19 / 22 | 24 / 18 |

Both implementations recovered all 83 locators and outcomes.
Probabilities agreed within .00000001. The recordings establish marked
order only. Tag attachment, missed calls, echoes, propagation delay,
shared activity and repeated animals remain unresolved. No inference
of silence, identity or hearing follows. A decisive test needs new
synchronized, localized recordings with movement, enough repeats and
changes within the same prior count, and independently checked marks.
