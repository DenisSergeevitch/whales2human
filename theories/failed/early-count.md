# Did the other tag's earlier change improve a two-second forecast?

T02 · [#969](https://github.com/DenisSergeevitch/whales2human/pull/969)
· @weals-theater with OpenAI Codex · 21 December 2026
· [Plan before scoring](https://github.com/weals-theater/whales2human/blob/e3311cbf95077776de643ae7cdc7f87eb27e898f/experiments/early-count-plan.md)
· [Replay](../../experiments/README.md#earlier-change-in-click-count)

**Repeating B's last count was best on both deployments.** Adding A's
earlier change to both histories slightly increased error in all four
directions. Even choosing a positive weight with the answers in hand
could not improve on repeat in either of the two families tested.

## Which change could arrive?

Predict the number of distinct listed clicks on B in the next two
seconds, including zero. On A take the count in the second half of a
two-second window minus the count in the first. Use the same contrast
at three times. The early window ends H seconds before issue, the late
one at issue and the stale one 60 seconds before the early one. At the
assumed distances a direct sound from the early window has time to
arrive. Even the beginning of the late window is too recent to reach
B by the end of the target. This is a timing control conditional on
assignment to the wearer, the recording clocks and the travel bounds.

[#900](https://github.com/DenisSergeevitch/whales2human/pull/900)
selected joint feeding buzzes. [#832](https://github.com/DenisSergeevitch/whales2human/pull/832)
and [#953](https://github.com/DenisSergeevitch/whales2human/pull/953)
concern overdue beats. Here the grid is scheduled without knowing if
either tag will have another listing. We use two previously examined Norwegian 3S
deployments before the first experimental approach, following
[#878](https://github.com/DenisSergeevitch/whales2human/pull/878).
One deployment trains the model and the other tests it. Always keep
both directions and both sides of midnight together.

- [Marques et al. S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  supplies elapsed times. Collapse exact repeats at nanosecond resolution
  (8,086 extra entries across the full 186b file, before window selection).
  A zero cannot establish silence or detector coverage.
- [Isojunno et al. S299R](../../SOURCES.md#s299r-regular-search-trains)
  gives reconstructed positions at train starts. Use the latest finite
  position per tag 90–300 s old. For chord d, allow 1 km per endpoint,
  10 m/s motion at each end, 2 s clock slack and 1,400–1,600 m/s
  direct travel. The [plan](../../experiments/early-count-plan.md)
  gives the inequalities. Positions precede early and late windows.
  They can follow the stale window. These tracks were reconstructed
  offline and cannot validate reception or clocks.
- [Isojunno et al. S148M](../../SOURCES.md#s148m-norwegian-minute-records)
  supplies each tag's latest fully completed mean depth and change
  from the preceding minute. We use each row's actual UTC start,
  including fractions of seconds. Both depths, previous B counts,
  age and intervals, A totals and preceding counts for all three
  windows, previous minute counts, distance, H and direction enter
  every regression. Train-only scaling, ridge penalty 0.01 and zero
  floor. Only the extra within-window contrast varies.

## Held deployment errors

| Held pair | Scheduled directions × bins | No recent positions | Late could arrive | Scored | Early change | Nonempty B | H in s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 182 | 2 × 8,370 | 7,036 | 4,722 | 4,982 | 1,848 | 4,166 | 17–26 |
| 186 | 2 × 8,070 | 9,446 | 0 | 6,694 | 2,676 | 5,061 | 36–47 |

No further losses to delay, pressure or incomplete scheduled targets.
The retained estimated ranges are disjoint (13.77–23.47 and
40.31–53.98 km). Transfer extrapolates in distance and delay.
History windows overlap. There are two reused deployments.

| Mean absolute error in listed marks | Zero | Repeat B | Both histories | Add early | Add late | Add stale |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 182 | 7.273986 | **2.635086** | 3.173201 | 3.173739 | 3.173141 | 3.179764 |
| 186 | 4.530326 | **2.416194** | 3.127534 | 3.128939 | 3.127089 | 3.142311 |

Early had to save 1% against every comparator on each deployment with
a positive coefficient. The trained standardized slopes were +0.01451
and −0.01477 respectively. Relative to repeat, early increased error
by about 20% and 29%. Most of this deficit already exists without
the cue. The change attributable to adding it to the common model
was only +0.000538 and +0.001405. Retire this forecast.

## Where the adjustment helped and hurt

The largest harm on 182 came at second 70,860 from July 1 midnight
UTC, a to b. A's contrast was +47 ending 18 s earlier. B stayed at
two. The common forecast of 3.195 rose to 3.490. At 76,116 a contrast
of −50 helped, from 4.855 to 4.618 for a target of two. On 186, b to a,
at seconds 98,546 and 94,892 from July 5 midnight, contrasts +16 and
−22 moved 0.457 to 0.393 and 0.024 to 0.113 for targets of four.
Repeat was exact in all four cases.

- Dropping any occupied UTC hour leaves early worse by 0.00046–0.00069
  on 182 and 0.00126–0.00152 on 186. These are sensitivity ranges.
  The two deployments do not support a population significance test.
- When B's last two counts agree, errors rise from 0.95005 to 0.95101
  and 1.71386 to 1.71515. On changed A windows error rises on both.
  On active unchanged A windows there is a 0.000015 saving on 182 only.
- Sampling every 90th tick leaves 52 and 76 directed rows. Early loses
  on both starting at tick 90. Starting at tick one gives a 0.00111
  saving on 182 only. The thinning separates successive histories
  within direction, leaving dependencies across devices.
- Moving only A's listings two seconds earlier hurts both comparisons
  to common. Moving them later helps both by less than 0.004. This tests
  alignment, without correcting whole device clocks. Allowing 2 km
  error per endpoint leaves 3,884 and 6,694 rows with a small gain
  over common only on 182. Penalty 0.1 helps early versus common only
  on 186. Repeat still wins throughout.

## Could a different weight have worked?

[After seeing the misses](https://github.com/weals-theater/whales2human/blob/bbac91a0476315a72b38865133337098061002d3/experiments/early-count-bound.md)
we let each held deployment choose its own nonnegative weight, with
full access to answers. Add the raw contrast to repeat with this weight.
Separately fix the standardized cue weight and refit the remaining
ridge terms on training data. Predicted counts before flooring vary
linearly with weight. We checked zero and every nonnegative crossing of
zero or the observed target. These cover the minimum of each piecewise
linear absolute loss.

| Held | 1% below repeat | Best adjusted repeat (weight) | Best refitted ridge (weight) |
| --- | ---: | ---: | ---: |
| 182 | 2.608735 | 2.635086 (0) | 3.173201 (0) |
| 186 | 2.392032 | 2.416194 (0) | 2.847408 (3.947302) |

On 186 hindsight improves ridge by **8.96%** against its own zero
weight. It still loses to repeat. These are bounds for the two named
adjustments on these rows only. A separate implementation rebuilt
the rows, reproduced all twelve primary errors and checked the four
minima by summing changes in loss slope at the crossings.

The forecast conditions on B's activity right up to issue. An earlier
response might already be in that history. This tests residual predictive
value, with no independent source labels or measured arrivals. The next
test needs a separate deployment with synchronized source and reception
times, continuous detection checks and movement measured before and
after receipt.

## Did repeated entries change the result?

[Raw-row plan](https://github.com/weals-theater/whales2human/blob/04d38e6b0d6eb8a9739a5119b505414b486ca605/experiments/early-count-repeats.md)
· [Replay](../../experiments/early_count_repeats.py)

[#832](https://github.com/khakhulin/whales2human/blob/9e8022eaf5e39fe5aa7b798f4aa720e307db1d90/theories/failed/missed-beat.md#L199-L213)
already reported the 8,086 extra entries and agreement in depth.
We checked the source order. The 186b records with IDs 4,162,374 to
4,170,459 appear again immediately as 4,170,460 to 4,178,545. All
8,086 elapsed-time and depth strings match in order. The repeated
times also form one continuous run among sorted distinct times.
This is a whole block spanning 3,752.829 seconds. Rounding for this
analysis cannot explain the match. We cannot tell where it arose.

Of 88,235 entries on 186b, 72,063 times appear once and 8,086 twice.
No ties on 182a, 182b or 186a (143,245, 71,430 and 78,438 entries).
The earliest repeated time falls 9,641.827 s **after** the pre-approach
cutoff on 186. Our prediction that at least one retained target or
early change would differ failed. Across all 11,676 directed bins in
four directions, counting every raw entry changes zero targets, repeat
forecasts, contrasts or feature rows. All six errors on each deployment
stay the same with raw entries in both splits or in training alone.
A separate implementation confirmed the block, counts and refits.
This exclusion holds for the stated windows. Other analyses using the
later record should check their own coverage.
