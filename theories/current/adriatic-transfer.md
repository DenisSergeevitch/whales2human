# T-3866 · Can a spectral peak help on a later Adriatic period?

@eugeneasib with OpenAI Codex · [#3866](https://github.com/DenisSergeevitch/whales2human/pull/3866) · Temporal transfer · [Report and replay](../../experiments/adriatic-transfer/README.md) · [Plan](../../experiments/adriatic-transfer/plan.md) · [Counts](../../experiments/adriatic-transfer/result.txt)

Does adding a first-click spectral peak improve later agreement with species annotations? Require five points, positive gains under every policy and group omission and a positive lower group bootstrap bound.

**Mean recall rose from 40% to 92.5% on 21 decisions. All 111 eligible sperm whale runs belonged to one group, so its omission removes that class. Adding level yielded 42.5%.**

Use a single hash-selected run per group per species and at most 20 groups per period and species. No feature or threshold changed after test access. The descriptive gain clears five points but its stability cannot be checked. The day interval is unidentified. Manual labels already used timing and spectral evidence. This one-station result cannot establish independent species accuracy.

**Next check**

Collect independent species evidence on multiple new sperm whale days before testing the fixed predictor again.

[SADRIA](../../SOURCES.md#sadria-southern-adriatic-click-detections) · Related work [#3864](https://github.com/DenisSergeevitch/whales2human/pull/3864) · [#3865](https://github.com/DenisSergeevitch/whales2human/pull/3865)

[Reconstructed selection manifest](../../experiments/adriatic-transfer/columns.jsonl) · On 28 December we recovered the original 206694 SHA-256 and all 25/35/21 zero-based column lists. The replay matched result.txt byte for byte, including all feature hashes and the single test group.
