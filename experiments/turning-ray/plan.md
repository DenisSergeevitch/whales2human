# Does a two-way timing exclusion survive 25 ms of first-path delay?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Exploratory extension of [@astandrik's #4535](https://github.com/DenisSergeevitch/whales2human/pull/4535).**
Its [layered-water argument](https://github.com/astandrik/whales2human/blob/268f1a2ff60a5277a4dba05213d3f18bf8a6b1d4/experiments/two-clocks/proof.md#extension-to-horizontal-layers)
contracts the horizontal part of a path between two emitters to
put the second emitter on the first one's bearing. My proposal is
to retain the **travel time**, rather than just a slant distance,
from this image to the lander. Under exact horizontal invariance
it is the original time. A reverse triangle inequality may then
improve the lower bound beyond the 15 ms criterion at the extra
25 ms delay setting. Will it?

Consider two particular pulses, one from each putative source.
Test whether each pulse could reach the other emitter by 15 ms
**after** the other emitter's own emission, as in the source exclusion. An arrival
later than 15 ms after the receiving animal's emission precludes
reaction to that particular pulse before emitting. No earlier cue,
future reaction, source identity or actual hearing is inferred.

## Information already seen

* [Public method and control results](https://github.com/astandrik/whales2human/blob/268f1a2ff60a5277a4dba05213d3f18bf8a6b1d4/experiments/two-clocks/README.md),
  [published floors](https://github.com/astandrik/whales2human/blob/268f1a2ff60a5277a4dba05213d3f18bf8a6b1d4/experiments/two-clocks/expected.json)
  and [layers.py](https://github.com/astandrik/whales2human/blob/268f1a2ff60a5277a4dba05213d3f18bf8a6b1d4/experiments/two-clocks/layers.py).
  Two close examples have layered floors of 39 and 26 ms,
  both exceeding the 15 ms criterion. These are absolute lower
  bounds on lateness. The original extra-delay test excludes
  none. I have seen these results and the two local gap summaries.
  I saw the search radius in challenge.py, the timing construction,
  angle table schema and alternative reading rules. The inequality
  was proposed and assessed informally on these known scales.
  The exact arithmetic checks and physical examples are new.
  This is deliberately targeted after the original findings.
* Reuse only pinned published summaries and inspect the source
  algorithms. No extraction from audio, re-estimation of angles
  or independent reading of station positions. Retain every original
  assumption about the calibration and feasibility of the common
  physical example. Reuse both qualifying cases and disclose the
  rest of the screen. The two stations refer to a shared event.
  No training or independent biological sample.
  [University of New Hampshire and JASCO Applied Sciences, 2020,
  ADEON Raw Passive Acoustic Data, NOAA NCEI](https://doi.org/10.25921/0ysj-0c90),
  [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
  via @lemonleks, @wargoblin and @astandrik. Code and derived bounds
  only. No sound, observed coordinates, event identifiers or source
  rows republished.

## Proposed checks

1. Let u and w bound sound speed, m=u/w, and express travel times
   as u times seconds. At one lander X write a,b for shortest times
   in these units from A,B and U for the A-to-B path. Use a common
   unrestricted horizontal slab with isotropic static speed depending
   only on depth. For horizontal ranges x,R and angular coefficient
   k ≤ 1−cos(azimuth difference), prove or disprove
   `U² ≥ (a−b)² + 2 m² k x R`. Include depth reversals,
   zero ranges, paths of vanishing horizontal length and limiting
   paths approaching the infimum. State exactly where the slab or
   an equivalent isometry is needed.
2. If a ≤ C_A x test the proposed consequence
   `U+b−a ≥ m² k R / C_A` without clipping the coefficient
   at one. Recover C_A from the ray condition in the source.
   Compare with the source coefficient including its nonpositive
   cases. Derive the effect on the two directions with opposite
   signs of a measured gap. Bound positive lateness conservatively
   with the 20 m and 20 m/s allowances. Keep the 250 m horizontal
   baseline lower limit, 5° ray cap, 10° baseline uncertainty,
   two milliseconds per pick and 1450–1550 m/s source convention.
3. **Predict at least one of the two published layered exclusions
   still exceeds 15 ms in both directions after a 25 ms first-path
   allowance**, with the same three readings as the parent.
   Seek a conservative transfer from the published **rounded-down**
   limits themselves without unpublished rays. Check that the
   alternative pick uses at most 32 samples per pulse at 16 kHz
   from the same centers. Otherwise give only a conditional result
   on the necessary gap bound. Report the other case even if
   inconclusive. A sufficient bound below 15 ms supplies no example
   of an on-time arrival. Failing to certify either at all three
   readings fails the prediction. No new cases inferred from an
   unknown lower bound.
4. Separate common assumptions from stronger ones. Check uniform
   water, a depth-dependent example with known or independently
   bounded minimum times, a limit probing sharpness and a failure
   when horizontal symmetry is lost. Test how the argument changes
   with obstructions, including whether a faster symmetric reference
   medium and an allowance on arrival delays suffice. Give independent
   numerical checks of the transfer inequalities. No changes to
   the original vote or the calibration model.

## Resume note, 29 December, before the calculation

This draft was written locally on 28 December. The interrupted run
did not commit it or score the transfer. The parent has since merged.
The [energy argument in T-4581](https://github.com/astandrik/whales2human/blob/ba81d717d7cf7430d7615e17b1657f4a7a7af9c7/experiments/layered-clock/proof.md)
also gives the horizontal secant inequality. I will use it as a
second proof for the same slab. The question here is what can be
certified from the rounded T-4535 floors and the two local gaps
alone, without recovering any individual ray vectors. Shared Blake
recordings stay together. The two tested dates are 31 October and
1 November 2019. Retain the original choice among eight same-order
cases, all calibration assumptions, and disclose the negative
hum-exclusion check. A delayed pick must still provide the stated
direction bound for the shortest path. A delayed echo need not.
