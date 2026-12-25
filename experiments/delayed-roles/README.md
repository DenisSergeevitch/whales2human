# T02 · The forecast clock can reveal the voice

[@weals-theater · #2884](https://github.com/DenisSergeevitch/whales2human/pull/2884)
with OpenAI Codex · 25 December 2026
· [Short result and previous study](../../theories/failed/marked-grid.md#one-second-without-voice-labels)
· [Plan](plan.md) · [Full output](results.txt)

**Requiring a second without a wearer start changes the sign of a
recent opening coefficient.** It also excludes the very opportunities
where knowledge of a recent wearer start helps most. Test the decision
to issue a forecast as well as its predictors.

## Replay

Use the exact [#794 input layout](../README.md#fixed-clock-for-wearer-marks).
The only manual step is obtaining the pinned originals outside the
checkout. D is the directory containing S19A, S04 and S06. Use the
repository root, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, xlrd 2.0.2
and SoundFile 0.14.0. The first program verifies and imports
[marked_grid.py](../marked_grid.py) for reading, the original fit,
pressure and the earlier comparison. Run with assertions enabled.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/delayed-roles/run.py "$D"
python3 -I experiments/delayed-roles/check.py "$D"
python3 -I experiments/delayed-roles/calibration.py
```

Expect 4,988 test ticks, 152 positives, 686 openings at forecast
ticks with 22 hits, and BP/CA/BR gains +1.502686/+0.146220/+5.964442.
[check.py](check.py) independently scans the whole grid, fits by solving
the score equations and reads FLAC frame counts directly. Its author,
a second Codex agent, knew the old loading conventions but worked
from the plan without viewing the new implementation. Both programs
agree to six decimals. The second program needs only S19A for the
main estimates. It also verifies May when S04 is present. A further
agent specified the wearer controls and the within-tick challenge.

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant, fieldwork by DSWP. Same deployment table at
  aab40e2. Use positive recorded click prefixes. Exclude 157 rows
  without roles on unselected 133b. Counts here refer to **marks**.
  A pulse interval (IPI) describes pulses within one click. The table
  cannot establish that the measurement was available online or that
  two measured values identify two animals. See [audio checks](../../theories/current/caller-audio.md)
  and [surface omissions](../../theories/current/deaf-surface.md).
- [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. v2,
  pressure, its earlier rates and [estimated attachment](../behaviour-labels/deployments.csv).
  Exclude 61 starts on training tags, zero on test tags. Keep 2,363
  and 483 respectively, including 826 and 198 wearer starts. No
  pressure gaps at the required samples. Clock skips on 091a remain
  a concern.
- [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach,
  Gero, Gruber and Diamant, DSWP and CETI. Check 30 first sheets.
  Omit three duplicate views, eight with incomplete/nonbinary roles and
  the two disputed clips from #794. Use 399 rows with 228 wearer starts
  from 17 files, exclude 133 ticks at audio edges. The role and
  anonymous comparisons transfer to two reused dates. We did not
  transfer the IPI models. No raw data redistributed. See the linked
  ledgers for release terms, including unclear separate data rights.

The [first commit](https://github.com/weals-theater/whales2human/commit/8b5374a14d2d50eac6f613bb3f5f2bacaf458fe1)
and [pre-score controls](https://github.com/weals-theater/whales2human/commit/680c7d778fc3b05d058dd0aa977e885126775c69)
used the path hidden-second. Moved these files to delayed-roles to
avoid mixing with #1008. The [first results](first.txt) precede
the [selection and pooled-click](https://github.com/weals-theater/whales2human/commit/89d3cbb36199ede979bac47a80b076e19712be41)
and [assignment](https://github.com/weals-theater/whales2human/commit/59f5be310383285705edd8ad894d888113f8fd1b)
challenges. No parameter was tuned to rescue an outcome.

## What changed on the same clock

The anchor is the last wearer start known **one second earlier**.
Ask every 200 ms whether the recorder marks another wearer start
in the next 200 ms. Keep the tick even if another start intervened.
Reversing hidden role labels leaves the anchor index and anonymous
inputs unchanged in 9,826 training, 1,963 test and 2,488 May ticks
with recent marks. A second implementation checks the endpoint cases.
All times are at the recorder. A tag may hear multiple whales or echoes.

Training on seven dates gives 20,054 ticks and 675 positives. The
3,335 restored training ticks contain zero positives. Keep all seven
later dates out of training. Gain is the reduction in log loss per
1,000 ticks, averaged equally by date. Only the first three contrasts
were candidates. The intervals resample these seven dates 20,000
times. They are descriptive and do not account for repeated whales.

| Added information | Mean gain | Dates above zero | Worst date deletion | Date interval | Holm sign p |
|---|---:|---:|---:|---:|---:|
| Opening split by first IPI beyond pooled IPI counts (BP) | 1.503 | 5 | 0.710 | 0.269 to 3.234 | .227 |
| Any opening beyond pooled clicks (CA) | 0.146 | 6 | 0.101 | 0.053 to 0.252 | .188 |
| Both role flags beyond pooled IPI counts (BR) | 5.964 | 6 | 3.428 | 1.518 to 11.710 | .188 |

Six dates met both support floors. BP and BR meet the operational
thresholds. CA falls short of 0.2. None passes the statistical gate.
The worst single BP loss (0.378 nats) occurs on 091a at 14,618.2 s
after line 2656 with no flagged opening and a positive target.

| Recheck | BP | CA | BR |
|---|---:|---:|---:|
| Offset grid 100 ms | 1.322 | 0.246 | 5.537 |
| Alternate tags on two dates | 1.090 | 0.131 | 4.114 |
| Remove competing credits and refit | 1.408 | 0.146 | 6.117 |
| Add earlier pressure and rates | 1.476 | 0.153 | 5.940 |
| Drop 091a | 1.430 | 0.148 | 5.307 |
| Omit one training day, range | 1.022–2.387 | 0.102–0.153 | 5.548–6.029 |
| Later REC support, 3,935 ticks | 1.787 | 0.172 | 7.300 |
| Other 1,053 ticks on six dates | −0.318 | −0.076 | −1.236 |

Exclude 45 training and eight test credits in that sensitivity only.
A later mark in the anchor's REC from the horizon through t+10 s is
a retrospective screen. It cannot verify full annotation. An older
anonymous cue gains 0.030. Rotating the pulse flags within tag and
band click count loses 1.761 relative to P, but can break pulse counts.

## Which click carried the pulse?

The direct question is whether it matters **which** click was called
the first. Preserve every measured pulse and the exact number of
openings in the band. With k openings among m clicks, give each
k-subset the same weight. The main program counts subsets by class.
The check enumerates them. Both average **loss** with the fitted
P coefficients frozen. Choices across ticks need not form possible
whole codas. This is a diagnostic, without a randomization p-value.

The forecast input changes on only **209 of 4,988** ticks. Three
of 152 positives can change. Each has one marked opening with a
different IPI, defined as over 0.10 ms from the earlier wearer median.
All three are nonwearer-only by the table. Rows count the header as 1.

| Tag, forecast time (s) | Opening → target lines | Different / similar clicks | Extra expected loss if reassigned (nats) |
|---|---|---:|---:|
| 091a, 15,175.2 | 2688 → 2689 | 3 / 2 | 0.338 |
| 091a, 15,193.4 | 2696 → 2697 | 2 / 3 | 0.513 |
| 134a, 330.6 | 3912 → 3913 | 2 / 6 | 0.656 |

The first two share one REC. The three supply 0.338 of the 0.505
per 1,000 advantage over reassignment. The rest comes from negatives.
The shifted grid gives six informative hits, still only on those two
dates. These figures concern the assignment contrast, not the entire
1.503. With the same three flags computed from any click, only
the earliest, only the latest or the pooled gap rule of
[#879](../../theories/failed/burst-timing.md), gains over B are
0.842, −0.227, 0.117 and 0.867. Adding the actual opening split
to all four together gains 0.726. The gap rule disagrees on 250
ticks with **zero** hits. Of 0.635 gained over that rule, 0.357
comes from swapping inputs at fixed P weights. Refitting explains
the other 0.278.

## What the role controls say

| Earlier test | Assumption tested here | Before and after | Limit |
|---|---|---|---|
| [#794](../../theories/failed/marked-grid.md) | Recent roles affect only predictors | For the same anonymous flag the slope moves from +0.990 to −0.345 when issue also changes | Forecasts for one selection do not transport automatically |
| [#879](../../theories/failed/burst-timing.md) | A pooled pause can stand for an opening | 169 identical flags under known roles. Without recent roles, 164 binary flag disagreements and 250 pulse disagreements | No positive outcome separates the latter flags at the main origin |
| [#2616](../../theories/failed/join-pulse-clock.md) | One earlier pulse could help before three are available | BP +1.503. Add recent wearer starts and clicks to both sides and the increment is +0.136 | Different target from the 159 cases in #2616 |
| [#737](../../theories/current/wearer-join.md) | A forecasting gain measures information from the other voice | With the wearer controls the actual nonwearer flag still adds +0.588 on five dates with worst deletion +0.273 | Shared activity, source attribution and arrival remain open. Its conditional rate is unchanged |

A [review check](https://github.com/DenisSergeevitch/whales2human/pull/2884#pullrequestreview-6508115727)
by @DenisSergeevitch raised the sensitivity of the remaining pulse
gain to the grid origin. We repeated BQ versus BQV with the original
training ticks, shifting only the test grid by 100 ms. The gain
changes from +0.136126 to −0.085235 nats per 1,000 ticks. Five of
seven dates still favour BQV, but the average changes sign. See
the final three lines of [the replay](results.txt). This post hoc
check concerns the increment after supplying wearer history to both
models. The planned BP contrast stays positive on both grids.

Among 333 wearer-only cue ticks and 120 mixed ones there are no hits.
There are 22 hits in 233 nonwearer-only ticks. On those last ticks
BP contributes 1.141 on the full denominator. Knowing recent wearer
activity changes the comparison even there. A different first pulse
occurs on 27 of the 333 and 153 of the 233. A similar one occurs on
274 and 52 respectively. These categories may overlap. Splitting
BR by averaging the two possible insertion orders assigns 5.053 to
the wearer and 0.911 to the other flag. That split is model dependent.

With just counts and timing, adding a single bit for **any wearer
start in the past second** alongside the anonymous opening saves
15.863 over A, 12.953 and 4.706 on the May dates. This post hoc
benchmark uses a privileged bit and a longer window. It helps
specify a test for a future sensor. It does not establish who answered.

## Calibration and output key

[Calibration](calibration.tsv) makes 800,000 Gaussian panels, zero
errors. Even with perfect support, the seven-date operational gates
pass for 17.355% of zero-mean primary simulations. With Holm, seven
positive signs are required. At true means 0, 0.2, 1 and 2 and unit
SD, primary pass rates are 0.837%, 2.156%, 29.848% and 85.007%.
Any contrast passes at zero in 2.296%. Six dates also require
unanimity. The realized BP SD is 2.247. This simulation calibrates
the gate under one artificial model. It cannot exclude a biological
response. Wilson intervals describe simulation error only.

Read two-letter contrasts as loss of the first minus loss of the
second. Use [plan definitions](plan.md#information-ladder) for H,
C, A, B, P and R. O adds any opening to B. T is the stale cue on C.
L adds both roles to C. K and J use the gap opening and gap pulse
flags beside B. W and N mean wearer and nonwearer. U is the opening,
V its three categories (different, similar, unknown), Q the six
recent wearer controls. In the post hoc role block, W and N add one
role each to C, X adds W and U, I substitutes U for N at L weights,
Z adds the one-second wearer bit to A. In the pooled block X/Y/Z
use all/earliest/latest clicks beside B. D combines them and the gap
flags, E adds V. I uses gap flags at P weights. M adds expected
subset flags to B, T adds V to M, S averages loss over assignments.
The fixed-weight and refitted comparisons answer different questions.
