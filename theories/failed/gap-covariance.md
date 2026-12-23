# Six fitted gap correlations missed the simpler shared-correlation benchmark

T-852 · [#852](https://github.com/DenisSergeevitch/whales2human/pull/852)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/b68e6a997b001e4be51f27a1285f16c9fa81660f)
· [Screen](https://github.com/weals-theater/whales2human/tree/research/sequence-tests/experiments/sequence-tests/pacific)
· [Replay](../../experiments/README.md#one-correlation-or-six)
· [Independent calculation](../../experiments/gap_covariance_check.py)

**One common correlation was enough to match the more detailed model
on these Pacific catalogue labels.** Allowing the four click gaps to
vary together helped compared with treating them independently. The
six pairwise correlations gave 61.82% agreement, short of the shared
model's 62.46%. The margin depends on how years are weighted. The data
leave room for a small gain or loss under this procedure.

## Why challenge the screen?

In the [earlier plan](https://github.com/weals-theater/whales2human/tree/b6aa5bf1d130e02619d7be5ba066451d6fbcb318/experiments/sequence-tests/pacific)
we held out one year at a time. On 6,681 five-click codas the full
matrix raised agreement from 53.53% to 64.74% in the year-weighted
average, winning in 18 of 21 years. This was selected among 50 questions.
A common change in pace could move all four gaps together, making the
specific pairwise pattern unnecessary. This goes beyond checking
[near collisions between labels](https://github.com/DenisSergeevitch/whales2human/pull/710)
by asking which fitted directions of variation travel to other areas.

We reused [Hersh, Gero, Rendell, Cantor, Weilgart and colleagues'
S02 archive](../../SOURCES.md#s02-pacific-codas). Of 24,237 codas, 7,005
had five clicks and 136 of these lacked a clan label. For each of the
remaining 6,869, exclude its area code and the five calendar years
centred on its year from training. Require ≥20 training examples in
≥3 years per type and ≥2 such types. Skip the 238 with a type outside
their library. The primary test covers 6,631 codas in 23 areas on
184 dates in 21 years. All views of a date are excluded from its fit.
Unique date, repertoire and coda-number keys check row identity. They
cannot settle whether different recordings contain the same event.

## Forecast and controls

After click five use the four log gaps in seconds. Each candidate type
has a template of four coordinatewise training medians. With equal
priors choose the closest template by squared Mahalanobis distance,
breaking ties by lexical type. Estimate a common matrix of second
moments around the corresponding training templates. Keep the four
diagonal entries and shrink the six correlations 20% toward zero.

- **Shared** replaces those six correlations by their mean. This is a
  control for broad co-variation. A single changing pace need not give
  exactly equal correlations.
- **Diagonal** discards all correlations.
- **Type diagonal** averages each type's own four second moments with
  the pooled diagonal, then adds the log determinant to its squared
  distance. It allows different spreads for different labels.

Accuracy averages calls within date, dates within year, then years
equally. Intervals resample those years 9,999 times on the fixed
predictions. Training sets overlap. The intervals describe sensitivity
to the observed years and do not correct for screening many questions.

| Comparison | Full | Control | Gain in points | 95% range in points | Year wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shared, primary | 61.821% | 62.456% | −0.634 | −2.180 to +0.357 | 9/21 |
| Diagonal | 61.821% | 53.399% | +8.422 | +3.261 to +12.812 | 18/21 |
| Type diagonal | 61.821% | 56.505% | +5.317 | −0.270 to +10.187 | 16/21 |
| Shared, raw seconds | 64.175% | 62.882% | +1.293 | −1.060 to +4.304 | 8/21 |
| Shared, earlier years only | 60.664% | 60.666% | −0.003 | −2.385 to +1.863 | 6/16 |

The seconds test keeps all 6,631 cases. Requiring earlier years at
least three years away leaves 4,738 on 112 dates across 16 years.
It excludes 1,738 for too few types and 393 outside the library.

## How 38 extra matches turn into a loss

The full model matched 4,798 calls, shared 4,760. They agreed with
the label together on 4,713 calls and both missed on 1,786. Full alone
matched 85 and shared alone matched 47. Pooling calls gives full a
0.573 point lead. The largest area by rows, CHL_N, supplied 31 of
the 38 net extra matches. Dropping that area's 3,069 rows leaves
a year-weighted difference of −0.676 points. Dropping the area with
the most dates, GAL with 104, leaves −2.014 points. These omissions
remove test rows while keeping the original predictions.

The yearly contrast is sensitive to one call in 2011. On CSV line
19394, counting the header as line one, full chose type 59 and shared
matched 53. The six other cases that year had equal correctness.
Omitting 2011 changes −0.634 to +0.048 points, still well below the
planned two points. In the other direction, line 415 had type 513.
Full matched and shared chose 59. Here are all yearly differences,
in percentage points. The last column drops the indicated year.

| Year | Calls | Dates | Full minus shared | Other years |
| --- | ---: | ---: | ---: | ---: |
| 1978 | 8 | 1 | +0.000 | -0.666 |
| 1985 | 504 | 20 | +0.389 | -0.686 |
| 1987 | 665 | 24 | +0.339 | -0.683 |
| 1989 | 278 | 11 | +0.297 | -0.681 |
| 1991 | 151 | 7 | -1.020 | -0.615 |
| 1992 | 57 | 7 | +0.000 | -0.666 |
| 1993 | 381 | 14 | -0.209 | -0.656 |
| 1995 | 143 | 8 | +0.417 | -0.687 |
| 1999 | 143 | 11 | +1.763 | -0.754 |
| 2000 | 3043 | 14 | +0.866 | -0.710 |
| 2001 | 248 | 8 | -2.636 | -0.534 |
| 2003 | 261 | 7 | +0.573 | -0.695 |
| 2006 | 17 | 1 | +0.000 | -0.666 |
| 2007 | 153 | 10 | -2.147 | -0.559 |
| 2008 | 21 | 5 | +0.000 | -0.666 |
| 2010 | 5 | 3 | +0.000 | -0.666 |
| 2011 | 7 | 1 | -14.286 | +0.048 |
| 2012 | 7 | 2 | +0.000 | -0.666 |
| 2013 | 375 | 15 | +1.319 | -0.732 |
| 2014 | 155 | 14 | +1.012 | -0.717 |
| 2017 | 9 | 1 | +0.000 | -0.666 |

## Decision and limits

Retire the prediction that the full model beats the three controls
in the primary comparison. The primary difference failed the frozen
direction and magnitude. The raw-seconds reversal cannot rescue it.
Use a shared-correlation control in future comparisons.

An independent implementation reproduced eligibility, labels, all
four predictions for each row in each variant and the weighted results.
Both implementations use the same archive. Type assignment itself
used timing and may include all test dates. Conditioning on a represented
type is retrospective. There is no independent type truth, caller or
listener assignment, or behavioral outcome here. To revisit the claim,
freeze the label definitions and the models before acquiring separately
annotated recordings from other areas.
