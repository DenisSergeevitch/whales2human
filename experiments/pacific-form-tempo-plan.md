# Can a tempo difference between two coda forms predict that difference in another clan?

Exploratory reuse of S02. Prepared by OpenAI Codex for @SeiOkami. Frozen before
inspecting the form-pair outcomes.

[T-1298](../theories/current/longer-faster.md) found shorter mean gaps with
more clicks in five of seven Pacific clans, with a flat or uncertain estimate
in REG and FP. Different clans contributed different forms and frequencies.
Here the exact same shorter and longer catalogued forms are required on both
sides of a clan comparison. A transferable form-pair effect predicts the
magnitude of their mean-gap contrast better than a length-only rule. If
timing depends on the clan or recording context, transferring the exact pair
may add no value, even when the longer form is often faster. A positive result
can also reflect the timing-based catalogue labels.

[T-659](../theories/current/clan-pairs.md) and [T-1149](https://github.com/DenisSergeevitch/whales2human/pull/1149)
compare normalized rhythm at fixed count. [T-755](../theories/failed/time-budget.md)
tests positions within matched fives and sevens. The current test predicts
absolute tempo differences between two counts. The review of open work noted
neighboring clans and style (#1314 and #1334), the last gap (#1377),
year trends (#1421) and position transfer (#1433).

## Input and comparison

Use Hersh et al. [S02](../SOURCES.md#s02-pacific-codas), Pacific v2
`pacific_coda_data.csv`, SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Use already studied Pacific dates and clans FP, PALI, PO, REG, RI, SH and SI.
All folds are exploratory. T-1298 slopes and sample sizes, the S02 coverage
limitations and related results above were known. No form-pair outcomes
were inspected. The prior S02 v2 comparisons include W01, T-659, T-755,
T-1149 and T-1298. S03 and all other archives are outside this comparison.
S02 has no separate dataset license identified in the ledger. Cite and link
the source and share the analysis and aggregate results.

Require a complete calendar date consistent with the recorded year, a
nonmissing broad location, listed clan and catalogue type, and 3–10 clicks
with exactly count-minus-one positive finite consecutive intervals. Keep
the first identical interval vector per date, with a sensitivity retaining
those repeats. Such matches can also be separate calls after rounding.
Use (catalogue type, click count) as the form key.

Within each date, broad location and clan, take the median log mean ICI of
each form represented by at least two calls. For each pair with different
counts, the observed contrast is longer minus shorter, so negative means
faster with length. The unit scored is a date, location, clan and form pair.
The comparison is retrospective at the ends of the two completed annotated
forms, with the donor summary fixed before scoring a fold. It predicts an
acoustic contrast, with a horizon confined to those two codas (first to last
marked click). Callers are anonymous and the archive does not identify a
recipient, arrival time, continuous coverage or behavior before a response.
Same date and broad location limit some context differences but cannot
establish the same recording session, group or caller.

## Forecasts and decision

For a target contrast, exclude its entire calendar year and entire clan from
training. Require at least three other-clan donor dates and two donor years
with that exact pair. The transferred forecast averages that pair's contrasts
first within donor clan and date (over locations), then within donor clan
(over dates), then equally across donor clans. Exclude targets without
support and report why.

Score the same targets against (1) the length-only forecast, a through-zero
slope of contrast on the difference in log(count minus one) over all
eligible training contrasts, giving every date equal total weight, and
(2) zero contrast. With pair effects removed the length-only model still
uses all eligible donor forms. As a sensitivity on common support, compare
against the exact-pair forecast from the target clan in other years under
the same date and year floors. This checks whether local history makes the
other-clan forecast redundant. Report counts for observed and predicted
directions on the same targets, including slower-longer counterexamples.

Primary loss is absolute log error, averaged first within date across its
scored targets and then equally across dates. Require at least 30 targets
across ten dates, five years, three clans and five form pairs. For each
baseline report its loss minus transferred loss, and the central 95%
percentile interval over 10,000 paired resamples of whole target years
(seed 129806, hold predictions fixed). Years and model folds may share
animals or training data, so these are descriptive uncertainty intervals.
Show year, clan and form-pair breakdowns, record every individual miss
against either baseline privately and repeat summaries after omitting the
largest date, each year, and the most frequent form pair from scored targets.
Use a separate implementation to rebuild eligibility, forecasts and losses.

Support within this catalogue requires at least 5% lower loss than both
primary baselines, a positive lower interval limit for both gains and
positive gains after each omission. Evidence against useful transfer is
an upper interval limit at or below zero against either baseline at adequate
coverage. Every other case is inconclusive. Direction agreement alone does
not meet the forecast criterion. No biological replication follows.

```sh
python3 -IB experiments/pacific_form_tempo.py ../inputs/pacific_coda_data.csv
python3 -IB experiments/pacific_form_tempo_check.py ../inputs/pacific_coda_data.csv
```
