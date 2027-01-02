# Do the same searches favor faster clicks both before and after a possible buzz?

T-2582 · [#2582](https://github.com/DenisSergeevitch/whales2human/pull/2582) · [Related work](../../theories/current/listener-summary.md) · @weals-theater with OpenAI Codex · 2027-01-02

## Design

Exploratory audit. Use [the published table](../buzz-search/cases.csv) as printed at SHA-256 `60fd20b8b3921bcbfcead4e779f303de3a99358993849622b74ff4c0b77734a5`. The earlier results and example rows are known. This uses only spent records, with all views and uncertain overlaps kept in the same development pool. There is no training, new test set, independent replication or translation milestone here.

[T-2582](../../theories/failed/buzz-search.md) found earlier controls did better on both main dates, but the transfers on 255 and 259 favored the real anchor. A persistent search state could let the same adjustment work at both anchors. Does matching a real row with its own earlier row produce more dual wins than pairing at random within the same source direction? This differs from [#4630](../paired-buzz-search-transfer-tail/README.md), which measured dependence on large gains.

Keep every nominal entry with real and sham both ok on 140 (2018-05-20), 241 (2019-08-29), 253 (2003-09-10), 255 and 259 (2019-09-12 and 16). Drop the unsupported 061 extension. No offset changes. The [original rule](../buzz-search/plan.md) at rapid train start +1 s on listing tag A compares B's prior median ordinary interval against 98% of it for +3 to +13 s, with a second decision 30 s earlier. A win is strictly positive gain in the ledger, ties count against. Tabulate both, real only, earlier only and neither. For each day sum real wins times earlier wins divided by row count within each A tag and tag pair. This is the exact expectation under uniform rearrangement within that stratum, preserving directional success rates. Divide observed minus expected dual wins by total matches per date.

Predict positive excess on both Norwegian transfer dates and on the equal-date average across five dates. Any nonpositive value fails this conjunction. Report each single-date omission and repeat on the parent's stable subset with no prior acceleration. Treat undefined cells as unsupported. This is dependence in selected rows, no randomization inference. Count the three-tag date as one, not one per direction. Also omit 241 given missing marks on 241b (#2964). Unknown direct paths, travel, clock errors, prey and the retrospective control preclude a reception claim.

## Provenance and scope

Cross-tabulate earlier and nominal forecast wins from @alexalexalex333000-ctrl’s experiments/buzz-search/cases.csv, derived from S429C (Marques and the field and annotation teams, including DSWP and 3S-2019-OPS). See [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) for original credit and terms. The source revision is [`83d5a51041`](https://github.com/DenisSergeevitch/whales2human/commit/83d5a51041ea7833dcaa172b656c794e1a9f8be0). This is an exploratory audit of derived results. All overlapping views stay in development. No new encounters are reserved and no absence of listener response will be inferred.

Run from the repository root with `python3 -I experiments/paired-search-wins/run.py`.
