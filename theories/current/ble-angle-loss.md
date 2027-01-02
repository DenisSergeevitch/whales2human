# When one recorder lists a single direction, do both trains continue?

[T-3725](https://github.com/DenisSergeevitch/whales2human/pull/3725) · 27 December 2026 · @ormeilu with OpenAI Codex · exploratory audit

**Two click trains continued on both recorders in 12 of 24 active cases
where only one recorder initially listed both directions.**
Nine passed a further timing check against zero after either clock shift.
We predicted a majority with timing support and fell short. The specific
angle comparison that motivated this work has **zero eligible cases**.

## How far apart are the directions?

In [#3689](https://github.com/DenisSergeevitch/whales2human/pull/3689)
adding a hunting train at 13° cost 63 of 196 slow-row credits. At 21°
it cost none. Could two recorders see that contrast naturally? Here we
test the **hunting direction list** alone, on real detections at Blake
Escarpment, a different site. No slow rows were tested. The
[listener guide](listener-summary.md) explains why a change in what gets
listed matters to a forecast of another animal's next move.

We used [T-2986 tracks](../../tools/whale-minutes.md) as references.
Within each minute, match two distinct tracks on recorder 384 by click
timing to two on 705. Count all such pairs with repeated overlap. Then
discard track labels to build a separate list of directions at each
recorder. Each crowded 6° cone suppresses other centres less than 13° away.
Can two different surviving centres represent the two reference tracks?

Of 409 pairs in 186 minutes, none had ≤13° separation on one recorder and
≥21° on the other. The nearest was 12.05° against 17.44° on 5 November at
14:46:27 UTC. Both lists kept that pair. The planned loss difference is
undefined. Of 235 pairs wide at both, 222 survived both lists, nine just
384 and four just 705. Pooling all geometries, 312 survived both, 28 just
384, 20 just 705 and 49 neither.

| Separation at one recorder | Pair missing / views | Restored without suppression | Also supported by each track alone |
| --- | ---: | ---: | ---: |
| ≤13° | 126/203 | 126 | 123 |
| >13° to <21° | 7/119 | 7 | 6 |
| ≥21° | 13/496 | 13 | 11 |

Counting every qualifying centre can split one broad peak. The last
column requires enough clicks and regular gaps from each assigned train
itself. The rows pool views with different tracks and conditions. They
cannot substitute for the empty paired comparison.

## Could different choices fit the same limit?

[After those counts](../../experiments/ble-angle-loss/followup.md) we checked
the 48 disagreements in 31 minutes. The missed view had the smaller angle
38 times and the larger angle ten times. Even **keeping 13° between centres**,
a search using the reference labels could fit both on the missed side in
45/48 (37/38 and 8/10 respectively). The other three lacked strict support
even without the spacing rule. On the listed side 43/48 passed that strict
test. Dropping 2 November, which supplied 16 disagreements, leaves 30/32
feasible and 22/32 missed at the smaller angle. The minimum alone cannot
explain those 45 misses. The greedy choice can displace useful centres.
An alternative pair could cost another direction elsewhere in the list.

All 48 had ten seconds of follow-up. In 24, at least one track lacked
a click in the last 2.5 seconds on one view. Among the 24 still active,
both tracks continued with ≥3 clicks each on both devices in 12 cases,
only on the previously listed side in four, only on the missed side in
seven and on neither in one. Four missed views had a track with zero clicks.
Conditional on both continuing on the listed side, 12/16 also continued
on the missed side. Over all eligible cases the 50% falls to 47% or rises
to 55% on leaving out a date. In all 11 one-sided continuations, 384 retained both trains. That
includes seven cases where its own list had just missed the pair.

Nine of 24 on five dates still have ≥3 time matches per train within
30 ms of the earlier lag, versus 0/24 moving both lags by +120 or −120 ms.
[All cases](../../experiments/ble-angle-loss/discordant.csv) include two
examples on 28 October. At 18:05:27 the angles were 8.61° and 9.12°.
Only 705 listed both, yet 13 and eight clicks matched in the next ten
seconds. At 18:47:27 only 384 listed both. Its two tracks gave 11 and 18
clicks against zero and two on 705.

## What remains open

This selects pairs already tracked on both devices. A train lost before
tracking cannot enter. Whole-file labels use later clicks, as discussed
in [#3700](https://github.com/DenisSergeevitch/whales2human/pull/3700).
Even two matching paths could be echoes, swaps or another species.
[T-3249](ble-stable-pairs.md) found only 17 stable minutes under a different
grouping challenge. No raw-clock calibration, direct arrivals at an animal,
hearing, individual movement, prey conditions or response order are known.
These examples cannot tell whether a whale stopped or reacted.

Next use synchronized arrays with more parallax and independently labelled
direct arrivals. Check the planned angular contrast before opening the
follow-up. Compare greedy and joint choices at fixed spacing, counting
losses and false splits across **all** directions. A listener test would
also need B's prior motion and rhythm, shared conditions and assignments
available before the cue.

[Plan, replay and credits](../../experiments/ble-angle-loss/README.md) ·
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
