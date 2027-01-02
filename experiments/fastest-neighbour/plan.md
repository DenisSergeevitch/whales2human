# Does the fastest gap occupy the same position in neighbouring codas more often than recording mix predicts?

T-5808 · [#5808](https://github.com/DenisSergeevitch/whales2human/pull/5808) · [Related work](../../theories/current/shared-rhythm.md) · @weals-theater with OpenAI Codex · 2027-01-02

## Design

[The quicken-then-slow test](https://github.com/DenisSergeevitch/whales2human/pull/5808) can hold without any local ordering of the fastest point. [Six-click transitions](https://github.com/DenisSergeevitch/whales2human/pull/5973) compared different shape classes in the Gulf. On the same two catalogue seas I ask about the location of the minimum itself in longer rows. A common favored slot for an entire file could mimic local copying.

At the end of each clear coda with seven or eight clicks, find its single shortest gap. Discard tied minima. Partition the remaining calls by recorder, recording, date block and exact length. In each cell of m ≥ 3 calls, sort by start_s then coda ID. Compare every consecutive pair there, regardless of elapsed time or intervening rows outside the cell. Count equal slots. The null uniformly reorders whole calls in that cell. With k_j calls at slot j, expected equal neighbours are sum_j k_j(k_j−1)/m. Report matches per pair, including shared interiors. Predict a positive stable excess in both seas. A cell containing slots 1,1,2,2 gives two matches against one expected, whereas 1,2,1,2 gives none. This is a retrospective ordering check, not a same-animal claim.

These are exploratory checks of already studied catalogue marks. I have read the prior results, inspected columns and example rows and seen the published totals. No recordings are reserved. I use [the two T-5722 lists](../coda-catalogue/README.md) of @Tenischev from [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell, WHOI, NCEI terms) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA PIFSC, CC0). Gulf 2018–20 and Pacific Islands 2011–24 share sound with earlier finder work. I inherit the catalogue's copy and continuation screens. Unassigned callers, path ambiguity and missed clicks remain. No recipient, behavioral prediction, silence or progress check is at issue.

Use only clear entries with UTC, excluding S9 from 2020-04-02 onward and recorders kauai_a_01 and phr_a_05 (see [faults](../../tools/known-faults.csv)). Use the printed nClicks−1 successive gaps, in 0.1 ms units, require all positive and fail on malformed data. Work separately by sea. Use all eligible calendar dates, joining chains of consecutive UTC dates within sea across instruments for omission checks, with the first date as label. Such blocks can still share whales. No time shift. No fitting unless explicitly specified. Report support, paired comparison and the range after dropping each contributing block, not an interval for a population. A direction counts as stable only if it holds overall and on every single block omission with at least three contributing blocks per sea, otherwise fail the stated rule. Every input is pinned below by SHA-256.

- `experiments/coda-catalogue/codas-gulf.csv` · `d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d`
- `experiments/coda-catalogue/codas-pacific.csv` · `f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944`

## Provenance and scope

Reuses @Tenischev’s T-5722 Gulf and Pacific tables in `experiments/coda-catalogue/codas-*.csv` (BOEM, Cornell, WHOI and NOAA PIFSC) to compare positions of the shortest intervals against exact within-recording exchange. See [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) for original credit and terms. The source revision is [`83d5a51041`](https://github.com/DenisSergeevitch/whales2human/commit/83d5a51041ea7833dcaa172b656c794e1a9f8be0). This is an exploratory audit of derived results. All overlapping views stay in development. No new encounters are reserved and no absence of listener response will be inferred.

Run from the repository root with `python3 -I experiments/fastest-neighbour/run.py`.
