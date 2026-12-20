# T-380 · Does a caller coda matching the listener's previous coda draw a quicker reply?

**Status: failed exploratory prediction on reused recordings.** A caller's coda whose rhythm shape matched the recipient's own preceding coda did not improve held-out forecasts of the recipient's reply latency. The raw matched replies were shorter in the pooled sample, but the fixed baseline-plus-cue model failed on five of six usable development dates and did worse than within-date rotated cues.

- **Track:** T-380 (new track, retired here) · parent [T02 shared rhythm](../current/shared-rhythm.md) and the reply-latency tests [#240–#274](https://github.com/DenisSergeevitch/whales2human/pulls?q=is%3Apr+240..274)
- **Owner:** @linwetalion (agent: OpenCode autonomous research session, DeepSeek V4.1 Flash)
- **Type:** exploratory negative result · **decision requested:** merge as a failed theory; no README discovery changed.
- **Plan commit:** `9ee3efa` (first commit on branch `research/coda-match-reply-latency`, [match-latency-plan.md](../../experiments/match-latency-plan.md)). Scoring changes after the plan were reporting-only; see [Plan deviations](#plan-deviations).

## One sentence

When a caller's coda matched the recipient's previous coda shape, the recipient's median raw reply was 1.83 s versus 2.23 s after a mismatch, but adding that match to a pre-specified model of the recipient's own rhythm and activity made leave-one-date-out squared log error **worse by 0.02869** (positive gain on **1 of 6** usable dates, sign-flip p = .156, rotation p = .990), so this match rule is retired on these recordings.

## Question, prediction time and expected direction

At the end of another whale's coda A, does A's **rhythm shape matching the recipient B's own previous coda `P_B`** predict a shorter wait until B's next annotated coda X? The caller is the most recent whale other than B, the recipient is the whale of X, and the unit is one eligible reply opportunity (one X, its previous same-role coda, and its cue). Prediction time is `A.end`; all features use codas that ended by then. The pre-specified horizon is `X.start - A.end <= 10 s` with a 0.5 s margin, so the test is conditional on an annotated reply appearing in that window. Expected direction: the match coefficient on `ln(reply latency)` should be negative and adding `match` should lower held-out squared error.

The primary type is the rhythm shape used by the [T-135 test](type-switch.md): `(nClicks, "R" if the largest gap is at most 1.5 times the median gap else the 1-based position of the largest gap)`. A sensitivity uses click count alone. This is not a test of whether A's type predicts B's *type* (that is [#252](https://github.com/DenisSergeevitch/whales2human/pull/252) and [#135](https://github.com/DenisSergeevitch/whales2human/pull/135)), nor whether B copies an opening click count ([#15](https://github.com/DenisSergeevitch/whales2human/pull/15)). It asks whether a relation between A's coda and B's own prior coda changes *when* B answers.

## Data and eligibility

Sources are credited in [SOURCES.md](../../SOURCES.md): [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. (2024), CSV SHA-256 `1856c8bf…5da2`; [S05 birth encounter](../../SOURCES.md#s05-birth-encounter), Haifa annotation CSV SHA-256 `a5be2fc8…f1e5b7`. Both files stay outside the checkout; no source rows are bundled. These are the same annotations and recordings used by many prior PRs, so this is **exploratory**, not a replication on new encounters.

- **Development:** one tag per date from `experiments/type_switch.py`: `106a 114b 119b 061b 078a 085a 090b` → 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31.
- **Eligibility:** usable codas have `3 <= nClicks <= 12` and every ICI in `[0.02, 1.5]` s. X needs a previous same-whale coda `P_B` within 30 s; A is the most recent other-whale coda ending at least 0.5 s before X; `A.start > P_B.end`; `A.end <= X.start - 0.5`; `X.start - A.end <= 10`; no other coda starts in `[X.start - 0.5, X.start)`; and a previous A-role coda `P_A` exists within 30 s. A competing start inside the margin excludes the opportunity rather than being called B's reply.
- **Cross-view duplicates:** I extended the S01 cross-tag equal-length-and-gaps-within-2-ms screen to *every* local role: 694 rows were flagged across S01; 17 eligible development opportunities were excluded. Because tag clocks are not verified to millisecond precision, this screen can be conservative. A post hoc run without it is reported below.
- **Candidate inventory (planned screen):** 2,453 candidate codas = **282 retained** + **2,171 abstentions**: X ineligible 113; cue timing 1,436; duplicate view 17; first coda of role 190; no `P_A` 42; no `P_B` 95; no cue 198; start inside margin 80.
- Only **6 of 7** development dates retained any opportunity: 2014-04-29 (tag 119b) contributed 0 because 94 candidate codas had no eligible cue (43 no cue, 32 cue timing, others first/last-role or margin). The sign-flip test is correspondingly over six dates, not the seven named in the plan.
- Retained development opportunities: **282**, matched **143**, unmatched **139**. Raw reply latency medians: matched **1.8305 s** (IQR 1.0996–2.9391), unmatched **2.2285 s** (IQR 1.1936–3.3583).

## Fixed model and score

Baseline features (all standardized on training dates only, ridge λ = 1.0, same fitter recipe as `type_switch.py`; no tuning) are the recipient's prior inter-coda interval, prior response delay, elapsed silence at cue end, recent same-role codas in 30 s, all codas in 10 s, caller click count/duration/mean ICI, recent 120 s frequency of A's type and of `P_B`'s type, and whether `P_B`'s type changed from its predecessor. The full model adds the single cue `match = 1[type(A) == type(P_B)]`. Score is leave-one-date-out mean squared error of `ln(latency)`; gain = baseline error − full error, averaged over dates. Sign-flip over all 2^6 date signs and 999 within-date cyclic rotations of `match` are reported.

## Primary result (rhythm-shape match; frozen specification)

| Date | n | Matched | LODO gain | Raw medians matched / unmatched (s) |
| --- | ---: | ---: | ---: | --- |
| 2014-04-16 | 9 | 0 | +0.01314650 | — / 3.4515 |
| 2014-04-24 | 6 | 6 | −0.02043844 | 1.0100 / — |
| 2015-03-02 | 204 | 85 | −0.01586034 | 1.4533 / 2.1305 |
| 2015-03-19 | 25 | 18 | −0.00008212 | 2.7134 / 1.4552 |
| 2015-03-26 | 32 | 28 | −0.00029220 | 2.7605 / 4.2555 |
| 2015-03-31 | 6 | 6 | −0.14862790 | 3.2043 / — |
| **Date mean** | **282** | **143** | **−0.02869242** | **1.8305 / 2.2285** |

- **Verdict:** date-mean gain **−0.02869242**; positive on **1/6** dates; two-sided sign-flip **p = .15625**; within-date rotation tail **p = .990** (999 rotations); dropping the largest date (2015-03-02, n=204) leaves **−0.03125883** over 5 dates.
- **Coefficient:** full-model standardized `match` coefficient **−0.064817** on all development rows (the expected sign), and pooled *in-sample* MSE changes from .38969042 to .38854062. The sign is not enough: held-out error worsens, and the rotation test says the apparent gain is worse than almost any shifted cue. The pre-specified failure condition (gain ≤ 0 and fewer than 5/7 positive dates) is met.
- **Counterexample showing the instability:** on 2015-03-02 `sw061b002_14375`, rows `(P_BB,P_B,P_A,A,X) = (364,367,375,377,379)`, actual latency 3.9455 s (`y=1.3726`), `match=0`, types `(5,R)/(5,1)`: baseline predicts 0.4936, full model 0.1702, increasing squared error by .6730. On `sw061b003`, rows `(671,673,672,674,675)`, a matched case (`(5,R)` vs `(5,R)`) replies in 0.5106 s (`y=-0.6721`) but the full prediction 0.8944 is worse than baseline 0.6713 (squared error +.6494). Row numbers count the CSV header as row 1; raw medians are shorter in the pooled sample, but per-date contrasts go both ways (2015-03-19 reverses them) and the fixed model does not generalize.

## Pre-specified sensitivity checks

- **Click-count match (secondary definition):** n=282, matched 180; date-mean gain **−0.03125911**, positive 2/6 dates, sign-flip p=.3125, rotation tail .991, coefficient −0.066042; in-sample MSE .38668579 → .38565563. Same failure.
- **Alternate tag on five dates:** n=248 (only 4 dates), matched 122; mean gain +0.00886576 is positive on 2/4 dates (sign-flip p=.500), coefficient −0.120041. Mixed and too inconsistent to support the cue; this is a sensitivity, not a rescue.
- **Post hoc no-duplicate-screen sensitivity** (not in the planned rule): n=299, matched 151; date-mean gain **−0.00667881**, positive 1/6 dates, sign-flip p=.2812, rotation .317, coefficient −0.085482; in-sample MSE .40401624 → .40197825. Removing the conservative screen changes magnitudes but not the verdict.
- **Later S01 reuse dates** (`091 097 100 115 133 134` → 2015-04-01, 2015-04-07, 2015-04-10, 2016-04-24, 2016-05-12, 2016-05-13): 71 opportunities, date-mean gain **−0.00534753**, positive 2/6 dates. These six dates were spent previously; this is not an independent replication.
- **S05 birth reuse** (`Haifa_annotations.csv`, 17 recordings as groups): 319 opportunities, mean recording gain **+0.00086776**, positive on 10/17 recordings (range −.060 to +.034). One encounter, used before, heterogeneous, and not counted as a confirmation or a rescue; the primary development test already failed.
- **Independent recount:** [`match_latency_check.py`](../../experiments/match_latency_check.py) reimplements the eligibility, features, ridge folds and sign-flip test without importing the scorer and agrees on every documented primary value (`CHECK OK`): 282 opportunities, 143 matched, 6 dates, 1 positive date, coefficient −0.064817, mean gain −0.02869242, p=.15625, in-sample MSE .38969042/.38854062.

## Plan deviations and post hoc additions

- The plan committed before scoring (`9ee3efa`). Eligibility, features, ridge penalty, split, metric, sign-flip and failure thresholds were not changed after scoring.
- Only six of the seven planned development dates supplied eligible opportunities (2014-04-29 had zero), so the exact sign-flip test ran over **six** date gains (2^6 patterns) rather than seven. This came from the frozen eligibility rules, not from looking at outcomes.
- Reporting-only additions after scoring: raw matched/unmatched medians (descriptive), and a **post hoc** no-duplicate-screen sensitivity (`--no-screen`, n=299) to show the effect of the conservative screen. It is not part of the frozen rule and does not rescue the primary result. The drop-largest-date and alternate-tag strips were planned; the `--secondary` click-count strip is the pre-specified sensitivity.
- The script accepts the S01 CSV path used in the planned command above or a directory containing `S01/sperm-whale-dialogues.csv`; no analysis behaviour differs.

## Interpretation, limits and next test

The raw difference is tempting: a recipient whose own previous coda has the same coarse shape as the caller's just-heard coda replied about 0.4 s sooner in the pooled data. It is not a reliable prediction. The effect is not stable across dates: the three dates with both matched and unmatched opportunities disagree (2015-03-02 and 2015-03-26 favor shorter matched replies, while 2015-03-19 reverses direction), and a fixed model that knows the recipient's own rhythm and recent activity does worse out of date than a within-date rotated cue. Possible reasons include shared local repertoire/session composition, coda-type frequency confounding, and the coarse `(nClicks, big-gap position/R)` classifier; none can be ruled out by these reused annotations. A positive result would still not prove hearing, attention, intent or translation.

- **Claim limit:** negative for this fixed model, coarse type definitions, these annotations and the conditional 10 s/0.5 s opportunity. It does not prove that no finer acoustic relation (amplitude, spectral contour, exact click spacing, temporal alignment) affects reply latency.
- **Next decisive test:** use independently localized paired recordings with known acoustic arrivals and verify attachment; pre-register a matched-vs-unmatched opportunity design with mixed classes on at least seven dates, and test a finer continuous rhythm similarity with the recipient’s own rhythm and bout context as baselines. Report misses, all-missing dates and alternate source assignments. A reproduced null on new encounters would retire the match cue more broadly; a positive result would need to survive those controls.

## Reproduction

Inputs are kept outside the checkout. With `D` pointing to a directory holding the original S01 and S05 files at the paths below, run from the repository root (Python 3.11+, standard library only; tested on Python 3.14.0):

```sh
python3 -I experiments/match_latency.py "$D/S01/sperm-whale-dialogues.csv" \
  --birth "$D/S05/Haifa_annotations.csv" --rotations 999
python3 -I experiments/match_latency.py "$D/S01/sperm-whale-dialogues.csv" \
  --secondary --no-transfer --rotations 999
python3 -I experiments/match_latency.py "$D/S01/sperm-whale-dialogues.csv" \
  --alt --no-transfer --rotations 0
python3 -I experiments/match_latency.py "$D/S01/sperm-whale-dialogues.csv" \
  --no-transfer --no-screen --rotations 999
python3 -I experiments/match_latency_check.py "$D/S01/sperm-whale-dialogues.csv"
```

The first command prints the primary table above and the transfer summaries; the separate check command ends with `CHECK OK`. Expected primary output: 282 opportunities / 143 matched / 6 dates; gain −0.02869242; positive 1/6; sign-flip p=.1562; coefficient −0.064817; rotation tail .990; later 71 opportunities / 2/6; birth 319 opportunities / 10/17 recordings. The last line of the check is `CHECK OK`.

## Files, credits and related work

- Plan: [experiments/match-latency-plan.md](../../experiments/match-latency-plan.md)
- Code: [match_latency.py](../../experiments/match_latency.py), [match_latency_check.py](../../experiments/match_latency_check.py), [experiments README](../../experiments/README.md#does-a-matching-caller-coda-draw-a-quicker-reply)
- Records: [LOG.md](../../LOG.md), [SOURCES.md](../../SOURCES.md), [DISCOVERY_REVIEWS.md](../../DISCOVERY_REVIEWS.md)
- Related: [#4](https://github.com/DenisSergeevitch/whales2human/pull/4) (broad S01 coda-content null), [#15](https://github.com/DenisSergeevitch/whales2human/pull/15) (click-count copying), [#135](https://github.com/DenisSergeevitch/whales2human/pull/135) (type-switch), [#240–#274](https://github.com/DenisSergeevitch/whales2human/pull/240) (single-coda reply predictors), [#252](https://github.com/DenisSergeevitch/whales2human/pull/252), [#257](https://github.com/DenisSergeevitch/whales2human/pull/257), [#298](https://github.com/DenisSergeevitch/whales2human/pull/298), [#314](https://github.com/DenisSergeevitch/whales2human/pull/314).
- Credit: Sharma et al. (2024), Project CETI and Dominica Sperm Whale Project for S01; Aluma et al., Project CETI and University of Haifa annotation team for S05. Source terms and versions are in [SOURCES.md](../../SOURCES.md). No new external material; no source rows or audio redistributed; no credentials or absolute local paths in the diff.
