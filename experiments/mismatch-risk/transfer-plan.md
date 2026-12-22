# T02 · Do fewer false alarms transfer?

@mansurkadimov with OpenAI Codex, follow-up to [#1305](https://github.com/DenisSergeevitch/whales2human/pull/1305).
Frozen before scoring further dates. I saw development outcomes, sw103a,
other published studies, source schemas and row counts. No later turns
were used to choose settings. This is a new test for this PR on
previously studied dates, exploratory under [F04](../../theories/failed/dive-state.md).

## Split and observation

Retain [the decision at B2](plan.md), 100 ms guard, 500 ms horizon,
2 ms screen, 1.25 mismatch and 1.20 break, and
[all within-group cyclic offsets](control.md), identity included.
Test the warning flag itself, not a cut on model probabilities.
Use all selected excerpts, with no cross-excerpt joins. No fitting.
Keep the old seven dates for descriptive comparison only. Exclude
sw103a, partial dates, parallel tags, other sensor views and
reannotations. Repeated animals may cross days.

- Primary, remaining six [S01](../../SOURCES.md#s01-dominica-dialogues)
  dates, one tag per day following the later panel of the two-return study
  ([selection](../both-return-plan.md)) excluding sw103a. 2015-04-01/07/10
  sw091a/097a/100b and 2016-04-24, 05-12/13 sw115b/133a/134a.
  Same pinned dialogue CSV. As in #1305 require positive local roles.
- Separate [S04](../../SOURCES.md#s04-may-recordings) sensitivity,
  2018-05-20 and 23. Use [#1240 selections](../older-rhythm/sources.md)
  from 27 pinned launch sheets. Exclude eight blank-role and two disputed
  sheets, use first sheet click times and Focal 0/1 as two local classes.
  Rotate within sheet and ordered classes. Also show B focal only, since
  nonfocal labels can pool callers. Keep each date together. No inference
  of two verified individuals or movement, arrival at B, hearing or cause.
  Omit S05 whose roles can be reconstructed from timing itself.

## Decision before seeing results

For each B with no break, a mismatch is a false alarm. On each day
subtract actual false alarms from their mean under rotations and divide
by all scored nonbreaks. Primary effect is the equal-day mean of this
saving in percentage points. Include fixed groups, days without any
nonbreaks get no rate. Report pooled counts too. Compare misses among
actual breaks, defined as no warning, using pooled counts. A reduction
in all warnings could otherwise look good. A shared bout or correlated
choice of call form could also lower the number of mismatches.

Require at least 30 nonbreaks overall, with at least three dates
where some nonbreak's flag can change under rotation. Otherwise
inconclusive. Require ≥3 points saved (about half the original pooled
6.35), positive after removing each date and a lower-tail probability
≤.05 for observed equal-day false alarm rate under independent uniform
cyclic offsets per REC and ordered roles. Use exact enumeration by
convolution, ties included. Failure with sufficient support retires
this transfer criterion. For usefulness also require ≥10 actual breaks
and no more misses than expected. Fewer breaks leave that guard open.
S04 cannot rescue a failed primary. Report singletons and repeat the
comparison rotating only among the nearest adjacent scored turns
within the same group (mean of preceding and following without
wraparound, singleton fixed) to challenge local trends.

Run `python3 -I experiments/mismatch-risk/transfer.py S01.csv ROOT --rows`
with ROOT/S04 holding original sheets. Reconstruct primary counts
independently from the CSV. Report every date, exclusions and examples,
no silence labels and no retuning.
