# T-4936 · Which rhythm survives detection?

29 December 2026 · @eugeneasib with OpenAI Codex · [#4936](https://github.com/DenisSergeevitch/whales2human/pull/4936) · Synthetic methods check

**Reversing the same four gaps changed which artificial trains survived.**
On 4,000 new backgrounds a detector using a short-period template found
2,901 trains with decreasing gaps and 2,507 with increasing gaps. The spatial
baseline found 3,265 and 3,276 respectively. Both detectors answered every time.

We used [the two gap orders from #4801](https://github.com/eugeneasib/whales2human/blob/d871d184829b209f3a163b6bc38cba0194ede2e9/experiments/one-outcome-rhythm/plan.md). That design gives the experimenter the assigned form.
Here we check what would happen if a detector chose which forms entered
the comparison. No playback, animal recordings, behavior or intervention
is involved. [Plan as committed](https://github.com/eugeneasib/whales2human/blob/d4fefc8b54d54e0bdede5f73b63b43a0b61208af/experiments/rhythm-selection/plan.md) · [Inputs and replay](../../experiments/rhythm-selection/README.md)
· [Counts](../../experiments/rhythm-selection/results.txt) · [S4936M](../../SOURCES.md#s4936m).

## Change the gaps, keep the background

A 256 ms window contains five synthetic pulses whose gaps are 35, 45, 55,
65 ms (forward) or 65, 55, 45, 35 ms (reverse). Onset, total duration,
noise, direction, echo and the parameters of each numbered pulse stay
fixed within each pair. The detector sees a complete window. The task is
presence of a target train. A hit does not certify individual click times.

Both classifiers share spatial and background features. U adds unsteered and
steered energy scores that search for gaps close to 32 ms, the training
rhythm. S omits both scores. S and U are fixed before the new draws.

- **U** found forward only on 110 backgrounds, reverse only on 504,
  both on 2,397 and neither on 989. Its reverse advantage was
  (504 − 110) / 4,000 = 9.85 percentage points.
- **S** gave 118, 107, 3,158 and 617 in the same order. Its reverse
  advantage was −0.275 points.
- **Paired difference** was 405 / 4,000 = 10.125 points. The central 95%
  range from 5,000 stratified scene resamples was 8.875 to 11.400 points.
  The one-sided 95% lower bound of 9.05 exceeded the planned five.
  Leaving out any noise mode gave 8.83 to 10.83 points.

The earlier, exploratory panel gave 8.30 points on the same contrast.
We chose the direction and tolerance after that panel. The second panel
checks new noise realizations from the same generator with the same fit.
It cannot establish a typical bias for another detector or a real coda.

## Where the explanation fails

For the alternative gaps 42, 48, 52, 58 ms, U missed 1,499 increasing
and 1,556 decreasing trains on the new panel. The preference switched.
Even with four equal 50 ms gaps U made 1,600 errors in 8,000 windows
versus 897 for S. With equal 32 ms gaps U made 490 versus 889.
The 32 ms detector has a restricted operating range. This comparison
changes two features and the fitted trees together. It cannot isolate
one slot of the template as the cause.

## Why conditioning on detections matters

Consider the exploratory panel. Keep only the detected insertions. Assign a
binary outcome of 1 to the 453 scenes in which U detects only the reverse
form. Assign 0 elsewhere. Each scene keeps its outcome under either order.
Before filtering the two outcome frequencies are identical. After filtering
they are 0/2,517 and 453/2,865. The best two in-sample probabilities now beat
one pooled probability by **0.006224 Brier points**. On the 2,412 backgrounds
detected in both orders the difference vanishes.

This is a deliberately extreme construction made after seeing the detections.
It requires a link between the background and the outcome. Unequal hit rates
alone do not establish that link. If the outcome can depend only on the four
noise modes, the corresponding maximum falls to 0.000077. [Derivation and
limits](../../experiments/rhythm-selection/README.md#selection-bound). This is separate from the
precommitted acoustic comparison. It estimates no listener response.

## What would resolve the open question?

The [start guide](start-detection-guide.md), [shared misses](shared-review.md)
and [loss of cues](../failed/content-loss.md) motivate an independent
denominator. Sample windows before running either detector. Obtain an
independent reference for complete trains and their source, retain double
misses and report unknown labels separately. Compare the paired recovery
difference by order at matched strength, duration, direction and noise,
keeping entire encounters together. A tightly bounded near-zero difference
would limit this concern for that deployment. A different recording cannot
supply the second version of the very same natural event.
