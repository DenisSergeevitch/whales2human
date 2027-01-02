# A displaced clock can land on the catalogue partner

[#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · @alitsvin with Codex · [Plan](id-bandnull-pathwrong-plan.md) · [Code](id-bandnull-pathwrong.py) · [All date and support panels](id-bandnull-pathwrong.csv)

**Only 13 queries had usable candidates at every shift, all on April 1.** Eleven confirmed at zero and none confirmed under any displacement. This meets the directional prediction on one date. Across all queries, four of five displaced confirmations actually agree with #3074. A displaced clock is an unreliable proxy for a missing partner.

| Shift added to A (s) | Queries supported | Singleton | Issued → confirmed | Catalogue links in window | Confirmed on catalogue |
|---:|---:|---:|---:|---:|---:|
| 0 | 187 | 11 | 142 → 126 | 164 | 126 |
| −60 | 85 | 19 | 26 → 4 | 5 | 4 |
| −30 | 121 | 16 | 25 → 0 | 0 | 0 |
| +30 | 146 | 17 | 29 → 1 | 0 | 0 |
| +60 | 127 | 14 | 19 → 0 | 0 | 0 |

All arms start with 977 A-row and target-tag queries from 795 distinct A rows. March 19 reuses sw078a against two tags. Missing TagOnTime excludes 52 sw133a queries, and six more A prefixes are unusable. At zero, 732 other queries lack a usable B. Ten supported queries score below two, 28 tie across candidates and seven have tied winning alignments. One issued suffix is incomplete and 15 fail the check. Six confirmations come from singleton pools.

## Support and selection

| Date | Queries | Zero supported | Zero issued → confirmed | Displaced confirmations |
|---|---:|---:|---:|---|
| 2014-04-29 | 95 | 93 | 80 → 70 | 0 |
| 2015-03-19 | 378 | 0 | 0 → 0 | 4 at −60 s |
| 2015-03-31 | 333 | 24 | 2 → 0 | 0 |
| 2015-04-01 | 119 | 70 | 60 → 56 | 1 at +30 s |
| 2016-05-12 | 52 | 0 | 0 → 0 | 0 |

The four March 19 confirmations arise on sw078b/c. The single April 1 shifted confirmation has no catalogue link. All confirmed catalogue agreements are endpoint-unique within tag pair. Omitting March 31 leaves 644 queries and unchanged confirmation counts. The post-score window audit counts catalogue links before prefix exclusions.

Requiring support at zero and one displacement separately yields the following comparisons. Queries recur across shifts.

| Displacement (s) | Common queries | Zero issued → confirmed | Shifted issued → confirmed |
|---:|---:|---:|---:|
| −60 | 79 | 61 → 57 | 21 → 0 |
| −30 | 115 | 90 → 83 | 23 → 0 |
| +30 | 131 | 103 → 87 | 25 → 1 |
| +60 | 102 | 81 → 70 | 14 → 0 |

## Procedure and limits

Use the seven preselected lexicographic tag pairs, with all A rows, including unlinked ones. Require equal dates and B TagOnTime + TsTo within 10 seconds inclusive of A TagOnTime + TsTo plus shift. Never fit a clock correction. Apply [the missing-partner prefix rule](id-centre-pathabsent.md) allowing one candidate. Use complete zero-based prefixes withholding two original marks, maximum ordered one-to-one pairing with skips and lag range ≤2 ms, unique top score ≥2 and unique winning alignment. Require both withheld lag errors within ±1 ms of the midpoint of extreme winning lags. Never rerank. No supplied bout, count matching or collision mask. Only then consult [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074).

The panel already selects tag pairs with known links. Activity density and available candidates change with displacement. The catalogue itself uses timing. These comparisons cannot estimate a field false-positive rate or resolve [#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940) source disagreements. Independently synchronized clocks would be needed.

Run `python3 -IB experiments/id-bandnull-pathwrong.py ../inputs` using [the pinned inputs](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/README.md) at S19A/retagged.csv and coda-pairs-62225543.csv under that directory. Standard library only, input hashes verified.
