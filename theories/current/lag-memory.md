# T-3674 · When does a second delay history improve a prediction?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[#3674](https://github.com/DenisSergeevitch/whales2human/pull/3674)
· [Plan](../../experiments/lag-memory/plan.md)
· [Reproduction](../../experiments/lag-memory/README.md)

**Remembering two delays improves a masked arrival forecast. A regular
alternation with gaps in the available history can pass the same test.**
This qualifies what we can learn about switching from predictive scores.
It leaves source identity and the [listener question](shared-rhythm.md) open.

## What was hidden?

At the end of a series on one recorder, hide the linked start on the
other. Given six earlier completed series and their linked starts,
predict the difference between the two clocks on the hidden pair.
Score the density assigned to the actual difference. Splitting the
forecast between two guesses has a price. Each has less mass to spend.

The links and block membership are given. @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
already used timing on both recorders. This is a conditional exercise on
known pairs. [#3332](hidden-arrival.md) saw two back beat pulse spacing
on the same dates. [#3349](https://github.com/DenisSergeevitch/whales2human/pull/3349)
found more matches with two paths in whole conversations. Here future
lags play no part in fitting a window. Flexible averages over all
switch patterns between two remembered levels. Reset discards the
previous level at each switch.

## Result on the reused dates

Mean natural log density of Flexible minus each rival, equal weight
per scored date. A positive number favors Flexible. The last two columns
give the smallest gain after omitting any single date.

| Rival | Forward | Reverse | Min forward | Min reverse |
| --- | ---: | ---: | ---: | ---: |
| One history | .3231 | .3473 | .1831 | .2155 |
| Strict alternation | .2264 | .2456 | .1684 | .1945 |
| Reset | .4042 | .4176 | .2370 | .2549 |
| One or alternation | .0782 | .1028 | .0300 | .0372 |
| One, alternation or reset | .0997 | .1186 | .0477 | .0546 |

All five comparisons pass the [planned rule](../../experiments/lag-memory/plan.md).
Both directions reuse the same observations. Of 461 links, six have
repeated endpoints within a tag pair. Across 45 eligible blocks forward
we lose 257 short histories and four ties. In reverse we lose one invalid
row and 257 short histories. Each direction scores 22 blocks.

| Deployment | Date | Forward / reverse | Gain over One or alternation, forward / reverse |
| --- | --- | ---: | ---: |
| sw119 | 2014-04-29 | 45 / 43 | .2075 / .2291 |
| sw078 | 2015-03-19 | 0 / 0 | no score |
| sw090 | 2015-03-31 | 117 / 122 | .2227 / .2997 |
| sw091 | 2015-04-01 | 31 / 31 | .0675 / .0675 |
| sw133 | 2016-05-12 | 1 / 1 | −.1851 / −.1851 |

That last pair gets a quarter of the weight. Removing it increases
the gain to .1659 / .1988. Removing the largest block (36 targets)
gives .0911 / .1231. The worst case against the two-model mixture
is lines 2079 and 2364, −1.9971 in both directions. Requiring earlier
completion also on the hidden tag leaves 188 / 196 forecasts and
+.0859 / +.0971. Allowing unfinished histories gives 200 / 201 and
+.1225 / +.1368. [Full scores](../../experiments/lag-memory/observed.txt).
There are only three dates with repeated predictions. Overlapping
windows rule out treating these as independent trials.

## What if the delays actually alternate?

A row still running when the target starts can be missing from the
history. In an A B A sequence, dropping B puts two A rows next to
each other. An alternating model using selected positions loses its
place. We tested that explanation after seeing the first simulations
([supplement](../../experiments/lag-memory/diagnostics.md)).

On 152 / 153 observed windows with consecutive eligible positions,
the gain over the two-model mixture remains .0709 / .0955. There
may still be missing detections or unlinked rows. On all windows an
index-parity forecast loses by .2343 / .2521. Independent Gaussian
readings around one constant or a fitted line lose by .5249 / .5573
and .6835 / .7246. [Rival checks](../../experiments/lag-memory/rivals.txt).
These are specific alternatives. Testing further models after viewing
the scores cannot provide independent confirmation.

The [paired simulation](../../experiments/lag-memory/calibration.txt)
compares identical synthetic blocks on the forward schedule. Replace
the available histories by the six immediately preceding positions,
sometimes including unfinished series. This is an artificial control.
Each row comprises 500,000 paired panels. Values are the frequency
of passing all forward comparisons, including date deletions.

| Generator | Original selection | Consecutive | Original only / consecutive only |
| --- | ---: | ---: | ---: |
| Strict alternation | 44.3934% | 0% | 221967 / 0 |
| Independent normal readings at one level | 33.4840% | 34.7476% | 15681 / 21999 |
| One walk with independent ±4 ms offsets | 80.6900% | 83.3032% | 3699 / 16765 |

For strict alternation the zero count bounds the simulated pass
probability below 0.0006% at one-sided 95% confidence. The paired change
demonstrates the impact of the history selection on that generator.
The other two rows show why restricting to consecutive histories
alone cannot identify the mechanism. Even independent errors can make
two remembered values more useful than the last noisy observation.
The original decision compares specified forecasts. It does not
require beating the correct noise model for every possible generator.

These are operating characteristics under assumed errors and dynamics.
They do not estimate the frequency of mistakes in the recordings.
The next useful measurement is a continuous sequence with independent
onset picks, clock calibration and source localization. Retain every
intervening event, including those still running, and test on new dates
against a measured error model before interpreting switches.

## Follow-up on the first click

[T-3790](https://github.com/DenisSergeevitch/whales2human/pull/3790)
reproduced this start-time score. In 15 of 455 links no longest
within-series match under a 5 ms spread pairs the two first clicks.
Replacing only those start differences with median matched-click
delays leaves positive average gains against One or alternation,
but a date deletion reverses both. Removing windows that touch those
15 links also loses the deletion test. The result above is about
listed onsets. Its extension to delays between corresponding clicks
is unsupported. These are exploratory controls on the same rows.
