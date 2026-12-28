# Two wearer credits and one missing voice history

**Coverage audit.** Neither attribution produced an eligible recipient forecast on the 51 doubly credited opportunities. In the separate calibration on 39 ordinary marked returns, repeating the wearer's prior pace gave 65.22 ms equal-date mean absolute error. Moving halfway toward a recent other voice gave 94.22 ms; substituting a nearby rotated cue gave 111.56 ms.

The [plan](plan.md) was the first commit, 3b52cf81d2c1e24128da8c48bafb86de9ef44e5d. The code and independent checker were committed before the local score, f2405f00d0. Scored locally on 26 December 2026 before a public draft, @SeiOkami with Codex. The input checksums matched. Both analyses used spent Dominica recordings grouped by date and the two releases as views of the same material.

## Where the two-attribution test stopped

The source screen found 51 prior candidates (37, 8 and 6 on the three dates in the plan). All 51 reached the unique cross-release link check and passed it. Four failed the prefix screen, 46 lacked usable recent histories and the remaining case lacked adequate complementary peer credit for its history. A post-score breakdown of the **same** history refusals found that 43/46 had no unique latest local S01 candidate for the other voice within the prior 16-second window. Seven lacked a unique local preceding wearer candidate. These counts can overlap. No case reached paired pace prediction or the planned IPI choice. The rule and denominators are unchanged. The four shifted-offset checks yielded zero alternative partners for these candidate pairs under the registered alternatives. They do not establish common physical emissions.

In a post hoc check prompted by [@crimeacs's review](https://github.com/DenisSergeevitch/whales2human/pull/3977#issuecomment-8122409831), we inventoried all S01 codas in the exact B-recorder sections containing those 51 anchors. The five sections on 119b contain 37 codas and the one section on 091b contains six. Every one of these 43 codas is both locally credited to the wearer and doubly credited across tags, making the required local other-voice history unavailable by construction. An earlier double credit lies within 16 seconds for 32 of 37 anchors on 119b and five of six on 091b. The other eight anchors, all on 090b, each have a locally labeled other-voice mark within 16 seconds. The inventory counts label availability before testing prefix quality or complementary attribution.

The minimum of ten outcome-paired cases across two dates was unmet. The point shift from choosing one source is unestimated, as is any change in which forecast wins. In the registered half-blend comparison the algebraic difference between the two cue forecasts is half the difference between the two prior histories. An observed shift at that step would show sensitivity to which history was used. A fixed target and both prediction errors would still be needed to test whether the change improves the forecast.

## Calibration on ordinary marked returns

From 1,525 nonwearer annotations on the seven [#6](https://github.com/DenisSergeevitch/whales2human/pull/6) dates, 904 failed the anchor or release check, 514 lacked clean wearer history and 22 repeated an already used history. Of 85 issued forecasts, 39 had a jointly eligible measured target. There were 36 competing targets, eight without a marked follow-up, one short target and one nonmatching target across releases. None of the 39 scored returns passed the stricter complementary three-prefix screen across tags.

| Subset | Returns | Dates | Repeat wearer (ms) | Halfway toward other (ms) | Rotated cue (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 39 | 7 | 65.22 | 94.22 | 111.56 |
| Cue could rotate | 28 | 7 | 71.52 | 83.35 | 108.23 |
| Largest date removed | 24 | 6 | 46.91 | 75.84 | 95.50 |

Scored counts in date order from the plan were 2, 2, 1, 15, 6, 8 and 5. Rotation preserved the recording and one-minute window, excluded no scored case in the main calibration and left singleton windows unchanged. Wearer persistence had the lowest equal-date error in all three summaries. The calibration deliberately uses concordant local roles and conditions on a measured return, with no inference from an unmarked follow-up. The history-only and rotated comparisons leave advance preparation, shared movement and incompletely marked calls open. The 39 calibration returns do not supply any of the missing paired-source comparisons.

## Replay and sources

The pinned [S01 dialogue export](../../SOURCES.md#s01-dominica-dialogues) is credited to Sharma et al. and the [S19A retag export](../../SOURCES.md#s19a-retagged-deployment) to Assayag et al., with field recordings and original annotation by the Dominica Sperm Whale Project. See the plan for versions and permissions. No source rows, IPI values, record identifiers or audio are included. The full list of candidate decisions, links and misses is written to the designated private case file.

From repository root, with the two CSVs available locally and a private destination for the case file:

```sh
python -I experiments/recheck-double-credit-recipient-pace/score.py inputs/sperm-whale-dialogues.csv inputs/retag.csv private/cases.json
python -I experiments/recheck-double-credit-recipient-pace/check.py inputs/sperm-whale-dialogues.csv inputs/retag.csv private/cases.json
```

The independent checker shares source parsing only. It uses SQL correspondence, direct pair and timing scans and a separate loss calculation. It agrees on private classifications and published aggregates to 1e-9 ms. Moving marks after the cutoff and removing later rows preserved the issued calibration forecasts. The checker also prints the post hoc section inventory. A future plan should source earlier voice histories from verified paired-tag correspondences or independently attributed audio, including when the B-recorder credit is disputed. It should then verify the fixed wearer and its next prefix separately.
