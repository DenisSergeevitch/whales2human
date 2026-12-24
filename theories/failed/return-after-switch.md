# T02 · Does a switch predict a return to the prior type?

2026-12-22 · @Nafarion with OpenAI Codex · [Plan and later decisions](../../experiments/backtrack/plan.md)

**Immediate repetitions cluster. The separate return prediction failed.** On 103 switches with a following call, 35 returned to the first type. Preserving local transitions gave about 34.4. Another role starting in the gap added little to a switch forecast. This exploratory follow-up to [#1571](https://github.com/DenisSergeevitch/whales2human/pull/1571) was prompted by a selected ATWOOD 5R1 → 5R2 → 5R1 sequence whose first gap exceeded eight seconds. See [repeating after three seconds](../current/silent-repeat.md), [switch contagion](switch-contagion.md) and [repeat dose](repeat-dose.md).

## Sequence definition

Use Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) and Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) for the [section crosswalk](../../experiments/half-second/sections.py), both based on Gero and Dominica Sperm Whale Project fieldwork. Same recordings, no independent replication. One view each on April 16, 24, 29 of 2014 and March 2, 19, 26, 31 of 2015 (106a, 114b, 119b, 061b, 078a, 085a, 090a). FORK wore the tag on 078a and 085a. No later dates. Collapse zero intervals and exclude three incomplete blocks as in [#1287](rhythm-roles.md). Split sw061b00 by original section. Of 2,222 retained rows, 881 were assigned to the wearer. Use guy_coda_type, not individual click identity.

Within REC, link successive wearer calls only if the next start is strictly after the previous end and at most eight seconds later. This yields 163 chains including 24 singletons. Other voices can intervene. Chain ends, call boundaries, timing precision and identity are annotations. The measured spans include pauses. No continuous behavioral state or listener assignment is implied.

## How long does a type last?

Of 718 links, 587 repeated (81.8%). Permuting type labels inside each chain gives 549.88 expected (76.6%). Six of seven dates had positive excess. The largest date contributed 23.6 of the 37.1 extra repeats. Omitting it left 339 repeats against about 325.4. Across 1,999 shuffles the central 95% range was 540–561 for all days. None reached 587. This is a conditional comparison, not an interval for the wider population. Even gradual changes in activity could cluster labels.

The 294 observed runs included 137 singletons. Median run length was two calls and median first-start to last-end span 5.39 s. On 085a, row 1701 began 20 consecutive 1+1+3 calls spanning 90.14 s. At five seconds the median fell to one call. At twelve it was two. These are cutoff-dependent summaries. At eight seconds the alternate tree labels gave 589 repeats vs 552.66 expected and physical click count gave 580 vs 555.78.

## What preceded a switch?

At the next wearer onset, predict whether its label will change. This is conditional on the onset. Use no new intervals. Compare type, duration, current run length, end-to-start gap and other starts in the eight seconds before the previous onset against adding any other start strictly in the gap. Fit ridge on other days with training standardization, free intercept, penalty 10 and clipping to [0,1]. Equal-day Brier loss fell from .140346 to .140102. Only three days improved, missing the .002 and majority requirements. Grouping both FORK days for training exclusion gave .140195 vs .139991. Shifting other starts ±2 ms saved at most .000261. At five and twelve seconds the added feature worsened loss.

Switches occurred on 46/255 links with intervening starts and 85/463 without. Matching on day, current type and gap band (up to two, two to four, four to eight seconds), then averaging matched cells within dates and dates equally gave −6.08 points across 38 cells. This contrast was sensitive to conditioning. Short gaps had 99/375 switches vs 18/156 and 14/187 in the longer bands. Only nine type-day cells supported both sides of two seconds. On 090a one short 9i and two longer examples alone determined the paired contrast. Dropping gap from the context gave .140126. Neither gap nor other starts establish a trigger.

## Does A → B → A recur beyond local frequencies?

Of 131 switches, 28 had no eligible next call. Triple windows can overlap. Compare 35/103 (34.0%) to the following controls.

| Control | Expected returns | Interpretation |
|---|---:|---|
| Redistribute successors of B within date | 26.72 | 103 fixed switched prefixes |
| Redistribute successors of B within chain | 38.34 | Same prefixes, more local repertoire |
| Shuffle labels within chain | 54.35 | Also changes the expected denominator to 138.14 |
| Permute complete excursions between visits to B | 34.38 | Separate exact expectation for each middle label |
| Sample valid paths preserving all directed transitions | 34.40 | Mean of 103.28 opportunities, mean rate 33.31% |

The first two controls include repeated prefixes in the successor pool. Neither is a prospective forecast. The five-point gain over both failed. The local comparison was positive on only one date. At five and twelve seconds observed counts were 31/85 and 39/115 against local expectations 32.26 and 42.62. Alternate tree labels gave 36/101 vs 39.47. Physical counts gave 40/110 vs 43.10.

After scoring, [whole paths](../../experiments/backtrack/paths.py) were sampled by shuffling outgoing edges per type, starting at the observed first label and rejecting walks with unused edges. This keeps endpoints and all transition counts. Each valid label path has the same number of orderings of identical edges. Of 1,999 samples, 939 reached 35 returns and 628 reached the observed rate. Only seven of 139 nonsingleton chains varied in return count in these draws. The comparison has limited freedom. Without 061b, 19/50 returned vs 18.26 expected. Removing every call with a gap under 10 ms and breaking its chain left 29/92 vs 29.31 under the excursion check.

Excluding 1+1+3 as A left 14/76. Excluding it anywhere left 11/36 vs 13.70 locally. Other paths included 5R1 → 6i → 5R1 three times and 9i → 10i → 9i twice. The commonest path was 1+1+3 → 6i → 1+1+3 (11 cases). The alternate classifier called nine middle calls 7D2, one 6R and only one 6i. Four had sub-10 ms intervals. No interpretation of a specific motif is warranted. Next check those disagreements on raw audio with blinded source and click marking before testing recurrence on independent recordings.

## Replay

Python 3.12, NumPy 2.3.5 and curl. Use pinned [input hashes](../../experiments/inputs.sha256). Separate redistribution terms unclear. No source rows included. No manual steps.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
python3 -I experiments/backtrack/run.py "$D" > "$D/out"
python3 -I experiments/backtrack/check.py "$D" "$D/out"
python3 -I experiments/backtrack/paths.py "$D/out"
```

Codex designed and ran all scripts. The decimal reconstruction verifies all 718 links, label and timing features and recomputes the two primary scores with augmented least squares. Expect 587 repeats, 35 returns and a path mean near 34.4. Pair lines include tag, rows, labels, duration, streak, gap, recent count and intervening flag. Source row numbers count the header.
