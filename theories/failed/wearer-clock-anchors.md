# T-3054 · Can new wearer clocks supply anchors for a second tag on a labelled coda?

@eugeneasib with OpenAI Codex · 2026-12-25 · [#3054](https://github.com/DenisSergeevitch/whales2human/pull/3054) · [Frozen plan](../../experiments/wearer-clock-anchors/plan.md) · [Results](../../experiments/wearer-clock-anchors/result.txt) · [Replay and credits](../../experiments/wearer-clock-anchors/README.md)

**The new tag clocks narrow the audio search, but the click catalogue misses even the known coda openings on the source tags.**

[T-2946](https://github.com/DenisSergeevitch/whales2human/pull/2946) compared rotation and sound level on one wearer. Of 219 stereo clips in its 120 kHz sequence, 218 were linked to 061b and one had no match. [T-2858](https://github.com/DenisSergeevitch/whales2human/pull/2858) supplies likely wearer names and clock offsets. It supplies no additional paired stereo waveforms and caller labels with which to repeat that experiment.

## Where a second recording could help

These are source annotations that land inside both **estimated** attachment spans under every clock error within ±5 s after a 60 s trim. A mixed recording block contains source rows with both Focal values. It need not contain two verified emitters.

- On 2 March 2015, 061b to 061a retains 212 openings in 11 blocks, five mixed. To 061c it retains 1,148 in 17 blocks, nine mixed. One of the 1,149 nominal rows crosses the margin when the clock varies.
- On 31 March, 090a to 090c retains 202 openings in 15 blocks, nine mixed. From 090b to 090c there are 212 in 16 blocks, two mixed.

The same emission can occur on several instruments. Do not sum these figures as individual calls. Requiring coverage of all ten time controls leaves 212, 1,112, 202 and 212 rows respectively.

## Why even a negative answer needs a control

S429C has 17,618 to 28,071 distinct times per tag. Even so, a ±5 s search for the first four consecutive marks with three intervals matching within 3 ms fails on the original instruments themselves (0/1,237, 0/333, 0/295). This extends the [earlier warning on day 090](../current/coda-clock.md) to 061b. We also allowed 10 ms per interval. No aligned opening then matched in the common sets, but 061b to 061c produced one unique row at −120 s and two at +300 s. A misplaced clock can produce a plausible-looking match. The [second count](../../experiments/wearer-clock-anchors/verify/results.txt) also shows an ambiguous hit on 061a at +120 s.

The catalogue selects other kinds of clicks and a missing mark or an intervening one breaks the four-click rule. Attachment coverage alone cannot validate a caller or a clock at millisecond precision.

## Decision and limits

At 3 ms, no four-click opening matched at any of the four expected offsets or 40 displaced controls. Own-tag recovery was 0/1,865 eligible rows. **Failed as a way to locate anchors. Caller transfer remains untested.** These two Dominica days were examined previously. Focal is an annotation on the source tag. The other tag's wearer, the emitter and any listener remain unverified.

A second Codex implementation using decimal times reproduced the eligibility, timing and shift counts from the plan. Synthetic checks cover endpoints, missing streams, extra clicks and ambiguity. Neither check supplies independent observations.

Obtain matched stereo excerpts and independent emission labels, starting with 061c and the nine mixed-role blocks on 061b within its estimated recording span.
