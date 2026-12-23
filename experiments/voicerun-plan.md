# Do two roles share a running click budget?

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

Unlike #177 and #770 this tests allocation over entire two-role
REC excerpts, not direct copying or a reply to a chosen series.
Keep excerpts with exactly two roles each marked ≥3 times. Use
smaller role number as A, other as B. This is a retrospective
test of annotated call order. Call content is allocated to fixed
ordered slots, not synthesized into new timed trains. No inference
that permuted durations would fit the actual timestamps. One
score per excerpt, then mean within date, then equally over dates.

- **H1.** Do roles with fewer calls catch up in click count?
  Compare absolute terminal difference between roles in total
  clicks with the expected absolute difference when assigning
  each complete call uniformly to either role subject to observed
  role counts. Use all excerpts. Require ≥10% lower mean difference.
  A common repertoire alone might explain the level of balance.
- **H2.** Is balance sustained within excerpts? Average absolute
  running click differences after each onset except the last.
  Require ≥5% lower mean than under independent cyclic shifts
  of each role's own call list, averaging all pairs of offsets
  including zero. Keep exact role order and each role's repertoire.
- **H3.** At each start after both roles have appeared, identify
  a deficit or surplus in total preceding clicks of that starting
  role relative to the other, omitting ties. Compare current click
  count minus this role's mean count over earlier calls in the
  excerpt. Require mean deviation ≥0.5 click higher under deficit
  than surplus and ≥0.25 above that contrast under H2 rotations.
  Include excerpts providing both states. For control average only
  valid rotations for that excerpt. Regression to the mean can
  already create apparent compensation.
- **H4.** Do extra clicks cost less time? For each role, compare
  successive own calls of unequal count in either order. Measure
  how much shorter the longer-count call is than predicted by
  the shorter-count call’s duration per gap × longer gap count.
  Require ≥80 ms saving and ≥30 ms more than expected averaging
  all unequal-count pairs within the same role (local effect).
  Pool eligible pairs in each excerpt separately for observed
  and control. Exclude excerpts with no such adjacent pair.

These are descriptive gates. Compare through March 2015 and from April
2015 separately, both previously studied. No fitting. Require each
threshold in both periods, a strictly positive advantage over each
stated comparator after dropping any date in either period, and ≥20
eligible units over ≥3 dates per period. Failing the count floor leaves
that question inconclusive. Report file counts, date means, counterexamples
and a separate replay from source. Group the same dates throughout.
Use an additional diagnostic excluding excerpts with any marks of
different roles within 2 ms. It can exclude real coincidences too.
