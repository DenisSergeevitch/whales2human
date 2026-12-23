# T-957 · Two pulse measurements barely distinguished adjacent marks

If we hide which of two marked clicks has the larger Phase estimate,
can two other measurements put them back in order? **They scored
51.74% against 50.53% from interpolating the neighboring Phase values.**
The gain missed the planned five percentage points. This retires a
specific expectation about the size of the advantage.

[Plan](../../experiments/pulse-pairs-plan.md) · [Replay](../../experiments/README.md#assigning-two-pulse-estimates)
· [Mevorach et al., S120](../../SOURCES.md#s120-dominica-pulse-intervals).
Exploratory. The plan was frozen locally before scoring, then mirrored
as the first PR commit. [#632](https://github.com/DenisSergeevitch/whales2human/pull/632)
asks about the next jump, [#924](https://github.com/DenisSergeevitch/whales2human/pull/924)
about the spread of estimates. Here the target is the direction of a
difference between two supplied values. Both are estimates of spacing
inside a click. The times between clicks only establish order.

## Equal-date comparison

Within each six-mark block hide the assignment of Phase on marks 3 and 4.
Give the larger value to the mark with the larger sum of Cepstrum and
Autocorrelation. To interpolate, use the direction from Phase on mark 2
to Phase on mark 5. A positive slope puts the larger value on mark 4.
For displacement controls apply the sum rule on 1 and 2 or on 5 and 6.
Award half credit for a tie. No parameters fitted. The interpolation
and later control see the future by design.

| Accuracy, % | Earlier, 29 dates | Later, 22 dates |
|---|---:|---:|
| Chance | 50.00 | 50.00 |
| Interpolation | 51.94 | 50.53 |
| Sum on preceding pair | 52.05 | 49.94 |
| Sum on following pair | 49.80 | 49.61 |
| Sum on same pair | 54.07 | 51.74 |
| Cepstrum alone | 52.78 | 51.79 |
| Autocorrelation alone | 53.75 | 51.59 |

Of 73 workbook dates, the first 48 were assigned to the earlier group,
the remaining 25 starting 28 February 2023 to the later group. Use
systematic recordings only. From 126,599 rows remove 25,190 from the
other protocol and 5,315 whose trimmed file name occurs in multiple
groups. No retained file name crosses the split. Disjoint blocks in
117 earlier and 85 later files leave 265 and 207 unused tail marks.
None of the complete blocks lost marks to invalid values or tied times.
Exclude 429 and 441 equal Phase targets. That leaves 7,795 and 7,272
pairs in 116 and 85 contributing files.

The later sum had 3,787 correct orders, 45 ties and 3,440 misses.
Weighting dates equally gave +1.21 points over the best of the first
four controls. A paired date bootstrap, reselecting the strongest
control in each of 10,000 draws, gave a 95% interval from −0.94 to
+2.54 points. Dropping one date gave +0.84 to +1.63 points and
dropping one sheet +0.54 to +2.04 points. Even with all equal targets
at half credit the gain was 1.15 points.

On 3,400 later pairs where the sum and interpolation made strictly
opposite choices the sum won 51.18%. On sheet A, 1 March 2023, rows
10019 and 10022, interpolation was right and the sum was wrong. This
happened 1,631 times. An independent integer calculation reproduced
the counts and date scores.

## What if the two measurements agree?

This additional check followed the primary result. Require both
auxiliary differences to be nonzero and have the same sign. Among
3,698 such later pairs the sum scored 52.83%, at most a 2.57 point
gain over the strongest control (50.26%). Among 3,048 opposite signs
the sum scored 49.67%. With at least one auxiliary tie, 526 cases,
it scored 55.91% against 50.97%. The latter subset had only 50.63%
on the earlier dates. A separate numerical check rounding all estimates
to nine decimal places in milliseconds gave 51.7448% overall on the
later dates. Neither check changes the primary decision.

Clustering by date does not separate repeated animals. Common signal
processing or shared measurement error can make the algorithms agree.
Nothing here validates a pulse spacing, identifies a caller or shows
what a listener heard. An independent waveform reading blinded to all
three values could test whether correct assignments are more accurate.
