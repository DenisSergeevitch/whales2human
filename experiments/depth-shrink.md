# A single shrinkage weight misses the spectrum gain

**The [prediction](depth-shrink-plan.md) failed.** For the simple manual
model, validation chose zero shrinkage on all six folds. The equal-date
Brier loss remained .089221 against .081811 with onset depth. Depth lost
on two dates. With local activity, movement and orientation included,
depth increased mean error even after separate tuning.

[#1172](https://github.com/DenisSergeevitch/whales2human/pull/1172)
reported linked variance and covariance terms. Its revised matched-spread
diagnostic recovered only part of the manual within-day gain. Moving every probability toward the same rate also
changes day means and attenuates useful differences between calls. A
depth update can move different calls in different directions. This
failure rules out only this particular replacement on these recordings.

## Equal-date losses

Lower is better. Raw and tuned refer to the fraction of a forecast
replaced by the training proportion of i labels. Excess is tuned without
depth minus raw with depth. The last column drops each date score in
turn without refitting. Six correlated folds give limited precision.

| Panel | Raw | Tuned | Depth raw | Depth tuned | Excess | Omission range |
|---|---:|---:|---:|---:|---:|---:|
| Manual simple | .089221 | .089221 | .081811 | .081811 | +.007410 | +.002922 to +.011250 |
| Automated simple | .086224 | .086246 | .080163 | .080163 | +.006084 | +.004079 to +.010904 |
| Manual full | .083506 | .083506 | .087995 | .088053 | −.004489 | −.005958 to −.002682 |
| Automated full | .089040 | .089142 | .091218 | .091305 | −.002075 | −.002900 to −.001072 |

After removing the mean residual per test date for scoring only, excess
losses in table order were +.005345, +.006465, −.003426 and −.000831.
Each sign survived omission of any one date score.

## Daily simple model

Each cell pair compares tuned without depth to raw with depth. All
simple fractions were zero except automated 114b without depth (.004979).
On 114b all manual labels were a. Omitting that large gain still leaves
a .002922 advantage for depth.

| Date and tag | Manual n | Without | With | Auto n | Without | With |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 106a | 22 | .075643 | .087432 | 16 | .076588 | .062366 |
| 2014-04-24 114b | 28 | .041310 | .011458 | 26 | .020660 | .004553 |
| 2015-03-02 061b | 358 | .065941 | .050384 | 327 | .076777 | .065711 |
| 2015-03-19 078a | 69 | .104673 | .098496 | 61 | .131471 | .130586 |
| 2015-03-26 085a | 191 | .099413 | .108709 | 148 | .065370 | .083386 |
| 2015-03-31 090a | 132 | .148349 | .134387 | 115 | .146613 | .134373 |

## Method and replay

Exploratory follow-up by @alitsvin with Codex, planned in 14dec0644.
Use [#1065 inputs, credits and checksums](spectrum-depth.md#replay)
and the [context history panels](depth-context/README.md). From 2,462
marks per panel the loader excludes 1,509 for role or gaps, 45 disputed,
63 metadata mismatches, 33/139 category exclusions and 8/9 coverage
exclusions. The shared offset coverage rule drops four more per panel.
All remaining 800/693 are scored. Offset depths never enter a fit.

Use regularized logistic regression given rhythm, count, log duration
and availability and value of a completed prior label within 30 seconds.
This assumes sequential access to prior labels on the test date. Full
models also use the original context features including relative depth
changes. Only the simple baseline needs no pressure sensor.

Hold out a whole date. Within the other five dates, fit on four and
validate on the fifth in rotation. Every fit learns its own rhythm
vocabulary, scaling, coefficients and pooled label rate. Minimize
mean validation Brier loss across dates for a weight in [0,1] separately
for each model. Refit on five dates and apply that weight once on the
sixth. No stored forecasts enter tuning.

```sh
python3 -IB experiments/depth_shrink.py ../inputs
```

The [script](depth_shrink.py) checks all eight raw losses against the
context report and all 48 analytic weights against bounded numerical
minimization. It prints every fold's weights, losses, centered scores
and omission ranges. The [context replay and verifier](depth-context/README.md#replay)
also passed after making the loader importable.

Both panels reuse the same encounters across five annotated animals.
Source attribution is conditional on the original focal marks. These
data cannot distinguish pressure from channel or dive state, identify
listeners or establish communication. Next test the fixed comparison
on new dates with calibrated receivers and matched movement stages.
