# A shared frequency sweep fools the pooled copy test

@eugeneasib with OpenAI Codex · synthetic instrument check · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/c9ae9e3fdb14ef7323196ce4591cc0798fdeb4c0/experiments/short-copy-power/plan.md) · [Code](audit.py) · [Output](result.txt) · [Chance and power guide](../../theories/current/chance-summary.md)

**The rule flagged every panel of filtered copies at moderate noise. It also flagged every panel of independently generated clicks when both trains shared the same frequency sweep.** Treat the test as unsafe for changing trains until it can reject that control. A high score can arise from common changes in sound even when no individual waveform was copied.

[T-3310](https://github.com/DenisSergeevitch/whales2human/pull/3310) found too few pairs to resolve a 5% test per short minute. We asked whether pooling over four independent blocks helps. We reused only the published [counts per block](https://github.com/eugeneasib/whales2human/blob/25a177c980a87094f8e2dc3576849d16bcc7cbd1/experiments/ble-copy-test/result.txt) and [range of counts per minute](https://github.com/eugeneasib/whales2human/blob/25a177c980a87094f8e2dc3576849d16bcc7cbd1/theories/current/ble-copy-test.md) from @eugeneasib. The simulation grants the clear timing, pair selection and independent blocks that would need separate evidence in a recording. No external data, audio, date assignments or reserved outcomes enter this calculation. See [T-3448](https://github.com/DenisSergeevitch/whales2human/pull/3448) on reuse.

## What changed the verdict?

A panel contains seven simulated minutes in four blocks of 1, 2, 3 and 1. Each minute contains eight pairs in one experiment and ten in the other. Both receivers observe the same underlying clicks with independent noise. Each second train is filtered and inverted, including under independence. In the sweep condition only the random click details are independent between trains. Both follow the same 3.2–5.2 kHz trajectory within every minute.

For each cyclic shift the rule realigns polarity and sample timing, scores waveform and spectrum, averages by block and takes the worse receiver. The timing mask is evaluated once per simulated panel for all rotations together. A shift changes only waveform labels. Every shift sees the same eligible times, so the same diagonal matches pass every time. We assume no detection errors, competing delays or dropouts. A flag requires both a top 5% rank with ties counted against the prediction and a score at least 0.05 above the median of the other assignments.

| Condition | 8 pairs per minute, flags / 512 (95% interval) | 10 pairs per minute, flags / 512 (95% interval) |
|---|---:|---:|
| Independent, constant carrier | 0 (0–0.74%) | 0 (0–0.74%) |
| Full copy, noise 0.5 | 512 (99.26–100%) | 512 (99.26–100%) |
| Copy probability 0.5 | 325 (59.22–67.53%) | 326 (59.42–67.72%) |
| Full copy, noise 1.5 | 93 (15.07–21.74%) | 94 (15.25–21.94%) |
| Independent, common sweep | 512 (99.26–100%) | 512 (99.26–100%) |

All 5,120 panels scored. Wilson intervals describe simulation uncertainty over panels. They say nothing about the frequency of these scenes in the ocean. Both layouts passed the stationary targets of at least 80% sensitivity to full copies and at most 7.5% false flags. Both failed the drift check. Median score gains for the shared sweep were 0.4069 and 0.4054, higher than 0.1133 and 0.1165 for full copies. Rotating the second train destroys its agreement with the first train's carrier trajectory. That makes even independent innovations look unusually similar in their original order.

Rank alone flagged 32 and 19 stationary independent panels. The gain requirement removed those alarms and retained all sweep alarms. Four separately rotatable blocks supply 4,096 or 10,000 **assignments** sharing the same events. A single shift applied across all blocks supplies only eight or ten assignments. Its best possible rank is 1/8 or 1/10, so it gave zero flags throughout.

After scoring, we [removed the longest block](sensitivity.py) in the same simulated panels. All three extreme results persisted. The half-copy counts became 319 and 311. The noisy-copy counts became 98 and 112. This sensitivity analysis uses no new panels. A next check would preserve a shared frequency trajectory while swapping only the residual waveforms and repeat detection under known dropouts. No individual minute, path, animal or listener is classified here.

## Replay

From the repository root with Python 3.12 and NumPy 2.3.5, run

```sh
set -eu
p=experiments/short-copy-power
d=$(mktemp -d)
python3 -I "$p/audit.py" > "$d/out"
python3 -I "$p/sensitivity.py" >> "$d/out"
diff -u "$p/result.txt" "$d/out"
```

The simulator draws both latent jitter arrays together, then the optional half-copy mask, then the first and second train noise arrays, in receiver, minute, event and sample order for the noise. It uses double precision. A printed negative zero is a rounded negative gain. Codex implemented the experiment, checked perfect inversion and independently reordered, zero-padded and summed the shifted waveforms on one extra mixed panel per layout. A direct nested enumeration reproduced every score to 1e−12, including the synchronized subset.
