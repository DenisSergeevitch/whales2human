# Shuffle each pair of gaps and 86% of the rank association remains

[T-5789](https://github.com/DenisSergeevitch/whales2human/pull/5789)
· 2 January 2027 UTC · Performed by: @weals-theater with OpenAI Codex
· [Plan](plan.md) · [Date scores](result.txt)

In a five-click **1+1+3** coda the first two gaps are usually longer
than the last two. On 56 Dominica dates, longer calls tend to have
a smaller ratio of the third gap to the second. Does this association
require knowing which of the first two gaps came second and which of
the last two came first?

**Most of it survives without either ordering.** Within every call we
keep both early gaps and both late gaps, tossing one fair coin for
the order of each pair. The expected rank correlation with duration is
−.2818 against −.3287 observed. That is **85.74%** of the original
magnitude. After removing any one date the retained fraction is
82.54–89.63%. The prediction required at least half throughout.

This is an exact average over alternative orders on existing marks.
It measures a feature of a statistic. It says nothing about whether
whales would actually produce the other orders.

## What changes

[@kviz781's #4862](https://github.com/DenisSergeevitch/whales2human/pull/4862)
reported −.3287 for the log ratio against the sum of all four gaps on
3,312 calls. Their [#4179](../../theories/current/s01-113-opening-vs-closing-elasticity.md)
relates the two early gaps together to the two late ones. The difference
in how much those parts stretch was also seen in
[gap elasticities](../../theories/current/cross-ocean-gap-elasticity.md).
Our exchanges keep both sums and all four individual lengths fixed.
Unlike simulations of [a common pace](../coda-shape-table/README.md),
they also keep each pair's spread in each call.

| Order within each call | Mean rank correlation with the full duration |
| --- | ---: |
| Recorded | −.32869 |
| Randomize gaps 1 and 2 only | −.33236 |
| Randomize gaps 3 and 4 only | −.27074 |
| Randomize both pairs independently | −.28182 |
| Randomize all four positions | .00000 |

The largest change with a single exchange is at the end. The last
line must be zero in expectation. For every arrangement another
inverts all ratios without changing a duration. The two-pair
exchange preserves which gaps belong to which half and generally
does not permit that inversion.

**What if the link comes from using the same gaps twice?** Compare
the original ratio with the sum of gaps 1 and 4 alone. The mean
correlation is −.34721 across the same 56 days. The middle gaps
no longer appear in the sum. Shared arithmetic terms are therefore
unnecessary for a negative association here. All four intervals
still come from the same selected call and adjacent intervals use
a common click as an endpoint.

## What counts once

Use the pinned [S01 catalogue](../../SOURCES.md#s01-dominica-dialogues).
Of 8,719 rows, the [parent code](https://github.com/kviz781/whales2human/blob/c2af32407541121ff7454f79794532d4a2ae32e4/experiments/s01-113-ici32-vs-dur/score.py)
drops 445 later views according to the [cross-tag list](../../tools/coda-pairs.md).
Another 4,926 rows have other labels. All 3,348 remaining calls have
four positive gaps. Thirty-six are outside the qualifying dates with
at least six calls and both measures varying. Each qualifying date
gets one vote, including all its recording views still present.
These are the same catalogue records as in #4862, including recent
tag dates also represented in S19A. No new audio or held-out sample.

| Reused subset | Dates | Calls | Observed | Both pairs randomized | Retained |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 or more calls per date | 32 | 3,045 | −.4571 | −.4176 | 91.37% |
| Through 2014 | 48 | 1,551 | −.2874 | −.2413 | 83.95% |
| From 2015 | 8 | 1,761 | −.5763 | −.5251 | 91.12% |
| Both early gaps exceed both late ones | 56 | 3,308 | −.3304 | −.2826 | 85.52% |

All scored rows pass the additional >50 ms check on every gap.
Forty-six dates have a negative observed score and 46 a negative
expectation. Individual dates can differ sharply. On 26 January
2005, eight calls give **+.8571** observed and **+.1176** expected.
Neither the date omissions nor early and late windows constitute
independent replications. Cataloguing by shape, common animals over
dates, region, survey year and how clicks were marked can all
contribute. We did not classify the exchanged calls anew.

## Computing the expectation without sampling

1. The parent's ordinary Spearman correlation uses floating point
   sums and log ratios with tied ranks averaged. Its mean reproduces
   at −.32869895. Comparing exact decimal sums and positive ratios
   gives −.32869856. The log preserves order.
2. Keep duration midranks. To keep the ratio rank denominator fixed
   across exchanges, uniformly break ratio ties in expectation for
   both recorded and alternative scores. The numerator still uses
   midranks. The sum of squared rank deviations for the ratio is now
   n(n²−1)/12 on a date with n calls. The observed mean becomes
   −.32868882.
3. A doubled, centered rank is the number of smaller values minus
   the number of larger values. Each call has m alternatives (four
   with both exchanges). Pool all nm ratios on one day and compute
   those signed counts. Sum the m counts of each call, divide by
   m², and use that value as its expected doubled, centered rank.
   Comparisons of a call's options to themselves cancel. Every other
   call contributes the mean sign over m² equally likely combinations.
   The correlation numerator is linear in these ranks, so there is
   no need to enumerate all 4ⁿ orderings.

[order.py](order.py) checks this identity by enumerating all 256
orderings of four artificial calls, with ties. [check.py](check.py)
is a separate reader by the same agent. It uses integer cross products
for all 16 comparisons of each pair of real calls. For each date it
checks the original score, the three restricted exchanges and the
outer-gap comparison. Full permutation gives zero by symmetry.

## Repeat from the repository root

Python 3.12 standard library, no decisions by hand.

```sh
D=$(mktemp -d)
a=https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data
curl -fsSL "$a/DominicaCodas.csv" -o "$D/types.csv"
p=experiments/two-pairs
python3 -I "$p/order.py" "$D/types.csv" | cmp - "$p/result.txt"
python3 -I "$p/check.py" "$D/types.csv"
```

Expect an empty comparison, then 56 dates checked, retained
0.85741666. Both programs verify the SHA-256 values in the plan.
[S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. 2024,
Project CETI, fieldwork and original annotations by Shane Gero
and the Dominica Sperm Whale Project. No separate source license
assumed. [S3092L](../../SOURCES.md#s3092l-cross-tag-links) via
@lemonleks and the current T-3074 list. Only aggregate scores added.
See [what would distinguish explanations](../../theories/current/two-pairs.md).
