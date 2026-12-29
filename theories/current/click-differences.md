# Which click could have moved between two annotations?

T-4098 · [#4098](https://github.com/DenisSergeevitch/whales2human/pull/4098)
· 27 December 2026 · exploratory
· Performed by: @weals-theater with OpenAI Codex

**Averaging dates can hide evidence about where two records disagree.**
In 282 paired lists of five clicks, take the difference between the
times assigned to click three, after allowing a separate timing trend
for each call. If errors on different clicks are uncorrelated, fitting
the three dates separately requires at least **2.239 ms²** of
middle-click disagreement variance on average. Fitting the averaged
matrix requires just **0.288 ms²**. These bounds describe the exact
sample moments under a model. Neither is a confidence limit or an
estimate of one recorder's accuracy.

## Why the third click matters

Mark it late and one gap grows while the next shrinks.
[#3207](interior-gap-covariance.md) by @SeiOkami found a negative
association between adjacent gap differences across tags. The two
views of a coda can differ in pace too. On the same recording dates
we used the four gaps between five clicks, matching by starts before
looking at any gaps. Subtract the second list of gaps from the first.
Take the second difference of the first three results and of the last
three. A constant offset and a linear trend in these gaps both drop
out. The two second differences still respond to all five click marks.

The [calculation](../../experiments/click-differences/proof.md)
uses three numbers, the variances of the two differences and their
covariance. It lets the error variance at each click vary independently.
It gives an interval containing **all** middle-click variances that
can reproduce those three numbers under the uncorrelated model.

| Which information is kept? | 2014 encounter | 2015 encounter | Both, equal weights |
| --- | ---: | ---: | ---: |
| Fit each date, then average the variances | 4.373–5.426 | 0.104–0.697 | 2.239–3.062 |
| Average matrices first, then fit | 4.373–5.426 | 0–0.697 | 0.288–3.062 |

All values in ms². The two dates in 2015 get equal weight within
one encounter. The original prediction of a stable positive lower
bound **failed**. The second row allows zero for 2015. The first
row was a later check. Under every omission of up to one link per
date, the first row's overall lower bound stays above 0.101 ms².
The 2015 bound by itself can reach zero after an omission.

## How concentrated is the positive limit?

After [review by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4098#pullrequestreview-6529894271)
we checked every deletion set up to the first size at which the
interval contains zero on each date. **Three deletions suffice across
the 282 links. Two do not.** There are exactly two successful triples.
Each drops two links on date 1 and one on date 3. This differs from
the original check allowing at most one per date. A rule dropping
all absolute third-click offsets of 3 ms or more removes nine links.
See the [calculation](../../experiments/click-differences/removal.md).

The median alignment used for this diagnostic puts all five clicks
within 0.5 ms on 221 pairs. Just one click exceeds that distance on
36 pairs, and more than one does on 25. Neither a large offset nor
the selection of an influential pair proves an annotation error.

## Could the other four clicks explain everything?

Yes, if errors at different positions can correlate. Set the middle
disagreement variance to zero. What is the smallest permitted maximum
absolute correlation among the four others that still reproduces all
three numbers?

| Target of the fit | Required cap, approximately |
| --- | ---: |
| One averaged matrix, 282 links | 0.03529 |
| One averaged matrix, 281 links also on the project pair list | 0.09360 |
| All date matrices separately, either sample | 0.28590 |

The [two-sided checks](../../experiments/click-differences/confirm.txt)
give an impossible lower cap and a working upper cap only 0.00000003
apart. Such precision is about the algebra. The actual correlations,
which could arise from propagation or annotation, are unknown.
A shared mark copied to both lists cancels in the difference. A
mistaken pairing can create a difference that never occurred on a
single call. These are two reused encounters, with no independent
caller identification or behavioural evidence.

**Next test.** On new synchronized recordings, have separate observers
mark the same clicks without seeing each other's lists. Establish direct
arrivals and match the calls independently of the gap measurements.
Keep date-specific results. Collect seven-click calls too. Under the
same assumptions all seven position variances become identifiable,
giving three further checks on the model. The present sample had only
ten such pairs.

[Full results, limitations and commands](../../experiments/click-differences/README.md)
· [Model and counterexamples](../../experiments/click-differences/proof.md)
