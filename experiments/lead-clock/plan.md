# How much time did the advance warning buy?

2 January 2027 · @weals-theater with OpenAI Codex · exploratory
[W01](../../theories/current/ending-guide.md) audit of [#223](../../theories/failed/advance-warning.md)

On the same seven spent Dominica development dates, one or two
remaining clicks are a variable amount of **time**. My prediction is
that, even requiring 100 ms to remain after the warning arrives
(one full trigger interval), the W01 rule beats the best single alarm
position chosen in hindsight for every date. A tie or reversal of
the equal-date contrast defeats that prediction. Measure the entire
curve, including any later recovery, instead of picking another deadline
afterwards. This differs from [#1942](../../theories/current/w01-previous-template.md)
and the inclusive [ending score](../../discoveries/closing.md).

Prior exposure: I have read the published results, opening and scoring
code, aggregate dates, correction lists, example rows and #2697's clock
matches. [#5762](https://github.com/DenisSergeevitch/whales2human/pull/5762)
used the same summaries to study how changes of endpoint affect counts.
No time-deadline scores calculated. This is retrospective, with no
new encounters, live listener, attribution, receiver, travel-time,
tag-attachment or hearing claim. The deadline describes a recorder's
annotated timeline. It has no biological reaction-time interpretation.

## Recreate the alarms

[S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. (2024),
Gero and Dominica Sperm Whale Project, Project CETI, dialogues at
7228c8ee, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Read only spent launch dates. Group by the first six characters of
REC as in [closing.py](../closing.py). Tag days sw106a/b, sw114a/b and
sw119a/b are 16, 24 and 29 April 2014. sw061b, sw078a/b/c, sw085a
and sw090a/b are 2, 19, 26 and 31 March 2015. Treat tags and every
reannotation of one date together. No training across the other six
dialogue dates. Exclude later years, other sources and all unpublished
material. Missing marks cannot establish silence.

* Preserve CSV order (header line 1). Require nClicks ≥9 on those dates.
  Build the first nClicks−1 gaps by adding each cumulative sum of ICI
  seconds to TsTo (binary64), including zero cumulative, then taking
  consecutive differences. Skip later rows with the same date and
  number of gaps if a previously retained different tag has all gap
  differences strictly below .002 s. Remember rows even if the next
  screen fails.
* On the first eight gaps require minimum ≥.015−1e−8 s and first two
  maximum ≤.230+.0000001. Select the larger of the first two (first
  on ties). If at least .100−1e−10 use the median of the six gaps
  immediately after it, else median of the first six. Require
  .030 ≤ median ≤ .060 s. Also require first-two maximum ≤.230+1e−10
  before rounding all gaps to seven decimal places, ties to even.
  Repeat the eight-gap and median screen after rounding without the
  extra tight maximum guard.
* W01 fires once at the first arriving click k≥9 that ends a gap of
  at least .100 s. An alarm at k earns one if nClicks−k is 1 or 2 and
  the remaining marked span is at least the deadline. Sum those final
  one or two rounded gaps as integer 0.1 microsecond ticks. All failures,
  terminal alarms and abstentions earn zero. Divide by all eligible rows
  per date and weight nonempty dates equally.
* The rival chooses one click number k≥9 per day before scoring all that
  day's calls, but is allowed to select k using the **answers**. At each
  deadline maximize over 9 through that day's largest nClicks inclusive,
  smallest k on ties. The alarm must reach k to score. This bounds any
  single count per date, even a randomized mixture in expectation, not
  a predictor with call-specific information. No learned parameters.
  Reproduce 115 rows, 63 strict advances, 8 terminal, 3 early and 41
  silent alarms (no forecast) and rates 49.45%, 33.21% within .01
  percentage points at deadline zero. Stop on disagreement.

## Decisions and stress tests

Sweep all deadlines from 0 through the greatest remaining time plus a
tick, evaluating only zero and one tick after each possible success
expires. Print sign intervals with exact endpoints. Report counts and
misses at 100 ms by date, best rival position and individual row
locators. Check 0 and 100 ms and the first loss of strict advantage
by a separate implementation. Repeat after removing each entire
nonempty date. Uncertainty means sensitivity on the fixed table.

Retain the published panel, then repeat on each of the following
cumulative restrictions, refitting the oracle each time:

1. [#2697](../second-view/README.md): remove S01 lines 2494 and 2496
   as second views on 31 March. Also separately keep the opposite two
   copies by removing 2206 and 2208 instead, at this step only.
2. With 2494 and 2496 out, exclude the [known faults](../../tools/known-faults.csv)
   on lines 52, 129, 3514, 110, 471, 556, 1085, 1408, 1671, 1672,
   1685, 2641, 2744, 3219 rather than imputing gaps, and both lines of
   each dialogues pair in [shared-clicks](../../tools/shared-clicks.csv)
   SHA-256 (LF) `6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2`.
   Also exclude any remaining row with a rounded gap <.001 s. Do not
   replace dropped views. This screen uses complete rows, not information
   claimed available by click nine. Report lost rows and dates.

Use `python3 -I experiments/lead-clock/lead.py S01.csv` from the repository
root. Include the exact trigger and deadline ties, terminal, abstaining,
too-early and short-lead controls. Only publish derived counts and
locators. No progress claim from replaying these recordings.
