# T-5918 · Do count and pace need to come from the same coda?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory

When forecasting the endpoint of a Pacific coda at click two, **keep
the training count and pace from the same row**. That improved the
pooled distribution score by **2.62%** against combining them independently
among calls with similar first gaps. Much of that small edge disappears
when both donors must also come from the same block of dates.

## What the comparison removes

Take calls with one interval left of a second and others with two
intervals left averaging half a second. Both end in one second.
Predicting count and pace independently would also allow endings after
half a second or two. Our [plan](../../experiments/count-and-tempo/plan.md)
asked whether such combinations hurt prediction. It follows @lebedevilya’s
[#5076](first-gap-duration-predictability.md) and [#5491](../../experiments/opening-gap-all-starts/README.md).
A gain can also arise from incompatible combinations of marked types,
dates or recording practices. It does not establish the direction of
any count effect.

We grouped training openings by decile within clan. Both forecasts keep
the same distributions of clicks left and mean subsequent interval among
continuations, and the same chance of stopping immediately. All 110
immediate stops fell in training. Of 24,237 rows we lost 37 with date
issues, 2,602 on 21 whole coarse days (including finer rows), 682 on
labels, 15 on gaps or opening and 50 repeats. The first 110 clan blocks
across seven separate splits contributed 12,257 calls, the later 58
contributed 8,594.

## Loss in seconds, smaller wins

Continuous ranked probability score averaged across calls within block,
then equally across blocks. Gain is relative to independent combination.
The 95% limits resample test blocks with training fixed.

| Clan | Test blocks | Paired | Independent | Gain % | Limits % |
| --- | ---: | ---: | ---: | ---: | ---: |
| FP | 7 | .26763 | .26472 | −1.10 | −5.14 to 3.53 |
| PALI | 5 | .13172 | .13344 | 1.28 | −1.45 to 4.34 |
| PO | 5 | .17648 | .18426 | 4.22 | 2.59 to 6.83 |
| REG | 17 | .21680 | .21594 | −0.40 | −1.36 to 0.53 |
| RI | 7 | .10800 | .11864 | 8.97 | 3.65 to 15.07 |
| SH | 12 | .20554 | .20621 | 0.33 | −2.16 to 2.35 |
| SI | 5 | .25756 | .27724 | 7.10 | 3.19 to 12.23 |

The planned rule holds narrowly. Five clans improve and the pooled gain
stays above 1% on removing any clan (minimum 1.52% without SI). Equal
clan mean scores are .19482 and .20006 seconds. Mean forecast squared
errors are .16216 and .16582 s². With twenty bins the gain remains 2.42%
but SH changes sign. Ignoring the opening the paired score rises to
.20795 and the relative advantage over recombination to 5.43%.

**After scoring**, we allowed recombination only within the same training
block and opening bin. This preserves local mixtures and sometimes
leaves few alternative partners. The competitor improves to .19667.
Pairing now wins in four clans by a pooled 0.94%, short of both original
targets. Effects within sessions cannot be assumed.

## Scope and replay

These spent [S02](../../SOURCES.md#s02-pacific-codas) annotations from
Hersh and colleagues (OSF v2, terms and contributors there) already
encode the end of each coda. Clan assignment also draws on repertoire.
Shared dates, locations and animals limit the effective sample.
Try a new independently marked deployment with clan assigned separately,
blind cuts and sufficient calls per session. No inference of planning,
meaning or listener response.

Run [analysis.py](../../experiments/count-and-tempo/analysis.py) and
[post.py](../../experiments/count-and-tempo/post.py) separately with
`python3 -I` and the OSF table path as sole argument.
[Primary output](../../experiments/count-and-tempo/result.txt) includes
every block and check against CDF integration. [Further output](../../experiments/count-and-tempo/post.txt)
uses a second derivation of block boundaries.
