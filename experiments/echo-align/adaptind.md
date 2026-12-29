# Independent replay finds opposite effects at 15 dB

The [planned comparison](adaptind-plan.md) fails. On the first new shape, subtracting the early score restored 151 echoes at 15 dB. On the second, it lost 29 and gained seven. Both directions persisted across all 100 component omissions. At 10 dB both methods made zero calls across every shape and class. Every condition had 200 valid pairs.

| Tap positions at 15 dB | Raw hits | Adjusted hits | Added / lost | Net after each omission | Swap calls raw / adjusted |
|---|---:|---:|---:|---:|---:|
| 0 6 12 18 24 |160|159|24 / 25|−4 to +2|4 / 0|
| 0 4 13 19 32 |6|156|151 / 1|+146 to +149|0 / 1|
| 0 3 9 21 29 |0|151|151 / 0|+147 to +150|0 / 6|
| 0 8 11 23 31 |187|165|7 / 29|−24 to −20|3 / 0|

Neither rule accepted any cross-donor replacements. The [full counts](adaptind.csv) hold decisions fixed while dropping four pairs per omission. These are constructed paths with known windows on one previously used day. They do not measure performance on natural reflections.

Run `python3 -IB experiments/echo-align/adaptind.py INPUT MANIFEST` with NumPy and [#3118 inputs](../recheck-shared-echo-path/plan.md). The [replay](adaptind.py) reuses @SeiOkami's inventory and original fixed calibration scenes on [S07](../../SOURCES.md#s07-wham-clips) by Paradise et al. and the Dominica Sperm Whale Project (CC BY 4.0). It independently constructs the new paths by convolution, combines channel Gram matrices for ridge fits and uses [explicit shifts](ind.py) for all alignments. Each threshold uses the 39th smallest of 193 calibration scores excluding both components.
