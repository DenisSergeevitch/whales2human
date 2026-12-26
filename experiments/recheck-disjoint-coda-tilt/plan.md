# Does a coda's early timing tilt forecast its later tilt?

Owner @SeiOkami · Codex · exploratory reanalysis of already used recordings.

## Forecast and coverage

For one annotated coda, number marks in order from its annotated start and let `gk` be the interval from click `k` to `k+1`, in seconds. Issue at click 3. The predictor is `x = log(g2) - log(g1)`. The outcome is `y = log(g5) - log(g4)` at click 6, conditional on three more marks in the same annotated coda. Predict a larger `y` for larger `x` after matching the opening pace and unsigned tilt. The putative caller is whoever produced the annotated train. A whale hearing click 3 is a possible receiver, but neither receiver identity nor hearing is established and the outcome is later timing of the annotated train itself. There is no inferred response by another whale. The horizon is the next three marks in the same annotated coda, with elapsed time summarized among scores and no extrapolation beyond the annotated end.

The two contrasts use marks 1–3 and 4–6 respectively. Moving a single click cannot directly change both contrasts. Uniform multiplicative tempo cancels from both. A persistent ramp could produce positive carryover. A type mixture, different scaling of parts of the coda, boundaries chosen using subsequent clicks, correlated marking errors, gaps from mixed callers, or common state can also do so.

Issue on dated eligible catalogue rows with two finite positive prefix intervals and at least three marked clicks. Freeze the prefix and the forecast before reading subsequent gaps. A finite positive `g3`, `g4`, and `g5` and at least six marked clicks are required for observed outcome. Record absent marked continuation and invalid continuation separately. Neither implies silence or a biological stop. Compare that coverage by archive, date and sign of `x` (including ties), and partition the scored gain by exactly six versus seven or more marks. Conditioning on continuation could induce a relation between prefix and suffix or change the form mix. All models and the matched control score only annotated continuations on their common eligible rows. Do not use final count, form, total duration, or future intervals as predictor inputs. The estimand remains conditional even if the coverage rates agree.

## Sources, units and exclusions

Use the original column units and the following pinned rows. No input copies, private locators, individual timestamps or coordinates enter the output.

