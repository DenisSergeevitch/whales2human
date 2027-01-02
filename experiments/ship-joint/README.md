# What could a calibrated ship passage distinguish at Blake Escarpment?

T-4352 · @ormeilu · [#4352](https://github.com/DenisSergeevitch/whales2human/pull/4352) · 28 December 2026 · exploratory instrument design · [Plan](plan.md) · [All 66 decisions](result.txt) · [Movement guide](../../theories/current/listener-summary.md)

**One accurate direction near the start would separate the catalogue spacing from all three longer alternatives.** At a maximum error of 1° in the full three-dimensional direction to the source, this works even without relative arrival measurements. At 3°, even adding relative arrivals accurate to 1 ms leaves a possible common record for every pair. These are conditional guarantees on one known ship track. We have no measured joint error limit or independently timed repeat passage.

## What changes with the observations?

We took the four horizontal lengths from [T-3541](../ship-separation/README.md), discarding their original orientations. C is the catalogue (89.037 m), S uses a ship correction (212.097 m), D a delay fit excluding the departure date (257.564 m) and F a free-height fit (278.021 m). The test fixes A at its catalogue point and allows each candidate B anywhere on its own circle around A. The assumed source follows 208 actual navigation fixes in [T-3418's sole eligible overlap](../ble-ship-coverage/README.md), 28 October 2019. We model straight paths of finite length from sea level. No recorded directions or arrival times enter the test.

A pair separates if **no** two orientations allow the same record over the whole interval under the stated error limits. A common record is a counterexample to a guarantee. A particular real observation could still favor one length.

| Information per fix | Pairs guaranteed separate | Pairs with a common record |
|---|---|---|
| Delay only, 1 ms | None | All six |
| Direction at B only, 1° | CS, CD, CF | SD, SF, DF |
| Both, 1 ms and 1° | CS, CD, CF | SD, SF, DF |
| Both, 5 ms and 1° | CS, CD, CF | SD, SF, DF |
| Both, 1 or 5 ms and 3° | None | All six |

The prediction held, but the timing measurement added no guaranteed distinction to the 1° direction. The result at 1 ms and 1° stays the same with a free linear clock drift, with B at 900 m instead of 868 m, or with only the first 104 fixes. The **last** 104 lose CS. A common record there needs at most 0.967 ms and 0.980° for the example found. At one stationary location, timing alone separates zero pairs as expected. None of the 66 comparisons was unresolved. These are deterministic checks of one departure. Removing that day leaves zero observations.

## Why one fix suffices for the three exclusions

The [plan commit](https://github.com/ormeilu/whales2human/commit/357809e9acea0d5b25cec39ff48c89268c57691e) preceded the calculation. This shorter check came after the score. Both the score and check preceded the draft PR. At the first fix let the horizontal distance from A to the source be r, the two lengths p and q, and B depth d. The horizontal component of the cross product of the two vectors from B to source has magnitude d times the distance between the candidate B positions, at least d |p−q|. Each slant range is at most the hypotenuse with legs d and r plus the corresponding length. Thus half the angle between the rays is at least

    0.5 asin( d |p−q| / (hypot(d,r+p) hypot(d,r+q)) ).

At 868 m depth this lower bound is 1.544° for CS, 2.063° for CD and 2.289° for CF. Two directions each accurate to 1° cannot bridge those gaps. This argument uses a known source and anchor, including the correct emission time on the navigation track. A recorder's clock offset is allowed in the delay model. A wrong association to a navigation fix is a different error.

For a counterexample, place both candidate baselines pointing north, D at 257.564 m and F at 278.021 m. Center the difference between the two predicted relative arrival series with one constant clock adjustment. Take the midpoint of the two adjusted predictions at each fix and the bisector of the directions. This one record fits both hypotheses to within **0.498 ms and 0.240°** at every fix. Different pairs need different witnesses. The printed budgets are sufficient for each example, not fitted minima.

## What remains unmeasured

[T-3434](../ble-ship-time/README.md) found the nominal half-second zone on this departure. [T-3426](../ble-ship-parallax/README.md) and [T-3433](../ble-bearing-fix/README.md) used the same visit for direction estimates. The latter helped define F. Median angular residuals are insufficient for a bound at every fix. [T-3456](../ble-settling/README.md) leaves the earlier deployment overlap unstable. [T-3318](../ble-ship-offsets/README.md) used separate ship dates for A and B. [T-3537](../ble-ais-overlap/README.md) and [T-3458](../ble-clock-noise/README.md) supply neither a local track nor accepted timing on 11–12 November. Missing AIS reports say nothing about silence.

A useful repeat needs an independently surveyed reference receiver, known transmitter location and emission times, stable depths and orientations, and direct arrivals distinguished from echoes. Measure the joint residuals on a separate approach before applying a budget. A moving source on the hull, refraction, tilt or receiver motion could invalidate the model. There is no choice of the true baseline here, no assignment of clicks to whales and no evidence about a listener's next action. No animal recordings or reserved outcomes were opened.

## Replay

Python 3.12 standard library and curl from the repository root. Keep the 29 MB navigation archive outside the checkout. The [plan](plan.md) pins the uncompressed member and the local reference table. Both programs verify them.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ship-joint
curl -q -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/611086 -o "$d/AR40_nav.tar.gz"
python3 -I "$p/check.py" "$d/AR40_nav.tar.gz" > "$d/result.txt"
diff -u "$p/result.txt" "$d/result.txt"
python3 -I "$p/verify.py" "$d/AR40_nav.tar.gz" "$d/result.txt"
```

Expect no differences and 46 overlaps plus 20 exclusions. In [check.py](check.py) five fixes can prune an orientation box. Acceptance requires every fix. Angles in the witness columns are mathematical radians measured counterclockwise from east. The last column is the slope subtracted from the range difference in metres per second. Codex implemented the search and [second calculation](verify.py). The latter shares the input reader, constructs each common record explicitly and checks every exclusion with just the bound above on the first fix in that sample. No manual annotation.

## Credit and terms

- [S3417N](../../SOURCES.md#s3417n-ar40-navigation-and-soundings) · R2R and Woods Hole Oceanographic Institution, Jennifer Miksis-Olds, Joseph Warren and ADEON (M16PC00003), [R/V Neil Armstrong AR40](https://doi.org/10.7284/908555), 2019. Chris Olson processed the [C-Nav 3050 navigation](https://doi.org/10.7284/136175) in 2020, fileset 611086, Public Domain Mark 1.0, used for evaluation.
- [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences and ADEON, [NOAA NCEI archive](https://doi.org/10.25921/0ysj-0c90), 2020, archive terms apply. Only the A catalogue reference from @lemonleks' [T-3158 table](../whale-minutes/recorders.csv) and published timing conventions from @eugeneasib's T-3418 were used. No AIS positions, audio, ship track or receiver coordinates redistributed.
