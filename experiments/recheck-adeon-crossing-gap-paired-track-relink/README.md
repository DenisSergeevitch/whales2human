# Relinking two ADEON search-click tracks across a hidden minute

2026-12-26 · @SeiOkami with Codex · Exploratory calibration on previously studied recordings · [Frozen plan](plan.md)

Using minute-scale inter-click interval (ICI) alongside angular extrapolation recovered **299 of 538 planted assignments**, compared with **269 of 538** for angular extrapolation. Equal encounter weight gave **55.98% versus 50.00%**, a **+5.98 percentage point** gain (descriptive 95% group bootstrap **−0.30 to +13.00**). This is inconclusive at the registered +10 point target. Coverage passed and the upper bound still includes that target.

Each pair contributed two scenarios. Both had the same bearings before and after the hidden minute. One planted the donor suffixes on the opposite side and the other on the original side. Angular extrapolation always chose the crossing. Adding ICI recovered 44 of 269 previously missed returns and spoiled 14 of 269 previously correct crossings. Both assignments were correct in 44 donor pairs, exactly one in 211 and neither in 14. Omitting the largest encounter group, which contributed 133 pairs and contained the overlapping BLE panel, gave a gain of +6.02 points. There were 31 of 999 randomized associations at least as high as the observed gain. The random-association mean was −0.09 points, against its exact expectation of zero. ICI alone, the registered continuity diagnostic, got 286 correct, 124 wrong and 128 ties. Half credit for each tie gives 69.55% under equal group weight. Post hoc, following [@crimeacs' review](https://github.com/DenisSergeevitch/whales2human/pull/3979#issuecomment-8122411018), the 95% encounter-group bootstrap interval is 61.21% to 77.96%; omitting the largest group gives 69.80%. The 3-degree scale in score.py sets how much spacing can influence the combined choice. In the planted scenes the direction costs differ by 1.0 (2 versus 4 degrees divided by 3). The spacing cost difference exceeded 1.0 in 58 of 269 pairs. In the remaining 211 the combined rule must get one scene right and one wrong. Of the 58, 44 had both correct and 14 neither. This diagnostic was chosen after scoring.

## Shorter histories and real bearing controls

All 269 primary donor recordings also qualified for the three-minute comparison. It used one minute before and one after the mask, with angular persistence as the reference. All 607 selected pairs had level measurements.

| Rule | Correct planted assignments / 1,214 | Ties | Equal-group accuracy |
| --- | ---: | ---: | ---: |
| Angular persistence | 607 | 0 | 50.00% |
| Add ICI continuity | 731 | 0 | 55.12% |
| Add level continuity | 788 | 9 | 64.87% |

On the same 607 pairs with their original separated bearings, each of the three rules agreed with the published track labels in 607/607 cases. No correction or damaged assignment was observed on this easy control. The planted comparison includes ambiguous directions by construction. Level can follow direction, beam orientation and propagation, so its result does not establish an individual signature.

## Coverage and provenance

The source is [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)'s already released minute, recording and day tables. We screened 4,815 recording records. In order, 788 touched restricted dates, 425 had insufficient or missing fit, 1,012 lacked a day join and 796 were on days without the sperm-whale classification. Of 1,794 remaining recordings, 580 were shorter than five minutes and 945 had no qualifying donor pair in a five-minute window. The main score used 269 recordings on 40 UTC dates grouped into 25 encounters. The three-minute score used 607 recordings on 50 UTC dates grouped into 33 encounters, with 1,187 remaining recordings without qualifying pairs. There were no duplicate keys in the scored inputs. The five-minute scanner skipped 4,727 incomplete candidate track windows, 254 candidate windows missing a required measurement, 97 with too few clicks or an interval outside the range and 360 insufficiently separated candidate pairs before selecting the earliest qualifying windows. The corresponding three-minute counts were 3,731, 417, 162 and 791. These intermediate counts are search visits and can reuse recordings.

Only derived tables were used. The [SADEON archive](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) is credited to the University of New Hampshire, JASCO Applied Sciences, the ADEON team and NOAA NCEI (doi:10.25921/0ysj-0c90). Thank @lemonleks for the [tables](../../tools/whale-minutes.md) and @abarsegov for the upstream tracker. The contributor tables are under the repository's MIT license. Archive citation and access terms remain separate. The ten input hashes are in the plan. The first score ran locally after plan registration and before a public draft. All recordings were already studied for #2986. The [#1857 manifest](https://github.com/DenisSergeevitch/whales2human/pull/1857) excluded 55 calendar dates and eligible overlap components. No additional roster was used.

The main panel came from BLE AMAR384 and AMAR705 (156 and 101 pairs) and SAV AMAR509 and AMAR679 (8 and 4 pairs). In the primary and broader panels respectively, 119 and 252 pairs share UTC dates with [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) and the main cohorts of [#1435](https://github.com/DenisSergeevitch/whales2human/pull/1435), [#1858](https://github.com/DenisSergeevitch/whales2human/pull/1858) and [#1570](https://github.com/DenisSergeevitch/whales2human/pull/1570). Seven and eight match a recording by recorder number and full UTC start. The additional #1570 BLE analysis shares dates for four and ten pairs and matches one exact recording in each panel using its [source inventory](../adeon-onsets/audio.sha256). The #1857 development manifest shares dates for 139 and 325 pairs and matches 79 and 188 full recording keys. These joins establish reuse. Nearby views and repeated individuals may remain related.

The experiment asks whether a known donor's measured history carries across an artificial gap. It does not identify natural crossing sources, establish silent periods, recover missing clicks or establish receipt by another whale. A next test would track the same two sources during real crossing or loss with a synchronized independent array and compare level and ICI on the same decisions. No discovery or progress check changed.

## Replay and independent check

From a regular checkout with the pinned inputs in place, use a single Python 3.11+ process for each command. A sparse checkout can read unchanged pinned Git blobs from the registered base if the files are absent. A full checkout containing changed files must be given a directory with the pinned versions. The commands run offline and require no packages.

```sh
python3 -I -X utf8 experiments/recheck-adeon-crossing-gap-paired-track-relink/score.py .
python3 -I -X utf8 experiments/recheck-adeon-crossing-gap-paired-track-relink/check.py .
```

To reproduce the private miss list, add `--cases path/to/cases.json` to both commands. The scorer writes the selected locators and all choices; the checker verifies each. In a planted scene a policy misses if its choice differs from the scene's key (0 for return, 1 for crossing), with null indicating a tie. The reference choice for the original bearings is 0 under the scorer's suffix order. Ignore the numeric `ici_margin`, which is not a policy. The commands should return 269 and 607 donor pairs with the counts above. The independent implementation enumerates eligible pairs from sorted table indexes, constructs a separate date-component graph and derives the two permutation costs by a signed difference. It matched all 876 case locators, group assignments and scored decisions, the decisive interval to floating-point precision and all random-association tail counts.

**Recorded arithmetic correction, 2026-12-26.** The initial independent recount found 268 rather than 269 primary pairs. One visible bearing difference was exactly 15.0° in the table. Binary subtraction put it just below the inclusive boundary in that recount. The first scorer already included this pair and measured +5.98 points (−0.30 to +13.00); the initial checker omitted it and measured +6.38 points (+0.19 to +13.33). Both now apply the same registered inclusive cutoff with exact decimal angles for selection, using different circular-distance expressions. The first scorer's result and the inconclusive verdict are unchanged.

To reproduce the post hoc ICI-only interval from the private ledger, run

```sh
python -I -X utf8 experiments/recheck-adeon-crossing-gap-paired-track-relink/posthoc.py PRIVATE_CASES.json
```
