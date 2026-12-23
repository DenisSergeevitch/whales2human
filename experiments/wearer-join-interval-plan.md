# Plan · Is the 95% range on the wearer-joining result too narrow?

Audit of [T-737](../theories/current/wearer-join.md). Written before any of the intervals below was computed.

## Suspected error

T-737 reports that a tag wearer starts a coda 2.54 times as often in the second after another voice's coda begins, with a date-jackknife 95% range of **2.24–2.87** (standard error 0.0627 on the log scale). The [summary page](../theories/current/joining-summary.md) repeats that range beside much wider ones from other recordings.

A yes/no cue seen at 262 of 959 starts cannot be measured much better than about 0.07, even if all 959 starts were independent. Starts on one date share whales and circumstances, so grouping by date should not make the estimate *more* certain. One date supplies 378 of the 959 starts.

## Closest result and shared encounters

- T-737 (@Takexito) and its recounts in [#740](https://github.com/DenisSergeevitch/whales2human/pull/740) and [#865](https://github.com/DenisSergeevitch/whales2human/pull/865) confirm the estimate. None checks the range.
- @abarsegov's 1.54–2.93 is for a narrower cue on the same tags. [#1674](https://github.com/DenisSergeevitch/whales2human/pull/1674) tests shuffle comparisons, not ranges.
- All 14 dates of S19A are shared with those pages. This adds **no encounter** and cannot replicate anything.

## Already seen

The published numbers on the T-737 page and replay guide, including the standard error 0.0627. The figure of about 0.07 is a rough hand calculation from the published counts. No interval below has been computed.

## Two explanations

1. **The method fails here.** With 14 very unequal dates the jackknife with ±1.96 gives ranges that are too narrow in general.
2. **An unlucky draw.** The method is sound on this design, and this one standard error happened to come out small.

They differ in how often the method covers a *known* true value on this same design.

## Data and model

[S19A](../SOURCES.md#s19a-retagged-deployment) and the dates of [S01](../SOURCES.md#s01-dominica-dialogues), checked by [wearer-join.sha256](wearer-join.sha256). T-737's own code builds the 1,002 silences, risk sets and five covariates, unchanged. Same penalty (1).

**Gate.** Before anything else the run must give 959 starts, cue coefficient 0.931412, jackknife standard error 0.062694 and range 2.2446–2.8699. Otherwise stop.

## Part A · Other ranges for the same estimate

| Name | How |
| --- | --- |
| model | inverse of the penalised information, ±1.96. Treats every start as independent |
| profile | profile of the penalised likelihood, drop of 1.92. The method T-737 used for May 2018 |
| date sandwich | scores summed by date, factor G/(G−1), t with G−1 degrees of freedom |
| date jackknife, t | the published standard error with t instead of 1.96 |
| wearer jackknife, t | leave out one whale (`IDN` of the wearer rows) at a time |
| date bootstrap | 2,000 draws of 14 dates, 2.5 and 97.5 percentiles |

## Part B · Coverage on a known truth

Keep every risk set and covariate row. At each start, draw which silence ends, with probability proportional to exp(x·β). β is the fitted vector. In date *d* the cue coefficient is 0.931412 + N(0, τ²).

- **World 0:** τ = 0, every date alike.
- **World 1:** τ = 0.3, dates differ.

2,000 studies per world, seed 20261222. For each, refit and form the published range (date jackknife, ±1.96), the same with t, the model range and the date sandwich with t. Coverage is the share of ranges that contain 0.931412. Also report where the observed ratio of jackknife to model standard error falls among the ratios in each world.

Limit: risk sets stay fixed, so a redrawn start does not change who is at risk later.

## Decision, fixed now

- **Too narrow here** if the published standard error is below the model one. If it is not, the suspicion is wrong, and we say so.
- **The method, per world.** *Fails* if the Monte Carlo 95% interval of its coverage lies wholly below 93%. *Adequate* if wholly above 93%. Otherwise *unresolved*.
- **An unlucky draw** if it is too narrow here and the method is adequate in world 0.
- **T-737's direction** stands if the lowest lower end among the six ranges of part A is above 1. If not, the page needs a stronger correction than its range.
- **Replacement range.** The widest of profile, date sandwich, date jackknife with t and wearer jackknife with t. Chosen now so that it cannot be picked for its value.

T-737's frozen verdict uses the upper end of this range only to refute, so its *supported* cannot change through this audit.

## Attempts to break the answer

- A second program that builds silences, covariates and the fit without importing T-737's code or the first program.
- Drop the penalty. Drop the date with two starts. Drop the busiest date.

Nothing here can show that a whale reacts to another.
