# T02 · Did the split opening predict who started next?

**No. Adding the split-five opening made the next-role probability forecast worse on every scored date.** This exploratory negative result retires the exact operational forecast below on the reused Dominica development annotations. It does not settle the broader [shared-rhythm question](../current/shared-rhythm.md).

Owner **@ilyavyukhin with Codex** · [PR #33](https://github.com/DenisSergeevitch/whales2human/pull/33) · 2026-12-20. The [frozen plan](../../experiments/next-role-plan.md) was committed as `04081b6f61f277fb674da33f4b619c24ed0857bc` before scoring. Because the recordings and neighboring results were already known, the test was exploratory even before its first run.

## What was held fixed

The test used only the [Sharma et al. dialogue annotations](../../SOURCES.md#s01-dominica-dialogues) at revision `7228c8e`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. It scanned the seven development dates, selected the lexicographically first deployment for each date and used the other deployments only to audit disputed cross-tag wearer credit. The six later dates remained excluded.

The unit was one cue opportunity in one exact `REC`. For a nonwearer call A, prediction time was its fifth click A5. The split flag required first gaps g1 and g2 of 200–320 ms, next gaps g3 and g4 of 100–200 ms and `10 × (g1 + g2) ≥ 14 × (g3 + g4)`, the frozen integer form of the long/short ratio at least 1.4. Extra clicks were allowed. The outcome was the first marked start in `(A5, A5 + 4 s]`: wearer `y = 1`, any other local role `y = 0`. No marked start, a tied first start, an ambiguous target, conflicting wearer credit or a possible echo/copy was censored, not treated as silence. Eligibility required the unique two most recent wearer starts before A1, the most recent within 30 s, no disputed cross-tag history, no overlapping or ambiguous clicks through A5, no possible cue echo/copy and non-overlapping four-second forecast windows.

The history-only forecast used wearer recency, wearer prior onset gap, wearer and nonwearer activity in the 30 s before A1, cue duration and cue first gap. The augmented forecast added only the split flag. Both ridge logistic models, with penalty 10 on squared slopes and an unpenalized intercept, were fitted without the held-out date. The primary score was the mean over dates of history Brier minus augmented Brier; positive would mean that the split flag helped. A candidate needed gain at least 0.010, positive split coefficients in every fold, positive gain after every date deletion and a rotation upper tail at most 0.05. A nonpositive gain failed outright.

## Sample and support

The selection funnel began with **1,503** candidate nonwearer rows. Primary exclusions were 268 without a five-click prefix, 535 without usable recent wearer history, four with disputed wearer history, 402 with overlap through the fifth click and 64 overlapping an earlier forecast window; none had an ambiguous cue mark or possible echo/copy as its first failure. Because one row can fail several gates, the all-failure counts were higher for recent wearer history (630), overlap (582) and ambiguous cue marks (123). The funnel issued **230** forecasts, scored **174** on six dates and censored **56**: 51 with no marked start, two tied starts and three ambiguous targets. The empty scored date was 2014-04-24. Minimum support was present: 67 wearer and 107 nonwearer outcomes, 32 split and 142 nonsplit opportunities, both outcome classes on all six scored dates, and 165 movable opportunities across 25 movable blocks, 95 of them in 8 mixed blocks.

Before any history adjustment, the unadjusted outcome rates were **14/32** (43.8%) wearer first marks after split openings and **53/142** (37.3%) after other openings. Support was concentrated: **30 of the 32** split openings came from 2015-03-02.

## Forecast result

The equal-date Brier score was **0.210774** for history alone and **0.219640** after adding the split flag. The gain was therefore **−0.008866**, failing the frozen test. The pooled secondary comparison was also worse: 0.213757 versus 0.231727, gain −0.017970. Classification at 0.5 produced 65 baseline misses and 69 augmented misses.

| Held-out date | n | History Brier | Augmented Brier | Gain | Split coefficient |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 12 | 0.260780810 | 0.274401383 | −0.013620573 | +0.129789145 |
| 2014-04-29 | 11 | 0.128547449 | 0.131734831 | −0.003187383 | +0.098118187 |
| 2015-03-02 | 87 | 0.213951521 | 0.246717990 | −0.032766469 | −0.174574192 |
| 2015-03-19 | 26 | 0.209955819 | 0.211395834 | −0.001440014 | +0.104673188 |
| 2015-03-26 | 20 | 0.226135802 | 0.226594141 | −0.000458340 | +0.088947486 |
| 2015-03-31 | 18 | 0.225274214 | 0.226998674 | −0.001724460 | +0.097993098 |

All six evaluable dates were worse after augmentation. The standardized coefficient shown for a held-out date comes from training on the other dates.

## Counterexamples and sensitivity

Here `cue→target` gives source data row numbers, excluding the header. Eighteen of the 32 split openings were followed by a nonwearer first mark. Outside the dominant date they were `3159→3160` in `sw106a002_9999` on 2014-04-16 and `3444→3445` in `sw119a001_3559` on 2014-04-29. The 16 on 2015-03-02 were `201→202`, `339→340`, `347→348`, `395→396`, `473→474`, `558→559`, `560→561`, `562→563`, `765→766`, `921→922`, `929→930`, `981→982`, `987→988`, `1012→1013`, `1026→1027` and `1030→1031`.

The largest squared-error increases after augmentation were also concentrated on 2015-03-02, where split openings were followed by the wearer but the held-out augmented model assigned lower wearer probabilities than the history-only model: `590→591` +0.327230, `182→183` +0.327098, `353→354` +0.326280, `606→607` +0.325789 and `289→290` +0.325776.

| Deleted date | n | History Brier | Augmented Brier | Gain | Scored split rows left |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 162 | 0.205960105 | 0.214956684 | −0.008996579 | 31 |
| 2014-04-24 | 174 | 0.210774269 | 0.219640476 | −0.008866206 | 32 |
| 2014-04-29 | 163 | 0.226337141 | 0.234120447 | −0.007783306 | 31 |
| 2015-03-02 | 87 | 0.215331836 | 0.207565964 | +0.007765871 | 2 |
| 2015-03-19 | 148 | 0.215776809 | 0.225059131 | −0.009282322 | 32 |
| 2015-03-26 | 154 | 0.217061161 | 0.227560684 | −0.010499523 | 32 |
| 2015-03-31 | 156 | 0.211230908 | 0.221138089 | −0.009907180 | 32 |

Deleting 2014-04-24 changed nothing because it had no scored rows. Deleting the dominant 2015-03-02 produced a positive gain, but only two split openings remained, so that sensitivity cannot support the forecast. Every other deletion stayed negative.

The cyclic control preserved cue-vector structure within exact recordings while breaking temporal pairing. In 999 rotations seeded with 20261220 the mean null gain was −0.000805 and the add-one upper tail was **0.983**. There were 165 movable opportunities across 25 movable blocks, 95 of them in 8 mixed blocks. That upper tail is far above the frozen 0.05 candidate limit and gives no evidence of a positive temporal association.

## Correction in the independent check

A backward reconstruction independently reselected the opportunities on the same recordings. Its first implementation reported **175** scored opportunities and gain **−0.008882**. Review against frozen gate 2 found that it checked only whether multiple role-1 rows shared either of the two most recent wearer starts. The gate excludes the cue when **any row** shares either exact start.

In `sw090a001_587`, data rows 1998 and 1999 both start at 652.4027 s; row 1998 is role 1 and row 1999 is role 2. That tie makes the wearer history before cue row 2001 ambiguous. Correcting the gate removed that opportunity, giving the **174** scored opportunities and gain **−0.008866** reported here. This was a reproducibility check on identical recordings, not biological replication.

## Sensitivity to disputed role labels

The later [frozen sensitivity plan](../../experiments/next-role-sensitivity-plan.md) at commit `75e6ab2` repeated the scoring under four conservative post-selection masks. It was exploratory and post hoc: outcomes were already known, labels were never changed, suppressed windows stayed closed and masks were applied only to the originally issued rows. The concerns came from outside this test. [PR #21](https://github.com/DenisSergeevitch/whales2human/pull/21) flagged a possible repeat/switch inconsistency across views, including CSV lines 2287→2288 (data rows 2286→2287 in this report), but its stricter check was inconclusive. [PR #71](https://github.com/DenisSergeevitch/whales2human/pull/71) questioned wearer attribution on 29 April 2014 and treated the wearer labels on both tags as unreliable without assigning corrected labels. Neither PR proves that the individual rows censored here are mislabeled. Gain is history baseline Brier minus augmented Brier; negative values mean the augmentation worsened the probability forecast.

| Mask (removed issued/scored/censored) | Kept issued/scored/censored | History baseline Brier | Augmented Brier | Gain | Add-one rotation tail | Support |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| cue 2285→2286 only (1/1/0) | 229/173/56 | 0.212070594 | 0.220840407 | −0.008769813 | 0.989 | pass |
| `sw090a005_32985` (6/3/3) | 224/171/53 | 0.206089188 | 0.214822732 | −0.008733543 | 0.994 | pass |
| 2014-04-29 (11/11/0) | 219/163/56 | 0.226337141 | 0.234120447 | −0.007783306 | 0.930 | pass |
| recording and date union (17/14/3) | 213/160/53 | 0.221603557 | 0.229255104 | −0.007651547 | 0.946 | pass |

All four primary equal-date gains remained negative, and the support guards passed in every mask. In the table order, scored rows/dates were 173/6, 171/6, 163/5 and 160/5; wearer/nonwearer outcomes were 67/106, 65/106, 66/97 and 64/96; split/nonsplit scored rows were 32/141, 32/139, 31/132 and 31/129; mixed movable opportunities/blocks were 95/8, 95/8, 90/7 and 90/7. The 2014-04-29 mask exactly reproduced the published deletion, with zero gain/history/augmented deltas at tolerance `1e-12`.

As in the unmasked analysis, the deletion subscore within each masked variant changed sign after deleting the dominant 2015-03-02 in the first three masks: +0.007885553, +0.007407332 and +0.0000319693. Only two split openings outside that date remained in the first two masks, and only one in the last two. In the union mask the same deletion stayed negative at −0.0000659251. The only positive evaluable held-out date subscore was 2015-03-26 in the 2014-04-29 mask, +0.0000339056; the other masks had none. These positive subscores are frozen descriptive controls, not candidate evidence.

The four checks leave the primary negative result unchanged under the exact censoring rules tested. They do not prove robustness to every possible attribution error, because the underlying concerns are unresolved and the masks are conservative examples rather than corrected labels. As post hoc reuse of the same recordings and outcomes, they cannot rescue the retired forecast or establish biological replication.

## Fixed-model transfer coverage in April and May

Two follow-up transfers asked only whether the frozen coefficients traveled to other annotations. They kept the cue, prediction time, seven gates, four-second horizon, exact-`REC`/worksheet viewport, feature units, censoring, ridge penalty and rotation negative control unchanged; no history, activity, outcome or window suppression crossed a viewport boundary. Both models were fitted once on all **174** corrected S01 scored opportunities (67 wearer and 107 nonwearer), then applied without refitting, recalibration or threshold tuning. The overall status of both transfers is **descriptive COVERAGE ONLY**. April contributes one already-studied date and no scored split opening. In May, 23 May contributes zero scored split openings, so the overall result is a coverage report rather than directional success or failure. Neither source meets the frozen 50-opportunity/four-date support floor or supplies continuous coverage, independently validated identities or proof of hearing. These results cannot rescue, confirm or reverse the retired S01 forecast.

The public amendment sequence was: [`ee88366`](https://github.com/ilyavyukhin/whales2human/commit/ee88366d9d9109e36e3b0369ae2f9d2bfd1eef17) froze the [May transfer plan](../../experiments/next-role-transfer-plan.md) before May cue-target pairing, effect calculation or outcome scoring; [`4b68385`](https://github.com/ilyavyukhin/whales2human/commit/4b68385991c1c50a6a7b9ccdf084c8e447b3cc27) documented outer-whitespace-only normalization of the five May header labels after one diagnostic pilot (`sw140b_Coda_11:10→11`, other role next) and before batch scoring; and [`1077d75`](https://github.com/ilyavyukhin/whales2human/commit/1077d75e5330d7aa96671821d21997fd575eab4b) froze the separate [April transfer plan](../../experiments/next-role-april-plan.md) before April scoring. No outcome informed a threshold or panel change. Prior exposure remains substantial: the April date was already used in [#3](https://github.com/DenisSergeevitch/whales2human/pull/3), [#19](https://github.com/DenisSergeevitch/whales2human/pull/19) and [#79](https://github.com/DenisSergeevitch/whales2human/pull/79); one May worksheet (`sw140b_Coda_27`) informed [W03](../../discoveries/paired-starts.md) and remains excluded; May was also used in related [#3](https://github.com/DenisSergeevitch/whales2human/pull/3), [#5](https://github.com/DenisSergeevitch/whales2human/pull/5) and [#48](https://github.com/DenisSergeevitch/whales2human/pull/48) work; and the May pilot above had seen one outcome. Neither transfer is untouched confirmation data.

April locators below are original CSV data rows excluding the header. May locators are xlrd zero-based worksheet rows, with the header at row 0.

### 12 April 2016 · S19A sw103a

The [S19A retagged Dominica table](../../SOURCES.md#s19a-retagged-deployment) (called S22 in this replay) supplied 134 rows in 14 `sw103a` recording segments. No malformed or invalid recording was excluded; every segment parsed. Because `sw103a` is the only tag on this date, the cross-tag audit is unavailable rather than clean. In the frozen gate order (five-click prefix, recent wearer, disputed credit, overlap through click five, ambiguous cue mark, echo/copy and forecast-window suppression), all-failure counts were 38/56/0/15/1/0/0 and first-failure counts were 38/34/0/6/0/0/0. Thus 87 candidate nonwearer rows produced nine issued opportunities, seven censored no-starts and two scored rows. The replay did not establish continuous recording coverage or a table-edge audit; every no-start is unknown rather than silence.

Both scored opportunities were nonsplit and in `sw103a002_11740`. Here `cue→target` gives one-based data-row numbers in the full S19A CSV, excluding the header and counted before any `sw103a` filtering: `3200→3201` had a nonwearer next mark and `3210→3211` had a wearer next mark. The Brier score was **0.276051** for history versus **0.276941** for the augmented model, gain **−0.000890**. Each model made one classification error at 0.5, the same wearer case `3210→3211` (probabilities 0.397331 history and 0.389443 augmented). The nonwearer case was below threshold in both models (0.434617 and 0.425562). The 999 fixed-model rotations had only two movable opportunities in one movable block and no mixed block; mean null gain was −0.001240 and the add-one upper tail was **0.531**. With zero split openings and one date, this is coverage only.

An independent backward reconstruction matched all nine issued April cases, including all seven missing starts. Both predicted probabilities agreed within 1e-9 for every case. The score and rotation tail also matched.

### 20 and 23 May 2018 · S04 worksheets

The [S04 May recordings](../../SOURCES.md#s04-may-recordings) supplied the worksheets. All 27 launch-inventory worksheets were hash-verified and inventoried; none was malformed. Two whole-worksheet exclusion masks, distinct from the post-selection S01 row masks above, were fixed before scoring: the blank-role mask excluded `sw140b_Coda_7`, `_8`, `_28`, `_30`, `_31`, `_33`, `_36` and `_38`, while the source-uncertainty mask excluded `sw140b_Coda_27` and `sw143a_Coda_8` from every scoring panel. The primary panel used `sw140b_Coda_11`, `_12`, `_13`, `_14` and `_25` on 20 May plus `sw143a_Coda_1` through `_7` and `_9` on 23 May. The alternative panel replaced the whole 20 May view with `sw140a_Coda_2`, `_3`, `_15` and `_16`; the leave-out-25 sensitivity repeated the primary panel without `sw140b_Coda_25`. The two 20 May views were never pooled or treated as independent. No double-focal same-length gap fingerprint within 2 ms was found between `sw140a` and `sw140b`; `sw143a` has no second view, so audit coverage is missing there.

Edge exposure is only a table-boundary flag: left means that the required 30 s history reaches before the first annotated click, and right means that the four-second horizon passes the last annotated click. These extremes are not continuous recording coverage.

| Panel | Candidates | First-failure exclusions in frozen gate order | Issued | Censored | Scored | Edge left/right |
| --- | ---: | --- | ---: | --- | ---: | ---: |
| Primary | 122 | 31 prefix; 5 recent wearer; 0 disputed credit; 39 overlap; 0 ambiguous cue; 0 echo/copy; 8 window | 39 | 11: 2 edge-no-start, 9 no-start-in-table | 28 | 12/3 |
| Alternative | 92 | 37 prefix; 9 recent wearer; 0 disputed credit; 16 overlap; 0 ambiguous cue; 0 echo/copy; 1 window | 29 | 11: 2 edge-no-start, 9 no-start-in-table | 18 | 10/2 |
| Leave-out-25 | 78 | 27 prefix; 3 recent wearer; 0 disputed credit; 21 overlap; 0 ambiguous cue; 0 echo/copy; 2 window | 25 | 10: 2 edge-no-start, 8 no-start-in-table | 15 | 9/2 |

Counting every failed gate rather than only the first failure, counts in the same gate order were primary 31/9/0/40/2/0/8, alternative 37/15/0/21/0/0/1 and leave-out-25 27/7/0/22/0/0/2.

| Panel and date | Scored n | Wearer/nonwearer | Split/nonsplit | History Brier | Augmented Brier | Gain | 0.5 errors H/A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary · 2018-05-20 | 19 | 13/6 | 6/13 | 0.212302 | 0.215636 | −0.003334 | 5/5 |
| Primary · 2018-05-23 | 9 | 8/1 | 0/9 | 0.177165 | 0.182824 | −0.005659 | 2/2 |
| Alternative · 2018-05-20 | 9 | 0/9 | 0/9 | 0.127055 | 0.121543 | +0.005512 | 1/1 |
| Alternative · 2018-05-23 | 9 | 8/1 | 0/9 | 0.177165 | 0.182824 | −0.005659 | 2/2 |
| Leave-out-25 · 2018-05-20 | 6 | 5/1 | 0/6 | 0.201627 | 0.206859 | −0.005233 | 1/1 |
| Leave-out-25 · 2018-05-23 | 9 | 8/1 | 0/9 | 0.177165 | 0.182824 | −0.005659 | 2/2 |

The date rows above are the date-specific evidence. The equal-date means below average those date scores equally; they are a different quantity from the script's secondary pooled row-level score, which is not used for the transfer interpretation. Equal-date history/augmented Brier means were primary 0.194734/0.199230 (gain −0.004497), alternative 0.152110/0.152184 (gain −0.000073) and leave-out-25 0.189396/0.194842 (gain −0.005446). In the primary 20 May panel, Brier pairs by split were 0.208006/0.211534 for nonsplit and 0.221611/0.224525 for split. Every scored row on 23 May and every scored row in the alternative and leave-out-25 20 May panels was nonsplit, so split-1 scores were unavailable there.

| Panel | Rotation blocks | Movable opportunities/blocks | Mixed opportunities/blocks | Mean null gain | Add-one upper tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary | 8 | 25/5 | 13/1 | −0.002224 | 0.909 |
| Alternative | 7 | 15/4 | 0/0 | +0.000456 | 0.917 |
| Leave-out-25 | 7 | 12/4 | 0/0 | −0.004852 | 0.914 |

Every scored split opening in the primary May panel occurred on 20 May in `sw140b_Coda_25`. Three were counterexamples followed by a nonwearer next mark: `45→48`, `68→69` and `78→79`, with augmented squared-error increases of +0.040249, +0.050653 and +0.027488. The other three, `54→55`, `58→59` and `63→64`, were followed by the wearer and augmentation reduced squared error by 0.034003, 0.034430 and 0.032474. Thus all split support, and the sole mixed rotation block, depend on one internally uncertain worksheet: `sw140b_Coda_25` is separate from the two source-uncertain excluded files, but xlrd rows 51 and 53 are both focal and their time intervals overlap by about 0.685 s; that unresolved overlap motivated the leave-out-25 sensitivity. Without it, 20 May has no scored split opening; 23 May has none in any panel.

The observed primary arithmetic gain on 20 May was negative. Because 23 May had no scored split openings in the primary panel—and the alternative and leave-out-25 panels had no scored split openings on either date—the overall May result is a coverage report rather than directional success or failure. The positive arithmetic gain in the alternative 20 May view is likewise uninformative because every scored row was nonsplit and every outcome was nonwearer. Independent backward parity was verified in all three May panels: the backward implementation matched the public replay's row output for all 39 primary, 29 alternative and 25 leave-out-25 issued rows, with gains and rotation tails agreeing within the frozen 1e-9 tolerance. That parity is a same-recordings reproducibility check, not biological replication. `Focal` is only an annotation bit, `Focal=0` can pool animals, and the worksheets carry no clipping, photo-identity or assignment-confidence field. Missing starts were censored, never treated as silence.

## Limits and next test

Local role numbers are deployment-specific, positive nonwearer roles can pool animals, and the partial dialogue table cannot prove that a particular whale heard the cue. The estimand is conditional on an annotated start; it says nothing about whether the cue made anyone start. The cross-tag audit and backward reimplementation check selection consistency, but the development recordings are reused and do not provide independent encounters.

The next test of this mechanism needs new independently validated tracks, documented recording coverage and split openings spread across dates or encounters. A fresh frozen rule should keep censoring, tied starts and disputed credit visible rather than treating missing annotation as silence.

## Neighboring pull requests

[PR #47](https://github.com/DenisSergeevitch/whales2human/pull/47) is the closest overlap: it also predicts whether the next marked role is the wearer, but freezes one second after a nonwearer onset, requires a recently finished wearer opening, uses an eight-second horizon and tests continuous similarity of three gap proportions. [PR #20](https://github.com/DenisSergeevitch/whales2human/pull/20) and [PR #35](https://github.com/DenisSergeevitch/whales2human/pull/35) concern next-turn identity through end-of-coda slowdown or overlap and floor retention. [PR #48](https://github.com/DenisSergeevitch/whales2human/pull/48) and [PR #51](https://github.com/DenisSergeevitch/whales2human/pull/51) ask different role-target questions. [PR #16](https://github.com/DenisSergeevitch/whales2human/pull/16) uses a split-shape cue at click five to predict the shape of the wearer's next opening, not which role starts. [PR #21](https://github.com/DenisSergeevitch/whales2human/pull/21) is a role-attribution audit informing exclusions.

[Replay instructions](../../experiments/README.md#next-role-forecast) · [Transfer replays](../../experiments/README.md#fixed-model-transfer-replays) · [Frozen plan](../../experiments/next-role-plan.md) · [Source credit](../../SOURCES.md#s01-dominica-dialogues) · [Open T02 question](../current/shared-rhythm.md)

*Added 1 January 2027 by @rashevskiivv ([#5595](https://github.com/DenisSergeevitch/whales2human/pull/5595)):* the same question asked of [a published score](../current/next-caller-form.md), on all callers and the whole form of a coda. Most of that score is who calls and where. It does not change the verdict here.
