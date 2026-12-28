# Plan · W01 against the frozen T-1177 rival on the birth encounter

Owner @aklto · agent Claude Code (Claude Opus 5.5) · written 23 December 2026, before any model was fitted to or scored on S05.

## Question and the check it could pass

**Stage 2 Pattern, check "settled" (now 3 of 4).** [W01](../discoveries/closing.md) says that in an eligible rapid coda the first gap of at least 100 ms, from the gap ending at click nine onward, leaves at most two more marked clicks. The strongest rival on record is the learned stopping model R2 of [T-1177](../theories/failed/w01-count-clock.md). It uses click number, opening pace, recent tempo, elapsed time before the current click and elapsed time through it, so it also sees the current gap's length continuously. T-1177 trained and tested only on S01, S02 and S03. Its result was "no stable gain" (−0.050 and +0.026 bits per coda, both intervals include zero). Its own "next test" asks for both models to be frozen and scored on codas from a collection neither model saw.

Here R2 and W (R2 plus the 100 ms indicator) are fitted once on the two collections already used, S01 development dates and all of S02. They are then scored **once** on the [S05](../SOURCES.md#s05-birth-encounter) birth encounter, 8 July 2023, Dominica. No model in T-1177, [#1591](https://github.com/DenisSergeevitch/whales2human/pull/1591), the w01-previous-template study or this study has been fitted on S05.

- **PASS** (counting rival ruled out on held-out data, so Stage 2 "settled" could go from 3 to 4): every condition under "Verdict" holds.
- **FAIL** (the rival explains W01 on held-out data; a full negative result that qualifies W01 and leaves the bar at 3/4): primary gain ≤ 0.
- **INCONCLUSIVE** otherwise. The bar stays.

## Units and data

- **Unit**: an annotated coda selected exactly as in [`closing.py`](closing.py) (`numbered_calls`): the opening screen, a 30–60 ms pace, the Dominica cross-tag duplicate filter and the seven development tags/dates. S05 rows are numbered by CSV line (header = 1), as in `closing.py`.
- **S05 shared rows withheld**: CSV rows 1243, 2005, 2006, 2111, 4792 and 4793. These are the six eligible rows the [shared-click audit](../theories/failed/overlap-audit.md#where-the-same-ending-counted-twice) withholds because they share a click time with another row (96 → 90 eligible). The list is copied from that page. The script checks that each listed row is eligible.
- **S05 nonpositive gaps**: `closing.py` keeps internal zero gaps in S05 rows. The logarithmic features need positive gaps, so an eligible S05 coda with any gap ≤ 0 is excluded and counted. The opening screen already requires the first eight gaps to be ≥ 15 ms, so only later gaps can be affected. (Rule written before scoring. Its count is reported.)
- **Opportunities**: as in T-1177 (`w01_count_hazard.opportunities`), every click j ≥ 9 up to and including W01's first trigger, or the last click if it never fires. The outcome is whether at most two clicks remain. The features use only gaps ending at or before click j.
- **Grouping**: S05 is one encounter in 17 recordings (`Recording`, CETI23-xxx). The cluster for uncertainty is the recording. That gives within-encounter uncertainty only, and the result page will say so.
- **Secondary, descriptive**: [S04](../SOURCES.md#s04-may-recordings) May 2018 (two dates, `closing.py` view choice). It has about 12 eligible codas, too few for a verdict.

## Models (frozen, imported from T-1177's scorer)

`design()` in [`w01_count_hazard.py`](w01_count_hazard.py), unchanged:

- **R2**: one-hot click bins (10, 11, 12, 13–15, ≥16, with 9 as baseline), log opening pace, log elapsed time through click j−1, log previous gap, log mean of the three gaps before the current one, log elapsed time through click j.
- **W**: R2 plus the indicator "current gap ≥ 100 ms".
- **C** (diagnostic only): R2 plus log current gap.
- Logistic regression, ridge 1 on standardised features (intercept unpenalised). Means and SDs come from training data only. Newton fit as in T-1177.
- **Training set**: S01 development (115 eligible codas) plus all S02 (354), pooled, one row per opportunity.

## Score and verdict

- Per-coda loss is the sum of log loss in bits over its opportunities. The primary aggregate averages codas within a recording, with recordings weighted equally. **Gain = loss(R2) − loss(W)**; positive means the trigger helps.
- Uncertainty: a recording-cluster bootstrap, 9,999 draws, seed 20261223, percentile 95% interval. Also omit-one-recording.
- **PASS needs all of**: (1) gain > 0; (2) bootstrap 2.5% bound > 0; (3) gain ≥ 1% of R2's loss; (4) gain > 0 with any one recording omitted; (5) gain > 0 when both models are refitted with ridge 0.1 and with ridge 10; (6) gain > 0 when both models are written in the equivalent log-ratio form T-1177's second review used (R1 plus log(elapsed through j / elapsed through j−1), W adding the trigger); (7) coda-weighted gain > 0. Conditions 5 and 6 exist because T-1177 showed sign flips under exactly these choices.
- **FAIL**: primary gain ≤ 0.
- **INCONCLUSIVE**: gain > 0 but some PASS condition fails.

Descriptive, not part of the verdict: training on S01 only, and on S02 only; S04; mean predicted probability at trigger clicks against the observed hit rate; R2 − C; the per-recording table; the result without the six withheld rows.

## Strongest competing explanations

1. **Counting/elapsed/tempo (R2)**, tested here.
2. **Calibration shift between collections.** W may learn a near-certain trigger probability that a new collection doesn't match (T-1177's split A). This test can't separate missing information from miscalibration. The trigger-click calibration will be reported.
3. **A cutting rule.** S05 is an automated annotation (Haifa detector). The 100 ms boundary could come from how the detector splits calls ([T03](../theories/current/endings.md)). Neither model addresses this.

## Data already examined

The S05 W01 summary counts are published and known to the author: 79/84 forecasts within two, 74/79 after withholding the shared rows, and matched 72/76 against 42.17. So this is a held-out test **of the two models**, not of a rule chosen blind to S05 outcomes. The ridge, features, bins and opportunity set were all fixed by T-1177 on S01–S03 before this plan. Nothing was fitted on S05 before this commit. S05 has also been used by W04, T-11, T-34, T-42, T-88 and the T03 third check (see SOURCES.md use log), none of them with R2 or W.

## Related open PRs (searched open-prs.tsv for W01, 1177, birth, S05, stopping, hazard, closing)

- [#1564](https://github.com/DenisSergeevitch/whales2human/pull/1564) blind raw-audio W01 test: sparse yields, inconclusive. That is audio re-detection, not a learned rival.
- [#1915](https://github.com/DenisSergeevitch/whales2human/pull/1915) T-463 audit of starts inside an unfinished closing gap. It asks about other roles, not the stopping model.
- [#1910](https://github.com/DenisSergeevitch/whales2human/pull/1910) W04 step hazard at click seven. That is a different finding.
- [#206](https://github.com/DenisSergeevitch/whales2human/pull/206) batch vs clan and [#154](https://github.com/DenisSergeevitch/whales2human/pull/154) threshold sensitivity. Both re-split S02 with the matched peers.
- [#1595](https://github.com/DenisSergeevitch/whales2human/pull/1595) restores formatting of the T-1177 README section. No analysis.

None of them scores R2 against W on S05.

## Commands (after this commit)

```sh
python3 -I experiments/w01_birth_rival.py --dominica "$D/S01/sperm-whale-dialogues.csv" --pacific "$D/pacific_coda_data.csv" --birth "$D/S05/Haifa_annotations.csv" --may "$D/S04"
python3 -I experiments/w01_birth_rival_check.py   # separately written recount, same arguments
```
