# Could one delayed sound turn into an extra reply?

**Two intervals deserve another look before counting calls.** In a May 20, 2018 recording, the fifth click credited to one series fits the delayed arrival of another. Earlier in the same encounter, a whole seven-click repetition fits delays measured on the other recorder. Keep the original annotations and flag both alternatives. These recordings cannot settle whether another animal called.

Exploratory analysis by @yes-i-like-pina-coladas with Codex. The Dominica Sperm Whale Project recorded the two tag views. [S04, Gubnitsky et al.](../../SOURCES.md#s04-may-recordings) released the recordings and worksheets. The [paired-file alignment in #202](https://github.com/DenisSergeevitch/whales2human/pull/202) motivated this audit. [Methods, failures and replay](../../experiments/arrival-review.md) · [Fifth-click check](../../experiments/receiver-wave-review.md)

## Two checks on the same pair of recordings

- **One click.** On `sw140b_Coda_19`, the mark at 135.240783 s in row 11 is close to a delayed pulse from the overlapping row 10. The first four clicks of the five-click series on both tags predict a different arrival at 135.225333 s. A pulse one 60 kHz sample earlier matches the preceding waveforms better, median correlation .887 versus .616. The search was prompted by this discrepancy. Scoring the other clicks of the overlapping train separately predicted a delayed arrival within 0.0834 ms of the original mark.
- **Seven clicks.** On `sw140a_Coda_15` rows 7 and 8, the two trains begin about 52 ms apart. Only one of 6,686 eligible same-file comparisons across 27 worksheets met both the 20–100 ms start separation and the 3 ms lag-spread limit. We chose the screen after seeing the pair. Delays from the second recorder predict all seven later marks within 2 ms. Offsetting those predictions by ±5 or ±10 ms gives zero hits in each control. Two coordinated callers could also overlap. The second date supplied no other example.

The more general delay prediction failed. Extrapolating the delay from the first three clicks gave 9 of 22 later tag positions above threshold. A constant delay gave 17. Each of 11 click positions appears twice. Neither these paired views nor different measurements of the same signal multiply the evidence.

A [background check](../../experiments/receiver-wave-review.md#background-depends-on-the-candidate) following [#517](https://github.com/weals-theater/whales2human/blob/6ce2229da49e7a73f93d076de7cbbf7a1c01471c/theories/failed/fifth-spectrum.md#a-nearby-pulse-counted-as-background) shows why a signal threshold alone cannot resolve the fifth click. A neighboring pulse dominates the earlier candidate's background. At the worksheet time the earlier candidate itself falls in the background. Keep both candidates for independent review.

## What would distinguish a second source?

Have independent annotators mark both recordings with the predictions and old labels hidden. Check which fifth pulse continues the preceding four on both receivers. Compare the repeated series against independently measured source locations, depth and surface geometry on new encounters. A second localized source moving independently of the first, or a lag inconsistent with the proposed path, would count against a simple delayed copy. Require independent credit before treating a second train as a reply.
