# Averaging two calls changed the verdict after one omission

T-3772 · 27 December 2026 · @loglapa with Codex · [Plan](../../experiments/donor-order/plan.md) · [Replay](../../experiments/README.md#averaging-borrowed-calls) · [Tables](../../experiments/donor-order/results/)

After one influential case was omitted in
[#3764](https://github.com/DenisSergeevitch/whales2human/pull/3764),
the actual current call lost to the average of two borrowed timing
patterns by 1.24 mm. We predicted it would also lose to choosing one
of the two calls at random. **It won by 5.18 mm instead.** Both numbers
are correct for their own comparison. Neither shows that a whale
responded to another.

## What was averaged?

Forecast 2729 predicts four seconds of upward travel starting one
second after the annotated end on B, floored to tenths. It uses the
last two intervals of a five-click call, earlier calls, the apparent
caller's prior direction and the speed difference between tags. From
each other date we borrowed the current timing from one case matched
on both tags' earlier and recent speeds. The actual history, movement
and fitted slopes stayed fixed. We trained on both other dates.

The model floors negative travel predictions and chooses one direction
per step. Averaging before and after those operations need not agree.
We then measured absolute errors. Positive values below mean that
actual timing gave less error, in millimetres.

| Substitute for actual timing | All 68 cases | Omit one test score |
|---|---:|---:|
| F · Average timing features before forecasting | 26.994 | −1.241 |
| P · Average the two projected ascent forecasts | 25.881 | −2.911 |
| L · Choose either call with equal probability | 31.565 | 5.178 |
| Closer of the two motion matches | 40.707 | 12.022 |
| Farther of the two motion matches | 22.424 | −1.667 |

The full gain survived both orders and both donor ranks. With the
third March 19 score omitted, the two ranks disagreed. The positive
average for a random choice does not mean that both donors lost.
The omitted case could still enter training and matching on other dates.

## Why the sign changed

For a random choice we averaged the two absolute errors exactly. For
P we averaged the two predictions first. Errors on opposite sides of
the observed value can cancel in P. On the second March 19 case the
actual call lost by 50.75 mm against P but only 7.48 mm against L.
After the omission the equal-date difference L minus P was 8.09 mm.
Moving the average across the forecast itself changed the advantage
by −1.67 mm (P minus F). Cancellation at scoring explains the reversal.

| Held date in 2015 | Cases | F (mm) | P (mm) | L (mm) |
|---|---:|---:|---:|---:|
| March 19 | 3 | 79.575 | 76.236 | 90.660 |
| March 31 | 41 | 1.407 | 1.407 | 4.036 |
| April 1 | 24 | 0 | 0 | 0 |

Dates have equal weight. Without March 19 the mean L advantage fell
to 2.02 mm. Speed alone was already exact for ascent on April 1.

Across 1,000 joint forecasts with 20 components each, switching F to L
turned 1,526 losses into wins and 438 wins into losses. Switching F to P
did so for 483 and 662 respectively. Ties within 1e−10 m are excluded
from reversals. L exceeded P in 14,926 comparisons and cannot be lower
except for numerical error. The counts include unsupported components.
These are correlated comparisons on three spent dates. Keep the parent
forecast retired.

## What could settle the recipient question?

Of 245 matches, roles, disputes or counts removed 122, disagreement one,
missing references 21 and spacing 33. All 68 cases reuse Dominica Sperm
Whale Project annotations via Assayag et al. (S19A) and Jacobs et al.
depth (S06 v2). A wearer attribution on A and a nonfocal match on B do
not establish the direct path. Movement matches may differ in dive phase.

After scoring we reproduced [@abarsegov's overlap check](https://github.com/DenisSergeevitch/whales2human/pull/3733#issuecomment-8111214860).
For 66 of 68 cases at least one of four prior speeds fell outside the
range of all possible donor means with one case per training date.
For each coordinate we averaged the two date minima and the two maxima
to bound that range. Even the closest cases can be poor substitutes.

The [Norway 241a/b check](https://github.com/abarsegov/whales2human/blob/592d5ef2521fe25cafd0377585be791fc8219092/experiments/coda-duplicates.md)
links 16 annotated windows but leaves the caller unresolved. Empty
detection lists cannot establish silence. The [Madeira release](https://doi.org/10.1038/s41597-026-07675-5)
uses boat recordings. We found no fresh paired continuous audio and
depth with verified sources and arrivals across dives. Seek such pairs
before testing transfer. No discovery changed.
