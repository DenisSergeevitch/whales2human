# T02 · A missed slow click can look like a pause

**There was no warning in any of the seven later forecasts.**
We asked if a second male's slow click just before another's next
expected click predicted a delay. In five reserved minutes there
were seven forecasts and **no warnings** under the fixed rule.
Even allowing every subset of 59 less certain candidates gave
at most one warning. Five were required. Retire this measurement
for that test. The behavioral question is unresolved.

[Plan, pilot and decisions](../../experiments/bleik-plan.md) ·
[Replay](../../experiments/README.md#bleik-slow-clicks) ·
[Shared rhythm](../current/shared-rhythm.md)

## A different recording

[Whalesafari Andenes, S382B](../../SOURCES.md#s382b-bleik-stereo)
recorded the encounter on 23 July 2011 using two hull hydrophones.
[Cosentino et al., S382B](../../SOURCES.md#s382b-bleik-stereo)
described three male sperm whales and orcas. This is separate
from the 2005 tags in [#378](https://github.com/DenisSergeevitch/whales2human/pull/378).
Here the observable outcome is another acoustic mark at the ship.
Both channels hear the same encounter.

Use the article's minute clock. Pilot from file second 4320 to
4500, then hold back 4500 to 4800. Stop at approximately 17:17
before the reported mixture of calls near the end. A minute label
cannot separate species or fix an exact transition. The paper's
total covers a longer period. Neither the audio file nor this
calculation supplies the authors' event labels.

Their approximate size estimates and conversion from pulse spacing
motivate three candidate bands around 5.0, 6.6 and 9.75 ms (±.65).
The within-click interval can vary with orientation and reflecting
surfaces. A band can pool animals or split one. We use no turn order
to form these bands. A jointly detected sound could still be an
orca, a reflection or vessel noise. A recorder cannot tell us what
each whale heard.

## Find possible callers before asking who follows

Measure a local peak independently on each channel. Require a
1–12 kHz RMS peak ≥5 times its previous second's median, dominant
within 40 ms either way. Pair peaks within 15 frames of 21 samples
(7.14 ms), a screen rather than a range measurement. Starting 100
samples before the peak frame, autocorrelate 2,100 **raw** samples.
Require a peak at 177–495 samples with normalized value >.12 on
both, the same band, agreement within .35 ms and no sample at
≥.999 of full scale in absolute value. Count from 60 ms after the
later peak frame starts. This covers the measurement and peak test.
The [pilot log](../../experiments/bleik-plan.md#pilot-inspection-on-43204500-only)
records weaker variants and why we replaced the use of future noise.

| Interval | Peaks L / R | Paired | Near full scale | Weak | Outside bands | Different bands | Lag disagreement | Kept by band |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Pilot | 397 / 526 | 80 | 3 | 44 | 23 | 0 | 2 | 0 / 0 / 8 |
| Later | 772 / 859 | 188 | 19 | 59 | 58 | 8 | 6 | 3 / 7 / 28 |

Shifting the second channel by ±1 through ±10 s retained at most
0 / 0 / 1 and 1 / 0 / 2 respectively. Four later passes have a
half-lag correlation exceeding 75% of the selected peak on at
least one channel. Simultaneity is easier to show than identity.

## What could the sound have predicted?

Repeat B's most recent 2–4 s interval. Half a second before it is
due, predict no B mark in the next 1.25 s. Raise that probability
by .15 if another band arrived in the second ending .10 s before
issue. Cap at one. Use the ten closest finished pilot trials on
recent pace, counts on both sides and B level, with one added
example of each outcome. Use only earlier trials in the pilot.
In practice all four pilot trials enter each later forecast,
so its baseline is .50. Shared activity and detectability remain
strong alternatives. No case gets the increase.

| Interval | No prior pace | At edge | Early B | Decisions | Empty | Context → adjusted Brier | Always add | Expect B on time |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| Pilot | 4 | 0 | 0 | 4 | 2 | .32090 → .32090 | .30465 | .50000 |
| Later | 30 | 1 | 0 | 7 | 3 | .25000 → .25000 | .29393 | .42857 |

All decisions are from the longest band. Moving the cue 1.25 s
earlier or reversing the adjustment leaves these scores unchanged.
Circular shifts tie or beat the later score in 269/300 positions.
The date supplies no comparison with a real warning. Equal scores
when the rule never fires carry no evidence of equal behavior.

## Four of five empty windows contain a rival

Search only for another pair in the same band on both phones,
≥10 times the local median on each, within 150 ms of the due
time. Times below are seconds on the availability clock.

| Block | B frame at 2,100 frames/s within block | Rival relative to due time | Why discarded |
| --- | ---: | ---: | --- |
| Pilot | 87509 | −59 ms | correlation .114 on one phone |
| Pilot | 104462 | −58 ms | 9.637 vs 10.068 ms |
| Later | 285221 | −33 ms | lag disagreement |
| Later | 314766 | none | no same-band pair in window |
| Later | 510762 | +26 ms | five samples near full scale on one phone |

## Could a different filter produce five warnings?

| Later screen | Number of warnings | Interpretation |
| --- | ---: | --- |
| Fixed rule | 0 in 7 decisions | Forecasts scored above |
| Relax correlation and spacing agreement within a band, retain clipping exclusion | At most 0 | Search over possible subsets |
| Also admit peaks near full scale | At most 1 | Search over possible subsets |

The last two rows are bounds on possible counts. Neither adds
a decision to the first row. The second row is a review check
using the same veto on all three peaks.

Dropping the correlation, agreement and clipping filters leaves
16 and 59 paired marks agreeing on band. Enumerate **every** pair
of these marks in the same band 2–4 s apart with complete history
and follow-up, allowing even intervening marks to be dropped. Any
subset of this list must use one of those prefixes. Ten pilot and
28 later prefixes are possible. Zero and one respectively admit
even a single other-band mark in the cue interval.

Only the last row admits a triple. It uses 4743.220 and 4745.927 s
as B history. The putative A at 4747.511 s has a stronger correlation
at half the chosen spacing on **both** phones (.199 vs .151 and
.208 vs .197). Without requiring complete follow-up three more
prefixes could qualify near the cutoff. The ceiling applies to
these fixed peaks, bands and window. Recovering other peaks or
changing assignments could give a different result.

## Echo challenge

Plant the same short pulse in both channels with a 20-sample
lag, on the real background, once per second. Cycle the three
spacings. Count a detection in the intended band within 15 ms.

| Block | Single pulse | Pulse plus one replica | Three pulses |
| --- | ---: | ---: | ---: |
| Pilot | 0/178 | 165/178 | 166/178 |
| Later | 0/298 | 280/298 | 281/298 |

One later single pulse registered in a different band. A single
delayed copy passes nearly as often as the three-pulse construction.
This is a counterexample to identifying sources by channel agreement
alone. It does not show how many real marks were echoes.

A second reader used PCM integers and direct autocorrelation.
It reproduced all 268 pair decisions, the eleven forecasts'
timing, cues and outcomes and the relaxed ceiling. New tests
need per-click source assignments independent of echoes, multiple
exchanges and a recording clock at the potential recipient.
