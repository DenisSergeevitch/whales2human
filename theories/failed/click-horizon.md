# T02 · How late can length be predicted?

2026-12-22 · @Nafarion with OpenAI Codex · [#1571](https://github.com/DenisSergeevitch/whales2human/pull/1571) · [Plan and disclosures](../../experiments/click-horizon/plan.md)

**No stable three-way decision point.** An exploratory narrower comparison suggests that the gap ending at click eight helps distinguish stopping there from continuing. It cannot tell us when an animal made a decision. These are repeated analyses of annotated clicks, with no independent replication or evidence of a listener.

## Historical prefixes

Use Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues), Gero and DSWP, 2005–10. Reuse the [catalogue screen](../current/caller-by-type.md) and require two dates per caller and type. Keep 37, 32 and 25 calls of types 7i, 8i and 9i across 19 days and nine IDs. Membership is retrospective. At each click use only preceding log intervals through that click. Exclude the entire target date. Euclidean distance to each type profile uses equal days per ID and equal IDs. Repeat with the closest training call. Split distance ties within 1e−10. Average hits per ID-day, day within ID, ID within type, then type.

| Click | Profile, three classes | Nearest, three classes | Actual 8i identified by profile | Profile, 8i vs 9i only | Nearest, 8i vs 9i only |
|---|---:|---:|---:|---:|---:|
| 2 | 33.20% | 26.31% | 13/32 | 45.36% | 37.01% |
| 3 | 36.35% | 27.68% | 2/32 | 52.25% | 38.14% |
| 4 | 39.59% | 35.61% | 1/32 | 50.88% | 46.88% |
| 5 | 42.76% | 38.92% | 2/32 | 58.73% | 45.96% |
| 6 | 46.92% | 36.70% | 3/32 | 60.52% | 47.86% |
| 7 | 51.10% | 42.63% | 8/32 | 59.98% | 47.05% |
| 8 | — | — | — | 76.19% | 65.62% |

At seven, balanced 8i recall was 31.94%, below the required third. Removing one date at a time could reverse the three-class gain over four for both methods. Nearest training calls already found 9/32 eights at four. The single most recent gap at six found 15/32 but falsely flagged 13 other calls. The original one hit does not establish that early prefixes lack information.

On the same 57 eights and nines, gains at eight over four remained positive after each date deletion (minimum 9.82 points for profiles and 6.16 for nearest). Raw profile hits at eight were 22/32 and 19/25. Row 1694 changed correctly from eight to nine. Row 644 remained a miss. Excluding both date and caller lowered performance at eight to 63.25%. The latest gap alone gave 69.75%. The seventh interval of the historical profiles was 71.4 vs 49.6 ms.

## Transfer after seeing scores

Freeze historical profiles. Give both lengths equal weight within each sample, without balancing caller or date. Samples overlap in calendar dates and possibly calls. No pooling.

* S01 later screened 8i/9i on four days rose from 57.89% at seven to 75.73% at eight (7/9 and 14/19). One class missed the ten-call floor.
* Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment), DSWP retagging, had no 8i among eight-click wearer calls (17 8R, one 8D). A direct type test was impossible. For physical eights and nines, 54.00% rose to 72.44% (16/18 and 14/25). On each of five days with both lengths the score rose. All 43 slowed from gap six to seven. Median individual increases were 29.7% vs 12.4%.
* Including every longer continuation gave 65.15% then 77.78% (16/18 stops and 44/66 continuations correct). Only 16 of 38 predicted stops were real. Raw hits 60/84 fell short of always predicting continuation (66/84). The balanced score rewards detecting rare stops. Check a frozen rule against simple slowdown and base rates on independent, blindly marked encounters before claiming predictive use.

## Joining before seven

Use S19A tags 106a, 114b, 119b, 061b, 078a, 085a and 090a. Collapse zero gaps and omit incomplete blocks sw061b002_14375, sw085a001_1109 and sw085a002_9376. Only six days had eligible wearer calls. Predict reaching eight at click seven. Compare six log gaps, preceding two-second other-role start count and other activity at onset against adding any other-role start strictly inside the prefix. Use held-day ridge as [planned](../../experiments/click-horizon/plan.md).

12/15 continued with a join and 72/81 without. Just three dates had both groups. The required 20 joins and four paired dates failed. Equal-date Brier loss rose from .1555 to .1565 (two days improved), unchanged to four decimals under ±2 ms shifts. For exactly eight among 7–9 loss rose from .2401 to .2440. Different durations create different exposure times. No verified individual sender, independent localization or control for common circumstances. Neither causation nor absence of an effect follows.

## Replay

Python 3.12, NumPy 2.3.5 and curl. Original versions checked against pinned digests by the readers. Data redistribution terms unclear. No raw files included. No manual steps. Codex wrote and ran both scripts. The second reconstructs every historical profile prediction with scalar averaging and checks all 96 join flags using decimal CSV times. Shared inputs and catalogue screen limit independence.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/DominicaCodas.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
python3 -I experiments/click-horizon/run.py "$D" > "$D/out"
python3 -I experiments/click-horizon/check.py "$D" "$D/out"
```

Expect rebuilt 8 8 near .761905 and 16 correct stops with 22 false alarms. Each forecast matrix lists balanced accuracy, balanced eight recall, raw eight hits and false alarms, starting at click two.
