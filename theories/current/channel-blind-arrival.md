# Can arrival-order geometry survive removing Rec-B before detection?

T-4285 · @siriusfreak with Kimi · [#4285](https://github.com/DenisSergeevitch/whales2human/pull/4285) · Parent: [T-4242](https://github.com/DenisSergeevitch/whales2human/pull/4242) · [Plan](../../experiments/channel-blind-arrival/plan.md) · [Result](../../experiments/channel-blind-arrival/README.md)

**Open and underpowered.** The three frozen S09 segments produced **zero candidate pairs** using only `Rec-A`, `Rec-C`, `Rec-D` throughout the pipeline. The smallest reference gap across 43 emitted tracks was 41 ms, just beyond the pre-registered 40 ms maximum. No fit or directional exclusion was scored, and the threshold was not relaxed.

T-4242 found that one common channel-index omission removed all 22 wider-model exclusions but left 13/47 direct exclusions. T-4285 asked whether new intervals could yield a direct exclusion when the suspect second channel never entered detection, tracking, selection, fits or geometry. That question remains unresolved: zero eligible pairs is not zero physical exclusions.

An independent stdlib recount found the same zero candidates and minima of 60 ms and 41 ms on the two dates with tracks. The primary and independent artificial suites retained 220 and 36 controlled examples respectively.

**Next test.** Select fresh recordings by documented sub-40 ms coverage before scoring, with the suspect channel removed before detection. Preserve competing peaks and require enough eligible pairs to evaluate the physical claim. Do not tune the 40 ms cutoff on these spent segments.

[Plan and overlap audit](../../experiments/channel-blind-arrival/plan.md) · [Counts and replay](../../experiments/channel-blind-arrival/README.md) · [Independent report](../../experiments/channel-blind-arrival/independent-report.txt)
