# Does stretching the end of a repeat predict the other role's return?

@weals-theater with OpenAI Codex · 21 December 2026 · before scoring

[Shared rhythm](../theories/current/shared-rhythm.md). We have seen
these tables, their coverage problems, and the outcomes in [#506](https://github.com/DenisSergeevitch/whales2human/pull/506).
This is exploratory. Prior work tests [repeat vs single](https://github.com/DenisSergeevitch/whales2human/pull/110),
[an extra click](https://github.com/DenisSergeevitch/whales2human/pull/125),
[absolute closing slowdown](https://github.com/DenisSergeevitch/whales2human/pull/240)
and [overall acceleration](https://github.com/DenisSergeevitch/whales2human/pull/265).
Here we ask if **redistributing time to the last interval on an
immediate same-count repeat** predicts the return of a specific
recently marked role B beyond its own activity and A's timing.
"Emphasis" denotes timing only. We have no statement about loudness,
messages, hearing, silence or intent.

## Opportunities and time order

Use [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues), one tag
per date from continuation.py ([split](README.md#which-recordings-count)).
Order starts inside each REC by exact time, then CSV line. Never skip
an intervening start. Take adjacent calls X and Y of local role A,
same count of at least three clicks, positive intervals. Require unique
starts, X ending at least 100 ms before Y starts and onset separation
at most 8 s. Take B from the latest start of a different role before
X in the same REC, no more than 30 s before Y. Exclude tied B and any
older call still active at Y onset. Reconstruct ends by summing gaps,
using Duration if a row is truncated or malformed. B may overlap X.

Decide 1.25 s after Y starts, requiring Y to have ended at least
100 ms earlier. This gives a common observation window. Annotated
boundaries are given, so this is an offline task. Require the very
next start Z strictly after the decision and within 8 s of Y onset.
Score B next (1) versus A next (0), conditional on one of those two
marked next. Exclude ties, third roles, missing and late Z. Include
short Z. Separately count B already starting by the penultimate and
final clicks and by the landmark among otherwise timely A/B outcomes.
Nothing about an absent mark establishes a failure to reply.

## Fixed comparison

For each call define q = last gap / mean of all previous gaps.
Emphasis e = ln(qY / qX). A uniform tempo change gives zero.
Compare two logistic forecasts using only the preceding information.

- History: natural logs of seconds since B started (at Y onset),
  Y minus X onset, X duration, Y duration, X click count, and
  1 plus the numbers of A and B starts in [Y minus 30 s, Y).
  Also log qX to control the starting shape.
- Add e. Fit ordinary ridge logistic regression minimizing summed
  log loss plus half the sum of squared slopes. Leave intercept
  unpenalized. Standardize features with training means and population
  SDs, zero out constant features. Use the positive part of the fitted
  e slope (if negative, revert to history), also report the freely
  fitted slope and score. No other tuning.

Leave out each of seven development dates, train on the others.
Primary score is mean of date means of squared probability error
(history minus augmented). Need 50 cases, 10 B returns, four dates
with both outcomes and both training classes, else inconclusive.
A useful rule needs gain at least .002, positive on a strict majority
of scored dates and positive after omitting any one scored date
from the mean. Otherwise retire this forecast when supported. A lead
also has to beat a control replacing e with the analogous **first**
gap change (first vs mean of rest, controlling initial first shape)
and stay positive on the six already spent later dates combined,
training on development only. No unseen test or biological replication.

## Diagnostics, never replacement endpoints

- Show counts at e > 0 vs e <= 0 and separately for q increasing
  by at least 10% vs changes within a factor 1.10 of one (lower
  bound inclusive, upper exclusive). Report dates, total calls,
  clicks, exclusions, errors, row locators, and recurring histories.
- Rotate e forward one position within date, REC and ordered roles
  in time order, wrapping around, refit with the original history.
  Record how many values move. A tie or better for this decoy blocks
  specificity. Repeat with the decision at Y end + 100 ms instead,
  keeping the 8 s deadline. Test row overlap by taking earliest
  disjoint X,Y,Z triples per REC. Rerun without March 2 entirely.
- Replay separately using [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment)
  with the same tags. Link eligible histories by tag and exact starts
  B,X,Y,Z for a shared-case audit. Record coverage and label or
  feature disagreements. Also score the separate sw103a (2016-04-12)
  with S01 development fits, previously examined in the project.
  Check whether e > 0 also has a longer absolute last gap.
- Independent recount from source lines. Score later dates only
  after freezing the implementation on development. Keep the analysis
  reproducible from the two original CSVs. No changes to either source.
