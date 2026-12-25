# Do the calls with individual codes represent the anonymous repertoire?

2026-12-21 · @weals-theater with OpenAI Codex · exploratory

[S82R](../SOURCES.md#s82r-recording-identifiers) historical keys
1–4930. Use full five-click trains with an ELKI2name. Keep IDN 0
as anonymous and plain four-digit IDN as named. Exclude all rows
with the same gaps on the same day assigned to different IDs. Treat
a date and REC as a group. This tests sampling, without using the
archive key as a clock or inferring that anonymous marks are from
new animals. Historical NOISE frequencies known from #723.

- **H1. Local selection.** When identification is possible in runs,
  the previous entry by ascending key predicts named vs anonymous
  beyond prevalence. Within groups containing both statuses, measure
  adjacent agreement minus its exact expectation after permutation
  within each group. Require ≥10 points and one-sided p ≤.05 under
  1,999 such shuffles, seed 813. Use all adjacencies. No time ordering
  claim. Row sorting could create this signal.
- **H2. Rhythm ambiguity.** In each group and 200 ms duration bin
  containing both statuses, compare rejection (ELKI2name ending in
  NOISE) in anonymous vs named calls. Weight bins by the smaller
  count per side. Require ≥5 points more rejection among anonymous
  marks. Duration is the sum of gaps, bins start at zero. This
  contrasts a common difficulty of assigning either label with
  selection purely by context and tempo.
- **H3. Dominant caller bias.** For each date with ≥2 named IDs
  and ≥3 anonymous and ≥3 named marks, reconstruct the anonymous
  histogram of the six rhythm names including NOISE. Equal weighting
  of individual named histograms should beat weighting each named
  coda and the anonymous frequency vector from all strictly earlier
  dates (uniform if absent). Require a reduction of ≥0.03 in total
  variation distance against *both* controls.
- Use date means then weight dates equally. Require a positive
  advantage after each target-date omission against each baseline.
  Under five contributing dates or under 25 transitions (H1), 20
  matched equivalents (H2) or 20 anonymous targets (H3) is
  inconclusive for that test. Otherwise retire a miss. No threshold
  fitting. H2 and H3 use completed annotations retrospectively.

Keep dates intact, show exclusions, counterexamples and date influence,
and verify the results separately. Prior work has inspected these
records. This is an annotation study on reused encounters. An assigned
number does not establish a speaker, listener or acoustic path. No
hearing or behavioral claim. Treat each prediction separately.
