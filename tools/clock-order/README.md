# Can the proposed responses all fit one clock?

T-5675 · [#5675](https://github.com/DenisSergeevitch/whales2human/pull/5675)
· @eugeneasib with OpenAI Codex · 2 January 2027 ·
[Design before replay](https://github.com/eugeneasib/whales2human/blob/5fa5a551ac694ab91015d509ff573eed93f370b0/tools/clock-order/plan.md)

Two events can each fit the same clock bounds but require opposite
clock corrections. [order.py](order.py) checks each event and then asks
whether **one** offset and drift can explain all the proposed time orders.
This is a feasibility check, with no model of how likely each clock is.

## Try two constructed cases

From the repository root, Python 3.11 or later, standard library only.

```sh
python -IB tools/clock-order/order.py tools/clock-order/conflict.json
python -IB tools/clock-order/order.py tools/clock-order/compatible.json
python -IB tools/clock-order/replay.py
```

Both queries in [conflict.json](conflict.json) are individually possible.
At B time 10 the correction must exceed +0.05 s. At B time 20 it must
be at most −0.4 s. The permitted drift can change the correction by
at most 0.0005 s in ten seconds. Joint status is `impossible`.
[compatible.json](compatible.json) extends the second horizon from
0.6 to 1.2 s. Joint status becomes `possible` and a witness is included.
Keep the chosen horizon fixed in actual use.

## Supply one continuous clock pair

Use a UTF-8 JSON file or `-` for standard input. The examples show
all required fields. Supply integers, quoted decimals like `"0.25"` or
quoted fractions like `"1/60000"`. Each part can have up to 24 digits.
Use seconds except for drift. Give intervals as ordered pairs with
both ends included. IDs are unique nonblank strings across the file.

Let A be the reference clock. A mark b on clock B corresponds to
b + offset + b × drift / 1,000,000 on A. Positive offset moves B later.
Use local seconds from declared origins, even on repeated segments.
Change origins only after transforming the correction bounds.

* `offset_s` and `drift_ppm` bound the correction at B zero and
  the rate correction. The corrected rate must be positive.
* `anchors` may be empty. Each has `id`, `a_s`, `b_s` and
  `residual_s`, the allowed signed interval for corrected B minus A.
  Account for propagation, marker uncertainty and filtering in this
  interval. Use independent calibration events for a real response test.
* `queries` must be nonempty. Each has `id`, cue emission `a_s`,
  candidate action `b_s`, nonnegative `travel_s` interval from cue to
  recipient, symmetric nonnegative error radius `error_s` on the lag
  **in reference seconds**, and positive `horizon_s`. For example,
  use a travel interval of [0, 0] if A already marks the arrival.
  Independent per-query delays and errors may vary over their full
  bounds. Any additional shared constraint can narrow the feasible set.

If calibration is missing, use defensible outer bounds or abstain.
One clock for a batch requires no clock reset or unmodelled drift.
No candidate search, attachment or follow-up coverage check is performed.
A compatible order establishes neither hearing nor a response.
See [one clock per tag](../../theories/failed/reciprocal-clocks.md),
[search coverage](../audio-coverage.md) and [cutoff checks](../cutoff-check.md).

## Interpret the JSON

The action lag is corrected B minus A minus travel, plus any signed
error in the permitted radius. The qualifying interval is (0, horizon].
Each case gives its exact minimum and maximum lag as fraction strings.

* `too_early` includes a latest possible lag of zero. `too_late`
  means even the earliest lag exceeds the horizon.
* `guaranteed` means every allowed choice qualifies. `possible` means
  some choices qualify and some do not.
* The joint status uses the same distinction, with `impossible` for
  no joint solution. A witness gives an example correction and feasible
  lags. No parameter is estimated from the frequency of solutions.
* `inconsistent_anchors` means no calibrated clock survived. The first
  empty prefix ends at `empty_at`. This does not identify a faulty mark.
  No individual order is scored in this case.

All four joint outcomes return exit code 0. Malformed inputs return
2 without a partial report. Exact clipping retains feasible lines and
points. The joint check first intersects the closed constraints. Its
relative-interior witness then tests the strict lower edges. If an
affine inequality is tight there and nonnegative throughout the region,
it is tight everywhere. This avoids an arbitrary numerical tolerance.

## A replay on previously selected peaks

The [T01 match table](../../experiments/t01-onset/matches.csv) from
[@eugeneasib's #5529](../../experiments/t01-onset/both.md) contains
23 disjoint five-peak matches from two excerpt pairs on **one day**,
20 May 2018. We used only that table, with no new sound or animal data.
[S04](../../SOURCES.md#s04-may-recordings) credits Gubnitsky, Mevorach,
Gero, Gruber, Diamant, DSWP, CETI and the field teams. We retain the
original selection, including clipped windows. These peaks represent
putative copies of sounds, never candidate responses.

Under a constructed ±2 ms residual limit, each of 20 first peaks on
a15/b19 fits on its own. **No common correction fits all 20**, with
either fixed rate or ±100 ppm drift. The three on a16/b21 fit together.
Adding the fifth peaks preserves both decisions. Both pairs fit at
±30 ms as expected from the parent selection. At ±0.1 ms neither
pair fits jointly. A path change, an echo or a mismatched peak can
mimic a clock error. These limits are stress cases, not measurements
of accuracy. No movement clock has been recovered.

[Full table](pairs.txt) · [centres and criteria](plan.md).
[Independent offset elimination](eliminate.py) agreed with polygon
clipping in all 162 fits, including individual trials. The replay also
runs 15 tests, both examples and [500 generated clock families](oracle.py)
checked by enumerating boundary intersections and verifying witnesses.
A useful next check would supply independent synchronization pulses,
arrival ranges and verified action times on a continuous tag pair.
