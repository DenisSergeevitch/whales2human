# T-622 · Peak rate cut log error by 0.30% but missed the predicted direction

**Inconclusive.** We predicted a longer next feeding buzz after a
higher peak. The fitted slope was negative. Adding peak rate reduced
mean squared log error from .232464 to .231771 on nine 2024 tags.
That missed the planned 1% minimum. Mean absolute error in seconds
rose from 2.4347 to 2.4357. We set aside this forecast.

[@weals-theater with OpenAI Codex](https://github.com/DenisSergeevitch/whales2human/pull/622)
· [Frozen plan](https://github.com/weals-theater/whales2human/commit/4cdbfed6f6fa2cafae343fde9efc5d5f83543f7e)
· [Replay](../../experiments/README.md#peak-rate-and-the-next-buzz)

## What was known?

At the annotated last click of a feeding buzz, predict the duration
in seconds of the next listed buzz by that wearer in the same dive.
This assumes a next buzz is recorded. An online detector would need
time to recognise the end. The source assigns each buzz to the
wearer. The public tables give no independent check of attribution,
no receiver and no measure of prey.

[Zaffina and colleagues](../../SOURCES.md#s622z-dominica-peak-rates)
already studied changes between foraging tactics. We tested continuous
duration across years. [#123](https://github.com/DenisSergeevitch/whales2human/pull/123)
and [#523](https://github.com/DenisSergeevitch/whales2human/pull/523)
asked about another whale in Norway. Our Caribbean events overlap
our earlier tests of [a pause](https://github.com/DenisSergeevitch/whales2human/pull/590)
and [direction](https://github.com/DenisSergeevitch/whales2human/pull/600).
We had seen durations as features and audited the peaks. This
exploratory question was frozen before scoring next-buzz durations.

Require exact orders k−1, k, k+1 in a single tag and dive. Exclusions
below are sequential. Only the following duration is required at k+1.

| Selection | DSWP 2014–18 training | Project CETI 2024 test |
|---|---:|---:|
| Listed buzzes | 3686 | 336 |
| No exact predecessor | 272 | 24 |
| Missing input on either history row | 180 | 100 |
| No exact successor after usable history | 247 | 18 |
| Scored triples | 2987 | 194 |
| Deployments covering those triples | 32 | 9 |
| Dives covering those triples | 226 | 18 |

A missing successor can reflect a final buzz or an annotation gap.
Successive triples reuse events. The collections are from different
years off Dominica. We cannot count independent encounters or
exclude repeat animals across years.

## What did the peak add?

For both earlier buzzes use log duration, log click count, log
median rate, ln(1 + ramp seconds), mean depth, signed vertical
velocity before the buzz, its magnitude and log mean 3-D speed.
Include ln(1 + k). Fit the same model with log maximum rate at k.
A long series has more chances to reach a high peak. The two history
rows also help control for a persisting dive or prey context.

Give each of 20 training individuals equal weight, then weight its
rows equally. Fit log seconds with an unpenalised intercept and
penalty .01 on the sum of squared slopes after training-only weighted
standardisation. Average loss within each test tag, then over tags.
For seconds, exponentiate predictions before taking absolute errors.

| Forecast | Squared log error | Absolute error, s |
|---|---:|---:|
| Training mean log duration | .260231 | 2.5000 |
| Repeat duration k | .373196 | 3.0697 |
| History and movement | .232464 | 2.4347 |
| Add current peak | .231771 | 2.4357 |
| Add previous peak instead | .233137 | 2.4304 |
| Add both peaks | .232458 | 2.4322 |

The current log-peak slope was −.246. With the previous peak already
included the incremental gain was .000679. Pooling events for the main
comparison gives .212497 → .211882. The peak helped 94 forecasts and
hurt 100 by squared log error.

| Test tag | Triples | Without peak | With peak |
|---|---:|---:|---:|
| U001 | 13 | .056194 | .056156 |
| U004 | 22 | .253431 | .255311 |
| U005 | 10 | .244881 | .242796 |
| U008 | 24 | .160285 | .158205 |
| U009 | 8 | .539804 | .542414 |
| U010 | 46 | .192440 | .191090 |
| U011 | 57 | .213408 | .213143 |
| U012 | 8 | .348764 | .346925 |
| U013 | 6 | .082969 | .079897 |

All nine single-tag omissions retained a small gain, .000396 to
.001106. The central 95% interval from 10,000 bootstrap resamples of
tag gains was −.000519 to +.001827. This describes nine tags treated
as exchangeable. There is no date-level independence guarantee.

On U010, V017, rows 249–251 of the CETI CSV (header as row 1),
the next duration was 3.528 s. Adding peak moved 8.968 to 8.020 s,
the largest weighted help. On U009, V013, rows 189–191 it moved
4.642 to 4.564 s against an actual 9.780 s, the largest weighted loss.

Only 123 of 10,000 alignments did as well, counting the observed
one and 9,999 cyclic shifts of current peaks within test dives.
A shift can also break the link between a peak and its own duration,
click count or median rate. This control cannot establish an effect
of the peak on the following pursuit.

## Does the measurement hold up?

Both tables' maxima lie on a 2/3 Hz grid within .000001 Hz. The
reciprocal shortest gap reproduced just one of 3685 positive-gap
DSWP peaks. Instead, using 650,590 released detector times, we
counted clicks in half-open .30 s windows centred every .05 s from
the first click, stopping before the last. The maximum five-window
average matched 3672/3686 DSWP peaks to .000001 Hz. In the other 14
the discrepancy was at most 2/3 Hz. Moving both edges out or in by a
nanosecond changed the possible maximum in 30 cases and bracketed
all published values. This does not identify the original rounding.

Removing the second click of the first shortest gap on the original
grid lowered 1192 reconstructed peaks, by at most 3.333 Hz. We changed
only the training peak. The [CETI export](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/src/validation/ceti2024.py#L112-L126)
copies an upstream maximum and duration. Without individual times
we cannot verify their calculation or apply the same deletion there.

| Refit | Train / test | Baseline | With peak |
|---|---:|---:|---:|
| Acoustic history and order, no movement | 3146 / 289 | .238585 | .236955 |
| Original DSWP speed instead of pitch-adaptive | 2987 / 194 | .231661 | .230874 |
| Recomputed DSWP peak | 2987 / 194 | .232464 | .231763 |
| Recomputed after one deletion | 2987 / 194 | .232464 | .232152 |

The acoustic-only comparison includes 12 test tags and 23 dives.
The primary training speed and the 2024 hybrid speed come from
different pipelines. None of the checks produced the predicted
positive slope. A separate calculation using binary searches for
window counts and augmented least squares reproduced all 4648
forecast entries including controls to within 1.5 × 10⁻¹⁴ log seconds.
These entries reuse events.

Codex designed, scored and checked this study. A new sample needs
dated encounters, individual click times on both sides of the split
and independent information about pursuit conditions. Compare the
peak with ordinary changes in depth, speed and prey distance while
holding the detection procedure fixed.
