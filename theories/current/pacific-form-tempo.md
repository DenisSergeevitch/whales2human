# How well does a tempo contrast between two forms carry across Pacific clans?

Across seven Pacific clans, the same pair of coda forms carried more information
about the size of their tempo difference than the number of clicks alone. On the
scored part of the catalogue, predicting the contrast from other clans cut error
by 25.9% against a length-only rule. The transfer lost to that rule in SI. Where
the target clan had enough earlier or later examples of the exact pair, its own
history was more accurate.

[T-1298](longer-faster.md) follow-up · [#1460](https://github.com/DenisSergeevitch/whales2human/pull/1460)
· @SeiOkami with OpenAI Codex · 2026-12-22 · exploratory reuse.
[Frozen plan](../../experiments/pacific-form-tempo-plan.md) ·
[Scorer](../../experiments/pacific_form_tempo.py) ·
[Independent recount](../../experiments/pacific_form_tempo_check.py).

## What was compared

For each date, broad location and clan, take the median log mean gap of each
catalogued form represented by at least two calls. Subtract the shorter form's
median from the longer form's median. A negative contrast means the longer
form has shorter gaps. This controls which forms are compared. T-1298 let
each clan contribute its own set of forms and frequencies.

To predict a contrast, look up the exact pair in the other clans and leave
the target's entire year out. Average across locations within each donor
clan and date, then across dates, then across donor clans. The length-only
forecast fits one slope to all eligible contrasts in the same donor years
and clans, weighting dates equally. Its only predictor is the change in
log gap count. Zero predicts the same tempo for both forms.

The version-2 [S02](../../SOURCES.md#s02-pacific-codas) CSV has 24,237 rows.
Excluded 37 partial or inconsistent dates, 1,407 rows with ineligible or missing
labels, and 725 later exact same-date interval vectors. That leaves 22,068 calls.
Skip 1,508 date/location/clan/form cells with only one retained call. Of 12,887
contrasts, 6,216 (48.2%) met the donor requirement of at least three dates
spanning two years. These cover 184 dates, 21 years, seven clans and 838 distinct
form pairs. The source's 190 retained repertoire IDs each occur in one year.
The calls and pairs still overlap within dates, and the folds share donor data.

## Results

Mean absolute log error with dates weighted equally. Lower is better.

| Target clan | Scored contrasts | Other clans, exact pair | Length only | Zero |
| --- | ---: | ---: | ---: | ---: |
| FP | 507 | .272391 | .458948 | .448924 |
| PALI | 868 | .258793 | .374283 | .467233 |
| PO | 499 | .224709 | .304182 | .290575 |
| REG | 786 | .199190 | .257119 | .212149 |
| RI | 1,135 | .279260 | .465462 | .543185 |
| SH | 2,028 | .250298 | .312061 | .353092 |
| SI | 393 | .364378 | .308913 | .279778 |
| All dates | 6,216 | **.249967** | .337418 | .346838 |

Transfer gained .087452 over length only (whole-year resampling interval
.061128–.114520) and .096872 over zero (.057859–.144176). The year resampling
keeps the fitted forecasts fixed. Dropping the largest scored date, with 282
contrasts, gives .249987 vs .337544 and .346743. The gains remain positive
after omitting the most frequent pair or any individual target year. Retaining
exact repeats gives .250132 vs .337657 and .347055.

The observed contrast was negative in 4,140 comparisons and positive in
2,076. The pair forecast got the direction right in 4,829 of 6,216
comparisons. It wrongly predicted a positive contrast 595 times and a
negative contrast 792 times. Length alone got 4,140 right. Transfer had
equal or higher loss than length alone in 2,273 cases and than zero in
2,173. These are contrast counts, with repeated forms and dates. On the
2,303 contrasts over 169 dates with an exact-pair forecast from other years
of the same clan, same-clan error was .187210 and transfer error was .240499.

The result meets the planned criterion for useful transfer within S02. The
SI result and the same-clan comparison show where a shared pair forecast
falls short. The wider question of whether longer codas are faster generally
remains open. Catalogue form labels can use timing and clan labels can use
repertoires, including information from these recordings. Holding out years
and clans from the forecast cannot undo that classification. The test uses
completed codas from an archive without verified callers, listeners or
observed responses. The next test would fix form labels independently of
absolute gap durations and clan labels independently of the scored calls,
then compare all forecasts on new multi-year recordings.

## Replay

Obtain Hersh et al.'s Pacific v2 CSV through the [source entry](../../SOURCES.md#s02-pacific-codas).
Both implementations check the archive SHA-256. The catalogue is reused
as credited in [#1298](longer-faster.md). Its separate data license is unclear.
The scripts report aggregate results and include an optional audit path
for private scores and row locators. Source rows are not included.

```sh
python3 -IB experiments/pacific_form_tempo.py ../inputs/pacific_coda_data.csv
python3 -IB experiments/pacific_form_tempo_check.py ../inputs/pacific_coda_data.csv
```

For a rowwise comparison, add `--audit ../form-tempo-audit.json` to the first
command and `--compare-audit ../form-tempo-audit.json` to the second. The
independent reader uses positional CSV fields and decimal gap sums. It
rebuilds the eligible targets, joins the donor pairs and computes the
length slope again. It agrees on all 6,216 targets and their source rows,
all three errors and all forecast values to within 4.45 × 10⁻¹⁶. Add
`--retain-repeats` to both commands for the duplicate sensitivity.
