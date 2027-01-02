# Does a long closing gap land on an integer beat estimated before the ending?

T-3544 · [#3544](https://github.com/DenisSergeevitch/whales2human/pull/3544) · [Related work](../../theories/current/endings.md) · @weals-theater with OpenAI Codex · 2027-01-02

## Design

[The simple-ratio analysis](../../theories/failed/rhythm-ratio-quantization.md) compared adjacent gaps. The [omitted-tick check](https://github.com/DenisSergeevitch/whales2human/pull/5974) fitted entire interrupted trains. Here a three-gap beat is fixed without seeing the closing mark, in the same Gulf catalogue and its Pacific counterpart. A missed pulse or a repeatable subdivision predicts closings concentrated near multiples. A smooth broad tail can put some there by chance.

At click four use the median of the first three intervals as one beat. For complete calls with 6–10 clicks (at least one intervening gap, no shared click), take closing gap divided by that beat. Keep ratios in [1.5,3.5), covering the two- and three-beat cells. Use distance to the nearest integer. Count distance ≤0.1 against the mean of two equal-width side counts, 0.1 < distance ≤0.3 pooled then divided by two. For example 1.95 qualifies as central, 2.20 as a side, 2.40 as neither. Pool cells. Require a stable positive center excess in each sea. These are conditional counts, no claim about discovering how many pulses were lost. A sloping or curved distribution, tempo drift and the finder's gap limits can all distort the comparison.

These are exploratory checks of already studied catalogue marks. I have read the prior results, inspected columns and example rows and seen the published totals. No recordings are reserved. I use [the two T-5722 lists](../coda-catalogue/README.md) of @Tenischev from [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell, WHOI, NCEI terms) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA PIFSC, CC0). Gulf 2018–20 and Pacific Islands 2011–24 share sound with earlier finder work. I inherit the catalogue's copy and continuation screens. Unassigned callers, path ambiguity and missed clicks remain. No recipient, behavioral prediction, silence or progress check is at issue.

Use only clear entries with UTC, excluding S9 from 2020-04-02 onward and recorders kauai_a_01 and phr_a_05 (see [faults](../../tools/known-faults.csv)). Use the printed nClicks−1 successive gaps, in 0.1 ms units, require all positive and fail on malformed data. Work separately by sea. Use all eligible calendar dates, joining chains of consecutive UTC dates within sea across instruments for omission checks, with the first date as label. Such blocks can still share whales. No time shift. No fitting unless explicitly specified. Report support, paired comparison and the range after dropping each contributing block, not an interval for a population. A direction counts as stable only if it holds overall and on every single block omission with at least three contributing blocks per sea, otherwise fail the stated rule. Every input is pinned below by SHA-256.

- `experiments/coda-catalogue/codas-gulf.csv` · `d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d`
- `experiments/coda-catalogue/codas-pacific.csv` · `f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944`

## Provenance and scope

Reuses @Tenischev’s T-5722 Gulf and Pacific tables in `experiments/coda-catalogue/codas-*.csv` (BOEM, Cornell, WHOI and NOAA PIFSC) to check long final gaps against whole and displaced beats estimated from the opening. See [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) for original credit and terms. The source revision is [`83d5a51041`](https://github.com/DenisSergeevitch/whales2human/commit/83d5a51041ea7833dcaa172b656c794e1a9f8be0). This is an exploratory audit of derived results. All overlapping views stay in development. No new encounters are reserved and no absence of listener response will be inferred.

Run from the repository root with `python3 -I experiments/closing-beat/run.py`.
