# Does ship-noise context favour the most recent rhythm over the one before it?

@rtalyutin with OpenAI Codex · [T02](../theories/current/shared-rhythm.md) · exploratory

[Our earlier test](../theories/failed/slower-restatement.md) looked for
a slower return after a brief interjection. Here we ask whether, in
recordings labelled for shipping noise, one focal track repeats the
**immediately preceding pattern** more selectively. If one pattern
dominates a noisy stretch, almost any pair could look like a repeat.
We compare both predecessors against exactly the same return.

Related tests address [intervening starts](https://github.com/DenisSergeevitch/whales2human/pull/637),
[noise-conditioned opening weights](https://github.com/DenisSergeevitch/whales2human/pull/585),
[label persistence](https://github.com/DenisSergeevitch/whales2human/pull/930)
and [depth confounding](https://github.com/DenisSergeevitch/whales2human/pull/345).
This is a new contrast on previously analysed encounters. We have seen
published results, the header, row counts, tag and label coverage and
the historical #302 outcomes. No new scores seen. No model selection.

## Sampling and timing

Use only the original [S82R workbook](../SOURCES.md#s82r-recording-identifiers),
SHA-256 eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29,
sheet allcodas. The field records overlap S01, S06 and S19A. Never count
another annotation or simultaneous view as an independent event.

| Group | Dates and single primary tags |
| --- | --- |
| Development | 2014-04-16 sw106a, 04-24 sw114b, 04-29 sw119a, 2015-03-02 sw061b, 03-19 sw078a, 03-26 sw085a, 03-31 sw090a |
| Separate replay | 2016-04-12 sw103a only, used before in #302 |
| Out | Six spent S01 dates, older data, unknown dates. Other views of included dates only screen duplicate credits. |

1. Keep rows with Focal 0 or 1. Within each date, Tag, REC and Bout
   order by TsTo then worksheet line. Do not join across groups. Within
   each group take every three consecutive Focal=1 rows P, A, C. Keep
   invalid rows in the ordering. Convert starts and individual ICI values
   to nearest microsecond. Sum the first nClicks minus one intervals.
2. Require three or more clicks per focal row, each interval 15–600 ms.
   Exclude tied focal starts, any focal pattern also assigned focal
   on another tag that day (equal count, every interval within 2 ms),
   and rows ending at or after 30 s before the release flags in
   [dive.py](dive.py). Flags are unavailable for sw090a and sw103a.
   Require both end-to-next-start pauses in [0.1,10] s. Require A's
   URN in {0,1}. Do not use C's noise class for selection or scoring.
3. At the first click of C, compare a prediction of its rhythm from A
   with the prediction from P. This conditions on a recorded return.
   C's count, interval quality, duplicate and release guards are
   retrospective outcome checks. Report their attrition by A class.
   The URN label for A uses a window including later audio (Diamant
   et al., §2.1.3). It defines retrospective strata only, never a
   real-time feature or evidence that a click was masked.
4. A match means equal count and all corresponding gaps as fractions of
   their series durations within a factor of 1.15 as in #302. Overall
   duration is free. Per trial score = match(A,C) minus match(P,C),
   in {-1,0,1}. Ties stay in. The competing explanation includes
   repertoire, normal temporal persistence, diving, unequal spacing
   and different visibility of other marks.

## Decision and challenges

For each development date with both classes take the mean score at
URN=1 minus that at URN=0. Average the differences equally by date and
report in percentage points. Show both match rates separately, pooled
rates, the leave-one-date-out range and inclusive one-sided exact
sign-flip tail over whole dates as a descriptive symmetry check.

The prediction is at least +5 points (one extra net match per 20
returns) and positive after omitting any date. Require at least four
mixed dates and 30 trials per arm across them. Below this support
report insufficient coverage. With support, missing either effect
criterion retires the prediction here. This does not rule out smaller
effects or other mechanisms. No inference from counts alone.

- Report the raw adjacent difference alongside the two-step difference.
  Recompute the contrast using only triples disjoint in focal rows,
  greedily earliest C first, and separately with both onset spacings
  within a factor of 1.5. Exclude dates without release flags separately.
- To hold local conditions closer, contrast within each Tag/REC/Bout
  containing both labels, averaging groups within dates, then dates.
  Also rotate A labels forward one trial within each date in time order
  (last to first), preserving outcomes. Count labels changed.
- Secondary only. Within each noise class compare trials with vs
  without an annotated nonfocal start strictly between the last A
  click and C onset. Report their counts and scores and the change in
  the primary contrast, with-minus-without, on dates with all four
  cells. Check sensitivity to a 100 ms margin at each boundary.
  Absence of a mark is not silence. Starts are recorder times only.
- An apparent pass stays inconclusive unless disjoint, spacing, release
  and local comparisons are positive on at least two mixed dates each,
  beats rotation, and the separate replay has a positive difference.
  No tuning on that date. No study of playback or individual intent.

Only elapsed times within a recorder enter. No calibrated propagation,
attachment confirmation, independent source localization, continuous
coverage or movement controls are available from the used columns.
No claim of a listener response. Use a second implementation to check
source lines, flags and decisive contrasts. Report every miss with
`python3 -I experiments/noise_repeats.py Results.xlsx --cases`
(Python 3.11+, openpyxl). Keep the workbook outside the repository.
