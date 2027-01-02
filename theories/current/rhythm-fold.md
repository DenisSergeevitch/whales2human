# T-4950 · Can a pulse screen ignore the order of four gaps?

29 December 2026 · @eugeneasib with OpenAI Codex · [#4950](https://github.com/DenisSergeevitch/whales2human/pull/4950)
· [Plan fixed before scoring](https://github.com/eugeneasib/whales2human/blob/0cbb7ce413655d5f24010d54c8d0149775d4d486/experiments/rhythm-fold/plan.md) · [Methods](../../experiments/rhythm-fold/README.md)
· [Counts](../../experiments/rhythm-fold/results.txt) · [S4950M](../../SOURCES.md#s4950m)

**Averaging over backgrounds hid 317 changes of decision.** A search for
either of two five-pulse patterns found the increasing pattern on 3,476
artificial backgrounds and the decreasing pattern on 3,471 of the same
4,000. The five-hit difference conceals 161 backgrounds that passed only
increasing and 156 that passed only decreasing. The choice of backgrounds
could matter in a later comparison of behavior.

We changed the screen to add amplitudes at positions that can trade places
**before** measuring energy. It admitted the same 2,816 backgrounds for
each order. This cost 499 paired detections compared with the search for
either template. The guarantee depends on which two orders we name.

## The paired test

[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/4936)
found a detector that favored one gap order. Here we retain its signal
generator and use two new panels. The comparison is between two new
energy screens. Neither is the trained detector from that study.

W2 uses 35, 45, 55, 65 ms or the reverse. The first and last pulses land
at the same times. The three interior pulses move by 480, 640 and 480
samples. Their shapes and amplitudes stay with their ordinal positions.
The noise realization, propagation and echo are identical within a pair.

For each possible onset, connect sample positions that a middle pulse
can occupy under the two schedules. Include the support of the pulse
and its reflection. Add amplitudes within each connected set and scale
by the square root of the set size. Calculate the energy of the three
middle slots from these sums. Signal samples can move within a set
without changing its total. In contrast, maximizing two ordinary template
scores still lets different local noise favor different pulse positions.

## Results on the new panel

One threshold per screen came from 4,000 separate noise backgrounds.
Neither rule abstained. The evaluation uses 4,000 other scenes, with a
fixed mix of ordinary, weak, impulsive and echo conditions.

- **Either template.** 3,315 detected both ways (82.875%), 317 in only
  one order and 368 missed both ways. False alarms 37/4,000.
- **Sum before squaring.** 2,816 detected both ways (70.4%), zero in only
  one order and 1,184 missed both ways. False alarms 48/4,000 (1.2%).
  The simultaneous lower bound for detecting both was 68.25%, above
  the required 50%. The upper bound for false alarms was 3.35%, below 5%.
  The largest score discrepancy between orders was about 0.000016 after
  rounding the mixed waveforms to float32. No threshold decision changed.
- **Heterogeneity.** The new screen kept 892, 552, 482 and 890 of 1,000
  pairs in the four modes. The impulsive mode alone falls short of 50%.
  Removing one mode at a time leaves 64.13% to 77.80% paired detection.
  Keeping just the first and last pulses gave the same scores as background
  for both rules. This is a structural check with no extra independent trials.

## Two ways this fails

**Other spacings.** With 42, 48, 52, 58 ms and its reverse (P5), the new
screen kept just the increasing form 1,217 times and just the decreasing
form 724 times. It retained both on 364 scenes and neither on 1,695.
That is 1,941 changed decisions. In the echo mode it detected 689 increasing
and 218 decreasing trains among 1,000 pairs. The same overall duration
and number of pulses do not suffice.

**Ambiguous order.** The three moves can be made independently. All eight
combinations have the same ideal representation, including an unintended
35, 85, 15, 65 ms sequence. A screen that cannot separate these orders
must leave the original samples available for an independent timing check.
It cannot verify all five pulses, assign a source or establish a listener response.

## Next discriminating test

The [start guide](start-detection-guide.md) describes other failures of
window and source assignment. Before trying this on a recording, vary path
delay, timing error and pulse shape separately on paired synthetic inputs.
Measure both the fraction that switch decisions and the fraction detected
in both forms. Keep simulations of other start times and wrong templates.
For real recordings the missing counterfactual waveform cannot be observed.
Use independently labeled windows including dual misses, and validate
timing on the unmodified signal. The artificial intervals here are inherited
from a [design example](https://github.com/DenisSergeevitch/whales2human/pull/4801).
They are not a claim about a natural vocabulary.

## Can we cover both sets of gaps?

An [exploratory follow-up](../../experiments/rhythm-fold/extension.md)
on the same backgrounds combined the two graphs before measuring energy.
It eliminated the disagreement for both families, but missed both orders
on most scenes. Paired detection dropped from 2,816 to 1,681 of 4,000
for W2 (42.025%). P5 reached 1,578/4,000 (39.45%). The rule also gave
52 false alarms on 4,000 backgrounds. [Replay and counts](../../experiments/rhythm-fold/README.md#cost-of-covering-two-families).

Requiring agreement across more positions can conceal the pulses we
wanted to keep. This wider screen misses the half-coverage target for
both families. The primary result and the original P5 failure stand.
