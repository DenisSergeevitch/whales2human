# Does a unit repertoire persist between dates or concentrate inside excerpts?

2026-12-21 · @weals-theater with OpenAI Codex · exploratory

Use [S82R](../SOURCES.md#s82r-recording-identifiers) historical
keys 1–4930. Five-click trains with positive gaps, Unit, REC and
an ELKI2name other than NOISE. Archive groups need not have fixed
membership. Historical template counts are known from #724. No
chronological interpretation of the order of rows inside a date.

- **H1. Group memory.** At the start of each date and Unit with
  at least five marked trains, predict its histogram of type names.
  Compare the last earlier day of that unit (≥5 trains) to an
  earlier day of a different unit (≥5, closest in date to the first
  donor, then closest count, later day, alphabetical unit). Require
  a rival within 30 days of the donor. Require mean total variation
  ≥0.05 smaller than the rival and smaller than the pooled histogram
  of all earlier days. A common calendar regime could rival memory.
- **H2. Timing within a type.** Given class 1+1+3, the two outer
  endpoints and clicks two and four, predict click three. Interpolate
  halfway between two and four, then try the median position fraction
  among all prior dates in the unit. Require ≥5% less mean absolute
  error in ms than both midpoint and the all-unit prior median.
  Require ≥5 earlier examples in the unit. This is imputation
  conditional on a supplied class which can already encode timing.
- **H3. Local concentration.** If each REC samples a distinct
  mixture, two trains drawn from one excerpt should more often have
  the same type than two drawn without replacement across the unit
  day. Require a ≥5 point excess and one-sided p ≤.05 under 1,999
  random partitions preserving exact excerpt sizes and daily type
  counts (seed 204). Require ≥2 REC, ≥2 types and at least one
  within-excerpt pair. Score all such pairs inside each unit day.

Average within unit day, then within date, then equally over dates.
Under six scored dates per test is inconclusive. Otherwise retire
a threshold miss or a nonpositive advantage after omitting any
target date. Keep history fixed on omissions. Report reuse of donors,
effects of excluding repeated individual IDs where available and
whether the gain appears in more than one unit. No new confirmation.

Keep dates intact, show exclusions, counterexamples and date influence,
and verify the results separately. Prior work has inspected these
records. This is an annotation study on reused encounters. An assigned
number does not establish a speaker, listener or acoustic path. No
hearing or behavioral claim. Treat each prediction separately.
