# T02 · How much does the shape of a coda tell us?

2026-12-22 · @Nafarion with OpenAI Codex · [#1287](https://github.com/DenisSergeevitch/whales2human/pull/1287) · [Shared rhythm](../current/shared-rhythm.md) · [Replay](../../experiments/README.md#rhythm-roles)

**Retire three predictions on these recordings.** Extra clicks sometimes fixed a caller match, but a fixed four-gap window at the end did better on average. The split rhythm 1+1+3 failed to improve predictions of two close returns. The apparent excess of 5R1 at entry shrank when we compared the same role in the same excerpt. Which animal made a sound and what another animal did with it remain separate questions.

The [plan before scoring](https://github.com/Nafarion/whales2human/blob/84028d6b46d26f7d574e703b1919f98418cf15bf/experiments/rhythm-roles/plan.md) set five percentage points as the minimum useful difference for each contrast, plus the comparisons below. We knew the full-call scores in [#1275](https://github.com/DenisSergeevitch/whales2human/pull/1275) and had seen these recordings for other outcomes. This is exploratory. [#189](identity-reply.md) tested a single reply latency, [#446](../current/audience-identity.md) audience size and [#1260](https://github.com/DenisSergeevitch/whales2human/pull/1260) gaps. Here we compare different parts of identical calls and test two specific roles for common five-click forms. All dates and recordings stay grouped across views. Deletion ranges below describe sensitivity to whole dates, without counting repeated calls as independent encounters.

## 1 · Do extra clicks help identify a known caller?

[Sharma et al. 2024, S01](../../SOURCES.md#s01-dominica-dialogues), collected and originally annotated by Shane Gero and the Dominica Sperm Whale Project. Use the [historical filter](../../experiments/id-verification.md) through the duplicate screen. Of 4,388 calls from 2005–10, exclude 2,769 for ID, 107 for unit or type and four for repeated same-day intervals. Of 1,508 left, 163 belong to the four target types. Keep IDs recorded on at least two dates for that type, leaving **138 calls, nine IDs, 20 dates and three units**. Each type has a different roster.

Given the final type, find the nearest mean log-interval vector by Euclidean distance, with equal weight for each training date per ID. Withhold the entire test day for every candidate. Use the same positions in training and testing. Average accuracy within ID-day, then across days per ID, IDs per type and types equally. A tie within 1e−10 splits credit. A known roster and known type make this a retrospective comparison. Matching catalogue labels cannot show that listeners recognize callers.

| Type | Calls / IDs | First five | Full | Last five | Mean over all four-gap subsets | Uniform guess | Fixed / lost by extending the start |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6i | 44 / 4 | 56.45% | 50.89% | 55.06% | 55.41% | 25% | 0 / 2 |
| 7i | 37 / 5 | 38.79% | 48.79% | 72.73% | 58.21% | 20% | 1 / 0 |
| 8i | 32 / 5 | 43.33% | 52.22% | 52.72% | 48.60% | 20% | 4 / 0 |
| 9i | 25 / 7 | 48.02% | 53.17% | 49.60% | 48.11% | 14.29% | 3 / 1 |
| Equal types | 138 / 9 | 46.65% | 51.27% | 57.53% | 52.58% | 19.82% | 8 / 3 |

Raw correct calls went from 84 to 89. Balanced mean rank improved from 2.04 to 1.96. Three types improved but the gain was **4.62 points**, below five, and full calls lost to both equal-size controls. S01 CSV row 3404 (header is row 1) went from correct 6035 to 6058. Row 879 went from 5151 to correct 5560. All four 8i rescues were for 5560.

* Rebuilding rosters after deleting each day gave −1.94 to +6.09 points (omit 2010-02-11 or 2010-02-01 respectively). Removing F, J or U gave +0.46 (three types left), +4.35 or −1.04. Within units, 122 calls gave 76.81%, 78.86%, 76.62% and 80.20% in the same column order. Changing the competition changes the comparison.
* [After scoring](../../experiments/rhythm-roles/plan.md#additional-diagnostics-after-the-primary-tests) we removed each ID in turn. The last five still beat full calls each time. Removing 7i left just **52.46% vs 52.10%**. The closing advantage is fragile across types. Age, unit, duration and the recording schedule can all help match a label.
* Next test the first and last five of 7i on new dates with independently localized, age-matched peers in the same unit. Fix the roster before testing. Overlap of these windows means a positive contrast would only localize a difference between their unmatched intervals.

[First five of six](six-edges.md) compared similarity to earlier five-click calls. The [duration and shape follow-up](duration-shape.md) tested identification and found no overall closing advantage after centering each window.

## Marked exchanges for tests 2 and 3

[Assayag et al. 2026, S19A](../../SOURCES.md#s19a-retagged-deployment) retagged DSWP data. Use one tag per development day shared with S01, leave the six previously spent dates out, and keep 103a separate. Of 2,461 development rows remove three incomplete excerpts (sw061b002_14375, sw085a001_1109, sw085a002_9376, 239 rows). Reconstruct times from TsTo and positive gaps, collapsing zero gaps. Of 2,222 remaining rows, 1,629 have five distinct clicks. One carries a 6R label. Use 1,364 split (1+1+3) and 264 other named five-click forms from guy_coda_type.

The table gives raw numerators and opportunities. The comparisons below weight dates equally. The middle column gives mean squared probability error with and without the split label, lower is better.

| Date / tag | Close after split | Close after other | Error, context → added type | 5R1 at entry | 5R1 continuing |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 106a | 2/3 | 4/5 | .2486 → .2651 | 5/6 | 5/14 |
| 2014-04-24 114b | 1/12 | 0/0 | .1586 → .1492 | 0/3 | 0/24 |
| 2014-04-29 119b | 4/7 | 1/2 | .2564 → .2606 | 0/4 | 0/16 |
| 2015-03-02 061b | 109/265 | 11/20 | .2402 → .2392 | 8/93 | 32/482 |
| 2015-03-19 078a | 13/42 | 0/5 | .2487 → .2461 | 0/26 | 0/80 |
| 2015-03-26 085a | 42/87 | 4/13 | .2625 → .2605 | 1/30 | 4/151 |
| 2015-03-31 090a | 29/50 | 10/14 | .2633 → .2804 | 2/37 | 12/138 |
| Pooled | 200/466 | 30/59 | — | 16/199 | 53/905 |

## 2 · Does 1+1+3 predict two close returns?

At A onset plus two seconds choose B as the last other role starting in the previous eight seconds. Require five clicks ending before issue, no newer A, and two unambiguous starts per role within 16 seconds. Verify features with later marks hidden. Require both roles to be between series and both next starts to appear within eight seconds of issue. A hit means these starts fall within 500 ms of each other. Eligibility still uses completed labels and both future returns. This cannot forecast whether either role will return. In split / other order we lost 479 / 141 for A history, replacement or missing B, 96 / 20 for B history, 8 / 3 for ties, 95 / 2 for ongoing calls and 220 / 39 for missing endpoints.

The 525 opportunities cleared the sample floors (100 total, 20 per class, four mixed dates). Alignment on six mixed dates was **50.36% vs 47.87%**, a 2.50 point gap before rounding. Pooling calls even reverses the sign. For all seven held dates use ridge regression with training standardization, penalty 10, free intercept and clipping to [0,1]. Context includes both prior periods, B recency, start separation, A span, both activity counts and whether B started after A. Adding the split flag **worsened Brier error from .239769 to .243012** against a required reduction of .005. Cycling it one opportunity within excerpt and role yielded .246070, a weak control changing only 36 flags. For sw061b00 row 487 the flag raised the probability from .595 to .629, yet starts 489 and 488 were too far apart.

Refitting after any one date deletion increased error by .00121 to .00692 with the flag. Excluding both FORK dates (078, 085) gave .241248 → .243306 and 55.74% vs 64.11%. Switching to decision_tree_coda_type gave .239776 → .243022. Shifting non-1 roles by −2 or +2 ms and reselecting gave .238166 → .241560 and .236692 → .240050.

### Movement check after scoring

[Jacobs et al. 2024, S06 v2](../../SOURCES.md#s06-depth-and-posture), six 10 Hz tags. Reuse [joint settling](../current/joint-quiet.md) and its [matching and pitch calculation](../../experiments/recount_quiet.py). Of 51 disjoint matches, leave April 1 out before reading pitch. Of 50 remaining, 45 agree on a named five-click type across both views. Require both sums of absolute pitch changes to fall by more than 20% at 2–4 s relative to the two seconds before onset.

| Pair | Split | Other | Both classes combined at −12 / +12 / −4 s | Split / other hits with ±1 sample shifts |
| --- | ---: | ---: | ---: | ---: |
| 119a/b | 1/5 | 2/3 | 1 / 3 / 1 | 1 / 1–2 |
| 078b/c | 0/1 | 0/1 | 0 / 0 / 0 | 0 / 0 |
| 090a/b | 10/30 | 2/5 | 5 / 8 / 8 | 8–11 / 1–2 |

**Inconclusive.** Only one date reaches five marks per class. Three were required. The two traces share an encounter and timing helped select matches. Neither independent callers nor reception have been established.

## 3 · Is 5R1 more common at entry?

At each unique onset with another role starting in the preceding eight seconds, mark A's first appearance in the excerpt or a return after over eight seconds between A starts. Exclude 524 tied or unsupported onsets. The 199 entries across seven days included 4/61 first appearances and 12/138 returns with 5R1. Row 3321 is a first 5R1, yet rows 621 and 622 are consecutive 5R1 continuations. A recording boundary can manufacture an apparent arrival.

Day means gave **14.38% vs 7.67%**. Match each entry to the mean of all continuations by that same role in its excerpt, then average across entries within day and equally across days. For 187 matched entries this gave **13.61% vs 10.57%**. Coverage cleared 30 entries, four mixed days and 15 matches. Only the unmatched contrast reached five points.

* First appearances alone gave 1.99% vs 2.09% matched (50). Returns gave 18.25% vs 13.84% (137). Dropping 106a gave 2.89% vs 3.00% unmatched and just +0.22 points matched. Across all single-day deletions the matched gap ranged from +0.22 to +3.55 points.
* Removing both FORK dates left +4.26 matched. Tree labels gave +2.98 and either 2 ms shift gave +3.04. After scoring, allowing all lengths gave 4.90% vs 4.61% matched (272). Requiring two other starts before first appearances and their controls left 22 matches and no 5R1 in either group.

## Later recordings and limits

On 12 April 2016 (103a, 134 rows), neither target type appeared among the five-click cases. The 15 joint forecasts cannot compare types. Error rose from .287345 to .389905. The eight matched entries had no 5R1.

[Gubnitsky et al. 2025, S04](../../SOURCES.md#s04-may-recordings), May 20 and 23, 2018. Follow [#272](duet-history.md) for eight sheets with missing roles and two disputed sheets, leaving 399 rows across 17 sheets. Role 0 can pool several animals. Infer types from the nearest historical S01 mean log-gap vector (602 split, 288 5R1, 82 5R2, one 5R3, three 2+3). On development data this recovered 1,351 of 1,364 split labels in 1,352 predictions and 144 of 144 5R1 in 146 predictions. Accuracy in May is unknown. Train on development proxy labels only. On 63 May cases error **improved** from .222653 to .213736, yet all 19 close returns came on May 20 and none in 15 on May 23. The 20 matched entries gave 33.33% vs 33.33%. Two dates with inferred types cannot settle transfer.

The strongest alternatives are unequal repertoire, shared pacing and selection on annotated activity. Role labels are local. Missing annotations, echoes, overlapping callers, direction, propagation delay, prior motion and common external events remain unresolved. Test the two exchange contrasts on new continuous recordings with independently assigned sources, verified sound arrival and tracked prior activity. A first annotated call cannot establish self-introduction.

[Original versions](../../experiments/onset-sources.tsv) · [SHA-256](../../experiments/inputs.sha256) · [Sensor files](../../experiments/frame-qc/files.tsv). S01, S19A and S04 lack clear separate table redistribution terms. S06 is CC BY 4.0. Only code and derived results are included. Codex designed, ran and checked the tests for @Nafarion. A separate implementation matched the primary decisions and probabilities from source rows. It shares assumptions and observations with the first implementation.
