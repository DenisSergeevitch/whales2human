# T-3377 · Do fading clicks warn of a missing beat?

**Inconclusive.** On two winters at the same Canadian recorder site,
the detector missed the expected beat after **80 of 331 fades** and
**82 of 331 matched controls**. Giving each week the same weight, the
difference was **+5.88 percentage points** one winter and **−2.26** the
next. Both intervals include zero and the predicted five-point increase.
We would not use the warning to discard observations.

26 December 2026 · @AlexandrYZ with OpenAI Codex · [#3377](https://github.com/DenisSergeevitch/whales2human/pull/3377)
· [First plan](https://github.com/AlexandrYZ/whales2human/blob/002ab09c595778271182f04198bb652475a7d685/experiments/fade-warning/plan.md)
· [Winter plan](https://github.com/AlexandrYZ/whales2human/blob/6ce232afc88c439b196640684fb2cc3dd2248485/experiments/fade-warning/extension.md)
· [Replay](../../experiments/fade-warning/README.md)

## Two winters on dates outside the first test

The first test at stations 4 and 6 had too few matches. We then
committed to a larger repeat at station 17 with the same rules and
separate dates. Both winters passed the coverage requirement. There
were matches on 55 of 128 sampled dates in winter one and 62 of 128
in winter two. Each had 78 recordings with matches.

| Winter | Pairs / weeks | Empty after fade vs control | Equal-week rates | Difference, points (95%) | Omit one week |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2015–16 | 168 / 26 | 40 vs 39 | 34.26% vs 28.38% | +5.88 (−5.65 to +18.16) | +2.11 to +8.11 |
| 2016–17 | 163 / 24 | 40 vs 43 | 27.08% vs 29.34% | −2.26 (−14.51 to +9.84) | −5.26 to −0.18 |

The pooled counts give each pair a vote. In the planned comparison,
a week with one pair has as much weight as the busiest week (15 and
16 pairs respectively). Empty windows were more frequent after a fade
in 9 weeks of each winter, less frequent in 7 and 9, and tied in 10
and 6. Each winter kept its sign when any week was left out.

### What happens when the last peaks are nearly equally loud?

| Planned check | Pairs | Empty after fade vs control | Equal-week difference, points (95%) |
| --- | ---: | ---: | ---: |
| Final levels within 0.5 dB, winter one | 106 | 15 vs 23 | −11.90 (−24.41 to −1.24) |
| Final levels within 0.5 dB, winter two | 122 | 27 vs 35 | −9.84 (−25.20 to +5.19) |
| Look for weaker returns, winter one | 168 | 16 vs 11 | +3.81 (−1.35 to +11.22) |
| Look for weaker returns, winter two | 163 | 14 vs 8 | +3.94 (−1.54 to +9.33) |

**The closer matches went against the warning both times.** The
first winter's positive count difference came from pairs removed by
this check. Looking at those excluded pairs afterwards, fades had 25
empty windows against 16 among 62 pairs, then 13 against 8 among 41.
Their last peaks averaged 0.35 and 0.34 dB weaker than controls,
compared with gaps of only 0.01 and 0.02 dB in the retained pairs.
Residual differences in level could matter. Selecting closer matches
also changes which histories contribute. These checks cannot tell
whether fading itself protects against a missed detection.

Dropping the return threshold from 9 to 6 dB filled 50 of the 80
empty fade windows and 63 of 82 empty control windows. Some weaker
peaks may be unrelated noise. Neither threshold measures silence.

## First test

The first test was **inconclusive**. Neither station reached 100
pairs. Of 80 sampled dates each, 15 at station 4 and 10 at station 6
had matches. The largest weeks supplied 5 and 7 pairs. At station 6
six of the eight informative weeks had the same count in both groups.

| Station | Empty after fade | Empty in controls | Equal-week rates | Difference, points (95%) | Omit one week |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4 | 6/29 | 10/29 | 26.94% vs 42.22% | −15.28 (−47.50 to +18.06) | −25.76 to −7.58 |
| 6 | 8/24 | 7/24 | 34.20% vs 29.73% | +4.46 (−5.36 to +18.75) | −2.04 to +7.14 |

**Both outcomes happened at nearly identical final levels.** On
3 September 2015 in AMAR373 at 08:03:56 UTC, the fade at frame 3628
ended at 13.33 dB and a mark followed on time. The control at 8290
ended at 13.35 dB and missed. On 23 September at 02:03:56 the fade
at 11862 ended at 13.17 dB and missed, while its control at 17859
ended at 12.98 dB and hit. The empty windows in both examples filled
when the target threshold fell to 6 dB. Frame numbers locate the
fourth peak, starting at zero.

## What the warning means

An observer might mistake a weak or delayed detection for a whale
pausing to listen. If recent clicks are getting quieter, should we
flag the next beat as especially unreliable? The main rival is simple.
The last peak may be close to the detection threshold, and a louder
past may add little once that last level is known.

[T-241](../failed/pulse-risk.md) compared missed returns with another
path's irregularity in Hawaii. [T-1877](../failed/bearing-loss.md)
asked about track loss and direction on ADEON. Here we test a
warning from one channel, without assigning a second animal.
The [comparison guide](../current/chance-summary.md) discusses how
apparent effects can arise from the baseline. We compare nearby
histories in the same file, with the same detector and similar final
levels, background, pace and regularity. Matching is retrospective.
Only the warning is available at the time of the forecast.

- Use four consecutive peaks in the 2–3.5 kHz band with intervals of
  350–1,000 ms. The longest can exceed the shortest by at most 25%.
  Decide after the fourth peak's 100 ms look-ahead.
- Warn when the last peak is at least 3 dB below the mean of the
  previous three, each measured relative to preceding background.
  Compare with one unused history without the warning in the same
  two minutes. Require at least five seconds between fourth peaks.
- Predict **at least five percentage points more empty windows** after
  a fade. A window is empty if no detected peak falls within 15% of
  the median interval on either side of the expected beat.
- Count matched pairs within UTC weeks and average the weeks equally.
  Resample whole weeks for 95% intervals. Require at least 100 pairs
  in ten weeks in each deployment of a test before deciding. Each
  test stands alone. The [plan](../../experiments/fade-warning/plan.md)
  gives the full decision rule and every detector and matching limit.

## Which observations are independent?

[JASCO Applied Sciences via NOAA NCEI](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada)
supplied daily sperm whale detections and the original 8 kHz sound.
Each two-minute excerpt begins at the start of a different recording.
Daily flags select dates, so these are conditional estimates on days
flagged as active. A flag does not assign a peak to a species.
The [first inventory](../../experiments/fade-warning/inputs.csv)
contains four excerpts per date. The [winter inventory](../../experiments/fade-warning/extra.csv)
contains eight. No date is in both, including across stations.
No training, held-out label tuning or replacement of quiet excerpts.

The [air-gun studies](../../discoveries/air-guns.md) used station 17
during survey seasons excluded here. [T-2865](../current/went-quiet.md)
used station 5. Other recorders can share regional conditions.
Station 17 contributes two winters at one site. Dates and instruments
are distinct, but animals could return. Repeated windows can share
peaks, and uncertainty across weeks may miss longer persistence.

## Accounting for every history

| Station and sensor | Files | Marks | Quartets | Clip / irregular / edge exclusions | Fades / controls | Unmatched fades / controls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 · AMAR373 | 320 | 22,162 | 21,202 | 321 / 19,693 / 4 | 41 / 1,143 | 12 / 1,114 |
| 6 · AMAR508 | 320 | 16,868 | 16,432 | 0 / 15,605 / 3 | 38 / 786 | 14 / 762 |
| 17 · AMAR383 | 1,024 | 79,449 | 76,377 | 1,029 / 69,401 / 36 | 236 / 5,675 | 68 / 5,507 |
| 17 · AMAR505 | 1,024 | 72,598 | 70,775 | 4 / 65,102 / 25 | 238 / 5,406 | 75 / 5,243 |

[All first-test dates](../../experiments/fade-warning/dates.csv) ·
[All winter dates](../../experiments/fade-warning/winter.csv).
All 2,688 excerpts decoded in full with distinct sample hashes.
A second calculation reproduced every matched frame pair and outcome
(53 first, 331 winter). Truncating the sound at the first qualifying
decision preserved the observed peaks and levels in all 132 and 657
files with an eligible history. Codex designed, ran and checked the
analysis. No independent human review.

A single hydrophone cannot distinguish a weak direct click, a reflection,
a different train, a change of pace or a real pause. The next test
needs synchronized receivers on new dates. Choose histories on one,
then independently mark whether the same source continued on the others
without seeing the fade labels. This could separate a detection failure
from a real change in timing. No individual, hearing or listener response
is established here.
