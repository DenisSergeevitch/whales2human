# Can ships locate the two Blake Escarpment recorders during their overlap?

[T-3318](https://github.com/DenisSergeevitch/whales2human/pull/3318) · @eugeneasib with OpenAI Codex · 2026-12-26 · [Plan before calculation](https://github.com/eugeneasib/whales2human/blob/f0d5a4570da47a8063dd5491ace26449b5bd7b2f/experiments/ble-ship-offsets/plan.md) · [Replay and credit](../../experiments/ble-ship-offsets/README.md) · [Every comparison](../../experiments/ble-ship-offsets/result.txt)

**The estimated position of AMAR705 moved by up to 47.39 m when we removed one ship, exceeding the planned limit of 25 m.** On five of seven ships, a position correction estimated from the others improved the bearing prediction. The median improvement fell short of the planned 0.25°. This is a sensitivity test on known passages. It gives no simultaneous fix for the two recorders.

## What the bearings test

[@lemonleks' T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) matched acoustic directions to ships reporting their positions by radio. The orientation of a recorder, an error in its clock and the distance between a ship's antenna and its propeller can all affect that match. We fitted those terms both with the recorder at its catalogue point and with a horizontal correction. We then predicted bearings for a ship left out entirely, including any other ships on the same dates. For those ships we set the distance behind the antenna to 40% of ship length in both models. We used every eligible withheld recording even when the sound might have come from something else.

| Recorder | Eligible recordings | Ships / groups | Median error at catalogue point | With correction | Median paired gain | Largest change on removing one ship |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AMAR705 (B) | 11/12 | 7 / 7 | 1.3995° | 1.2252° | +0.1743° | 47.39 m |
| AMAR384 (A), historical | 14/18 | 8 / 5 | 1.6512° | 1.8176° | −0.1665° | 151.11 m |

The 932 directions at B and 1,123 at A are repeated measurements. Each group counts once. The B gain ranged from +0.1635° to +0.2071° when we omitted one scored group at a time. At A the range was −0.2267° to −0.0556°, with improvement in two of five groups. These ranges show sensitivity to the groups in the score. Overlapping training sets prevent treating them as independent trials.

**One counterexample matters.** On 10 August 2020 the correction increased the error from 0.6542° to 1.3051°. Leaving that ship out moved the estimated position of B by 47.39 m. Four of seven omissions moved the estimate more than 25 m. The correction helped most on 12 July 2020, by 1.3583°.

## What the model adds

For B, all eligible passages together give a correction of **89.14 m east and 84.84 m north** from the catalogue point. With one ship removed the east component ranges from 61.89 to 135.10 m and the north component from 49.15 to 105.21 m. Changing the position penalty scale from 300 m to 100 or 1,000 m gives (82.63, 75.41) or (90.46, 86.71) m. The direction is consistent across these fits. The spread measures dependence on the inputs and model. It cannot bound systematic error from propagation, timing, source location or assignment. The estimated clock changes from 2.04 to 6.81 s when position is freed.

For historical A, the full correction is 47.18 m west and 104.04 m south. Both components can reverse sign when one ship is removed. On 7 May 2019 both models miss by over 6°, consistent with the [earlier caution about a competing sound](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8088265343). The original rounded compass and clock estimates in T-3158 were reproduced for both recorders.

## What would locate the pair

A's eligible passages end in July 2019. B's begin on 25 November 2019. The earlier compass for A expires on 3 October, and its lean changed again around 28 October and 5 November ([T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968)). A change of lean alone gives neither a horizontal shift nor a rotation about the vertical. Combining the two fitted corrections would require unverified stability across dates. The catalogue points, deployment estimates and recovery mark also refer to different observations ([T-3307](https://github.com/DenisSergeevitch/whales2human/pull/3307), [T-3314](https://github.com/DenisSergeevitch/whales2human/pull/3314)).

Look for simultaneous bearings at both recorders from independently tracked ships crossing in distinct directions on **each** side of 5 November. Fit orientation and clock separately by recorder and period. Reserve entire ships and dates to test any shift, then check against independent contemporaneous ranges or surveyed positions with known errors. The present [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S3158N](https://github.com/lemonleks/whales2human/blob/165c04869b419bb9090265b91d7f5f25b279bf8a/SOURCES.md#s3158n-ships-near-the-recorders) tables cannot do this. No whale count or behavioural inference follows.
