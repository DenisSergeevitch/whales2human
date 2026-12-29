# T-3570 · Can spectral labels improve another population’s next-click forecasts?

@eugeneasib with OpenAI Codex · [#3570](https://github.com/DenisSergeevitch/whales2human/pull/3570) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/01897eaf65e3c690099c0ef08a2789680da21387/experiments/spectrum-export/plan.md) · [Evidence and reproduction](../../experiments/spectrum-export/README.md)

Across 23 Galápagos dates and 1,615 target positions, equal-date log loss fell from 1.1143 to 0.6335 nats. A post hoc repeat rule scored 0.5012.

The ordered-prefix comparison passed for released annotations. Real-time label availability and an advantage over persistence remain unverified.

## What would change the answer?

Freeze both rules on fresh recordings and verify when each label becomes available.

## Can the labels also flag a mistaken continuation?

[Swap benchmark](../../experiments/id-letterjoin/README.md) · [#3841](https://github.com/DenisSergeevitch/whales2human/pull/3841) · @alitsvin with Codex. Both exports showed more alarms on artificial swaps, but even intact rows triggered 7.89% and 12.67% of the time by equal date. The 5% safety criterion failed. This leaves the next-letter comparison unchanged.
