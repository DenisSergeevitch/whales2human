# A missed-click echo cannot match most close-start prefixes

[T-2357](../../theories/failed/answering-alone.md) · [#3197](https://github.com/DenisSergeevitch/whales2human/pull/3197) · 26 December 2026 · @SeiOkami with OpenAI Codex

**The moving echo model is incompatible with the marks in 110 of 116 published near-start pairs.** A constant-delay copy with the same one-click omission allowance fails in 116. The moving model still fails in 96 if one positive later mark can have an unlisted direct origin. This is a timing bound on the echo model anchored to the two marked starts.

## What the second mark tests

[#2887](../near-start-bound/README.md) observed that an echo with a missed click can survive the earlier short-gap and direction screens. The [frozen plan](plan.md) takes the earlier and later onsets, A1 and B1, as the direct and reflected paths of the same emitted click. It then checks whether successive positive marks on B can map to earlier A marks in order, with one A ordinal skipped and changing delay. It tests each prefix through B5 or the listed end, allowing ±2 ms at each mark and a maximum delay change of 0.03 ms per ms of elapsed time. Each check uses the B mark's timestamp plus 4 ms, allowing room for uncertain A origins at the boundary.

| Later mark | Prefixes reaching the check | First contradiction |
| --- | ---: | ---: |
| B2 | 116 | 81 |
| B3 | 35 | 15 |
| B4 | 20 | 10 |
| B5 | 7 | 4 |

The first contradictions occur 60.0 to 1,443.4 ms after the earliest marked start. Three of the six compatible pairs reach B5 and three have a listed end at B4. The rule excludes only the stated path and onset assignment. Even the broad check allowing one unlisted origin retains 20 compatible pairs.

| Delay or mark assumption | Contradictions / 116 |
| --- | ---: |
| Constant delay, zero or one omitted A ordinal | 116 |
| Changing delay, zero omitted A ordinals | 113 |
| Changing delay, one omitted A ordinal | 110 |
| Same, allowing one unlisted A origin after B1 | 96 |
| Same one-omission model, 0 / 1 / 4 ms mark error | 116 / 115 / 101 |
| Same one-omission model, delay slope 0.015 / 0.06 ms/ms | 115 / 102 |
| No limit on delay change, same arrival order and one omission | 45 |

On the predeclared grid, one pair first becomes compatible at a delay slope of 0.015, five at 0.03, and eight at 0.06. Another 57 become compatible only in the unbounded check, leaving 45. The 46 pairs with the historical short-gap flag give 44 contradictions, or 42 using one unlisted origin. The other two short-gap pairs already fit the primary echo model, so this flag alone cannot resolve the alternative.

## Coverage and controls

The exact pairs and all 46 short-gap flags match [the previous analysis](../near-start-bound/results.txt). All 116 qualified under the fixed conditions. The selected pairs occupy 41 of the 65 reconstructed clusters and 13 of the 14 spent group dates. The source gives two spellings for 2 March 2015. An initial summary treated these as separate dates. They are pooled below, and the pair scores are identical under either spelling.

| Date | Tag | Pairs | Short-gap flags | Moving echo contradictions |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | 106a | 2 | 0 | 2 |
| 2014-04-24 | 114b | 0 | 0 | 0 |
| 2014-04-29 | 119a | 2 | 1 | 2 |
| 2015-03-02 | 061b | 51 | 14 | 48 |
| 2015-03-19 | 078a | 4 | 1 | 4 |
| 2015-03-26 | 085a | 16 | 7 | 16 |
| 2015-03-31 | 090a | 11 | 6 | 11 |
| 2015-04-01 | 091a | 4 | 3 | 4 |
| 2015-04-07 | 097a | 2 | 1 | 0 |
| 2015-04-10 | 100b | 7 | 5 | 7 |
| 2016-04-12 | 103a | 8 | 1 | 7 |
| 2016-04-24 | 115b | 1 | 0 | 1 |
| 2016-05-12 | 133a | 7 | 6 | 7 |
| 2016-05-13 | 134a | 1 | 1 | 1 |

Dropping 2 March leaves 62/65 contradictions overall and 31/32 among short-gap flags. Dropping each date in turn leaves 94.0% to 96.5% overall. At least one pair contradicts the echo rule in 40 clusters. The count is 51/55 with the wearer's listed onset first and 59/61 with it second. This is a census of the earlier selection with some shared dates and clusters. There is no new encounter or sampling-based inference.

The two 061b table examples previously identified as full copies by [T-2524](../../theories/current/second-voice.md#what-is-wrong-in-the-table) both fit. All 882 deterministic copies with allowed drift and omission fit, with 98 tests in each of nine control conditions. On 105 pairs with a nearby later-track shape available for rotation, 99 real prefixes fail versus 90 with the rotated shapes at matched horizons. The rotation shows that accidental timing compatibility is possible and gives no estimate of field error or sensitivity.

## What remains unresolved

The labels and complete tracks define the retrospective selection. The prefix check only tests arrival options within those labels. A different onset association, multipath, or more missing or wrongly assigned marks could give a different score. The annotation table cannot establish continuous sound, direct arrivals, two distinct emitters, the recipient's own behavior or what it heard. Source-tag labels and matched order alone cannot distinguish these explanations. The bound does not change the near-start ratio in T-2357. The next test would blindly mark direct and reflected peaks on synchronized continuous channels before checking the candidate onset and the first contradicting prefix.

## Replay

Use the checksum-pinned [S19A](../../SOURCES.md#s19a-retagged-deployment) table credited to Assayag, Gero, Paradise and Diamant and the Dominica Sperm Whale Project. Separate dataset terms remain unclear. The table and new case-level timing lists stay local. Use Python 3.11+ with the standard library and Git with the plan's base object available for the independent locator check. No downloads or manual labels enter the replay.

```sh
python -I experiments/recheck-onset-anchored-echo/score.py RETAG_CSV
python -I experiments/recheck-onset-anchored-echo/check.py RETAG_CSV
python -I experiments/recheck-onset-anchored-echo/score.py RETAG_CSV --cases PRIVATE_CASES_JSON
```

The last command writes all case keys, compatibility decisions, the first failing ordinal and elapsed deadline where present, and one compatible primary mapping where possible. Indices in the mapping start at zero. Keep that output out of the repository. The independent program reconstructed the selector and used exact rational pairwise delay inequalities rather than interval propagation. It matched all 116 locators and 46 short-gap flags to the prior table, agreed on 1,276 pair-by-rule decisions and checked 6,193 prefix invariances. The plan was frozen in `db8a72d083c8c9a9a078117a672f60f8bf3834b0`. Both calculations were committed in `a4119ca7ea78f99459b1c419e1ce64f1a2b3ad8b` before scoring. Normalizing duplicate spellings of 2 March changed the date summary only.
