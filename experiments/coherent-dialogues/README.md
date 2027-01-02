# One type per coda: what can the comparison change?

1–2 January 2027 UTC · @musashimiyomoto with OpenAI Codex · [#5615](https://github.com/DenisSergeevitch/whales2human/pull/5615) · exploratory audit of [#5543](https://github.com/DenisSergeevitch/whales2human/pull/5543), not a new sample. [Question](../../theories/current/coherent-dialogues.md) · [Coda choice guide](../../theories/current/coda-choice-summary.md) · [Frozen plan](plan.md) · [Output](result.txt) · [Post-score checks](challenge.md).

Across 1,095 adjacent pairs of differently labelled roles in Dominica, **955 pairs have the same five-click type**. Is that unusual if each role keeps its own patterns of repeating and changing type? The answer depends on what survives a shuffle. With those transitions intact the reference mean is **953.46**, and 41.8% of possible orderings match at least as often. This is a result about the comparison, not evidence that the whales ignored each other.

**2 January follow-up · [Can the order be tested?](direction.md)** Of 100 strictly ordered returns with a usable past and future cue, 97 have identical cues. On the other three the returning role repeats itself. Requiring a future cue excludes four of the five apparent switches toward the past cue.

## Replay first

[@rashevskiivv's reviewed comparison](https://github.com/rashevskiivv/whales2human/tree/503de70e5f7fbdb72cd5abc27dc53256c17cf50f/experiments/own-last-type) asks about association with the other role's preceding type beyond the returning role's last type. The original targets, [reviewer's exact tail](https://github.com/DenisSergeevitch/whales2human/pull/5543#pullrequestreview-6586436556) and some structural counts were known. The [plan](plan.md) was saved at `2875c5df00`, with a coding clarification at `2c29909ae5` before scoring. The audit reconstructs pairs from CSVs, not the submitted scores or a notebook.

Of 3,840 dialogue rows, 2,790 pass the four-type screen. Of 106 missing direct links to the retagging, 12 remain without a bout. The adjacency, role, time, type and bout rules leave 1,224 pairs. Removing 129 with both ends on secondary copies gives the 1,095. No replacement neighbors. Day 106 of 2014 contributes zero pairs; the other 12 days contribute 6–356 each. Day numbers and the joined deletion blocks are in the [plan](plan.md); day-by-day counts in [result.txt](result.txt).

The parent permutes the later type B among answers with the same file, B role and own previous type H, also fixing bout for non-1 roles. It scores mutual information with the earlier type A, **0.153555 nats** here. My reconstruction agrees with the exact recount, not just the published Monte Carlo approximation .0511. This is not a claim that the original random draws were miscounted.

## A row can return in another column

757 B rows also occur as A. On the [S01](../../SOURCES.md#s01-dominica-dialogues) sheet, counting the header as line 1, exchanging the B labels of 1778 and 1785 changes 1778 from `5R2` to `1+1+3`. Yet 1778 remains `5R2` as the cue for 1779. Exchanging 1295 and 1300 similarly conflicts with the history for 1298. These are allowed operations **on a table of pairs**, not possible relabellings of a single sequence with those cues and histories fixed. This extends [#5236](../../theories/current/shared-answers.md) to four-type association and both uses of a row.

Of 61 answer slots in 13 strata able to change the table, 39 also supply A, 39 supply H and 42 supply either. Keep those 42 fixed; 19 remain, but only eight can still affect the score. Six are on 26 March 2015 and two on 12 May 2016.

| Additional B rows fixed | Variable slots | Distinct tables | Assignments at or above observed information | Mean matches |
|---|---:|---:|---:|---:|
| None | 61 | 140 | 4,405,440 / 89,413,632 (4.927%) | 949.41 |
| Used as A | 12 | 18 | 7 / 72 (9.722%) | 951.67 |
| Used as H | 10 | 10 | 2 / 30 (6.667%) | 951.87 |
| Either | 8 | 10 | 1 / 18 (5.556%) | 951.67 |

Denominators count distinct placements in the **same originally informative strata**, not equally likely tables. Across *all* strata, including those unable to move the score, 144 of 8,812,607,569,920 placements respect both locks. The 18 placements above each have eight completions. A second calculation enumerating answer strings agrees on both denominators, upper counts and table counts for all four rows and all three panels. It shares the extraction, not the counting algorithm.

The predeclared crossing of .05 occurs, **but the observed information is the unique maximum among 18 assignments**. No possible score could have passed that threshold. The distinction between .0493 and .0556 should not decide a biological question. The crossing survives six of nine deletions of a contributing block (seven of ten counting the empty block). Without 26 March the first tail is .2915 and the last is .5. Dropping either secondary endpoint instead of both removes two matches and changes neither tail. The stricter [screen](plan.md) leaves 463 pairs and 397 matches: .2963 becomes .5, with only two placements. This checks sensitivity, not assignment of a particular recipient.

## Let cues and histories change together

For each role in a continuous piece of a file and bout, keep the first type and every count of directed transitions, including repeats. Allow the same row to change everywhere. For example `AABAB` and `ABAAB` use the same transitions. Compare [#3807](../exact-returns/README.md), which studied returns on compressed strings. Here repetitions matter, the outcome is cross-role association, and neither margin of the table is fixed. This is a **different null**, not an alternative way to estimate the preceding tail.

| What moves | Pairs with a movable end | Mean matches | Upper tail for matches | Upper tail for information |
|---|---:|---:|---:|---:|
| All types in the same string, ignoring order | 249 | 935.27 | .0003 | .0003 |
| Only interiors of the 13 variable strings, same endpoints (post-score) | 108 | 951.21 | .1560 | .1306 |
| Preserve transitions, planned simulation | 107 | 953.47 | .4199 | .4449 |
| Preserve transitions, exact recount (post-score) | 107 | 953.46 | .4177 | .4430 |

The simulations use 9,999 draws each plus the observation. The [post-score plan](challenge.md), `28a8853fda`, followed inspection of the simulation and possible couplings. The direct walk enumeration counts **24,190,451,712 joint orderings**, not that many observations. It combines independent components by counting their 16-cell tables, including the three pairs of strings with variable positions on both sides of a scored pair. Among 16,464 distinct tables, weighted by assignments, 10,103,582,336 orderings reach 955 matches, 10,716,388,416 reach the observed information. Margins are recomputed. Near ties use integer products, not rounded scores.

Only 13 of 568 typed strings can vary with transitions fixed. They move 125 rows and touch 107 pairs. The **endpoint check already removes much of the contrast**: do not attribute the entire difference to one-step habits. The models condition on different features and leave different amounts of the observation fixed. Features potentially carrying a response can themselves be fixed by the null. The exact mean is not a forecast made from the past.

- Opposite directions: 188 matches vs 185.06 expected on 26 March 2015, but 38 vs 41.54 on 12–13 May 2016. Omit March 26 and the residual reverses (767 vs 768.40). Omit the May block and the upper tail for matches reaches its minimum .0670. Across block deletions the information tail ranges from .0747 to .6902. These are sensitivity checks, not independent pair trials.
- Excluding either secondary endpoint: 953/1,093 matches vs 951.71, exact information tail .4501. Strict screen, also cutting strings at suspect rows: 397/463 vs 398.68, tail .7727. The narrower control cannot establish absence.
- No eligibility claim about full sound arrival: the parent allows overlap. Even the screened order on a tag clock does not locate a listener. Shared marks, echoes, pooled roles, missing calls and shared activity can imitate exchanges. We do not use IPI columns or equate tag views with individuals. A type is a catalogue classification, not a word.

## Reproduce from the repository root

Python 3.14.10, NumPy 2.6.0 and SciPy 1.18.1 here. No manual matching. Keep source files outside the checkout. The command checks all seven CSV digests before using them. The program stops on a parent recount mismatch; solver variation near classification thresholds should be investigated, not silently accepted.

```sh
d=$(mktemp -d)
s01=https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data
s19=https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset
curl -fLsS "$s01/sperm-whale-dialogues.csv" -o "$d/dialogues.csv"
curl -fLsS "$s01/DominicaCodas.csv" -o "$d/types.csv"
curl -fLsS "$s19/dswp-2014-2016-retagged-maor-2025.csv" -o "$d/S19A.csv"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.6.0 scipy==1.18.1
OPENBLAS_NUM_THREADS=1 "$d/env/bin/python" -IB experiments/coherent-dialogues/run.py \
  "$d/dialogues.csv" "$d/types.csv" "$d/S19A.csv" > "$d/out"
diff -u experiments/coherent-dialogues/result.txt "$d/out"
```

[Events and checksums](events.py) · [Table allocation](run.py) · [Second count](recount.py) · [String sampler](strings.py) · [Direct walks](paths.py). Expected: empty diff. Original [plan](plan.md) and [additional control](challenge.md) give the decision rules and full dates.

## Credit and scope

Shane Gero and the Dominica Sperm Whale Project collected and originally annotated the recordings. [S01](../../SOURCES.md#s01-dominica-dialogues), [Sharma, Gero, Payne, Gruber, Rus, Torralba & Andreas (2024)](https://doi.org/10.1038/s41467-024-47221-8), Project CETI: dialogue timing and roles, plus the full EC1 four-type catalogue screen, including overlapping dates; the catalogue's order is not used. Article CC BY 4.0, no separate repository data licence assumed. [S19A](../../SOURCES.md#s19a-retagged-deployment), [Assayag, Gero, Paradise & Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665): retagging used for bouts, not new encounters; dataset terms unclear. Links only.

Local exclusions: @lemonleks [S3092L](../../SOURCES.md#s3092l-cross-tag-links), @egbred [shared marks](../shared-click/README.md), @sergey-nechaev [S5064R](../../SOURCES.md#s5064r-s19a-repair-list), @yesetsissenov [S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings), [missing marks](../../theories/current/ending-sound.md) and the [S01 warnings](../../SOURCES.md#s01-dominica-dialogues). No raw recordings, external tables or third-party programs included. The agent chose and implemented the test; separate agent calculations checked the enumeration and sampler, not the identification of callers.
