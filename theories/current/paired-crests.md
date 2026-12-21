# T-573 · Do repeated peaks predict repeated peaks?

**Inconclusive.** Nine test starts had usable openings on both sides.
None followed an opening with two peaks. Even a forecast that always
said zero would have made zero errors. We cannot estimate what changes
when the other whale clicks in repeated bursts.

## Why score the opening?

A longer pursuit allows more rises and falls. At the instant B starts,
we cannot know how long its buzz will last. So we ask about the first
eight complete half-second bins of each buzz. The inference is conditional
on later getting eight good bins. That selection is unknown at onset
and could itself depend on prey or behavior. A short record is missing
for this question. The full-buzz question remains open.

This [shared rhythm](shared-rhythm.md) test reuses the Norwegian tags of
[T-119](../failed/buzz-peaks.md). [#234](https://github.com/DenisSergeevitch/whales2human/pull/234)
showed how a flat step during a decline could inflate the count. We
require a rise followed by a fall, counting a plateau once. We ignore
repChange. The outcome here is acoustic. #119, #234 and #555 forecast
pitch variation, #150 peak position and #280 opening pace.

## What entered the comparison

We used Isojunno and Miller's [S101B](../../SOURCES.md#s101b-buzz-tables)
wearer marks and rates, with the [recording origins](../failed/search-time.md#recording-origins)
checked by #148 and #127. The corrections relative to attachment are
−7200 s for the 2005 trio, −282 and 0 s on July 1, 0 and +5 s on July 5.
[Recording times](../../SOURCES.md#s148m-norwegian-minute-records),
[2005 deployments](../../SOURCES.md#s95t-norway-deployment-clocks)
and [2017 runs](../../SOURCES.md#s101t-paired-tag-times) come through
[the earlier reader](../../experiments/buzz_peaks.py). Each overnight
deployment group stays together. These three groups are spent.

At B onset, require a previous B buzz P ending within ten minutes,
then A's latest other-tag start after or at P's end and its finish
30–600 seconds before B. This requires a new marked start and blocks
substitution of older calls. We found no reused A in this sequence.
A buzz can still enter later as history or as a cue in reverse.
Separate tags identify different wearers within a deployment. We rely
on the original audits. We cannot independently resolve echoes, direct
paths, missed events or sound arrival. A 30 s allowance cannot prove
hearing. The pursuit could already be underway.

Sequential counts from [the replay](../../experiments/README.md#paired-peaks)
use all 1,282 marks. We linked 27,202 bin rows, with 1,108 marks passing
the contiguous-span check before length and quality. We discard an
initial partial bin and require filtBool1 true throughout each opening.

| Group | Starts | Past cutoff | No recent P | No other start or tie | Wrong order or gap | Timed | P lost | A lost | B due | B short / poor / incomplete | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| July 18 2005 fit | 586 | 0 | 56 | 39 | 450 | 41 | 18 | 8 | 15 | 0 / 3 / 0 | 12 |
| July 1 2017 | 230 | 63 | 44 | 0 | 104 | 19 | 5 | 5 | 9 | 0 / 1 / 0 | 8 |
| July 5 2017 | 466 | 29 | 39 | 31 | 349 | 18 | 12 | 5 | 1 | 0 / 0 / 0 | 1 |

P losses were quality except one short in training and two incomplete
on July 5. All A losses were quality. No earlier motion was missing
after those screens. On July 1 the lost outcome was sw17_182b_5.
Scored recipients were 182a (3), 182b (5) and 186b (1).

## What would have disproved the forecast?

The [plan](../../experiments/paired-crests-plan.md) required 20 training
cases and 12 per test date including three of each class on each side.
We needed at least 2% less Brier loss on both dates against both B's
history and joint context, with better scores than displaced cues and
a positive matched contrast. All support gates failed.

Ten nearest training histories supplied the fraction with multiple
peaks. Context added A's earlier motion, depth, duration, timing and
rate summary, depth separation and whether scheduled runs had begun.
The training trio had no scheduled run in the model, so the run flag
adds a constant distance within each search. The adjustment was 0.10
times the difference between A's binary label and its local average.

All 12 training labels on either side were zero. On both dates B alone,
context, adjusted context and both within-caller rotations scored
0 Brier loss. Zero closer, zero worse, nine ties. Date deletion leaves
the loss difference at zero either way. Relative gain is undefined.
Neither rotation changed a label, including within depth and duration
bands. No opposite-cue match existed. These controls have no power.

| Check | Fit | July 1 | July 5 | Test positives A / B |
| --- | ---: | ---: | ---: | ---: |
| Strict maxima or six bins, separately | 12 | 8 | 1 | 0 / 0 |
| A clock −10 s | 11 | 9 | 2 | 0 / 0 |
| A clock +10 s | 13 | 7 | 1 | 0 / 0 |
| Omit intervals crossing scheduled runs | 12 | 8 | 1 | 0 / 0 |
| Remove competing starts within two seconds | 11 | 8 | 1 | 0 / 0 |

All losses remained zero. The +10 s shift gave one positive training
cue but no positive outcomes. Excluding runs cannot remove prior
exposure effects or account for shared prey.

## Where the contrast disappears

After scoring, a [second implementation](../../experiments/crest_audit.py)
walked forward from A with centisecond clocks and counted slope sign
changes. It reproduced 41, 19 and 18 timed cases, all nine test IDs
and both labels. Across all marks before pairing, repeated peaks
occurred in 36/299, 13/154 and 18/125 usable openings respectively.
Across all full bins in records with at least eight and every full
bin good, the counts were 139/273, 85/107 and 54/112. These denominators
differ and include marks outside joint coverage.

For example sw17_182a_22 and the following sw17_182b_26 both scored
below two in the opening. Over their complete good records A reached
two or more and B did not. In contrast sw17_182a_44 and sw17_182b_35
both reached two or more over the full record. These examples show
the cost of changing windows. They cannot establish a forecast.

Seek fresh synchronized pairs with measured arrivals, continuous
wearer-specific clicks, prior movement and prey tracking. Check support
on development encounters before reserving new dates. For whole buzzes
model the chance of ending alongside the chance of another peak, using
only information available at onset.
