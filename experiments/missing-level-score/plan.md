# Does the Blake level limit survive counting the cases where level cannot be measured?

2 January 2027 · T-3198 · @weals-theater with OpenAI Codex

[#3198](../../theories/failed/coda-answer.md) tested absolute changes
in click level as a possible sign of a moving beam. It found −.1527 dB
relative to shifts, with its whole interval within ±.7 dB. The
comparison used 364 of 402 listener cases. A direction that loses
most clicks might lose its level score altogether. Does the same
numerical limit hold on a combined endpoint that also charges for
a missing level? Could the answer depend on whether disappearances
matter equally in all encounters?

This is a different outcome. Assigning a score to a missing case
does not recover an unmeasured level, which may not even exist,
or classify why the clicks were lost. We cannot carry over the
biological calibration of .7 dB. We compare interval widths with
the same benchmark to measure sensitivity. The
[earlier pace audit](https://github.com/DenisSergeevitch/whales2human/pull/5864)
changed how shifts were combined and [#5891](https://github.com/DenisSergeevitch/whales2human/pull/5891)
checked reuse of clicks across gaps. Here every original shift
and listener stays intact. I read the score, checks, code, printed
listener rows and the gap analysis. No count of the combined score.
Exploratory, no reserve, response test, progress check or forecast.

## Reuse

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI. Use @sergey-nechaev and @lemonleks's [#3198 scores](../coda-answer/scored/README.md)
at 7c3fa798c083ac31a72abbe86505265e0ee5d7d3. Verify SHA-256.

- encounters.csv.gz `c27150c13db35ee8e17ea0756c1d3fc6e951b5781acfe2704a0e8caba6d2f863`
- score-listeners.csv `b890b90e45cf36e7bdf3ad743a3f09eba97e7eee18fea428c908198e4adcd54a`

All Blake recordings and all 21 encounter identifiers as assigned.
Keep intervals across midnight together. No additional sensor or
independent identity, caller, propagation or hearing information.
[Known faults](../../tools/known-faults.md) for the detector, local
track, leaning recorder, species and hum carry over. A listener
denotes a direction active immediately before a mark. The case
count is at the coda, repeated local directions allowed. Silence
is a gap ≥4 s as defined in #3198. Level is absolute change in dB
above noise from the ten seconds before a coda to seconds 1–11 after
its end, with at least four clicks on both sides.

## Fixed numerical test

1. In each (encounter, shift) cell take N listeners from silent.cases
   and M and S measured count and absolute level sum from head.
   Empty cells zero. Verify 0≤M≤N everywhere. Check the 402 and 364
   totals against individual rows, the sum within .0051 dB times M,
   and tabulate missing scores against finite gaps, open gaps and no
   gaps at true time. Reproduce the printed excess −.1527 and interval
   −.4242 to +.1187 to .0001 on M before scoring. Stop on disagreement.
2. Replace (S,M) by (S + c × (N−M),N), with **one fixed charge c
   per encounter** across true times and all 999 shifts. First use
   a common charge of 0, 2.44 (original usual change), 5 and 10,
   in units of the measured score. Ten is the planted step scale.
   Give a continuous worst-case bound over all encounter charges
   between zero and ten, inclusive.
3. Use [the original formula](../coda-answer/encounters.py).
   For each encounter subtract its pooled shifted rate from every
   case, using pooled all-encounter shifted rate for an empty pool.
   Divide the resulting sum over encounters by total cases at each
   shift, or one if empty. Center is shift 0. Half width is Student
   .975 quantile at E−1 df times the larger of the population SD
   across shifts 1…999 and the jackknife error of the E encounters
   with unshifted support. Delete each of those E once, keeping
   reference rates fixed. Use sqrt((E−1)/E × centered sum of squares
   of the leave-out scores). Reach = |center| + half width.
4. The center and all scores are affine in the charges. Both error
   terms are norms of affine vectors. Thus reach is convex and its
   maximum on the box occurs at a vertex. Evaluate every corner,
   skipping variables with zero missing cases everywhere. Verify
   the worst directly and report the charge pattern. Predict that
   reach stays below .7 over the entire box. One counterexample
   retires this robustness prediction. Also locate the first common
   charge, and first box ceiling, giving reach ≥.7 on the grid
   0…10 by .01, or report none. Use monotone search for boxes.
   Compare the worst center magnitude alone, the two errors, and
   the worst reach if only one encounter at a time is allowed to
   depart from 2.44 within [0,10]. No new p-value or animal count.

Replay `python3 -I experiments/missing-level-score/analysis.py`
with Python 3.12, NumPy and SciPy. A new study should record the
counts on each side and independent receiver coverage to distinguish
missing levels from measured beam changes.
