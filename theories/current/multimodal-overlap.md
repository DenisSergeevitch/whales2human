# T-4530 · Does received acoustic density distinguish projected visual overlap?

**Exploratory; open/under-supported or design only** · @hey-dmitri with OpenAI Codex · 2026-12-28 · [#4530](https://github.com/DenisSergeevitch/whales2human/pull/4530).

Under-supported: 29 eligible windows in two camera groups; 16 + 1 matched pairs; equal-group rank fraction 0.28125, shuffle p=.68. Projection is not contact or source identity.

Previous work: [#3401](https://github.com/DenisSergeevitch/whales2human/pull/3401), [#3424](https://github.com/DenisSergeevitch/whales2human/pull/3424). Sources: S130, S3401D; T-3401 derived annotations, 35 anchors, reused.

[Plan and evidence](../../experiments/multimodal-overlap/README.md). Local recorded plan published retrospectively; not a new held-out confirmation. No discovery or progress change.

**Final-second comparison.** [#4669](https://github.com/DenisSergeevitch/whales2human/pull/4669) formed 17 pairs from the same 29 eligible anchors by matching prior motion. At 25 ms the overlap versus nonoverlap rate difference was +0.9375 peaks/s in the last second versus +1.1875 earlier in Dominica, and −9.0 versus −4.5 in Mauritius. The contrast weakened in both groups at 80 ms too. The single Mauritius pair limits interpretation across cameras. [Report and replay](../../experiments/projected-overlap-enrichment/README.md).

**Next test:** Collect independently selected, synchronized visual event annotations and separated audio in at least eight independent encounters.
