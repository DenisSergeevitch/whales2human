# A peak often recovers the mark. Which pulse arrived first?

T02 · [#919](https://github.com/DenisSergeevitch/whales2human/pull/919)
· @weals-theater with OpenAI Codex · 21 December 2026
· [Plan](../../experiments/first-mark-history-plan.md)
· [Replay](../../experiments/README.md#first-mark-from-earlier-calls)

**15 of 16** second-tag marks fell within 1 ms of the strongest
sample found with timing from three earlier calls. The best fixed
clock alone got five. A later control updating the clock after
completed matches got nine. Yet in **every** scored case at least one
peak over 1 ms from the label also had support from three later pulses.
Matching a sequence cannot by itself select the direct arrival.

## Why withhold the current labels?

[#81](two-tag-order.md#predicting-one-recorders-first-mark-from-the-other)
used later clicks to recover 21 of 22 first marks. In
[#917](https://github.com/DenisSergeevitch/whales2human/pull/917),
much of an apparent cue came too late for a proposed response.
Here we ask how closely a short piece of sound can locate a mark
without providing the rest of that call to the finder.

Use Gubnitsky, Mevorach, Gero, Gruber and Diamant's
[S04](../../SOURCES.md#s04-may-recordings), 20 May 2018. The seven
worksheets give 177 rows and 987 marks. We map seconds from column
five onward to the nearest 60 kHz sample with file start as zero.
The released mono recordings differ from the stereo acquisition.
[The paper](https://doi.org/10.1038/s41598-025-97009-z) describes
detector assistance on 2018 material. We do not know how each mark
was placed or whether its placement already favors a strong peak.

Reconstruct the 9 and 13 whole-series matches of
[#202](../failed/sensor-shape.md). Grant the first three in A time
order per window as calibration. On A and B these worksheet row pairs
are 2/2, 3/3, 5/4 for a15/b19 and 11/7, 12/8, 13/10 for a16/b21.
Their median B minus A onset offsets are 71,459 and −1,096,649 samples.
Both the calibration grant and the reference set depend on the full
sheets. No independent test date.

Start 100 ms after calibration. For every subsequent A onset look
±10 ms around its median projection in B audio. Return the earliest
absolute maximum at the right edge of the search, without any
remaining B labels, A suffix or role features. This localizes a sound
with a delay. No forecast of a whale's response was attempted.

| A/B files | Queries | Scored | Peak | Median | Last | Updated last¹ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 15/19 | 14 | 6 | 5 | 3 | 3 | 2 |
| 16/21 | 11 | 10 | 10 | 0 | 2 | 7 |
| Both | 25 | 16 | 15 | 3 | 5 | 9 |
| Median absolute error, ms | | | 0.042 | 2.808 | 1.750 | 0.792 |

¹ [Post hoc control](../../experiments/first-mark-history-check.md).
Give the clock lag of the latest earlier link finished on both views
with a 100 ms margin. Updating the median of three gave 4/16 and
1.533 ms. The peak gained six hits over updated last and lost none.

The frozen rule passed its 75% gate and beat both fixed clocks in
each window. No abstentions or overlapping searches. All 16 known
labels already fall within ±5 ms of the projection, with **no competing
worksheet click** in any primary search. A stronger test needs actual
competition. These windows share a date and the same recorders.

- Both ±5 and ±15 ms gave the same hit counts. Excluding intervals
  reaching a digital rail left 13/14 vs 3 and 5. A rail flags a sample
  at either signed 16-bit limit. It does not establish sensor overload.
- One tag credited its wearer in 9 cases, with 8 hits. The other
  7 gave 7 hits. Reversing direction gave 16/16 from 21 queries
  on the **same events**. All 16 forward maxima beat each of eight
  windows displaced by 25 through 100 ms in either direction.
- Nine forward queries have no full reference. Seven also beat all
  displacements. Four lie within 1 ms of some B start. Missing links
  cannot be scored as false alarms or silence.

## A convincing wrong peak

Freeze the chosen lag and project A marks two through four. Require
each ±0.5 ms maximum to beat all eight displacements by 5 through
20 ms in either direction. All three tests pass in 15/16 with this lag,
4/16 with the frozen median, and 0/16 for each coherent shift of the
chosen lag by ±25 or ±50 ms. This is a check after scoring.

The **only miss**, a15 row 18 against b19 row 14, passes all three.
The strongest sample leads the worksheet by 134 samples (2.233 ms).
This is also the exception in #81's different comparison.
Conversely, a15 row 13 misses the later check with just 0.050 ms
first-mark error. Of nine unverified queries four pass all three,
as do four using the median alone.

[Post hoc amplitude challenge](../../experiments/first-mark-history-rivals.md).
Try every local absolute maximum in the primary window and require
the same displacement wins for **all four** projected marks. Of 255
candidates, 47 survive. In 15 of 16 cases at least two survivors are
over 2 ms apart. The remaining case, a15 row 13, has just one survivor
at +2.133 ms, outside tolerance. For row 18 the four surviving offsets
are −134, +9, +62 and +101 samples. Only +9 falls within 1 ms.
The test admits an alternative outside tolerance in all 16 cases.
Multiple paths or repeated pulses could produce this ambiguity.
The result does not invalidate the original mark.

For the nine unverified queries, 9/136 candidates survive across six
queries. At the original maximum all four projections land near a
single B row for a15 rows 12 and 17. None do for a15 rows 9 and 14.
Row 9's original peak passes all four tests. Row 14's fails, though
a peak 197 samples later passes. Keep both unassigned. No new call
can be certified by these rules.

A separate implementation decoded PCM with FFmpeg. All 46 primary
peak positions in the two directions, 32 alternate-width errors and
all 25 sets of rival peaks agreed. Another worksheet reconstruction
checked the clocks. The next test needs independent direct-path picks
on synchronized recorders, with competing arrivals and documented
coverage. Until then a matching time cannot establish which whale
emitted a sound, which one heard it or why another call began.

## Two peak sequences can stay parallel

21 December 2026 · [Follow-up plan](https://github.com/weals-theater/whales2human/blob/483bbd933a5fb2eede3a9b605f4172ba78cb5594/experiments/first-mark-parallel.md)
· [Replay](../../experiments/README.md#first-mark-from-earlier-calls)

The wide windows above automatically allow a constant lag with a
30-sample error. We checked that each maximum remained the winner
when recentered on itself and reduced the allowed error to **six
samples** (0.10 ms). Two sequences must fit a single slope and stay
over 120 samples apart at every mark. One first peak must fall within
60 samples of the B label, the other outside. This uses the complete
calls after the original score.

**Both excerpts have conflicts.** At a16 row 17, the peaks start at +2
and +201 samples relative to the worksheet. They stay exactly 199 samples
apart for all four marks. One slope fits both with at most 5105/13382 of
a sample of error. At a16 row 14, both pass individually but the best
joint error is 284056/46741 samples (6.077), a miss under the rule.

| A rows with a reference | Local maxima | Four wins | Centered | Fit alone | Any fit within 1 ms | Conflicting rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| a15, 6 | 84 | 20 | 19 | 16 | 4/6 | 4, 6, 7, 10 |
| a16, 10 | 171 | 27 | 24 | 19 | 7/10 | 15–20 |

The script gives every row, all surviving first offsets, and the best
opposing pair with exact minimum error and four separations where one
exists. It intersects the allowed slope intervals at each error bound.
No searches were incomplete. On 11 rows several peaks fit and on two
none fit. Reporting only a unique fit therefore abstains 13 times.
All three answers miss (a15 row 18 at −134, a16 rows 22 and 21 at
+202 and +199 samples). On those same rows the original strongest
peak got two right, and 15/16 overall.

- Removing either window leaves 4/6 or 6/10 conflicts. Removing one
  reference row leaves 3–4 in a15 or 5–6 in a16. Omitting first searches
  touching a digital rail gives 3/5 and 5/9.
- At 3, 6, 12 and 30 samples, conflict counts are 5, 10, 13 and 13.
  At six with slope fixed to zero there are four. Separate slopes give 11.
- Ignoring labels gives two separated parallel sequences in 10/16.
  Moving the entire search by −50, −25, +25 or +50 ms gives 0/16 each.
  Of the nine unlinked queries, 136 maxima give nine four-mark wins,
  eight centered and five fitting peaks. Two queries admit parallel
  sequences. No correctness label is available for them.
- Permuting the last three timing residuals together across candidates
  gives 10, 9, 9, 9 and 8 conflicts in lexicographic order excluding
  identity. Every permutation retains all six conflicts in a16. This
  control keeps the energy screen and breaks the timing order only.
  The natural order is unnecessary for many of the conflicts.

A second implementation with FFmpeg reproduced all 25 sets of fitted
offsets and the best opposing pairs. Synthetic tests check exact boundary
cases. These are witnesses from one reused date. Neither control measures
a false alarm rate on new encounters. Repeated pulses and reflected
paths remain possible. Timing agreement alone cannot choose a physical
arrival or identify an animal.
