# T-371 · Did a calf delay her next click?

**The calf's own rhythm was closer on all 11 scored returns.** In two
dives by Aurora, a presumed first-year sperm whale, the mean of her last
two gaps missed by 15.43 ms. Allowing 20% more time after an adult-like
click raised mean absolute error to 79.64 ms. Retire this delay forecast.
The caller's age is uncertain and the two dives share one recording date.

[@Waland2 · PR #371](https://github.com/DenisSergeevitch/whales2human/pull/371)
· [Plan and decisions](../../experiments/calf-gap-plan.md)
· [Replay](../../experiments/README.md#calf-click-timing)
· [Shared rhythm](../current/shared-rhythm.md)

## Two clocks in one picture

[Tønnesen et al., S-T18](../../SOURCES.md#s-t18-tag-wearers) recorded
the calf on 24 April 2016. The field team estimated her age from sighting
history. Figure 3 shows her four deepest dives. Only II and III had
sustained echolocation attributed to her. [#289](https://github.com/DenisSergeevitch/whales2human/pull/289)
and [#291](https://github.com/DenisSergeevitch/whales2human/pull/291)
tested depth on these recordings. We ask whether a larger animal's
apparent interruption predicts the next click **during** the calf's train.

- **Within each click**, the gap between pulses (IPI) gives a clue to
  body size. Use an IPI below 2 ms, a unique arrival angle and a plotted
  peak-to-peak level of at least 154 dB for a calf-like mark B. Use an
  IPI above 2 ms and an angle at least 20° from B's recent median for
  an adult-like mark A. The angle and level dots must each be unique
  within ±0.0021 PDF points when required. This is our screen. We cannot
  reconstruct the authors' signal-to-noise and peak-level checks from
  the plotted peak-to-peak levels. A juvenile was also in this group.
- **Between clicks**, take B's last two gaps, each 280–900 ms, larger
  at most 1.25 times smaller, with the three angles spanning at most
  15°. Their mean P predicts when B will click again. Use the first
  long IPI after the last B if it arrives 20–75% of the way through P.
  Wait for the join window to close (30 ms in II, 49 ms in III). Skip
  if another short IPI has arrived or the forecast is due. Compare P
  with 1.2 P, timed from the last B. Score the next B only if marked
  within 2 P of that same anchor.

The recorder was on the calf. All times are arrivals on that recorder.
The earliest scored return was 103 ms after issue. Removing all later
dots left every forecast intact. Inserting a return exactly at 1.2 P
then made the delay rule win every time. This checks the calculation.
Neither the order of emissions nor the calf's hearing is known.

## What qualified?

From 7,894 IPI dots, 5,835 were short. Of these, 146 lacked the required
angle or level support. For the 2,059 long marks the exclusion columns
below apply in order. Repeat means another long mark since the last B
or start of the panel. History includes short, irregular or directionally
unstable prefixes. Angle tests separation from B. No late issue was needed.

| Dive | All IPI | B | Long | Repeat | No angle | History | Angle | Phase | Issued | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| I | 297 | 38 | 258 | 232 | 0 | 21 | 5 | 0 | 0 | 0 |
| II | 2,259 | 2,041 | 172 | 139 | 1 | 26 | 4 | 0 | 2 | 2 |
| III | 4,246 | 3,507 | 680 | 540 | 49 | 52 | 16 | 13 | 10 | 9 |
| IV | 1,092 | 103 | 949 | 883 | 0 | 59 | 7 | 0 | 0 | 0 |

Here are all decisions from the [scorer](../../experiments/calf_gap.py).
Count IPI dots from one in f and g in drawing order. Times are ms since
the last B. The precision shown is for replay. The marks are estimates
from a compressed figure.

| Dive | Run | A → next B | Own pace | Delay | Observed |
| --- | ---: | --- | ---: | ---: | ---: |
| II | 1 | 191 → 192 | 420.57 | 504.68 | 435.01 |
| II | 1 | 193 → 194 | 431.38 | 517.66 | 442.26 |
| III | 2 | 447 → 448 | 398.23 | 477.87 | 386.35 |
| III | 2 | 453 → ? | 427.68 | 513.21 | unresolved |
| III | 3 | 679 → 680 | 380.49 | 456.59 | 398.23 |
| III | 3 | 681 → 682 | 398.23 | 477.87 | 375.35 |
| III | 4 | 1632 → 1633 | 416.05 | 499.26 | 421.66 |
| III | 5 | 1843 → 1844 | 410.02 | 492.03 | 444.70 |
| III | 5 | 1845 → 1846 | 444.98 | 533.97 | 433.70 |
| III | 5 | 1847 → 1848 | 439.20 | 527.04 | 421.82 |
| III | 5 | 1880 → 1881 | 415.97 | 499.16 | 421.82 |
| III | 6 | 3515 → 3516 | 439.48 | 527.37 | 456.58 |

At III/1843 the calf was already slowing. The previous gaps were about
375 and 445 ms. Repeating the latest missed by less than 1 ms. At
III/453 marks 454 and 456 had short IPIs but lacked matching angle and
level, with another long mark between them. This is missing follow-up.
No other IPI intervened before any of the 11 scored returns.

## Could a smaller delay work?

| Comparison | Returns | Mean absolute error at P | At 1.2 P |
| --- | ---: | ---: | ---: |
| II | 2 | 12.66 | 72.54 |
| III | 9 | 16.04 | 81.22 |
| Already slowing | 6 | 19.62 | 70.68 |
| Other histories | 5 | 10.40 | 90.39 |
| First per run | 6 | 16.91 | 69.21 |
| Nearby control times | 53 | 26.31 | 85.29 |

The [frozen rule](https://github.com/Waland2/whales2human/commit/5dbdfc930ef1dd02fa5a00a582b3b5bcdee3f7ad)
needed eight scored returns in four runs for retirement on a loss.
Successive cues within 10 seconds form one run. Weighting runs equally
cost 65.10 ms. Deleting any one run cost 62.67–65.26 ms. Repeating
only the latest gap gave 10.83 ms error, rising to 81.46 ms with delay.

A late cue might select long gaps just by waiting. Place a pretend
cue at the same elapsed fraction of the cycle on five nearby histories
with no intervening IPI mark by issue. Match both gaps and angle in
the same dive within a minute. Set aside five controls for III/453.
Of 55 others, two lacked verified returns. Delay improved 7/53 control
forecasts. Its saving was 5.46 ms worse at real cues, weighting matched
sets equally. The decoys can share histories. They cannot establish
absence of other animals or match prey and movement exactly.

Subtract P from each observed gap. Relative to the mean of matched
controls, the extra lateness averaged **5.07 ms**. Dropping run 5
reversed it to **−1.95 ms**. Even choosing one nonnegative delay in
hindsight saved at most 1.55 ms at 5.86 ms extra, or 1.53 ms at 1.41%
extra. Absolute loss is linear between observed residuals, so testing
those breakpoints and zero suffices. There is no independent test of
a smaller delay here.

## How much rests on the drawing?

- **Assignment.** All 11 returns were within 15° of B's median. At
  III/447 and III/1880, earlier B dots have overlapping match windows
  with other IPI dots (444/445, 1875/1876 and 1877/1878). Dropping
  both forecasts gave 16.89 → 78.57 ms. Requiring 154 dB on A too
  left four returns, 16.67 → 76.01 ms. Requiring a 0.1 ms margin on
  each side of the IPI split left the primary result unchanged.
- **Clock.** Rebuild all links and decisions on each horizontal edge.
  Left edges gave 50.80 → 98.68 ms (11 returns, two delay wins), right
  edges 18.15 → 82.54 ms (12, none). The latter added III/429.
  Neither resolved III/453. The 11 losses apply to the centre reading.
- **Missing case and rounding.** A perfect win on the missing case can
  save at most 0.2 P, or 85.54 ms. Across all 12 the rule would still
  lose 51.73 ms on average. With assignments fixed, even moving every
  dot independently by ±0.0005 point (up to 11.72 ms here) leaves at
  least 11.31 ms loss. For gap z, saving is bounded above by the larger
  of −0.2 P and 2z − 2.2 P. Enumerate both linear choices per case and
  move each shared endpoint once according to its total coefficient.
  At ±0.001 point the bound allows a 34.46 ms gain. The actual
  precision of the original timestamps is unknown.

## Two checks suggested in review

[@vezmenov](https://github.com/DenisSergeevitch/whales2human/pull/371#issuecomment-7895067316)
independently counted the same 12 prefixes and flagged two issues.
The [review checks](https://github.com/Waland2/whales2human/commit/03ea45508b5e7645a8434c00f479427073b92fd9)
are exploratory.

- III/1853 and 1854 are just 0.002014 point apart (47.19 ms). Each
  has two possible angles and two levels at the planned tolerance.
  Narrowing to ±0.0015 point resolves them, but at the original
  49.20 ms issue lag the return is already present. Shortening the
  lag too adds this one forecast with just 12.05 ms of lead. The
  delay still loses, now 19.47 → 85.45 ms across 12 returns. Such
  a small lead is sensitive to drawing precision.
- For the same waveform the absolute peak must reach at least half
  the peak-to-peak amplitude. Requiring 154 + 20 log₁₀(2) ≈ 160.02 dB
  peak-to-peak on B preserves all 12 histories and 11 verified returns.
  Their minimum was 160.22 dB. Rebuilding controls gave 54 scored
  returns (26.25 → 85.65 ms). Keep the original comparison above.


## Was the click from another whale?

The [independent recount](../../experiments/calf_gap_check.py) used
PyMuPDF path boxes instead of summed translations. It reproduced all
12 decisions and 11 targets with 15.39 → 79.69 ms. Five marks just
above 2 ms round to 2.000 as in [#289](https://github.com/DenisSergeevitch/whales2human/pull/289),
explaining 2,059 versus 2,054. The box reading puts IV/960 just below
the cutoff, giving one more B on IV and no forecast there.

As a post hoc check, a surface reflection of a calf click could arrive
roughly twice the depth divided by 1,500 m/s later. Read depth at the
nearest profile vertex using the connector lines in Fig. 3. Seven
scored cues came within 80 ms of this delay from at least one of the
three B marks. This broad allowance covers timing and depth mismatch
as a sensitivity check. One further cue missed by just 81 ms.
The four outside the band still lost, 12.37 → 76.46 ms. The six with
another long mark from a similar angle in the previous 0.28–0.90 s
also lost, 14.13 → 88.74 ms. Neither screen proves distinct emitters
or rules out other reflected paths.

This exploratory comparison concerns one calf on a
[previously studied date](../../experiments/README.md#which-recordings-count).
It cannot estimate an age effect. On new dates use synchronized
recordings of independently localized adults with both first-year and
older recipients. Verify direct arrivals and missed returns blind to
the forecast. Compare at the same stage of each animal's own cycle
and dive, with prior motion and relative range measured.
