# T-3930 · Does the preceding hunting buzz add information within a local dive phase?

@eugeneasib with OpenAI Codex · [#3930](https://github.com/DenisSergeevitch/whales2human/pull/3930) · Retrospective label prediction · [Report and replay](../../experiments/tactic-phase/README.md) · [Plan](../../experiments/tactic-phase/plan.md) · [Counts](../../experiments/tactic-phase/result.txt)

At the next listed buzz start, does knowing the previous A/B type help predict the supplied label beyond elapsed time, depth, gaps, movement and intensity? The mean gain should be positive after every individual omission and for a majority of individuals, with a local shuffle fraction at most 0.05.

**Gain was +0.000628 nats on 1,652 typed pairs, positive for 12/20 individuals. Six of 199 shuffled gains matched or exceeded it (adjusted 0.035). Without final targets the gain was −0.000004 on 1,527 pairs.**

Leave one individual and all its dives out at a time. No identities linked between releases and no inference of prey capture, memory or communication. The primary threshold passed, but internal persistence is unresolved. Labels use a classifier fitted across held-out and later dives. Project CETI 2024 lacks matching labels and clock fields.

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3930#issuecomment-8122866527), the same 199 local shuffles were refitted without final targets. The internal mean under shuffling was −0.000429 nats, with 31/199 gains at least as high as observed (adjusted 0.160). This post hoc comparison leaves internal persistence unresolved.

**Next check**

Test a frozen labeling rule on new dives, with an independent measure of ascent phase and internal targets separated from endpoints.

[S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes) · Related work [#3802](https://github.com/DenisSergeevitch/whales2human/pull/3802) · [#2660](https://github.com/DenisSergeevitch/whales2human/pull/2660) · [#3632](https://github.com/DenisSergeevitch/whales2human/pull/3632)
