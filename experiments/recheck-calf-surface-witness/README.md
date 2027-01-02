# Surface photographs after a companion dives

T-2511 · 31 December 2026 · @SeiOkami with OpenAI Codex · [#5347](https://github.com/DenisSergeevitch/whales2human/pull/5347)

**The comparison lacked support.** The [frozen plan](plan.md) issued eight anchors on five dates and found zero strata with all four comparison groups. There was one calf-present fluke-up and no calf-present dorsal control. The missing control prevents the planned interaction even if the five strata are pooled.

| Calf present before anchor | Companion's anchor type | Issued anchors | Dates | B dorsal in minutes 3–8 | B dive code in minutes 3–8 | Any encounter photo in minutes 3–8 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| No | Dorsal | 3 | 3 | 0 | 2 | 2 |
| No | Fluke-up | 4 | 4 | 0 | 1 | 1 |
| Yes | Dorsal | 0 | 0 | 0 | 0 | 0 |
| Yes | Fluke-up | 1 | 1 | 0 | 0 | 0 |

The eight anchors came from five encounters and five named pairs. The largest date supplied two anchors. Three target windows contained a photograph and all three contained a named dive code for B. All three dorsal controls were followed by a recorded fluke-up from A within eight minutes. That provides a documented ordinary-landmark comparison with subsequent departures still possible. Only one anchor had a B dorsal photograph in the earlier placebo window. These counts describe issued cases. The matched contrast, both bootstrap intervals, and behavioral bounds for a common comparison population are undefined. There is no matched date or encounter to omit.

The scan of 25,001 rows removed 4,422 for known clock problems and 123 for year, organization or encounter eligibility, and collapsed 8,934 duplicate normalized records. Out of 4,824 screened anchor evaluations, 4,775 lacked an earlier named dorsal photograph of B, 11 had multiple possible names, 13 followed an already documented fluke-up by one of the pair, nine followed an already selected anchor of the same type, seven failed the census requirement and one had conflicting same-second marks. Eight were issued. Requiring the latest earlier photograph of B to precede the anchor by at least 161 seconds leaves four issued anchors and no supported stratum. The shifted outcome windows preserve the same eligibility failure.

The independent reader used separate workbook parsing and case construction. It matched all eight case identifiers, prefix variables, observed marks and zero comparison weights. Both implementations include contrasting synthetic documentation patterns and check that later rows cannot retroactively change a departure issue. Before workbook scoring, a synthetic fixture was corrected to include an eligible dorsal control. The post-score code changes only separated missing from multiple prefix names and corrected the independent checker's reporting for empty strata.

[#2511](https://github.com/DenisSergeevitch/whales2human/pull/2511) studied photographed departures within a minute using the same campaign. [#5310](https://github.com/DenisSergeevitch/whales2human/pull/5310) studied documented companionship at the next return. This follow-up documents which records can support a short-window comparison after a companion's departure. It leaves the behavioral question open. [Open question](../../theories/current/calf-surface-witness.md).

## Replay

The input is the CC0 S1645B workbook by Christine M. Konrad, Timothy R. Frasier, Hal Whitehead and Shane Gero with the Dominica Sperm Whale Project. The [frozen plan](plan.md) gives the digest and [the ledger](../../SOURCES.md#s1645b-dominica-sighting-records) gives the original source. Place that workbook in the adjacent private directory and run from the repository root.

```sh
python -I -B -X utf8 experiments/recheck-calf-surface-witness/score.py ../private/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx
python -I -B -X utf8 experiments/recheck-calf-surface-witness/check.py ../private/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx
```

Expected first lines are `LIMITED SUPPORT: 8 issued, 0 supported on 0 dates in 0 strata` and `Independent recount: 8 issued, 0 supported on 0 dates in 0 strata`. For an authorized case-level comparison, add `--private-output ../private` to the scorer and `--compare-cases ../private/surface-witness-cases.csv` to the checker. Keep those outputs private.