| Table | SHA-256 | Grouping and screens |
| --- | --- | --- |
| S02 Pacific v2 | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` | `date` as ISO calendar date, requiring agreement with `year`; `grpvar` is local context, `coda_type` for diagnostic only. |
| S782M Mediterranean `med.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | `date` as M/D/YYYY, `grpvar` is local context, `codatype` for diagnostic only. Screen `codacontam` equal to `clean` after trimming and case folding. |
| S01 `sperm-whale-dialogues.csv` | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` | One prior canonical tag per date, as specified below. `REC` and local `Whale` give match context. Missing role means no contextual pair. |
| S19A retag export | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | Overlapping focal sensitivity. `Focal` of `1` or `1.0` on the specified tags below. `REC` and local `Whale` give match context. `guy_coda_type` is the form diagnostic. |

Parse the integer marked count `nclicks` (S02/S782M) or `nClicks` (S01/S19A) and `ICI1` onward. Strip whitespace. Unresolved dates and malformed rows are counted and dropped or censored per the screen above. In the catalogue panels keep the first source row for an exact duplicate signature of date and the entire parsed gap vector up to the stated count, including count in the key, ignoring context. Only use fully valid vectors for this copy check. In the tag panels retain the first exact repeat of the same REC, role, TsTo, count and stored interval vector. Both screens are retrospective curation and model features are unchanged by them. Recount with these within-panel exact-copy screens removed. Whole-date testing prevents other views within a date being used as training examples. Single-tag selection removes mapped parallel tag views. Other offset copies in the catalogues are possible, and finite positive intervals alone do not establish correct boundaries or common source.

S01 canonical views follow [#1911](https://github.com/DenisSergeevitch/whales2human/pull/1911). Use the first six REC characters for the tag. S19A sensitivity uses the same views with these pre-existing substitutions: sw119b for sw119a and sw090b for sw090a. No extra dates. All excerpts of a date stay together.

| S01 tag | Date | S01 tag | Date |
| --- | --- | --- | --- |
| sw106a | 2014-04-16 | sw091b | 2015-04-01 |
| sw114b | 2014-04-24 | sw097a | 2015-04-07 |
| sw119a | 2014-04-29 | sw100b | 2015-04-10 |
| sw061b | 2015-03-02 | sw115b | 2016-04-24 |
| sw078a | 2015-03-19 | sw133a | 2016-05-12 |
| sw085a | 2015-03-26 | sw134a | 2016-05-13 |
| sw090a | 2015-03-31 | | |

S02, S782M, and Dominica are separate archive panels. Take only groups already exposed in the repository, by using these pinned releases and dates. List all full dates retained in the local ledger. S01 and S19A overlap each other and S28V. S02 and S782M overlap the S19 union. Split by date within each panel and never pool the two Dominica exports as separate evidence. Leave out all dates of one repeated known S19A wearer at a time as a sensitivity by removing the affected test dates and refitting. Use the source register's repeated wearer list and ignore unverified IDs. Equal-date comparisons describe the available recordings, with no claim of independent whales or independent encounters. Credit and terms are in [SOURCES.md](../../SOURCES.md#which-recordings-overlap).

## Comparisons and decision

In each archive hold out one date and train on the others. The baseline is ridge least squares for `y` with an unpenalized intercept and predictors `p=(log(g1)+log(g2))/2`, `a=abs(x)`, `p*p`, `a*a`, and `p*a`. These preserve the two opening gaps as an unordered pair. Add `x` in the signed model. For each column subtract the training mean and divide by the training population SD; omit zero-variance columns. Give each training date total weight 1, split equally among its rows. Minimize sum of these weighted squared errors plus `1 * sum(squared slopes)`. If the signed coefficient is negative, use the baseline for that fold and record the unconstrained coefficient. Models use the same training/test continuations. Require at least 30 scoreable rows on at least three other dates in a fold. Predict on the held date without calibration. Compute mean absolute error (MAE) for each model, equally weighted across scored dates, and baseline minus signed MAE. Report raw errors, gains, fold coefficients, cases that increase error, leave-one-date-out gains with complete refits, and an equal-date 95% percentile bootstrap interval (9,999 resamples of the held-date differences, seed 261217, linear quantiles). The interval describes observed fold leverage and does not establish population independence.

Use a second, within-date control because a forecast may learn to separate types or assign direction from shared day or recording state. For a metadata group on a date (S02/S782M `grpvar`; S01/S19A REC and role), match a positive-`x` coda with a negative-`x` coda with `|p_i-p_j| <= 0.10` and `|a_i-a_j| <= 0.10` on the log scale. Exclude missing group and exact zero `x` from matching only. Use the eligible continuations, with no repeated use of a row. Sort all edges by `(|p_i-p_j|+|a_i-a_j|, positive source row number, negative source row number)`, and take each if both rows remain unused. Predict that the positive opening has the larger `y`; award 1 for correct, 0.5 for a tie, and 0 for incorrect. The comparator is 0.5 from swapping ordering within pairs. Average by date first, give matched support and unpaired counts, and use the same date bootstrap and omission summaries. Report the one-sided tail probability of the observed centered mean under flipping entire date scores, exactly through 14 dates and with 9,999 fixed-seed flips otherwise using `(1+exceedances)/10000`. This is a matched diagnostic, with residual imbalance assessed by reporting matched prefix differences. Repeat the matching in each available published form and exact final count within the same group and date. That restriction is retrospective and can induce correlation itself. For S01 report no type comparison unless a label already exists in the pinned table. For S01/S19A also report an overlap sensitivity dropping an otherwise matched row when any other marked row in its REC overlaps its first six marks by a positive time on the TsTo clock; use the other row's TsTo and annotated Duration.

A panel is supported for the decision with at least 30 scores across five test dates and at least 20 matched pairs across five dates. A positive candidate needs lower MAE, positive 95% interval lower limit for the gain, and positive gain under each complete date omission; matched accuracy must exceed 0.5 with one-sided date-flip `p <= .05` and each date omission above 0.5. Nonpositive gain or matched accuracy at or below 0.5 on supported panels falsifies this particular positive candidate there. Cases meeting neither rule, including insufficient support, remain inconclusive. Call cross-archive recurrence only if at least two of S02, S782M and S01 meet the positive gate. If the supported type-and-count diagnostic loses the effect, report the repertoire rival as unresolved even if prediction held. Forecast failure leaves open other kinds of within-coda structure. This exploratory result changes no replication stage.

## Prior evidence and verification

[T-2957](https://github.com/DenisSergeevitch/whales2human/pull/2957) describes the ramp energy of the completed coda, and its review found a two-block fit to some uneven types. [T-2955](https://github.com/DenisSergeevitch/whales2human/pull/2955) compares adjacent gaps sharing a mark. [T-2953](https://github.com/DenisSergeevitch/whales2human/pull/2953) compares endpoint variability. [T-2631](https://github.com/DenisSergeevitch/whales2human/pull/2631) tested gap elasticity, and [T-2018](https://github.com/DenisSergeevitch/whales2human/pull/2018) tested fixed-form profile transfer. [T-893](https://github.com/DenisSergeevitch/whales2human/pull/893) used four gaps to predict targets including the fifth. [#2990](https://github.com/DenisSergeevitch/whales2human/pull/2990) forecasts termination at click five with four observed gaps. The present test asks about the direction of spacing change between two wholly future intervals after a click-three forecast. No new outcomes were consulted for this plan.

Planned commands from repo root, with the four private paths in the order above:

```sh
python -I experiments/recheck-disjoint-coda-tilt/score.py S02.csv S782M.csv S01.csv S19A.csv
python -I experiments/recheck-disjoint-coda-tilt/check.py S02.csv S782M.csv S01.csv S19A.csv
```

Check all file hashes on use. Independently reconstruct eligibility, cases, date MAE and matched wins from the source tables. Self-test that perturbing any later mark changes no issued feature or prediction, that a planted single-click displacement cannot alter both contrast values, and that a planted tilt with disjoint endpoints can beat the two comparators.
