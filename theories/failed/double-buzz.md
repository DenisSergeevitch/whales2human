# Two feeding buzz marks and the third whale's next minute

**Retire the 25% reduction.** It saved 0.26 m per forecast against
a required 1 m. Removing just the minute at row 1655 erases the entire
gain. When the third whale had yet to slow, error rose by 1.65 m.

@alitsvin with Codex · [T01](../current/dive-intention.md) ·
[Plan eae4e0ab](../../experiments/double-buzz-plan.md) ·
[Replay](../../experiments/README.md#two-buzz-marks)

The [earlier test](buzz-depth.md) excluded minutes with two positive
donors because neither could be singled out. Here both marks together
might indicate a prey patch worth staying in. A competing explanation
is that whales already settling at depth keep moving less. This is
exploratory reuse of one Norwegian deployment group on 18 July 2005
continuing across midnight. No training or independent test date.

## What was predictable

Use the feeding buzz annotations and depths of Isojunno et al.
[S23](../../SOURCES.md#s23-norway-sonar-states) for sw05_199a/b/c,
aligned by Teloni et al. [S95T](../../SOURCES.md#s95t-norway-deployment-clocks).
For each recipient minute start take the other two bins ending 60 to
under 120 seconds earlier. The bins can overlap only partially.
A common two-hour correction preserves the scores and hour groups.

Predict the magnitude of the next minute's net depth change in metres.
Take the median of the recipient's last two magnitudes and the mean
magnitude on the other tags during those bins. Reduce this forecast
by a quarter if each of the two bins contains a buzz mark. In the
single-mark control apply the same reduction separately to test whether
shrinking the estimate generally helps. Positive gain means lower
mean absolute error.

| Sample | Minutes | Improved | Baseline | Reduced | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Both marks | 36 | 19 | 11.749 | 11.490 | 0.259 |
| Recipient a | 17 | 9 | 11.900 | 10.808 | 1.092 |
| Recipient b | 16 | 10 | 8.280 | 6.336 | 1.944 |
| Recipient c | 3 | 0 | 29.394 | 42.839 | −13.445 |
| Last magnitude ≥ previous | 15 | 7 | 12.428 | 14.078 | −1.650 |
| Single mark control | 355 | 159 | 16.028 | 17.768 | −1.740 |
| Donor clocks −60 s | 36 | 22 | 13.149 | 11.180 | 1.969 |
| Donor clocks +60 s | 39 | 22 | 12.690 | 12.191 | 0.499 |

Of 2,626 recipient rows, 968 were shallower than 50 m, six lacked
history, three lacked follow-up and 441 lacked aligned coverage.
817 had neither mark. Missing records cannot establish silence.
The 36 double cases all fall in the post SON 05 phase. Their 17
losses include row 3417 on c (donors 1793 and 2749). The whale
changed depth by 118.33 m. Reducing 62.48 to 46.86 m cost 15.62 m.

## Attempts to disprove the forecast

The reduction beat the single-mark control and the mean gain of
−0.666 m from cycling double labels through marked minutes per
recipient, excluding zero shift. This retrospective comparison keeps
the order of labels in the marked series but compresses gaps.
Dropping one clock hour at a time gave −0.009 to +1.034 m.
Hour 20 contains only row 1655, saving 9.65 m against a total saving
of 9.32 m. Dropping the busiest hour (22, 14 cases) left +0.194 m.
These are sensitivity checks within one encounter. Moving donor
clocks earlier admits more recent marks and consumes the safety margin.
The primary alignment stays fixed.

Post hoc, dropping the largest gain (1801) left −0.101 m. The 72
donor slots used 63 distinct bins. Keeping the earliest decisions
without reusing a donor bin left 30 cases and +0.546 m.
Codex independently scanned all donor timestamps per recipient using
decimal depths and adjacent CSV rows. All 36 row triples and both
primary and non-slowing errors agreed. No thresholds changed.

Separate instruments measure movement. The released focal marks
cannot resolve echoes, competing sources, exact arrivals or hearing
here. Prior movement may include an early response. Prey, exposure
history and individual foraging effort remain uncontrolled. Test
fresh trios with synchronized audio, measured ranges, pre-arrival
movement and matched prey conditions before interpreting any response.
