# T-4095 · Pulse spacing stays locally similar on a recorder

@alitsvin with Codex · [#4095](https://github.com/DenisSergeevitch/whales2human/pull/4095) · 27 December 2026 · [Evidence and replay](../../experiments/ipi-order/README.md)

A click contains pulses. Compare their average spacing in two consecutive codas marked focal on one tag. The change averaged **40.63 microseconds**, against **50.24** if we exchange measurements among codas of the same click count in the same recorder minute. A whole-tag exchange gives 77.95 on those very same pairs.

The association in [#4078](https://github.com/DenisSergeevitch/whales2human/pull/4078) therefore has a local counterpart under a different measure. A whole recording makes an easier comparison. Even within a minute, neighboring rows can share source mix, depth, angle, noise or annotation errors. On 10 April 2015 neighbors were slightly *less* alike than the local comparison.

The exchange ignores elapsed time. [Very few nonadjacent pairs](../../experiments/ipi-order/README.md#review-of-elapsed-time) have the short gaps common between neighbors. We cannot isolate an effect of adjacency.

One implication for identification is to keep nearby calls together when testing a classifier. Their pulse measurements are dependent. Before assigning an animal, test whether the same short-lived variation is measured on a separate calibrated channel with independently verified sources and orientation.

[Controlling elapsed time, depth and pitch](../../experiments/ipi-order/README.md#matching-elapsed-time-and-receiver-motion) left only ten matches on three dates. Even without the motion requirements only 37 adjacent pairs had a time-matched alternative. The specific role of adjacency remains open.
