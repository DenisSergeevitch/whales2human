# Can spectral variation at click three predict a sixth click?

@weals-theater with OpenAI Codex · 2026-12-21 · before scoring

[Endings](../theories/current/endings.md) ·
[S03](../SOURCES.md#s03-galapagos-codas). In the Galápagos archive a
longer coda gives a sequence of a/i codes more chances to include both.
Does variation already present by the third click carry information
about length beyond timing and the first code? A positive result might
also reflect recording quality, motion or a local repertoire.

[#201](https://github.com/DenisSergeevitch/whales2human/pull/201) counted
480 of 687 S03 rows at five clicks or fewer.
[#229](https://github.com/DenisSergeevitch/whales2human/pull/229) fitted
separate length mixtures by classification status.
[#412](https://github.com/DenisSergeevitch/whales2human/pull/412)
tested gap order in Dominica. This is a fixed-prefix spectral test.
The archive has been explored. I saw the metadata, dates, counts of
codes and classifications, first two examples and the agreement of
string length with gap counts. I have not scored this comparison.

## Fixed rule

Use the pinned S03 CSV, 2023, one forecast per original coda row.
Check the number of nonblank ICIs equals code string length minus one.
Require at least three clicks, contiguous positive gaps and only a/i
in autovpkcodastr. Report exclusions and exact copies (all gaps and
letters). No caller, receiver, propagation path or ordering between
rows assumed. Treat the codes as supplied symbols at their click
indices. Whether their extraction is causal is unverified. Predict
a marked sixth click from the first three, regardless of eventual
autovbycoda, without using final length, mean spectral descriptors
or the mismatch fields. This is an offline prefix comparison.

Order dates chronologically. Use the first 12 dates as development
and the remaining dates once for transfer. Within development exclude
one whole date per fold. Freeze before transfer. Date is the grouping
unit, multiple encounters or the same animals could span dates.

Fit ridge logistic regression on the training rows with unpenalized
intercept, summed negative log likelihood and half the squared norm
of slopes. Standardize using training means and population SD, drop
constants. With x,y the first and second log gaps in seconds, baseline
features are x, y, x², xy, y² and first code i. Add one flag for
both letters among the first three. Expect a positive slope for that
flag. Score Brier error by date. Average dates equally. Gain is
baseline error minus updated error.

Require at least 30 mixed and 30 uniform openings and 20 long and 20
short examples per panel, else insufficient support. Require positive
development slope, gain ≥.002 in development and positive in transfer,
wins on a strict majority of dates in each panel, and positive means
after omitting any one test date (predictions fixed). Retire on a
failed test with support. No secondary win rescues the rule.

## Challenges

- Replace the flag with variation anywhere in the coda, explicitly
  unavailable at click three. Count late changes separately on long
  and short rows. Print whether this equals having an unknown whole
  coda classification. Never call the retrospective score a forecast.
- A toy null keeps each row's actual length and first letter. Estimate
  a constant hazard of first switch from just transitions two and
  three in training, pooling by first letter. A row contributes one
  opportunity if the second letter switches and two otherwise. Smooth
  with one switch and one stay. For n clicks the probability of ever
  seeing a switch is 1−(1−hazard)^(n−1). Compare implied and observed
  long-minus-short differences in full and three-click variation.
  This quantifies a mechanical route, not a model of whale production.
- Rotate the prefix flag by one row inside date and first-letter group
  in file order, wrapping around. Use this retrospective decoy only
  for specificity. Require the true gain to beat it on both panels.
  Also compare against timing plus first and third letters, then add
  the same flag. Check all primary scores again removing exact copies
  after their first appearance, if present.
- Check independent implementations against the source. Print date
  totals, directional failures and case predictions. No acoustic
  independence, vowel meaning, source attribution or listener claim.
