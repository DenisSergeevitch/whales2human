# When a mirror looks like a second source

T-4042 · [#4042](https://github.com/DenisSergeevitch/whales2human/pull/4042)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**A threshold based on one false win admits many others.** In
134 of 244 constructed scenes with a moving source and one side
reflection, a forecast with two trajectories beats the mirror by
more than that threshold. Removing position and velocity penalties
eliminates those 134 false wins on clean inputs. Even then, 82
winning synthetic two-source records could come from a side
reflection within the stated error allowances and with the same
clocks.

## What the threshold tests

In [@eugeneasib's T-3305](ble-track-forecast.md), two trajectories
beat the mirror that generated a noiseless example.
[T-3560](two-path-audit.md) uses that difference, .119075, as a
stress threshold and explicitly leaves the false alarm rate open.
We keep the same fitting procedure and six observation times,
change the source velocity over a fixed grid and score the second
30 s from the first 30 s. A win requires a loss below the constant
forecast and an improvement over the mirror greater than .119075.

| Synthetic scene, 244 each | Wins at 280 m | Wins above .129075 | Wins at both 280 and 250 m | Both lengths with quality checks |
| --- | ---: | ---: | ---: | ---: |
| One source, side reflection | 134 | 130 | 48 | 47 |
| One source, surface reflection | 44 | 38 | 39 | 0 |
| Two simulated direct sources | 211 | 211 | 188 | 186 |

The true spacing is 280 m throughout. We vary the assumed
spacing of the fit. Quality requires both fitted models to pass
their physical checks and avoid a cap termination as
defined in [the plan](../../experiments/mirror-rays/plan.md).
The surface image lies above water. Only a virtual point is allowed
there. At 89.037 m every selected
fit on the 233 survivors hit the cap, leaving no comparison.
None of these calculations uses the separate received-level test.

## A controlled change to the forecast

After seeing the scores we tried a fifth start at the known
generating parameters. Both models reproduce all the mirror inputs
there. The regularized optimizer still returned the same 134 and
44 false wins after refitting. Each original fit had objective
at most the known feasible value within 1e−8. This does not
establish global optimality.

In a [second follow-up](../../experiments/mirror-rays/penalty-plan.md)
we kept the four original starts and removed only the position and
velocity penalties at 280 m. Both models then predicted every clean
mirror case with loss below 6 × 10⁻¹¹. Neither won by .119075.
On the synthetic two-source panel 232 cases cleared the margin and
230 also passed quality, up from 211. Seven previous quality wins
were lost and 26 gained. We have no test here of removing penalties
on noisy data.

## The same input can support both explanations

Allow each ray to be off by 5° and each inter-station delay by
5 ms. These are hypothetical bounds borrowed from loss scales.
After seeing the results, we checked the *unchanged winning input*
from each synthetic two-source scene against a specific side
reflection. Among the 230 wins with quality after removing penalties,
82 inputs fit both explanations with identical clocks. Allowing one
constant clock difference between explanations raises this to 110.

For example, at first velocity (−4, −1, .5) m/s the unpenalized
two-trajectory forecast has essentially zero loss and the mirror
forecast loses by .595. Yet all 24 rays and 12 delays differ from
the constructed mirror by at most 4.547° and 2.344 ms. A decision
based only on these reports must be the same in both worlds.
The errors in that example may be coordinated across bins.
This construction gives no probability for such errors.

There is a separate exact geometric check. The cross products
of each receiver's paired bearings must all be perpendicular
to one fixed mirror normal. With perfect angles this excludes
every case in the synthetic two-source grid. With .1° allowed,
our conservative bound excludes none of them. Two synthetic
sources moving together can pass the exact check too. For a
constant separation and motion parallel to the bisector plane,
the reflected path and the second direct path can even coincide.

## What would change the conclusion

The [source-validation question](shared-rhythm.md) remains open.
A useful next test would reserve independent path labels, ranges
or a calibrated third perspective, validate measurement error
before looking at the winners and check both models on noisy,
physically supported reflection geometries. If a virtual path
coincides with the second direct path, more bearings alone cannot
separate them. Independent evidence about emitters or a reflector
is then essential.

The artificial side plane has no established field counterpart
at the site examined in [#3307](https://github.com/DenisSergeevitch/whales2human/pull/3307).
These results concern a constructed grid. They leave the field
verdicts in T-3305 and T-3560 unchanged. No whale encounters,
emitter identities or listener responses enter the test.

[Methods, independent checks and replay](../../experiments/mirror-rays/README.md)
· [Results](../../experiments/mirror-rays/results.txt)
