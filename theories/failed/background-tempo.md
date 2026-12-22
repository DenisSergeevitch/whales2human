# The older voices did not improve the next tempo forecast

[T02](../current/shared-rhythm.md) · @vezmenov · [PR #277](https://github.com/DenisSergeevitch/whales2human/pull/277)
· [Plan](../../experiments/background-tempo-plan.md) ·
[Replay](../../experiments/README.md#background-tempo)

A coda is a short series of clicks. Given its first click, can we
predict the average gap between clicks in this series? The most
recent coda by a different voice helped a fitted model on three
later dates. Adding the earlier tempos of other voices hurt on all
three. Simply repeating the tag wearer's last tempo had the lowest
average error in both sets. **Retire the older-mean update.**

## Why separate the histories

[@yesetsissenov in #269](https://github.com/DenisSergeevitch/whales2human/pull/269)
found a much smaller improvement after including the recent mean
tempo. That mean also included the recipient. I reproduced both
numbers independently from Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues).
Following the [original comparison](https://github.com/DenisSergeevitch/whales2human/blob/36a496e56ee5e73e800b39383dcf37a2aa4f200a/experiments/tempo-following-plan.md),
the latest cue saved .0074877 in squared log seconds, positive on all
seven dates. With the combined mean it saved .0000713 on 1,017
pairs. The original 1,018 pairs predict 897 distinct target rows.
789 occur once, 97 twice, nine three times and two four times. That
is a valid question per cue but a different weighting per reply.

The new test changes the sample, timing, recipient and history
together. It cannot attribute a score difference to duplicate
targets alone. Unlike [#34](https://github.com/DenisSergeevitch/whales2human/pull/34),
[#177](https://github.com/DenisSergeevitch/whales2human/pull/177),
[#214](https://github.com/DenisSergeevitch/whales2human/pull/214),
[#219](https://github.com/DenisSergeevitch/whales2human/pull/219),
[#271](https://github.com/DenisSergeevitch/whales2human/pull/271),
[the duration forecast](duration-before-entry.md) and
[the duet test](https://github.com/DenisSergeevitch/whales2human/pull/272),
the extra input is the mean within-coda tempo of earlier nonfocal
calls, leaving out the latest one. A positive result could reflect
a shared local repertoire.

## One prediction per wearer start

B is marked as the wearer. A pools all nonfocal voices. Use the
log of the mean interval in seconds, with at least three clicks
and every interval in (0, 1] seconds. Take the annotated B start
as given, including its eventual eligibility. Use only series
that started in the preceding 30 seconds and finished at least
half a second before it. Require two from each side. In onset
order stop looking back at a blocked or invalid row. Block both
potential wearer credits across tags as in [#108](../../experiments/early_entry.py)
and starts within 2 ms of another row's click. These retrospective
checks and annotated endpoints preclude a live detection claim.

- **Repeat** uses B's last tempo.
- **Own** knows B's last, mean and spread of log tempos, last
  log click count, counts of A and B calls and log times since
  their last onsets. It knows A's presence and timing.
- **Latest** adds the last A log tempo to Own. **Older** instead
  adds the mean A log tempo before the last A. **Background**
  adds both. All four regressions standardize on training rows
  and penalize slopes with ridge 1.

Use [S01](../../SOURCES.md#s01-dominica-dialogues) with 119b and
090b replacing 119a and 090a, one tag per development date.
Leave out each whole date. No launch test dates reused for scoring.
Fit once across those seven dates for Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) sw103a and
Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings).
Keep each May excerpt separate for histories and the whole date
together for scoring. Omit eight sheets with missing roles and
two disputed ones (sw140b_27 and sw143a_8), 359 rows in all.
The ten dates are familiar. This is exploratory.

| Dates | Recordings | Rows | Blocked rows | Wearer starts | Blocked targets | Too little history | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial | 101 | 2,453 | 100 | 860 | 67 | 306 | 487 |
| Later | 31 | 533 | 3 | 275 | 0 | 142 | 133 |

Of the 132 included recordings, 59 supply a forecast. Loss is mean
squared error in log seconds, averaged first within date. Positive
savings favor Background. The last column is its slope on the
older mean, in original log units.

| Date | Cases | Repeat | Own | Latest | Background | Saving vs Latest | Slope |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 24 | .14070 | .13168 | .13420 | .13398 | +.000221 | −.01599 |
| 2014-04-24 | 13 | .00161 | .00198 | .00186 | .00192 | −.000067 | −.01596 |
| 2014-04-29 | 9 | .00104 | .00253 | .00350 | .00319 | +.000307 | −.01335 |
| 2015-03-02 | 272 | .06507 | .06987 | .07065 | .07053 | +.000114 | −.00639 |
| 2015-03-19 | 34 | .01059 | .01030 | .00999 | .01007 | −.000078 | −.01685 |
| 2015-03-26 | 125 | .01571 | .01808 | .01787 | .01794 | −.000073 | −.01980 |
| 2015-03-31 | 10 | .00242 | .00408 | .00350 | .00292 | +.000583 | −.00866 |
| Initial mean | 487 | .033879 | .034076 | .034509 | .034365 | +.000144 | |
| 2016-04-12 | 17 | .02068 | .02303 | .02198 | .02233 | −.000343 | −.01538 |
| 2018-05-20 | 77 | .03514 | .03089 | .03027 | .03033 | −.000054 | −.01538 |
| 2018-05-23 | 39 | .02705 | .03436 | .03374 | .03412 | −.000382 | −.01538 |
| Later mean | 133 | .027622 | .029424 | .028665 | .028925 | −.000260 | |

Older alone gave .034301 and .029251. Six initial dates and all
three later dates reached ten cases. Background needed a positive
slope and .002 savings over both Latest and Own in each set, robust
to date omission and displacement. It failed. Even the apparent
benefit of Latest over Own on the later dates reverses on average
in development. A negative partial slope here cannot establish
that one whale responds by doing the opposite.

## Can the small improvement survive?

- Deleting one test file at a time at fixed fits gives savings
  over Latest of +.000071 to +.000158 initially and −.000319
  to −.000196 later. Leaving out one date gives +.000071 to
  +.000181 initially and −.000363 to −.000199 later. Refitting
  development after removing March 2 gives **−.000403**.
- Rotate only the older input within recording, retaining model
  and outcome. On 483 initial cases Background, replacing the
  input with its whole-file mean and averaging all nonzero shifts
  give .034388, .034474 and .034516. On 130 later cases the
  order reverses at the top, .029942, .029874 and .029900.
  The latter two controls see future values. Closely spaced
  histories overlap, so these are challenges, not independent draws.
- For one local role across A histories the savings over Latest
  were +.000141 (377) and −.000196 (129). Unchanged B click
  count gave +.000182 (393) and −.000208 (92), changed count
  +.000167 (94) and −.000886 (41). These splits use the outcome.
- The [#108 waveform screen](../../experiments/early_entry.py)
  compares the first two pulses of the most recent **older** A
  and the target. Require within-series similarity ≥.65 and
  across-series similarity <.55. Of 116 May forecasts, two weak,
  99 uncertain, 15 passed. On May 20 Background won 8/9 and
  saved .001405, versus 2/6 and −.001289 on May 23, all six in
  a single file. Even here Own beat Background on both dates.
- After seeing those scores, remove passes with any shared mark
  within 2 ms or overlapping focal attribution in a used row.
  May 20 drops to 5/6 and +.000886, May 23 unchanged. Equal-date
  saving flips from +.000058 to −.000202. In particular
  sw140b_Coda_25 row 52, the strongest favorable pass, overlaps
  another apparent wearer series, as seen in #272.

Two passes survive that last screen in sw143a_Coda_7 with opposite
results. At row 26 the last wearer gap average was 341 ms. Latest
predicted 315 and Background 311, closer to the observed 289.
At row 30, Latest predicted 301 and Background 315 against 291.
All row numbers count the header.

## What this leaves open

The observer can anticipate a great deal from the last wearer coda.
The models here have no direct measurements of vocal identity, range,
audibility or shared activity. A half-second buffer at the recorder
does not order arrivals at a distant whale. Even a waveform pass
cannot eliminate echoes or show who heard whom. Next try synchronized
individual tracks where B's previous tempo differs from both recent
A tempos, before knowing B's next click count.

OpenAI Codex designed and implemented this test. A separate forward
scan using decimal rounding and a cleared history on every block
recovered all 620 target keys and both ordered history lists.
Solving the penalized normal equations with a separate intercept
matched every forecast within 1e−10. A clean-environment replay
also reproduced the full output. No original data are included.
