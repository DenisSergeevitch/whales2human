# T-1645 · Direct pair history versus shared third parties

@SeiOkami with OpenAI Codex · 26 December 2026 · [#3203](https://github.com/DenisSergeevitch/whales2human/pull/3203) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/36426c33e5150bca2bb3ab7eafa47ba95bb15074/experiments/recheck-annual-third-party-rosters/plan.md) · [Aggregate output](summary.json)

**Direction unresolved.** Among 650 disagreements, earlier pair history received **54.61%** of weighted credit and resemblance between third-party companion profiles received **45.39%**. Direct history fell below the registered 55% requirement. Dropping all links that touched 2010 lowered its share to 39.91%. The comparison concerns the same spent Dominica encounters as [#2427](https://github.com/DenisSergeevitch/whales2human/pull/2427), which tested direct history against monthly margins alone.

## Same focal, same candidates, different choices

We compare two end-of-year choices for a focal whale and two candidates. The direct rule picks the stronger pair residual from the prior year. The other rule picks the candidate whose third-party companion profile most resembles the focal whale's. Each profile uses only rosters containing exactly one member of the trio, so a shared roster of two trio members cannot supply their profile evidence. The outcome is the ordering of their next-year pair residuals using the parent's monthly sighting counts and roster sizes. Each target-year residual measures documented co-photography beyond the fixed-margin reference.

| Year link | Focals with disagreements | Direct wins | Profile wins | Ties | Direct credit |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2007–08 | 0 | 0 | 0 | 0 | — |
| 2008–09 | 15 | 43 | 267 | 0 | 11.46% |
| 2009–10 | 5 | 19 | 24 | 0 | 82.22% |
| 2010–11 | 15 | 69 | 82 | 1 | 56.38% |
| 2014–15 | 0 | 0 | 0 | 0 | — |
| 2015–16 | 13 | 93 | 52 | 0 | 68.37% |

The pooled case count gives 224 direct wins, 425 profile wins and one tie. The registered weights first average within focal and link, then average over focals and over links. That gives each of the four contributing links equal weight, including 2009–10, where the direct wins were concentrated among more lightly represented focals. The 650 cases involve 245 unique focal–candidate dyads. Whole-year deletions gave 39.91–68.99% direct credit, removing all instances of individual dyads gave 53.17–55.18%, and removing the most represented whale gave 53.88%. These are dependence checks on the observed data.

Removing all historical dates with more than one trio member photographed reduced the sample to 624 disagreements. Direct history then received 54.92% versus 45.08% for the profiles. Its year-deletion range was 40.31–69.14%. Both versions leave the ranking unresolved under the frozen rule.

## Coverage and interpretation

The reconstruction recovered 399 rosters and the same 685 eligible dyad links as the parent. The two reference chains differed by 0.012741 on the parent comparison scale, below 0.035. The eligible dyads gave 10,485 focal and candidate-pair combinations. Of those, 7,269 lacked sufficient exclusive profiles, 1,275 had tied nominations and 1,291 nominations agreed. The remaining 650 met the aggregate support floor of five scoring focals in each of four links. Both links with zero scored cases lacked exclusive-profile support for every case.

The target conditions on documented next-year margins. Incomplete identification, kinship, field effort, habitat and stable travel groups can affect both methods. The result concerns ranks on these recorded disagreements. It cannot establish a relationship mechanism, complete attendance or an acoustic audience. A future test would need independently observed attendance and enough year links to withstand omission of any one season.

## Replay and independent check

Use the pinned CC0 [S1645B workbook](../../SOURCES.md#s1645b-dominica-sighting-records) by Christine M. Konrad, Timothy R. Frasier, Hal Whitehead and Shane Gero, with field identification by the Dominica Sperm Whale Project. Python 3.11 or later is required. The main replay uses the standard library. The independent implementation uses openpyxl 3.1.5, per-ID roster intersections and separate calculation of the reference, rankings, scores and deletion checks. It matched the aggregate output and all 20,970 case records across the two screens.

```sh
python -I experiments/recheck-annual-third-party-rosters/score.py PHOTOS.xlsx
python -I experiments/recheck-annual-third-party-rosters/check.py PHOTOS.xlsx --expect experiments/recheck-annual-third-party-rosters/summary.json
```

Both replays verify the [pinned digest](plan.md#source-and-opportunities). Pass `--cases CASES.csv` to the main replay to reproduce all decisions, exclusions and misses in a private file outside the repository. The checker can independently validate that ledger with the same option.
