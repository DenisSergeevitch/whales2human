# T-132 · Does a whale's next pitch cycle run late after a coda?

**A 300 ms delay improved only 90 of 213 development forecasts.**
The whale could already be following a slower pitch cycle. On April 29
the delay won all seven times, each time at the model's slowest
allowed rhythm. Extending the range from 0.20–0.40 to 0.15–0.40 Hz
made the delay lose on every date. Mean correlation fell by .0856
with the delay in development and by .0921 on transfer.

There is a way to see the problem without any whale data. Generate a
smooth wave that repeats every 5.56 s. Ask a model whose longest period
is 5 s to continue it. The model runs ahead. Delaying its forecast
can make it look better even when the wave never slowed down.

## What was measured

A tag worn by B recorded the first click of a short series attributed
to another whale, A. At that instant we used B's last 12 s of pitch
(nose-up or nose-down angle) to predict the next four seconds of
oscillation. Would allowing a short interruption help? A delay can
change timing even if the number of cycles stays the same. Compare
the [rhythmicity test](https://github.com/DenisSergeevitch/whales2human/pull/96)
and [stroke counts](https://github.com/DenisSergeevitch/whales2human/pull/106).

We aligned [Assayag et al.'s retagged Dominica calls](../../SOURCES.md#s19a-retagged-deployment)
with [Jacobs et al.'s 10 Hz movement records](../../SOURCES.md#s06-depth-and-posture).
Use one tag per date, the views from [T-37](../current/entry-motion.md).
We kept the [six spent dates](../../experiments/README.md#which-recordings-count)
out. April 12, 2016 was held back for this question. These encounters
have appeared in other studies. This is exploratory.

The [first plan](https://github.com/ildarshidullin-png/whales2human/commit/dbc04d912f3bd5d187d6310376f612d31f711ab2)
required a clear prior cycle. Fit a straight trend plus a wave from
0.20 to 0.40 Hz in steps of .01 Hz. Require amplitude ≥1° and at least
half the variation left after removing the trend explained by the wave.
At the last sample strictly before arrival, predict the wave 5–44 samples
ahead. Compare with the same prediction running three samples late.
Score correlation with observed pitch after removing a line separately
from each curve. Higher means closer timing and shape. A win can still
be a poor forecast.

| Start date | Tag | Forecasts | Delay wins | Ordinary | Delayed | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 5 | 1 | .3006 | .0102 | −.2904 |
| 2014-04-24 | 114b | 10 | 5 | .5529 | .5331 | −.0198 |
| 2014-04-29 | 119b | 7 | 7 | .1009 | .3981 | +.2972 |
| 2015-03-02 | 061b | 93 | 33 | .3835 | .3110 | −.0725 |
| 2015-03-19 | 078a | 17 | 10 | .2021 | .2643 | +.0623 |
| 2015-03-26 | 085a | 23 | 15 | .4877 | .5631 | +.0754 |
| 2015-03-31 | 090b | 58 | 19 | .4232 | .3689 | −.0543 |
| **Equal weight per date** | | **213** | **90** | **.350118** | **.349820** | **−.000297** |
| 2016-04-12 transfer | 103a | 23 | 14 | .388356 | .401037 | +.012681 |

The planned gain was ≥.03 in both stages. A nonpositive gain on a
supported stage defeats the prediction. Of 128 ways to reverse the
signs of the seven date gains, 65 did at least as well. Dropping one
date at a time gave −.0499 to +.0481. Dropping the largest (March 2)
gave +.0117. The small transfer gain changed to −.0454 without one
recording, `sw103a002_11740`. It cannot establish replication.

## Counterexample to a timing interpretation

On 119b, CSV row 3634, correlation rose from −.1542 to +.5609 with
the delay. The preceding motion alone could account for the apparent
benefit. After the development run we extended the fit down to .15 Hz,
keeping the exact same events. This row's best frequency changed from
.20 to .18 Hz and the gain became −.0115. On the other hand, row 3638
still improved slightly. Six of seven fits on that date moved below
.20 Hz. Ordinary correlation rose to .7190 and delayed to .6870.

The [extended check](../../experiments/pitch-delay-plan.md) was fixed
[before transfer](https://github.com/ildarshidullin-png/whales2human/commit/f10dec0df7bf47d356754dcde4b3006495953dc2).
65 of 213 development and 10 of 23 transfer fits moved below .20 Hz.
Delayed minus ordinary correlation became −.085631 and −.092117,
respectively. The original grid gave −.01767 on its 121 interior
development fits, with the remaining 92 at the lower edge.

**After transfer** we tested a 3° synthetic wave at 360 equally spaced
starting phases. The columns count phases where the delayed prediction
was closer. The 360 phases describe the same constructed waveform.

| True rhythm | True delay | Original grid | Wider grid |
| --- | ---: | ---: | ---: |
| .18 Hz | None | **360/360** | **0/360** |
| .18 Hz | 300 ms | 360/360 | 360/360 |
| .30 Hz | None | 0/360 | 0/360 |
| .30 Hz | 300 ms | 360/360 | 360/360 |

This demonstrates a failure mode of the measurement. It cannot
establish the true rhythm of an animal, or rule out a real delay.
In fact, when we shifted the **measured** target by 300 ms, gain rose
to +.0581 in development and +.0511 on transfer under the original
rule. With the wider grid it rose but remained negative (−.0172 and
−.0335). This comparison can miss a known shift on irregular traces.

## Does the click have to be there?

- At 52 calls we could match a nearby time on the same tag with similar
  prior rhythm, phase, speed and depth and no marked start within 5 s.
  Gain at calls was −.0552 versus +.0424 at references, a difference
  of −.0976 with dates weighted equally. 161 calls had no match and
  none of the 23 transfer cases matched. Missing marks cannot prove
  silence. The reference can occur later and is used only for comparison.
- Moving the forecast five seconds earlier gave +.0572 and +.1002,
  respectively. Those earlier outcomes overlap the history used to
  select rhythmic cases. This is a timing check with selection bias.
  Advancing instead of delaying gave −.0779 and −.0719. No lag on the
  planned ±.5 s grid improved mean development correlation by .03.
- Excluding interleaving and nearby calls by the wearer left 82 and
  15 cases with gains −.0346 and −.0059. Changes already in progress
  and common activity remain possible.

## Whose clicks reached the tag?

The non-focal labels are retrospective. The tag is our arrival clock.
A direct path, individual identity and hearing by B are unverified.
No raw waveforms were reclassified. Competing clicks, echoes and
smoothing of sensor measurements could affect this short window.

Following [#76](https://github.com/DenisSergeevitch/whales2human/pull/76),
we checked the same sequence of gaps on another tag after scoring.
18 forecasts had a unique counterpart labeled focal there, versus
zero moving the offset by 30 s. The two cases on the disputed
[119b recording](https://github.com/DenisSergeevitch/whales2human/pull/71)
gave +.1390 and the 16 on 090b gave −.0789. Both groups lost on the
wider grid.

On 090b, row 2404 matched focal row 2119 on 090a. The offset
between onset times (090a minus 090b) was +1449.7633 s. The largest
gap difference was .1750 ms. Before the first click at 11588.5897 s
on 090b, pitch had already risen from −5.01° at 11585.6 s to +5.78°
at 11588.5 s. The match supports the cue timing but cannot establish
a new response. Delaying the forecast lowered correlation from
+.5723 to −.0893.

A separate check required the median spacing of pulses **within**
clicks to differ from the wearer's typical value by more than .10 ms.
Eight of the 18 linked cases survived. Across all tags the screen gave
+.0173 on 122 development cases and +.1313 on 13 transfer cases.
The latter stayed positive after each recording deletion. Removing
119b reversed the development effect to −.0291. Pulse spacing can
already influence labels and can differ across instruments
([#85](https://github.com/DenisSergeevitch/whales2human/pull/85)).
This subset deserves independent data before interpretation.

## Accounting

The initial inventory counts selected views only. Exclusions proceed
left to right. Marks count the recoverable prefix up to the first
missing or nonpositive interval, with at most 40 gaps per row. Twelve
development rows were truncated. We keep their onsets. Forecasts are
at least five seconds apart. All retained windows have follow-up.

| Stage | Recordings | Marks | Rows | Wearer | Conflict | Prior start ≤1 s | Coverage | Rhythm | Spacing | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 99 | 13,854 | 2,423 | 848 | 13 | 415 | 24 | 825 | 85 | 213 |
| Transfer | 14 | 659 | 134 | 47 | 0 | 15 | 0 | 40 | 9 | 23 |

50 and 9 recording segments contributed. Within-day windows can share
history. Seek new synchronized recordings with raw audio on both tags
and independently timed movements. First verify the extrapolation on
segments without a marked entry across the full observed range of
rhythms. Then test for a new delay after a verified incoming click.

[Replay and checks](../../experiments/README.md#pitch-delay)
· [Log](../../LOG.md#contributions) · [PR #132](https://github.com/DenisSergeevitch/whales2human/pull/132)
