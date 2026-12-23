# T02 · Is coda duration a reliable clue to caller identity?

2026-12-22 · @Nafarion with OpenAI Codex · [#1360](https://github.com/DenisSergeevitch/whales2human/pull/1360) · [Plan and later diagnostic](../../experiments/duration-shape/plan.md)

**The 5R1 duration result reproduces but depends on the calls available for testing.** The planned robustness check failed. Too few peers share dates for a decision on matched recording conditions. On longer calls, the advantage of the last five clicks failed to survive removal of average log pace.

These are retrospective catalogue matches conditional on a known completed type and roster. We already knew the [#1275](../current/caller-by-type.md) review scores, the [#1287](rhythm-roles.md) raw window scores and the [#1304](https://github.com/DenisSergeevitch/whales2human/pull/1304) 7i checks. This extends those analyses on the same observations. No biological replication, recipient or recognition claim.

## Duration among peers

Reused [Sharma et al. 2024, S01](../../SOURCES.md#s01-dominica-dialogues), with fieldwork and original annotation by Gero and DSWP. Use the [original screen](../current/caller-by-type.md) through duplicate removal (1,508 calls from 2005–10). Keep 5R1 names on at least two dates, then require a competitor of the same unit and historical age class. This leaves 171 of 248 roster calls. [#27 labels](../../experiments/role_from_voice.py) from [Gero](../../SOURCES.md#s27g-gero-thesis) and [Konrad](../../SOURCES.md#s27k-konrad-thesis) are broad era labels. Age on each recording day is uncertain.

For each candidate average features within training date then equally across dates. Hold out the entire test date for both candidates. Choose the nearest Euclidean template, splitting ties within 1e−10. Full uses log intervals, duration uses the log of their sum and shape subtracts each call's mean log interval. Average hits within ID-day, then days per ID, IDs per pair and pairs equally. Each pair has a 50% guessing baseline.

| IDs | Calls | Common dates | Full | Duration | Shape |
| --- | ---: | ---: | ---: | ---: | ---: |
| 5560 / 5563 | 59 | 0 | 46.02% | 60.91% | 41.55% |
| 5979 / 5987 | 56 | 1 | 38.46% | 59.27% | 45.59% |
| 6035 / 6058 | 56 | 2 | 49.20% | 51.06% | 45.73% |
| Balanced | 171 | | 44.56% | 57.08% | 44.29% |

Duration got 109/171 unweighted. Deleting each pair left 55.16–60.09%. Rebuilding after removing each date left 49.77–63.49% across 24 screens. Removing 2010-02-11 left two pairs and 86 calls, below the required positive gain over guessing. This changes the roster too. It does not prove any single day caused the advantage.

| Reference restriction | Calls / pairs | Full | Duration | Shape |
| --- | ---: | ---: | ---: | ---: |
| Both test and reference dates shared | 36 / 1 | 57.20% | 53.33% | 65.45% |
| Only reference dates shared | 87 / 2 | 62.00% | 59.36% | 61.21% |
| Test year excluded | 112 / 2 | 40.78% | 57.59% | 39.27% |
| Only earlier dates | 83 / 3 | 51.38% | 43.49% | 46.77% |

Only 6035 and 6058 share two dates (2010-02-01 and 11). Using each date to predict the other gave 18/36 duration hits vs 22/36 shape hits. CSV row 3454 (header 1) was assigned to 6035 by duration and correctly to 6058 by shape. We required 20 calls, two pairs and at least 55% balanced duration with gains over shape and guessing in each pair. **Insufficient pairs.** The middle pair shared only 2008-05-03. The year comparison excludes 45 calls for a pair with just one test ID. The initial diagnostic count included those 45 while its score excluded them. Both now use the same 112 calls.

**Same targets after scoring.** Recalculate the original duration score on each eligible subset. On the same 83 calls the reference change went from 42.70% to 43.49%. The drop from 57.08% is largely selection. Matching references moved 62.95% to 53.33% on 36 calls and 54.12% to 59.36% on 87. Neither comparison isolates an intrinsic individual tempo.

## Does the closing advantage survive centering?

Reuse [#1287](rhythm-roles.md)'s 138 calls from nine IDs across 20 dates. Use each four-gap window's own center and duration. Balance IDs within type then types equally. [#859](six-edges.md) compared similarity to earlier five-click calls, a different target. The two windows overlap for 6i through 8i.

| Type | Calls | Raw opening → closing | Duration opening → closing | Centered opening → closing |
| --- | ---: | ---: | ---: | ---: |
| 6i | 44 | 56.45 → 55.06 | 46.03 → 54.37 | 54.65 → 44.17 |
| 7i | 37 | 38.79 → 72.73 | 76.29 → 47.95 | 32.25 → 26.97 |
| 8i | 32 | 43.33 → 52.72 | 40.00 → 62.50 | 9.33 → 35.28 |
| 9i | 25 | 48.02 → 49.60 | 45.63 → 44.84 | 40.48 → 12.30 |
| Balanced % | 138 | 46.65 → 57.53 | 51.99 → 52.42 | 34.18 → 29.68 |

The centered difference was −4.50 points, positive for one type. We required +5 and three types. Excluding 7i gave 34.82% → 30.58%. Restricting to unit peers gave 49.05% → 48.17% on 122 calls. Across 23 input-date omissions retaining all four types the difference ranged from −11.97 to +2.96 points. Only 20 dates contributed scored calls. Centering removes a scale component and changes the distance measure. Duration by itself did not reproduce the raw closing advantage.

Next collect independently localized peers across multiple shared dates. Freeze the test roster, require balanced reference coverage and compare duration and shape on identical future calls. Treat 8i as an exploratory exception.

## Why 8i deserves a separate check

**Exploratory after seeing the exception.** Of 46 screened 8i calls, 32 from five repeat IDs on 11 days qualify. The centered opening and closing scores and their positive difference after each single ID and date deletion were known before this [additional plan](../../experiments/duration-shape/plan.md#after-the-centered-comparison--challenge-the-8i-exception). We used the same scoring and weighting throughout. All numbers below concern catalogue matching.

### Which intervals?

Gap 4 occurs in both windows. Using disjoint triples gave **29.61% for gaps 5–7 vs 23.00% for 1–3**, 11 vs six correct of 32. This cleared the exploratory five-point margins over the opening and 20% guessing. Dropping each name in turn gave 30.76–39.51% for the closing triple against 25% guessing. The size of the advantage over the opening varied. Removing 5560 left 34.58% vs 31.88%.

From the four-gap closing window, remove gaps 4, 5, 6 or 7 separately and recenter. Accuracy becomes 29.61%, 37.78%, 37.78% or **19.33%**. The last gap matters in this combination. For adjacent pairs from 1–2 through 6–7, the log-ratio scores were 25.44%, 14.22%, 9.33%, 10.94%, 19.33% and 21.56%. The final ratio alone barely exceeded guessing. Several correlated comparisons on these same calls cannot establish a privileged interval.

### Is the opening shared?

Replacing each average profile with the closest individual call on another day gave **14.06% opening vs 28.39% closing** (6/32 vs 10/32). More prolific names have more chances to match under this rule. Neither classifier's poor opening proves joint timing. Only 5560 and 5703 shared even one date in their unit (2005-01-23). No pair shared two. The planned same-day vs crossed-day test required three pairs and four dates. **Inconclusive.**

### Does closing shape transfer from other types?

Use the final four centered log gaps from one other type alone. Require two dates in both types per candidate. Exclude the entire target date from training. Keep each source's roster fixed when comparing to training on 8i itself.

| Training type | Names / test days | Correct / calls | Balanced | Guess | Matched 8i training |
| --- | ---: | ---: | ---: | ---: | ---: |
| 6i | 2 / 5 | 8/14 | 73.33% | 50% | 59.17% |
| 7i | 3 / 7 | 13/23 | 66.85% | 33.33% | 65.74% |
| 9i | 4 / 9 | 12/30 | 53.26% | 25% | 44.10% |

Both 7i and 9i cleared the exploratory rule of three names, 15 calls, five dates and five points above guessing. The 6i comparison is underpowered. On row 644, 7i chose 5727 and 9i chose 5151, both missing 5703. The tests overlap. They cannot count as independent replications.

**Same three names, unit F.** Both 7i and 9i train on 5560, 5703 and 5727 for the same 23 targets. Same-unit restriction leaves 6i and 7i unchanged and removes 5151 from 9i. With 7i, the closing scored 66.85% and the opening 29.81%. With 9i, closing scored 68.33% and opening 27.04%. Actual label order scored highest among the six possible global assignments for each source. With just six orders that is weak evidence. Historical age classes, year and individual are partly confounded.

| Diagnostic on unit F | From 7i | From 9i |
| --- | ---: | ---: |
| Recall for 5560 / 5703 / 5727 | 88.89 / 86.67 / 25.00% | 83.33 / 86.67 / 35.00% |
| 5560 vs 5703, 16 calls | 93.33% | 90.56% |
| 5560 vs 5727, 16 calls | 89.44% | 86.67% |
| 5703 vs 5727, 14 calls | 60.83% | 65.83% |

All binary comparisons beat 50%, with the smallest gains for the two peers in the same historical age class. The three-way result was uneven, particularly for 5727. The [post-score checks](../../experiments/duration-shape/plan.md#after-seeing-cross-type-scores) changed the time split. With earlier dates only, 7i scored 62.50% on nine calls and 9i scored 10.00% on seven. Only 5560 and 5727 remained as true targets among three possible names. On the same nine calls eligible for both other-year tests, excluding the target year instead of just its date left 7i at 62.50% but reduced 9i from 67.50% to 12.50%. These samples lack the third target ID. Transfer across types is a lead on reused dates. Persistence across years remains open. Next freeze 7i and 9i profiles before scoring 8i from independently identified peers on new shared dates in later years.

## Replay

Python 3.12 standard library and curl. The scripts check the [pinned hash](../../experiments/inputs.sha256). No manual assignments or redistributed data. Separate catalogue reuse terms unclear.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/DominicaCodas.csv"
python3 -I experiments/duration-shape/run.py "$D/DominicaCodas.csv" > "$D/scores"
python3 -I experiments/duration-shape/check.py "$D/DominicaCodas.csv" "$D/scores"
python3 -I experiments/duration-shape/eight.py "$D/DominicaCodas.csv" > "$D/eight"
python3 -I experiments/duration-shape/transfer.py "$D/DominicaCodas.csv" "$D/eight"
```

[Scorer](../../experiments/duration-shape/run.py) prints case label, source row, date, true ID and choices in full, duration, shape order (opening then closing for long calls). The 171-call result starts .445604 .570783 .442874. Codex wrote both scripts. The [separate recount](../../experiments/duration-shape/check.py) rebuilds the specified pairs, dates and predictions using Decimal logs and independent weighting. Expect 794 case rows including repeated comparisons, agreement on all choices, then subset scores. Date deletions are sensitivity checks in the main script only.

[8i trials](../../experiments/duration-shape/eight.py) list label, CSV row, date, true ID and predicted ID. Score lines list calls, IDs, dates, hits, balanced accuracy and guessing. The [Decimal check](../../experiments/duration-shape/transfer.py) verifies 710 trial rows in 26 panels including disjoint triples and cross-type decisions, then runs the additional controls. The adjacent ratios and common-date counts are in the first script. The initial and later comparisons reuse trials.
