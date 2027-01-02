# T-3896 · Do the DCCE file numbers recover the labelled rhythms?

@eugeneasib with OpenAI Codex · [#3896](https://github.com/DenisSergeevitch/whales2human/pull/3896) · Source alignment audit · [Report and replay](../../experiments/clip-index/README.md) · [Plan](../../experiments/clip-index/plan.md) · [Counts](../../experiments/clip-index/result.txt)

Which catalogue mapping fits clip timing and how much of the T-1011 warning survives the exclusions? Neither mapping should guarantee paired support for a majority of the retained clips.

**738 of 1,383 retained files and 441 of 754 individual examples intersect the 799-file warning. Under half-second padding no retained literal assignment fit the duration to a sample. Full rhythms matched once versus twice for decoys.**

The two mappings share 1,403 files but no row assignments. 417 order-map wins against same-count decoys do not validate literal labels. This audit concerns file provenance only. A different extraction rule could invalidate the duration test. Overlap does not count incorrect labels or establish a voice.

**After review.** Outside the warning, the two maps disagree on unit for all 555 retained files with an order row, including all 237 in the individual subset. The 738 overlaps do not estimate the label error rate.

**Next check**

Validate a recording-time manifest against the original crops before treating file numbers as identity evidence.

[S01](../../SOURCES.md#s01-dominica-dialogues), [S07](../../SOURCES.md#s07-wham-clips), [SDCCE](../../SOURCES.md#sdcce-dcce-clip-labels) · Related work [#1011](https://github.com/DenisSergeevitch/whales2human/pull/1011) · [#1459](https://github.com/DenisSergeevitch/whales2human/pull/1459) · [#3578](https://github.com/DenisSergeevitch/whales2human/pull/3578)
