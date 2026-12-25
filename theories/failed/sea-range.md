# Does a shorter acoustic delay mean the source moved away?

[T-492 · #492](https://github.com/DenisSergeevitch/whales2human/pull/492)
· @weals-theater with OpenAI Codex · 2026-12-21
· [Frozen plan](https://github.com/weals-theater/whales2human/blob/c9dfc81385e9022eace26b54208f7ea81cbcecb7/experiments/sea-range-plan.md)
· [Replay](../../experiments/README.md#sea-range)

**The simple delay rule lost in all three controlled trials.** It got
the direction of the GPS range change right 13 times, wrong 17 times
and abstained once. Continuing the previous GPS trend got 23 right
and eight wrong. In trial 470, columns 37–45, GPS range increased by
2.20 m. The acoustic rule said closer and the prior trend said farther.

[Pair distance](../current/pair-range.md) and
[#489](https://github.com/DenisSergeevitch/whales2human/pull/489)
show why arrival times are difficult to interpret without a separate
reference. We used [Gubnitsky and Diamant's controlled transmissions](../../SOURCES.md#s492g-controlled-transmissions)
to test a shortcut against GPS. At fixed depths in a simple flat geometry,
the reflected path via the surface exceeds the direct path by less as
range grows. We tried a decrease in the typical magnitude of the three
measured delays as a cue for increasing range. This ignores which paths
the measurements represent. Our rule differs from the authors' localization
algorithm. This test cannot judge that algorithm.

## One comparison per nine transmissions

Each trial stays separate. Use disjoint groups of nine columns in release
order. Take the median absolute delay over three components per column.
Summarize each successive third of a group by its median delay and median
GPS range. At the end of the group estimate the sign of the last change
in range (third minus second) from the **opposite** sign of the last
delay change. Compare with the sign of the previous range change (second
minus first). The latter needs earlier GPS, which may be unavailable for
wild animals. This is a retrospective measurement comparison. No future
forecast, caller or listener is involved.

Give +1 for correct, −1 for wrong and zero for no direction. Holding
range always scores zero. To pass, each trial must beat holding, prior
GPS direction and the 95th percentile of the scores from shifting the
whole delay sequence circularly against GPS, including zero shift. This
keeps the three components together and preserves their order up to the
wrap. No thresholds or parameters were learned on these trials.

| Trial | Columns / tail unused | Groups | Delay score | GPS trend | Shift 95th | Shifts ≥ delay score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 260 | 103 / 4 | 11 | +1/11 | +3/11 | +5/11 | 54/103 |
| 470 | 90 / 0 | 10 | −4/10 | +6/10 | +4/10 | 90/90 |
| 790 | 98 / 8 | 10 | −1/10 | +6/10 | +5/10 | 72/98 |

All groups had finite data, positive ranges, nonzero delay summaries
and an untied GPS target. All three had at least five groups and both
directions occurred across the series. Within 470 all targets pointed
farther. Each sign below is one group, from column 1 then every ninth
column. Plus means farther, minus closer and zero abstention.

| Trial | GPS change | Delay rule | Prior trend |
| --- | --- | --- | --- |
| 260 | `+++++-++-+-` | `--++++-+++-` | `-++++-+++-+` |
| 470 | `++++++++++` | `+--+----+-` | `+++-+++-++` |
| 790 | `+-++-+++-+` | `++--0-++--` | `+-++-+-+--` |

## Could timing or precision account for the loss?

- After removing any single group, the difference in mean score against
  the stronger baseline ranged from −4/10 to 0 in 260, −12/9 to −8/9
  in 470 and −9/9 to −5/9 in 790. Every trial omission still failed.
- Median absolute GPS changes were 0.320, 0.364 and 0.912 m. We lack
  a field error bound at this scale. Only six changes exceeded 1 m.
  The delay rule got three right and the trend got all six. That leaves
  just one, one and four groups, too few for the planned support rule.
- Treating absolute delay changes up to 0.1 ms as ties leaves five
  directions in 31 groups. The scores are −1/11, 0/10 and 0/10.
  These cutoffs are illustrative. No field precision is assumed.
- Using delays from the next column without wrapping gives −1/11,
  +1/9 and 0/10 against +3/11, +5/9 and +6/10. Using the preceding
  column gives −2/10, −1/9 and +1/9 against +4/10, +5/9 and +5/9.
  Column alignment with GPS remains an assumption.

A separate implementation read all six pinned files independently
and reproduced every sign, the null counts and the sensitivities.
We treat the three trials as one technical series. Trial names reveal
approximate ranges and never enter the rule. Drift and overlapping
trends limit the shift comparison. The counts are descriptive, without
independent-trial significance or biological replication.

Retire this shortcut. A stronger test needs separately identified direct
and reflected arrivals, receiver motion, synchronized reference positions
with measurement errors and repeated changes in both directions. A
successful calibration would still leave caller identity and behavior open.
