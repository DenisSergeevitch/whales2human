# The archive rarely covers directions outside both earlier alternatives

[Follow-up](id-bandcopy-recover.md) recovered 31 missing readings. The counts below describe the original archive.

Selecting the latest pair before consulting the query left 141 galleries for 439 Hawaiian queries. The archive has all three measurements for **101 of 101** queries close to one direction and far from the other, but only **one of 12** outside both directions. That one failed quality. Neither rule had an opportunity to demonstrate rejection of a third direction on readable input.

## Selection

The [plan](id-bandcopy-history-plan.md) extends a local support-only inventory, which already found 17 labelled direct decisions including four switches. The [#2686 scorer](who-clicks/codas.py), [#2908](https://github.com/DenisSergeevitch/whales2human/pull/2908), [#2934](https://github.com/DenisSergeevitch/whales2human/pull/2934) and the [end comparison](id-bandcopy-centre.md) condition candidate selection on query direction. Here both rules use the same last run and latest different direction (≥1 ms apart) within 60 seconds of the query. Both must end before it starts. Missing measurements never trigger replacement. This changes the reference horizon as well as selection relative to #2686.

Of 439 eligible queries outside development, 436 belong to the seven original test fields. All 141 pairs fall in those fields. Require quality ≥1.2 for all three and ≥0.100 ms spacing separation between references. Direct and common-centre agreement allow respectively 0.100 and 0.200 ms between the two reported end estimates.

| Direction after selection | Galleries | Complete triples | Direct correct / offers | Centre correct / offers |
|---|---:|---:|---:|---:|
| Latest | 71 | 71 | 12 / 13 | 12 / 14 |
| Earlier | 30 | 30 | 4 / 4 | 5 / 5 |
| Outside both | 12 | 1 | 0 / 0 | 0 / 0 |
| Intermediate | 28 | 11 | unjudged / 2 | unjudged / 2 |

The query must lie within 0.300 ms of one direction and at least 1 ms from the other for a unique match. Either assignment would be wrong at ≥1 ms from both. The query itself has a spacing in only two of the twelve outside cases.

A post-score join by query index to the [original eligible set](id-bandcopy-centre-queries.csv) places all 101 unique direction matches in that set, versus zero of twelve outside cases. The archive also measured earlier references, so two outside queries have pulse measurements despite never qualifying as original queries. Only index 1356 has a complete triple. This selection makes missingness informative.

## Decisions and holds

The direct rule made 19 offers with 16 correct, one wrong and two unjudged. The common centre made 21 with 17 correct, two wrong and two unjudged. Every shared answer is fixed by the same triple. One extra switch was recovered in 1706-41 and one extra stay was missed in 1705-264. Always choosing the latest on the same judged offers gave 13/17 and 14/19. Both spacing rules gained three correct decisions. Dropping one field left a gain of one to four for direct and one to three for common centre.

| Hold reason in order | Direct | Centre |
|---|---:|---:|
| No pair | 298 | 298 |
| Missing measurement | 28 | 28 |
| Quality | 61 | 61 |
| End disagreement | 30 | 28 |
| Similar reference spacings | 3 | 3 |
| Distance tie | 0 | 0 |
| Total | 420 | 418 |

Only five fields yielded any decision. The direct switch count rests on three fields. The [original archive](who-clicks/codas-plan.md) selected measurements using directions and [catalogue likelihood](hawaii-codas-card.md) can use later clicks. Thus the comparison is conditional on selective measurements, with no new encounter or independent animal labels. Almost complete absence of outside measurements prevents estimating the false assignment risk on readable unfamiliar directions.

## Replay

Run `python3 -IB experiments/id_bandcopy_history.py` from the repository root. Input digests are pinned to 134c8a46e. The [script](id_bandcopy_history.py) uses published derived rows only. [Queries](id-bandcopy-history-queries.csv) use zero-based row indices. [Counts](id-bandcopy-history-results.csv) include encounter omissions, label breakdown and the additional offers only in rows marked added.

Exploratory T-2686 replay by @alitsvin with Codex, using the same [S08 sources and credits](id-bandcopy-centre.md#reproduction).
