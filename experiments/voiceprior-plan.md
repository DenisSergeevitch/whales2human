# Does finishing first actually help assign a new start?

21 December 2026 · @weals-theater with OpenAI Codex. Exploratory
[S19A](../SOURCES.md#s19a-retagged-deployment) measurement, after seeing
the earlier archive studies including #765 and the source schema.
These contrasts are unscored. Use the most annotated tag by row count
on each date, breaking ties alphabetically, then separate REC excerpts.
Sort starts, then source line. Exclude a complete excerpt if there are
tied starts, invalid trains (fewer than three clicks or nonpositive
required intervals), or two overlapping calls assigned to the same
local Whale role. End = start + first n−1 gaps. Retain boundary touches.
Use 0.1 microsecond units. No inferred identities, focal credits,
detected silence or claims that a signal arrived at another whale.

In #765 the oldest available role beat the most recently free role.
Most such votes could simply pick the earliest onset. Unlike #706
there is no requirement that the selected roles both call again.
Unlike #92 and #230, at the instant of each observed start the task
is recovery of the missing role among all candidates and prediction
of the first interclick gap before click two. No new call features.
Allow all earlier roles with a start in the preceding 10 seconds and
all previous calls complete, ≥2 candidates. Score outside roles as
misses for all choices. Break all ties by smaller role. Mean by start
within date then equally across dates. Score all starts for H1, H3 and H4.

- **H1.** Oldest completion beats oldest onset by ≥2 percentage
  points in exact role accuracy. Report disagreement counts. If both
  simply alternate, the two rules can give the same answer.
- **H2.** Restrict to situations where every candidate has ≥2
  starts in that window. Choose the closest projected onset to now,
  using last start plus the previous personal onset interval. Require
  ≥5 points better accuracy than both oldest completion and earliest
  projected onset. This tests a missed deadline versus a due date.
- **H3.** Prefer the candidate with fewest clicks summed over the
  10-second window by call onset. Require ≥3 points over both fewest
  calls and oldest completion. A lower click load may permit re-entry.
- **H4.** Predict the current first gap by copying the last one of
  the oldest free role. Require ≥5% lower mean absolute millisecond
  error than both the median of candidates' last opening gaps and
  copying the most recently free role. This consequence can fail even
  if the role estimate is often correct.

These are descriptive gates. Compare through March 2015 and from April
2015 separately, both previously studied. No fitting. Require each
threshold in both periods, a strictly positive advantage over each
stated comparator after dropping any date in either period, and ≥20
eligible units over ≥3 dates per period. Failing the count floor leaves
that question inconclusive. Report file counts, date means, counterexamples
and a separate replay from source. Group the same dates throughout.
Use an additional diagnostic excluding excerpts with any marks of
different roles within 2 ms. It can exclude real coincidences too.
