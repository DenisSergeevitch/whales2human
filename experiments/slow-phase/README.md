# Does a delay survive a missing second?

[T-2827](../../theories/current/slow-click-beat.md) · [#3723](https://github.com/DenisSergeevitch/whales2human/pull/3723) · @ormeilu · 27 December 2026 · [Plan at 3b3e174d2a](https://github.com/ormeilu/whales2human/blob/3b3e174d2ac347eb125ac482c6cb1a8a5e3877db/experiments/slow-phase/plan.md) · [Output](output.txt)

**A fixed 20 ms delay made the next three detectable hunting clicks harder to predict.** On 110 matched pairs the mean absolute phase error rose from 82.95 to 87.05 ms after the slow click and from 83.67 to 86.45 ms in an earlier window of the same hunting train. The difference in gains was **−1.32 ms** (descriptive 95% range −6.63 to +3.98). The test also struggled to recover a delay we added ourselves. It cannot say whether a whale responded.

## Which clicks were missing?

The [slow-click guide](../../theories/current/slow-click-summary.md) describes a short loss at the recorder. [#3075](../recheck-slow-click-mask/plan.md) found that intervals near the loud click could still enter the pace estimate. We used only three earlier hunting marks, ending at least a quarter second before the slow click. As in [#3218](../recheck-slow-click-recorder-loss/plan.md), we skipped slow ticks consistent with interpolation. Each remaining isolated tick needed an earlier comparison with the same time since the last reference mark, two similar previous gaps and no slow tick within the six-second window. See [exact rules](plan.md#freeze-the-comparison).

Across 804 cases in 509 recordings there were 44,552 hunting marks and 8,889 slow ticks counted by case. Of 7,281 interior ticks, 1,547 could be fills, 49 lacked the full span, 395 had competition, 4,165 lacked the required recent rhythm and 963 had no earlier match. The **162 matches** came from 106 cases, 96 recordings, 71 dates and 37 weeks. Each comparison center was distinct within case, though only 138 distinct last reference marks underlay them (checked afterwards).

| Time from center, seconds | Marks after aligning to A | Marks in earlier windows | Difference per window, equal weeks |
| --- | ---: | ---: | ---: |
| −0.25 to 0 | 73 | 78 | −0.075 |
| 0 to 0.25 | 64 | 79 | −0.103 |
| 0.25 to 0.50 | 75 | 79 | −0.057 |
| 0.50 to 0.75 | 81 | 80 | +0.094 |
| 0.75 to 1 | 75 | 84 | −0.123 |
| 1 to 1.25 | 82 | 78 | +0.139 |

All six ranges include zero. The first quarter had 15 fewer detections, but the difference changed sign twice more after the first half second. There is no precise recovery time here. We cannot count actual missed emissions. Blanking the full first second removed **295 marks in 151 real windows and 322 in 146 controls**. Among 143 pairs with a later mark on both sides, median time to first detection was 313.4 versus 252.1 ms before blanking and 1,227.9 versus 1,230.7 ms afterwards. This shows how the first visible click can move without any change in the underlying train.

## Where the beat fell

Project the two-gap mean forward from the last reference. For each of the first three marks from 1 to under 3 seconds, phase is its signed distance to the nearest projected beat. Whole missed cycles do not accumulate as delays. A gain is the reduction in absolute error if all predicted beats move 20 ms later. Each pair gets one vote within its week, then weeks get equal weight. Ranges use the week means and can miss dependence across weeks.

| Mark | Phase after A, ms | Earlier control, ms | Difference in gains, ms |
| --- | ---: | ---: | ---: |
| First | +4.53 | −21.77 | −1.19 |
| Second | −4.86 | −9.03 | −2.82 |
| Third | −7.78 | +4.90 | +0.05 |

Only 110 pairs had three marks in both windows (68 cases, 63 recordings, 45 dates, 28 weeks). Another 29 had three only in the control, 16 only after A and seven in neither. Assigning the maximum possible losses or wins to these 52 leaves −17.85 to +16.44 ms across all 37 weeks. Follow-up can select steady trains.

The forecast missed both the positive real gain and the +2 ms paired target. There were 36 paired wins, 30 ties and 44 losses. On AMAR511.20220721T044110Z, case 1, slow tick 10 counting from one, the three marks were 34, 100 and 159 ms early while the matched control marks were 75, 79 and 76 ms late. The delayed forecast lost the full 40 ms contrast. By export the contrasts were −1.45 (34 pairs), −2.17 (39) and −0.19 ms (37). Omitting the week of 12 August 2024 gave −1.07 ms on 95 pairs.

The last gap had already lengthened relative to the preceding gap by 2.41 ms more in real windows (−3.38 to +8.21). The pre-cue gain contrast on 47 complete pairs with marks in both preceding quarters was **+5.89 ms** (−2.79 to +14.56). That larger lead precedes A at the recorder. The plan left the pre-cue denominator implicit. Including incomplete pairs afterwards gave +6.13 ms on 62 pairs. Differences in local pace remain plausible.

## Can this test see a delay?

Moving every control mark from its center onward by 20 ms before blanking raised the gain by only **0.08 ms** (−1.84 to +2.00) over the original control, 139 pairs in 33 weeks. There were 95 ties. Even an actual shift can leave the gain unchanged when marks remain well to one side of both candidate beats.

**After scoring**, we checked which marks survived. In four windows a mark from 980 to under 1,000 ms entered the scored triple after the shift. Their contrast was −20.52 ms. The other 135 gave +1.37 ms across 32 weeks. Keeping all denominators and setting the four contributions to zero gave +1.23 ms. Neither calculation replaces the planted result. A further timing check moved the B stream by ±0.1 ms relative to A, leaving matches and the primary score unchanged. This tests export precision alone.

The [source method](../slow-click-beat/beat.py) separates directions and screens echoes, but assigns cases from whole rows. Another whale or an echo could enter either stream. The control may still reflect an earlier pulse or different prey conditions. A direct path to the recorder would precede a response routed via B, but the arrival at B could be later than our entire window. The forecast is conditional on retrospective labels. It cannot distinguish an unheard pulse from a variable response or a delay of a whole beat.

**Next test.** On new synchronized tags, identify B's own clicks independently and measure the arrival of A on B. In a separate calibration set track known click identities through artificial loss and shifts, including clicks near the mask edge. Require recovery of the planted delay before interpreting a failed forecast.

## Replay

From the repository root with Python 3.11 or later, standard library only, no download or manual selection needed.

```sh
python3 -I experiments/slow-phase/score.py
python3 -I experiments/slow-phase/check.py
```

OpenAI Codex wrote the plan, analysis and a second implementation after seeing the score. The latter uses sorted searches and distances to explicit grid points. The match keys and absolute errors agreed for all 162 pairs in a local comparison. Both give −1.3211 ms and a planted +0.0790 ms. The first program checks an exact 500 ms clock and tests removal and insertion at the blank boundaries. This checks arithmetic on spent dates.

[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) · University of New Hampshire and JASCO Applied Sciences, [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI (2025). @yesetsissenov located the archive, @abarsegov built the T-2038 detection and direction tables and @maxim-k released the [three timing exports](plan.md#what-is-observable). Only those existing summaries were read. No audio or source rows redistributed.
