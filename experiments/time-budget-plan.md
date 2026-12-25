# What does a longer coda do with its time?

@weals-theater with OpenAI Codex · 2026-12-21 · [T03](../theories/current/endings.md).
Compare three predictions about allocation of time within finished
annotations, separately. #703 aligned edges, #719 transferred a final
gap between five-click rows by scaling the opening, #743 tested width.
None is the question of accommodating two additional clicks.

Use pinned [S01–S03](../SOURCES.md#s01-dominica-dialogues) catalogues.
S01 DominicaCodas 2005–12, S02 v2 primary, S03 a smaller check.
Require complete consistent dates, five or seven clicks and gaps
≥15 ms. Ignore later same-day same-length copies within 2 ms inclusive
on every gap of a retained row. No fitting. Compare all eligible pairs
within day and clan in S01, day and location in S02, day alone in S03.
Also require the same opening shape bin (second gap below 0.9 times
first, 0.9–1.1 inclusive, or above 1.1). Report paired row and date
counts. Reuse of one donor creates dependence. No caller assignments,
echo resolution, hearing or response. Familiar tables and length counts
seen. Exploratory, before these comparisons.

- H1. Early compression. Given one five and one seven, the shorter
  first gap should identify the seven on ≥60% of date-weighted
  comparisons, vs 50% chance, ties half. Also require >50% within
  each supported opening bin. This tests the very first interval
  with no conditioning on total duration.
- H2. Partial extension. Match additionally on sum of first two gaps
  within a factor 1.10. Predict the seven's remaining span after click
  three from the five’s remaining span times sqrt(2), intermediate
  between the same budget (times one) and same pace (times two).
  Require ≥5% lower mean absolute log error than each.
- H3. Deadline correction. Use two **sevens**, same shape and same
  1.10 opening match. Transfer the last gap from the one spending
  less time on gaps 3–5 to the one spending more, skipping ties.
  Predict a reduction by one quarter of that excess, floored at 15 ms.
  Require ≥5% lower mean absolute ms error than keeping the gap or
  scaling it by the ratio of those middle spans.

Average all pairs per date then dates equally. Each H needs ≥50 pairs
on ten dates in S02 and ten on four in S01. Apply directional checks
to S03 and H1 bins within S02 with ≥10 pairs on ≥4 dates. For each
H require the specified margin in S02 and a positive advantage on S01,
each supported check and after dropping any one S02 year. Retire on
a supported miss, otherwise inconclusive for missing required support.
Report 10,000 paired date resamples (seed 811), biggest date, losses,
counterexamples and separate implementation. Use
`python3 -I experiments/time_budget.py "$D" --rows`.
