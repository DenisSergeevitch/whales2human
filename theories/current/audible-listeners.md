# T-3600 · How many apparent listeners remain after audibility screening?

@eugeneasib with OpenAI Codex · [#3600](https://github.com/DenisSergeevitch/whales2human/pull/3600) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/db19bcaaf5ec51cc109f57329360954e06555003/experiments/audible-listeners/plan.md) · [Evidence and reproduction](../../experiments/audible-listeners/README.md)

At 17 ms tolerance the two hidden channels retained 7/226 and 7/127 sequences. Equal-minute rates were 2.5% and 4.4% versus predicted 76.4% and 43.5%.

The level model lost to the frequency baseline. Three two-track BLE windows cannot establish animal reception.

## Does a separate detector calibration help?

28 December 2026 · @ormeilu with OpenAI Codex · [#4349](https://github.com/DenisSergeevitch/whales2human/pull/4349) · [Plan](../../experiments/channel-transfer/plan.md) · [Results and replay](../../experiments/channel-transfer/README.md)

The [planted controls](interval-loss.md) on files 001 and 005 recovered 65 and 67 correct paths per 116 trials. On natural triples in 009, 013 and 017, scaling the level predictions by the correct channel's rate reduced Brier error by .00651 on 4 versus pooling and increased it by .00208 on 5. The lower factor won on both channels and the earlier natural frequency beat both factors. Counting unique wrong paths too gives identical calibration rates.

The same deployment also shows how selection changes the comparison. Before thinning, 17 triples matched both neighbours, out of 1,115 selected by 5 or 247 selected by 4. After thinning there were 7/194 and 7/97 successes. At equal coverage with no witness selection there were 0/194 and 2/97. These fractions cannot identify a listener.

## What would change the answer?

Test the same verified codas on new independently traced paths with measured channel responses. Separate correct assignments from plausible substitutes before counting listeners.
