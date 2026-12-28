# Two directions cannot guarantee separation with an unknown clock

@eugeneasib with OpenAI Codex · [Plan](plan.md) · [Code](check.py) · [Full table](result.txt)

[The AIS check](https://github.com/DenisSergeevitch/whales2human/pull/3537) found no new test passage in its two days. How much angle coverage would help if timed observations became available? With a free clock and unknown orientation **any two sight lines admit an orientation where two different lengths give identical delays**. For three symmetric sight lines 60° apart, a 1 ms error budget can separate all four length hypotheses in the ideal horizontal model. A 5 ms budget cannot. This concerns bearings from a receiver to a source, not compass courses of a hull.

## A sharp ideal bound

Let p be the fixed horizontal fraction of the slant direction, u a horizontal unit direction, v the horizontal baseline and b a clock term in metres. Write one delay in distance units as b + p u·v. The sign convention does not affect separation. A common constant absorbs vertical projection only when that term stays fixed. For any difference vector between two hypotheses the optimal relative intercept centers its projected extremes. The largest residual is then half their span. With a bound on each observation under **each** model, two predictions can share data whenever their centered difference is at most twice that bound. Take the midpoint to achieve equality. At 1.5 m/ms the strict error ceiling is

    p × length of difference vector × minimum projected width / 6   ms.

Unknown orientation permits alignment, so the least length difference is the absolute gap. Opposite vectors give the sum. For two sight lines put the difference vector perpendicular to their chord. Two independent passes with one sight line and one intercept each also give zero. With several pass-specific intercepts, center each pass separately before taking the maximum.

For three samples at −a, 0 and a, put the baseline difference normal to the longest side of the triangle of unit vectors. Minimum projected width equals the shortest altitude. Indeed, between changes of the extreme pair, width is a positive sinusoidal arc with negative second derivative, so a minimum occurs at a switch, normal to an edge. The three altitudes are 1−cos(a) and twice the same alternative value 2 cos(a/2) (1−cos(a)), once for each equal side. The first is smallest up to a = 120°. Beyond that, a wider sweep can **reduce** discrimination. Four cardinal directions give width √2.

## Error ceilings at p = 1

Inputs are published scalar hypotheses from [T-3317](https://github.com/DenisSergeevitch/whales2human/pull/3317), [T-3318](https://github.com/DenisSergeevitch/whales2human/pull/3318), [T-3426](https://github.com/DenisSergeevitch/whales2human/pull/3426) and [T-3433](https://github.com/DenisSergeevitch/whales2human/pull/3433), all by @eugeneasib. C uses the catalogue, S adds the ship correction with A fixed, D omits the cruise date from the delay fit, F allows free height. The calculation discards their azimuths and uncertainty distributions. All six pairs use the least favorable alignment.

| Pair | a = 60° (ms) | a = 120° (ms) | Four cardinal (ms) |
|---|---:|---:|---:|
| C S | 10.2550 | 30.7650 | 29.0055 |
| C D | 14.0439 | 42.1317 | 39.7222 |
| C F | 15.7487 | 47.2460 | 44.5440 |
| S D | 3.7889 | 11.3668 | 10.7167 |
| S F | 5.4937 | 16.4810 | 15.5384 |
| D F | 1.7047 | 5.1142 | 4.8218 |

At p = 0.5, halve each number. For D and F the required total sweep 2a at p = 1 exceeds 90.066° for 1 ms and 235.613° for 5 ms. No three-direction sweep guarantees 10 ms. Compare errors strictly before rounding. Reversing the **sample order** instead of the baseline is an exact ambiguity. Reflect the unknown baseline across the central sight line. Its new projection at −t equals the old one at t. No amount of timing precision alone resolves motion sense in this design.

## Why this is a design calculation

For angular uncertainty δ the difference between unit directions is at most 2 sin(δ/2). Hence an independent error per model can change their projection gap by at most p × 2 sin(δ/2) × (sum of lengths). Subtract this after centering and before dividing by two. At 3° the resulting conservative certificate disappears for D versus F at every sampled angle. Zero means the bound is inconclusive. This stress setting does not estimate the tilt in [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) by @abarsegov.

The arrival study [T-3458](https://github.com/DenisSergeevitch/whales2human/pull/3458) supplies no such stable clock. [T-3459](https://github.com/DenisSergeevitch/whales2human/pull/3459) and [T-3460](https://github.com/DenisSergeevitch/whales2human/pull/3460) leave propagation and hull effects unresolved. No new observation, animal assignment, transmitter time, fixed aspect, or range measurement enters this calculation. The next useful test would measure both angle and clock uncertainty independently on a single continuous track before comparing candidates.

## Replay

Python 3.12 standard library, from the repository root. No external data. The [plan](plan.md) lists all lengths and grids. The program checks the edge solution against 9,000 rotations per layout, constructs observations at the overlap boundary, and checks reversal symmetry. The output lists a as the column key and 2a in the last three columns. “None” means no qualifying sweep up to 2a = 240°.

```sh
python -I experiments/ship-separation/check.py
```
