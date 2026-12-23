# Can a classifier learn when to withhold a whale's name?

[T02](../theories/current/shared-rhythm.md) · @ildarshidullin-png · 2026-12-20 · exploratory

A prerequisite for linking partners across days. [#166](https://github.com/DenisSergeevitch/whales2human/pull/166)
misnamed absent individuals even on their **own** tags. At the end
of one complete coda, can a model combining pulse interval, rhythm
and spectral shape identify the wearer on a different day and say
unknown for outsiders? A common pulse interval might be resolved by
the spectrum. Alternatively, spectra may reflect the recorder or
call type. Only focal spectra are linked here. No recipient, response
horizon, hearing or off-tag attribution is scored.

I know earlier pulse results, dates, eligibility, file structure and
some example spectra. No scores yet for these learned rules. Use
[S19A](../SOURCES.md#s19a-retagged-deployment) and
[S58B](../SOURCES.md#s58b-spectral-labels) codamd.csv at the ledger
revisions, and [clickspec.csv](https://osf.io/download/eqvt5/)
from [OSF](https://doi.org/10.17605/OSF.IO/A32KE), SHA-256
`f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60`.

## Same cases for every model

- Keep focal S19A series with 4–41 clicks and all between-click gaps
  positive. Drop both focal credits on different tags the same day
  for equal lengths with every gap within 2 ms, even if unnamed.
  Require IDN present other than 0 or 9999, same nonempty focal name
  by coda number in S58B, duration within 1 ms of the gap sum,
  valid IPI1–3 (each in (0,65535) ms) and spectra for clicks 1–3.
  This is a label proxy. Upstream annotation might use acoustics.
- Hold out each of the [seven development dates](README.md#which-recordings-count)
  in turn. After committing the scorer, replay all other S19A dates
  against development only. Earlier analyses used these dates.
  No tuning or confirmation on them. Keep all views of a day together.
- Enroll name-days with ≥5 eligible series in training. Each eligible
  test series whose name is enrolled is known, all others absent.
  No predictive use of tag, date, hand labels or name metadata.

## Fit on training name-days only

P = median of three IPIs. T = natural logs of the first two gaps,
gap sum and click count. S = log spectral values in all bins with
1000 ≤ Hz < 10000, subtract each click's mean log value and average
the first three vectors. Require positive finite values in these bins.
This removes overall level. No phase or individual pulse width is available.

Standardize each feature over enrolled training rows (population SD,
use 1 for zero). Learn each name's centroid by averaging its daily
means equally. Distance is mean squared difference averaged within
each block then equally across blocks. For each training row find the
nearest **other** name's distance. Accept the closest unique name
if distance ≤ the lower empirical fifth percentile of these distances
(sorted index floor(0.05 × (n−1))), else unknown. Abstain with fewer
than two enrolled names. This is a heuristic against impostors.

1. Compare P+T+S to P, P+T, S, always unknown and the fixed
   [#166 rule](https://github.com/DenisSergeevitch/whales2human/pull/166)
   on these cases (median of daily medians, within .05 ms and all
   rivals ≥.10 ms away). Also force a nearest full-model name unless tied.
2. Remove each known query's true centroid at test with calibration
   unchanged. Count names still issued. In a separate control shift
   spectra forward by half the eligible rows (floor) in S19A file order
   within each tag, wrapping around. Refit and test. This breaks
   alignment with the same coda while retaining tag and wearer effects.

## Failure and reporting

Average correct / known and named / absent equally over contributing
dates separately. Score = (recall + 1 − false-name rate) / 2.
Report counts, abstentions, date breakdown, examples and ranges after
dropping each test date or true name from scoring, keeping fits fixed.

Where both strata have ≥10 cases each on ≥2 dates, reject operational
use on that panel if recall <50%, false names >10% or score fails
to beat P. Candidate only if both panels pass, beat P+T, fixed and
always unknown, survive single deletions, misname ≤10% after removal
and include ≥2 returning animals each. Otherwise inconclusive unless
already rejected. Require improvement over shifted spectra to attribute
a gain to same-coda alignment. No generalization from a single returner.

Run `python3 -I experiments/acoustic_id.py "$D"` (NumPy, three CSVs
outside the tree), then add `--later` for replay. Use `--details`
for every row locator, label and decision. Independently rebuild
the comparison from source.

## Alignment audit after replay · T-182

The [frozen scorer](https://github.com/ildarshidullin-png/whales2human/commit/468febb798de1b22c73552738e7b1ae7a7f3ec84)
gave 26/297 known hits and 22/657 outsiders named in development,
then 0/87 and 21/137. A separate code review flagged ten series
where S19A length differs from the number of published spectra.
All had clicks 1–3. The reviewer already tried excluding them
and reported 0/87 and 24/135 on replay. Make this **post hoc**
sensitivity reproducible with `--complete`. Require exactly the
indices 1 through the reported length in both training and scoring,
refit the unchanged model and retain the original result. No threshold
selection or new test set.
