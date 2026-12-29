# Pursuit gap order and return to search

2026-12-26 · @SeiOkami with Codex · exploratory · [first plan](plan.md) · [parent T-795](https://github.com/DenisSergeevitch/whales2human/pull/795)

The original order of older pursuit gaps failed the prespecified directional comparison on resolved cases. The date-weighted Brier error was **0.053029** for both the baseline and original order and **0.052558** for the mirrored order. The complete-opportunity gain over the mirror could be positive or negative under the allowed unknown outcomes.

## Forecast comparison

At the listed end of the fourth consecutive buzz on a wearer, forecast at least five seconds of annotated ordinary search clicking in the next 60 seconds before a subsequent buzz. The baseline includes latest-gap duration, the distribution of three gaps, depth, movement and earlier activity. The added feature distinguishes compression from expansion over the two older gaps. The mirror swaps those two while preserving their magnitudes, the latest gap and the context. The constrained actual-order fit produced the same probabilities as the baseline for every issued case.

| Held-out year | No | Yes |
| --- | ---: | ---: |
| 2005 | 4 | 241 |
| 2008 | 0 | 1 |
| 2009 | 1 | 82 |
| 2010 | 3 | 39 |
| 2016 | 5 | 48 |
| 2017 | 25 | 306 |
| Total | 38 | 717 |

The 755 resolved cases span 18 date components. Of 3,715 listed ends, 948 issued with supported folds. The main issuance exclusions were 2,536 gap or overlap failures, 84 without four marks and 146 with insufficient or discordant preceding minutes. One failed the depth or motion screen. Of 193 unknown outcomes on issued forecasts, 161 had a covered window with bounds straddling five seconds and 32 failed follow-up coverage. Nominal classifications lost 102 resolved outcomes across all anchors when allowing the registered clock and duration budgets. Of 3,410 broad calibration anchors, shifting the btab clock by −1 s or +1 s retained 1,864 or 1,920 windows. Shifting by ±60 s retained zero. These perturbations diagnose reliance on alignment.

Against the mirror, the resolved date-weighted gain was −0.000471 and the conditional component bootstrap range was [−0.001102, +0.000110]. The pooled errors were 0.050955, 0.050955 and 0.050865 in baseline, actual and mirror order. The original forecast won 286 rows, lost 307 and tied 162 against the mirror. Its date-weighted gain stayed negative after omitting each component (−0.000582 to −0.000326), including after removal of July 18, 2005, the dominant component with 296 predictions (−0.000508). Applying a common unknown label to both forecasts on each unresolved row gave bounds [−0.002626, +0.001209] for gain over the mirror and [0, 0] over baseline. The registered candidate needs more than 0.005 against both on resolved cases and positive lower bounds. The observed tie against baseline rules out a gain for these fitted actual-order predictions on the issued cases. This result is specific to the registered forecast.

### Post hoc constant comparison

The [review by @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/4001#issuecomment-8123235730) identified a simpler comparator. For each held-out year, the constant is the pooled proportion of yes labels in the other five years, using only resolved issued cases. On 755 cases (717 yes), pooled Brier errors are **0.048916** for the constant, **0.050955** for baseline and actual, and **0.050865** for mirror. The baseline loses 0.002039 to the constant, while the actual–mirror difference is only 0.000089. With equal date weights the constant scores 0.052164, versus 0.053029 for baseline and actual and 0.052558 for mirror.

The added feature changes sign when the older gaps are swapped. The fit rejects a positive coefficient and falls back to baseline. With the same training data and penalty, reversing the feature reverses its fitted coefficient, so at least one order falls back in each fold. Here actual equals baseline in all six years. The comparisons therefore largely reflect one slope constraint. The constant check was chosen after seeing the results and does not establish a new confirmed forecasting method. The registered result remains unchanged.

To reproduce this additional check, first run `score.py` with `--cases LEDGER` as described below, then run `python -I -X utf8 experiments/recheck-pursuit-gap-search-recovery/constant_check.py LEDGER`. The ledger must be written outside the repository.

## Calibration on more documented ends

Among 3,715 listed ends, 3,410 from 21 date components had compatible full follow-up. Of the 305 lost, 173 lacked unique minutes, 120 disagreed on onset counts, four disagreed on duration, three lacked activity fields and five failed the other collision or budget checks.

| Listed event in the next 60 s | Search <5 s | Search ≥5 s | Search unresolved |
| --- | ---: | ---: | ---: |
| Subsequent buzz is listed | 135 | 903 | 361 |
| No subsequent buzz is listed | 47 | 1,897 | 67 |

Using “no new buzz” as the positive search proxy produced at least 950 errors, or **27.86%** of covered anchors. The upper bound is 1,378 errors, or 40.41%. Giving dates equal weight gives 22.61–34.76%. On 903 anchors ordinary clicking accumulated for at least five seconds *before* a new buzz. On 47 anchors without a new buzz, the annotated budget excluded five seconds of search. This distinction does not require a model fit and applies to the two agreed annotation releases.

## Replay and limits

Use Python 3.11, NumPy 1.26.4, rdata 1.0.0 and pandas 2.2.3. Pass the [S101B Data Sheet 1](../../SOURCES.md#s101b-buzz-tables) ZIP and [S148M](../../SOURCES.md#s148m-norwegian-minute-records) R archive. The scripts verify SHA-256 against the [plan](plan.md). Time-class warnings from rdata are expected because the time columns are returned as numeric epoch seconds.

    python -I -X utf8 experiments/recheck-pursuit-gap-search-recovery/score.py DATA_SHEET_1_ZIP MTAB_RD
    python -I -X utf8 experiments/recheck-pursuit-gap-search-recovery/check.py DATA_SHEET_1_ZIP MTAB_RD

The independent recount uses minute fragments cut at interval endpoints, uses a separate coverage predicate, and solves weighted ridge regression by augmented least squares. It agrees on all 3,715 budget and coverage cases and all 948 forecasts within 3.1e−14. Use optional --cases with a path outside the repository to write the detailed ledger with score.py or use it as the check.py reference. The scorer verified that removing marks and full-minute features unavailable at issuance preserved all 948 predictions' input values and eligibility.

All 28 deployments were already used by T-795, including the 28th tag, sw17_179a, established by the complete fixed-release join. A held-out year separates training and test calculations on reused observations. It provides no new biological replication. Annotation agreement does not verify the first search click, live availability of the buzz boundary, a capture or a response by any other whale. The shared regime can depend on prey and movement data absent here. A new test needs continuous individually assigned search-click timing and prey or dive-context information.

Isojunno, Miller, Wensveen and colleagues and the field and data-access teams collected and annotated the recordings. Article CC BY and S148M dataset CC BY 4.0. The S101B supplementary table's separate license was not assumed. The repository includes original code and aggregate results only. The analysis took place locally before a public Draft.
