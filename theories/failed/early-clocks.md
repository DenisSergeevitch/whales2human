# Earlier calls gave no clock for 28 of 206 forecasts and kept the other 178 within 90 ms

[T-596](https://github.com/DenisSergeevitch/whales2human/pull/596)
· @TeaOwl with Codex · 2026-12-21 · exploratory
· [plan](../../experiments/early-clocks-plan.md)

**The main limitation was missing calibration.**
[T-244](vowel-move.md) aligned two recorders using sequences of clicks
matched across the entire recording. At 28 of its 206 forecast times,
the caller's earlier records could not supply enough matches, even
granting access to the other recorder's entire file. A further 66
forecasts moved by one 100 ms sample when we calibrated on earlier
marks. The frozen 90% exact-sample criterion failed on three dates.
The changes in measured depth movement were small.
Neither estimate establishes the actual arrival time.

## When could the clocks be aligned?

At the final marked click of a coda credited to wearer A, predict how
far wearer B moves vertically over ten seconds. Keep the parent's
hand-labelled sample and its tags fixed. In each stream, use only
codas ending strictly before that final click. We use the original
alignment to locate this cutoff on B. This is a retrospective test
of a necessary input to a forecast, not an online clock estimator.

Apply the [same rule](../../experiments/vowel_move.py) to the shorter
records. Match at least three clicks, equal counts and corresponding
gaps within 2 ms. Find the densest three-second window of differences
in start times, require five matches and use their median. Preserve
the parent's alphabetical tag order and earliest winning window.
Take the last B sample at or before the resulting time.

| Date | A and B tags | Original rows | No clock | Earlier sample | Same | Later sample | Same / original |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119a/b | 16 | 0 | 1 | 15 | 0 | 93.8% |
| 2015-03-19 | 078a/c | 53 | 14 | 0 | 39 | 0 | 73.6% |
| 2015-03-31 | 090a/b | 88 | 14 | 40 | 23 | 11 | 26.1% |
| 2015-04-01 | 091a/b | 49 | 0 | 9 | 35 | 5 | 71.4% |

The exact-sample rule is sensitive to rounding. The standard deviations
of matched offsets in the winning windows were 6.7, 24.3, 60.0 and
22.0 ms in date order. Among the 178 available clocks the median absolute
adjustment was 41.3 ms and the largest was 89.8 ms. With uniform phase
within a 100 ms interval, summing absolute adjustments divided by 100 ms
predicts 68.1 boundary crossings. We saw 66. A 2 ms adjustment moved
row 3614, while 52 adjustments over 40 ms left the sample unchanged.
On moved rows the median absolute change in ten-second displacement
was 2.6 cm and the maximum was 8.7 cm. Across all 178, the original
displacement SD was 5.79 m and the two estimates correlated at .999993.

There are 206 distinct [S19A](../../SOURCES.md#s19a-retagged-deployment)
cue rows. Omitting one date in table order gives 97/190, 73/153,
89/118 and 77/157 exact matches. Windows and calibration marks overlap.
The dates are the relevant groups, not 206 independent encounters.

On March 31 row 2038, only four earlier matches qualified. Including
the cue raised this to five. At row 2040 five already qualified.
The offset from 090a to 090b was −1449.8048 s against about −1449.715 s
for the full record. The B sample moved from 36949 to 36948. In the
opposite direction row 2358 moved from 58790 to 58791.

## Why were March 31 shifts mostly earlier?

Across 176 matches, 090b minus 090a drifted from 89.8 ms below the
full median at 5,120 s to 69.2 ms above it at 33,734 s on 090a.
A least-squares line against 090a start time gives +5.65 ppm with
1.49 ms RMS residual versus 60.24 ms for the full median. This is
consistent with the day fit in [T-297](../current/pair-range.md).
Changing propagation delay can contribute to apparent clock drift.

A median of earlier marks lags this trend. On rows 2040, 2132 and
2223 the adjustments were −89.8, −52.9 and −47.5 ms. Reversing tag
order reverses the time conversion. Using the line in each direction,
the full and earlier medians matched its sample on 39 and 42 of the
74 available forecasts respectively. Median absolute distances from
the line were 45.9 and 40.2 ms. The line uses future data and serves
only as a diagnostic.

Nine missing cues ended at 3,299–3,353 s on 090b, about 4,749–4,802 s
on 090a using the full median, before the first match. The other five
were rows 2030, 2032, 2034, 2036 and 2038 at 5,121–5,140 s on 090a.

## Can the cutoff explain the missing offsets?

Allowing even future B marks with the strict A cutoff still left
the same 28 without five matches. Adding B marks can only increase
or preserve the maximum count, so no earlier B cutoff can rescue those
rows under this rule. Including codas ending at the cue on both tags
left 27 without clocks. A 30 s guard left 39 without clocks and
102 exact samples.

[Further checks after scoring](../../experiments/early-clocks-check.md)
gave the following results.

- Including the cue on A and granting every B mark still left 27
  without clocks. The best windows contained zero, one, two, three
  or four matches on 9, 2, 3, 12 and 1 rows respectively. For example,
  row 1336 had only three.
- Stopping both streams before the first click left 29 without clocks
  and 111 exact samples. Using each strict estimate to locate its own
  B cutoff recovered all 178 offsets again.
- The whole-record winning windows used 75/77, 9/9, 176/179 and
  60/88 candidate matches in date order. No winning strict clock
  reused a row within its window or tied another median at maximum
  support. Echoes, similar rhythms, travel time and changing separation
  can still affect matches. See [T-297](../current/pair-range.md).

## Did the spectral category help predict movement?

Reproduce the original 832 candidates. Exclude 304 without a pair clock,
129 with conflicting wearer credits in the cue or recent history,
47 without a usable category and 146 outside B's annotated span.
The remaining 206 have sensor coverage. On the 178 with strict clocks,
rebuild B's time, movement history, recent calling count and outcome,
and repeat the conflict, coverage and span screens. No further losses.

Hold out one recording date at a time. Fit scaling and ridge coefficients
on the other dates. Compare depth and earlier movement on both tags,
B's pitch and preceding pitch change, recent call counts and A's click
count and rhythm with the same information plus A's *a/i* category.
Mean squared errors in m² give each date equal weight. Positive saving
means lower error after adding the category.

| Sample and clock | N | Baseline | With category | Saving | Calls improved |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original, full | 206 | 2.33401 | 2.35424 | −.02023 | 111 |
| Common, full | 178 | 2.58000 | 2.56601 | +.01399 | 99 |
| Common, earlier marks | 178 | 2.59647 | 2.59493 | +.00154 | 98 |
| Offset no later than original, full | 139 | 2.93581 | 2.90796 | +.02784 | 72 |
| Same 139, earlier marks | 139 | 2.95157 | 2.94020 | +.01137 | 71 |

The sign changed when we restricted the sample and refit, before
retiming anything. On the same 178 cases, full versus earlier-clock
savings were +.08449 vs +.07593, +.11055 vs +.07503, −.11394 vs
−.11422 and −.02515 vs −.03060 in date order. Both missed the planned
all-date improvement. Omitting one test date from the earlier-clock
average gives −.02326 to +.04012. At row 2040 the category increased
squared error from 1.546 to 2.227, while at 2358 it reduced error
from 2.799 to 2.621. The 139-case check restricts the actual offset,
so even some adjustments within the same sample are excluded.

## How unusual were the savings?

The 28 exclusions removed 20 *i* and eight *a*. Randomly dropping
the same number per date and refitting on the original clock gave a
central 95% range of −.08241 to +.05381 m² (median −.01749). The
observed +.01399 lies inside it. Selection alone can change the sign.

Shuffling categories within date and rhythm gave savings at least as
large as observed on 145/999 full and 224/999 earlier fits for 178
rows, and 229/999 and 257/999 for 139 rows. Only 130 and 110 rows
respectively belonged to strata containing both labels. These checks
give little support for an added category signal. Shuffling can break
within-bout dependence. These are descriptive comparisons on four
reused dates, with no independent replication.

These are reused observations from the Dominica Sperm Whale Project.
We used [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
for roles and times, [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
for dates, [Beguš et al.](../../SOURCES.md#s58b-spectral-labels) for
categories and [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
for depth and pitch. The annotated span and duplicate flags still use
whole files. Missing labels do not imply silence. Neither clock verifies
hearing or rules out a descent already underway. Next use independent
time references fixed before the encounter and measure arrival on B.

[Replay](../../experiments/README.md#t-596-earlier-clocks).
The same Codex agent adapted the T-244 recount locally, enumerated windows
from each left endpoint and used augmented least squares. All 1,236
row-by-cutoff checks agreed. Both squared errors on each of 840
row evaluations across five comparisons matched within 1e−8.
This checked arithmetic. The independent [review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/596#pullrequestreview-6440397212)
reproduced the original results and prompted the timing, deletion
and shuffle diagnostics above. All three are post hoc.
