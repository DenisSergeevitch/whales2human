# Does another role start where an even ending would continue?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory before scoring

Question 36 of 50. In a completed annotation, use the last two intervals
of A's coda to predict where the next coda by a different local role B
will start on the same recorder. If the new start fills an expected
click position, it should land near one further interval more often than
half a step earlier or later. An ordinary concentration of entries at
short delays, or how annotators separate codas, could mimic this pattern.

This is a timing test on completed rows. The next mark and role are
selected retrospectively. [#953](https://github.com/DenisSergeevitch/whales2human/pull/953)
checked travel to a search click, [#1282](https://github.com/DenisSergeevitch/whales2human/pull/1282)
compared types and exchange lengths. Here only a prediction of recorded
onsets is at issue. The last click must already be identified as final.
Role attribution, transmission time, hearing and reaction remain unverified.

## Sources and decision

Reuse all dialogue dates in [S01](../SOURCES.md#s01-dominica-dialogues)
from Sharma et al., CETI and DSWP, with local Whale labels in REC,
and separately the 27 [S04](../SOURCES.md#s04-may-recordings) launch sheets
from Gubnitsky, Mevorach, Gero, Gruber and Diamant with DSWP and CETI,
20 and 23 May 2018, Focal as a local label. Verify hashes. Both sources
and nearby timing outcomes have been studied before. No new encounters
or fitted parameters. Keep all views of a date together. No pooling of
the sources. Stable sort by start per record. As in
[#1440](https://github.com/DenisSergeevitch/whales2human/pull/1440),
break at both members of any same-day cross-tag pair of equal counts
with differences at most 2 ms on every gap. Retain breaks at missing roles.

Take adjacent positive-gap rows of different known roles. A needs at
least three clicks. Require the last two intervals to differ by at most
10% of their mean p. Use that mean as the step. Require B's start after
A's end. Count already started rows, same-role successors, breaks and
tails separately. A missing successor is unknown. Keep long observed
delays as misses. No assumption of continuous coverage.

## Comparisons

* Count a hit if delay from A's end to B's start lies within 0.2 p of p.
  Shift the centre to 0.5 p and 1.5 p for two equal-width controls.
  A second control cycles p forward one place in start order within
  date, A count and 100 ms bins of A duration (floor, records ordered
  lexically). Score on identical rows, retain singleton strata unchanged,
  and also report movable rows separately.
* Weight dates equally and pairs equally within date. Require a strictly
  higher rate than each control, including after dropping each date.
  First use nanosecond precision. Repeat after rounding all absolute
  click marks to the nearest millisecond, half up, with the original
  cross-tag breaks fixed and recomputed eligibility. Print date rows,
  errors and source locators. Independently reconstruct the decisions.
* Require at least 20 comparable starts on three dates in the dialogues
  and ten on both dates combined with support on each in May. One loss
  or tie on a supported panel retires this prediction. Otherwise leave
  unsupported comparisons open. A win can justify a new recording test,
  never a claim about another whale anticipating a click.
