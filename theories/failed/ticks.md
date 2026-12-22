# Allowing skipped beats lost to the latest gap on sixth-click forecasts in two archives

T-698 · [#698](https://github.com/DenisSergeevitch/whales2human/pull/698) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan 58ac781](https://github.com/weals-theater/whales2human/commit/58ac781f7e6b692925b4a89adacdc0c225209c4e) · [Replay](../../experiments/README.md#skipped-beats-before-click-six) · [Independent code](../../experiments/ticks_check.py)

**Retire the general rule.** A fitted clock allowing two or three
beats between clicks did worse than simply using the latest gap.
The smaller Galápagos comparison was nearly tied. A planned subset
favored the fitted clock, with uncertainty spanning zero.

## Three chances for every forecast

At click five, require four opening gaps of at least 30 ms. Each
rule gives three windows centered one, two and three periods after
that click, each ±10 ms inclusive. Score a hit if the next marked
gap falls in any window. All periods are at least 30 ms so the
windows do not overlap.

For each vector of four integers from one to three with at least
two ones, fit the period by least squares through the origin,
bounded below at 30 ms. Choose minimum squared error on the observed
four gaps, breaking ties by fewer total beats then lexicographic
order. Compare using the arithmetic mean, median or last gap as
period. No training or final length feature. A check using exact
fractions evaluated squared residuals directly and reproduced all
9,396 period vectors and hits.

| Archive | Rows | Invalid date | Prefix excluded | Issued | Missing fifth gap | Scored | Dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Hersh et al. S02 v2](../../SOURCES.md#s02-pacific-codas) | 24,237 | 36 | 8,052 | 16,149 | 6,910 | 9,239 | 226 |
| [Beguš S03](../../SOURCES.md#s03-galapagos-codas) | 687 | 0 | 363 | 324 | 167 | 157 | 21 |

Date and coda keys were unique. Missing follow-up stays unscored.
These archives were previously used, including earlier tests of
[beat correction](syntax.md) and
[hidden clicks](https://github.com/DenisSergeevitch/whales2human/pull/586).
This comparison concerns the timing of a marked continuation. No
omitted clicks, separate voices, listeners or echo paths can be
established from these marks alone.

## What survived comparison

| Mean hit rate over dates | Mean gap | Median | Latest | Fitted |
| --- | ---: | ---: | ---: | ---: |
| S02 | .3352 | .3556 | .4057 | .3657 |
| S03 | .1637 | .1750 | .2430 | .2424 |
| S02 fitted at least one skip, 2,946 calls on 181 dates | .1623 | .2050 | .2511 | .2693 |
| S03 fitted at least one skip, 123 calls on 21 dates | .1379 | .1220 | .1970 | .2414 |

S02 gave 3,715 fitted hits vs 4,286 for the latest period. By
date 59 improved, 53 tied and 114 worsened. S03 gave 31 vs 33
hits, six dates improved, seven tied and eight worsened. The
program prints all dates. We required five percentage points above
the best simple rival in each archive. We reselected the best rival
on each omission and each of 10,000 paired date bootstrap draws.

| Fitted minus best, percentage points | Gain | 95% limits | Omit each date |
| --- | ---: | --- | --- |
| S02 | −4.00 | −6.37 to −1.56 | −4.46 to −3.57 |
| S03 | −.06 | −10.33 to +8.02 | −2.56 to +3.27 |
| S02 fitted skips | +1.82 | −2.43 to +6.08 | +1.27 to +2.39 |
| S03 fitted skips | +4.43 | −7.41 to +14.01 | +2.16 to +7.16 |

Shuffle the fitted period within date and quarter-octave bands of
median opening spacing. Groups with different fits covered 8,810
and 102 calls. Of 999 shuffles, zero S02 and 687 S03 matched or
beat the real assignments. Beating shuffled periods in S02 was
insufficient against the latest gap. Reused animals, similar
recordings and sparse matches may weaken these diagnostics.

On S02 CSV line 19 the latest period of 419 ms just covered the
409 ms target. The fitted 386.75 ms missed. On line 11 twice
the fitted 48.5 ms covered 101 ms and an 81 ms latest period
missed. The header counts as line one. Fitting skips may select
cases where simple repetition is difficult. A new test could use
independent annotations of multi-beat openings on new dates.
We kept the original rule and its negative overall result.
