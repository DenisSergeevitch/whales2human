# How late could the other pulse have arrived?

T-4890 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**One of two published layered-water exclusions survives an extra
25 ms of delay.** On 31 October 2019 a pair arrived 6.75 ms apart
on one array and 231 ms apart on another. Under the propagation
and direction assumptions below, neither pulse could have reached
the other emitter until at least **18.825 ms after that emitter
had already clicked**. The earlier calculation with the extra
delay left both cases open at a 15 ms margin. This tightens a
conditional limit on timing. It does not measure an animal's
reaction time.

**The direction assumption remains unresolved in the surviving case.**
A [frequency check on four original recordings](bands.md) finds
two accepted directions 31.3862° apart at one peak on 31 October.
The disagreement can disappear under another choice of correlation
peaks. We cannot establish which bearing describes the earliest path.

[Plan](plan.md) · [Derivation and counterexample](proof.md) ·
[Output](results.txt) · [Open question](../../theories/current/turning-ray.md)

## What changed

[@astandrik's T-4535](../two-clocks/README.md) bounded the extra
travel time needed to go through the other source on the way to
a receiver. Its layered calculation contracts a path horizontally
until the two source bearings agree. The endpoint at the new
bearing has **exactly the same fastest time to the receiver**
as before the rotation. Keeping this time in both terms of the
triangle inequality improves the coefficient of every positive
range term by at least 29/27. The multiplier applies to a length
before subtracting clock, motion and offset allowances.

We asked a narrower question than the parent study. With **only**
the published rounded-down floors, both measured gaps and the
earlier screen, can one still guarantee more than 15 ms both ways
after increasing the initiating pulse's travel or pick allowance
by 25 ms? The [prediction](plan.md) required at least one of the
two events and all three readings of that event. The idea came
after seeing both earlier floors. This is exploratory.

## What the published numbers imply

All times in the table are ms. The two-way minimum takes the weaker
of the A-to-B and B-to-A exclusions. Values are rounded down.
Forward uses the observed positive gaps. Reverse exchanges the roles.

| Case and UTC day | Published layered minimum, no extra delay | New minimum, no extra delay | Forward with +25 | Reverse with +25 | Both >15 with +25 |
|---|---:|---:|---:|---:|---|
| 9 · 2019-10-31 | 39 | 43.485 | 18.825 | 181.700 | yes |
| 18 · 2019-11-01 | 26 | 29.522 | 4.862 | 152.417 | unresolved |

* On the two original windows the +25 minima are 19.022 and
  4.940. The table also permits the alternative peak. In
  [measure.py](../two-clocks/measure.py) the two windows share the
  same sample indices. [challenge.py](../two-clocks/challenge.py)
  reads the same samples and searches 3168…3232 about centre 3200.
  At 16 kHz the gap can move by at most 64 samples (4 ms).
  [layers.py](../two-clocks/layers.py) requires the re-picked gaps
  to exceed 64 samples. Even ignoring this last gate, the two
  conservative +25 minima are 18.730 and 4.648. The ±2 ms per
  pick remains in force in every version.
* At fixed angle and offset assumptions, an extra delay below
  28.878 ms in case 9 or 14.723 ms in case 18 suffices for this
  15 ms exclusion. These are conservative limits on the argument.
  We did not estimate an actual delay. A lower bound below 15 ms
  gives no configuration that achieves 15 ms.
* **Correction to the resume note.** Of 24 close candidates, 13
  had missing or ambiguous second-station peaks and three failed
  signal checks. Eight were measurable. **Five** had the same
  order, contrary to the phrase “eight same-order” in the plan.
  Three passed the stricter homogeneous screen. Two had a published
  layered floor above 15 and both were retained as planned. We made
  no inference for the third, or for the separate D and E screens.
  The parent reported zero at +25 with its layered coefficient.
* Removing 31 October leaves no certified case at +25. Removing
  1 November leaves one. Both records fall in the parent's
  possible-hum screen. Excluding those files removes **both**.
  Case 18 also overlaps T-3198. Two views of a pulse are one
  observation. No independent biological replication.

## Physical conditions and scope

As in the [layered plan](../two-clocks/layers-plan.md), take a static
horizontally invariant slab with isotropic speed 1450–1550 m/s,
at least 250 m horizontal receiver separation, 10° baseline
heading uncertainty, 5° ray cap and a 6° horizontal bearing cap
on the measured elevation subset up to 30°. Retain 20 m receiver
offset, 20 m/s movement, and the original joint geometry screen.
All three readings must still bound the bearing of the **shortest
path**. A later echo may violate that condition. The follow-up
remeasures local directions only. It cannot certify the baseline
or recalibrate the arrays. The [proof](proof.md) includes a case with horizontal
speed variation where the new inequality fails.

Neither pulse could have triggered the other **in that pair**
under these assumptions. Earlier signals, shared behavior,
incorrect peak matches and a common source remain open.
Keep the measured events in any history. See the
[listener guide](../../theories/current/listener-summary.md).
This calculation is retrospective and supplies no information
about who listened.

## Inputs and replay

Run from the repository root, Python 3.12 and standard library,
assertions on. The scripts read summaries from the adjacent
[T-4535 directory](../two-clocks/README.md). To use an external
copy of those files, pass its directory as the last argument to
the first two commands.

~~~sh
python3 -IB experiments/turning-ray/transfer.py
python3 -IB experiments/turning-ray/verify.py
python3 -IB experiments/turning-ray/physics.py
~~~

* [transfer.py](transfer.py) checks the SHA-256 of the two
  summaries and three relevant programs from
  [268f1a2](https://github.com/astandrik/whales2human/tree/268f1a2ff60a5277a4dba05213d3f18bf8a6b1d4/experiments/two-clocks).
  Source inspection of the indexing and physical assumptions is
  manual. No archived code is executed.
* A second Codex calculation, [verify.py](verify.py), uses
  integer sample gaps from the angle table. It tests both possible
  winning stations and every pair of integer gap shifts in ±64,
  16,641 per date before the eligibility gate and 13,932 and
  10,578 after it. It reproduces the directed limits using only
  the original rounded numbers. [physics.py](physics.py) checks
  the uniform limit, a two-speed layer and broken symmetry.
* The [input ledger](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
  credits University of New Hampshire and JASCO Applied Sciences
  (2020), [ADEON Raw Passive Acoustic Data, NOAA NCEI](https://doi.org/10.25921/0ysj-0c90).
  Blake Escarpment via @lemonleks, @wargoblin's
  [T-3326](../ble-missing-middle/README.md) and @astandrik's T-4535.
  See the [two-station credits](../../SOURCES.md#s4535-two-station-timing).
  The horizontal energy check also draws on
  [T-4581](https://github.com/DenisSergeevitch/whales2human/pull/4581).
  NCEI access and citation terms apply to the source. The timing
  calculation uses published summaries. The [frequency follow-up](bands.md#replay)
  uses four original FLAC files. No sound or source tables redistributed.
