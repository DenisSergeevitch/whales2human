# A type-specific duration threshold lost its advantage at click three

T-883 · [#883](https://github.com/DenisSergeevitch/whales2human/pull/883)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/8bcd73a9561afea355e87748c3b6a920289e81fe)
· [Replay](../../experiments/README.md#predicting-the-upper-duration-tail)
· [Independent check](../../experiments/duration_tail_check.py)

Knowing the final catalogue type helped describe unusually long
five-click calls. **When the first three clicks had to identify the
type, the advantage disappeared in the Pacific and reversed in
Dominica.** There, the type-specific rule incurred 19.66% more loss
than pooling after accounting for how much each type varies.

## What is known, and when?

In a [50-question screen](https://github.com/weals-theater/whales2human/tree/0cc48bb33b20d4276b254658a8df25e1a75af51e/experiments/sequence-tests/pacific)
on 6,681 Pacific calls, separate 90th percentiles per type reduced
loss from 0.049122 to 0.037238 compared with pooling after subtracting
each type's median. We challenged that comparison by allowing the
pooled method to account for differences in spread as well. Unlike
[T-852](https://github.com/DenisSergeevitch/whales2human/pull/852),
the target is the upper tail of total duration.

Let y be the natural log of the sum of the four intervals in seconds.
Fit templates and thresholds only on training data, separately in each
archive. Use linearly interpolated quantiles.

- **Type** uses the 90th percentile of y for that type.
- **Scaled** subtracts the type median, divides by its interquartile
  range, then takes the pooled 90th percentile. Restore the target
  type's spread and median to express the prediction on the same scale.
- **Centered** repeats the pooled procedure without rescaling.

After click five, supply the catalogue type. This is a retrospective
diagnostic because the label can depend on all four gaps. For the
early test, select a template at click three by the Euclidean distance
from the first two log gaps to their training type medians. Break
ties by lexical type. Use that selected type in every rule. Only
calls eventually reaching exactly five clicks and having a represented
type are scored. We do not predict either of these conditions, identify
a caller or listener, or infer a response.

## Coverage

[Hersh et al. S02 Pacific V2](../../SOURCES.md#s02-pacific-codas)
contains 24,237 calls. Among 7,005 five-click calls, 136 lack a clan.
Exclude the entire test area loc and all training years within one
year of the test year. Of 6,869 remaining calls, 193 had a type
outside the training library. Score 6,676 calls on 184 dates in 21 years.

[Sharma et al. S01 DominicaCodas](../../SOURCES.md#s01-dominica-dialogues)
contains 8,719 calls. Of 6,384 five-click calls exclude 279 NOISE
labels, leaving 6,105 on 92 dates in ten years. Exclude each test
year from training. All remaining types qualified. Unit identity
does not enter the rule. In both archives require a valid date,
positive intervals, at least two types, and ≥20 training examples
in ≥3 years with positive interquartile range per type. Neither
archive is new to the project. Entire test dates are excluded from
the fits. Repeated encounters and shared training records remain
possible.

## Results

For threshold q use loss 0.9(y−q) when y exceeds q and 0.1(q−y)
otherwise. Lower loss is better. Gain equals scaled loss minus type
loss. Average calls by date, dates by year, years equally. The
central 95% ranges resample whole years 9,999 times on fixed scores.
They omit the uncertainty of screening 50 questions.

| Archive and type input | Type | Scaled | Centered | Gain | 95% range | Year wins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pacific, supplied | 0.037775 | 0.041011 | 0.051945 | +0.003236 | +0.000073 to +0.008116 | 16/21 |
| Dominica, supplied | 0.025055 | 0.026892 | 0.027903 | +0.001837 | −0.001252 to +0.004386 | 7/10 |
| Pacific, click three | 0.067589 | 0.067577 | 0.072002 | −0.000012 | −0.001274 to +0.001347 | 9/21 |
| Dominica, click three | 0.026165 | 0.021866 | 0.030197 | −0.004299 | −0.007012 to −0.001755 | 1/10 |

The three-click classifier matched the assigned type in 30.17%
of Pacific cases and 74.18% of Dominica cases under these weights.
The table below shows strict exceedance rates. The target is 10%.
The loss reflects the size and direction of errors as well as their
frequency. Dominica's early Type threshold is close to the nominal
rate despite its worse loss.

| Archive and type input | Type | Scaled | Centered |
| --- | ---: | ---: | ---: |
| Pacific, supplied | 11.23% | 9.75% | 16.68% |
| Dominica, supplied | 9.59% | 12.02% | 10.47% |
| Pacific, click three | 17.52% | 17.15% | 24.61% |
| Dominica, click three | 10.06% | 8.92% | 11.59% |

Type lost to Scaled on 1,906 Pacific and 2,278 Dominica calls with
supplied labels. Using the opening, those counts were 1,847 and
3,708. The loss in Dominica can occur even with the correct type.
On CSV row 2 counting the header, the opening selects 5R3, as
assigned. Type predicts 0.319152 log seconds and Scaled 0.248032.
Both exceed the observed duration. In Pacific row 39 the opening
selects 51 for a 510 call. With the supplied label the Type threshold
also overshoots farther than Scaled.

## Sensitivity and verdicts

Removing the most populous type from evaluation leaves the two gains
at +0.003256 and −0.000022 for Pacific 510 and +0.000738 and
−0.002629 for Dominica 1+1+3. Omitting 1999 cuts the Pacific
supplied-label gain to +0.001186. Each year below shows the two
loss gains and the corresponding results after dropping that year.

| Source | Year | Calls | Dates | Supplied | Omit | Click three | Omit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S02 | 1978 | 8 | 1 | +0.001301 | +0.003333 | -0.000061 | -0.000009 |
| S02 | 1985 | 504 | 20 | +0.001367 | +0.003329 | +0.000648 | -0.000044 |
| S02 | 1987 | 665 | 24 | +0.002168 | +0.003289 | -0.001439 | +0.000060 |
| S02 | 1989 | 315 | 11 | +0.001481 | +0.003324 | -0.000704 | +0.000023 |
| S02 | 1991 | 151 | 7 | -0.000102 | +0.003403 | +0.000568 | -0.000041 |
| S02 | 1992 | 57 | 7 | +0.000876 | +0.003354 | -0.002547 | +0.000115 |
| S02 | 1993 | 381 | 14 | +0.000134 | +0.003391 | -0.002808 | +0.000128 |
| S02 | 1995 | 144 | 8 | +0.001316 | +0.003332 | +0.001196 | -0.000072 |
| S02 | 1999 | 150 | 11 | +0.044242 | +0.001186 | -0.007572 | +0.000367 |
| S02 | 2000 | 3043 | 14 | +0.001043 | +0.003346 | -0.001184 | +0.000047 |
| S02 | 2001 | 248 | 8 | -0.001978 | +0.003497 | +0.007584 | -0.000391 |
| S02 | 2003 | 261 | 7 | -0.001187 | +0.003457 | -0.002296 | +0.000103 |
| S02 | 2006 | 17 | 1 | +0.002091 | +0.003293 | -0.002123 | +0.000094 |
| S02 | 2007 | 153 | 10 | +0.001531 | +0.003321 | +0.005179 | -0.000271 |
| S02 | 2008 | 21 | 5 | +0.004514 | +0.003172 | +0.004068 | -0.000216 |
| S02 | 2010 | 5 | 3 | +0.008388 | +0.002978 | -0.000299 | +0.000003 |
| S02 | 2011 | 7 | 1 | +0.003303 | +0.003233 | -0.000658 | +0.000021 |
| S02 | 2012 | 7 | 2 | +0.004617 | +0.003167 | +0.001397 | -0.000082 |
| S02 | 2013 | 375 | 15 | -0.004087 | +0.003602 | -0.001250 | +0.000050 |
| S02 | 2014 | 155 | 14 | +0.005704 | +0.003112 | +0.000490 | -0.000037 |
| S02 | 2017 | 9 | 1 | -0.008766 | +0.003836 | +0.001568 | -0.000091 |
| S01 | 2005 | 245 | 13 | +0.003189 | +0.001687 | -0.000986 | -0.004667 |
| S01 | 2007 | 39 | 1 | +0.005088 | +0.001476 | -0.001796 | -0.004577 |
| S01 | 2008 | 784 | 17 | +0.005182 | +0.001465 | -0.001582 | -0.004600 |
| S01 | 2009 | 218 | 8 | +0.003260 | +0.001679 | -0.002016 | -0.004552 |
| S01 | 2010 | 1532 | 36 | +0.003967 | +0.001600 | -0.000956 | -0.004670 |
| S01 | 2011 | 70 | 1 | +0.007400 | +0.001219 | -0.010256 | -0.003637 |
| S01 | 2012 | 309 | 2 | -0.001380 | +0.002194 | -0.008197 | -0.003865 |
| S01 | 2014 | 285 | 3 | -0.009211 | +0.003065 | -0.011172 | -0.003535 |
| S01 | 2015 | 2321 | 7 | +0.003206 | +0.001685 | +0.001215 | -0.004911 |
| S01 | 2016 | 302 | 4 | -0.002331 | +0.002300 | -0.007241 | -0.003972 |

- **Supplied type remains open.** Loss dropped by 7.89% in the
  Pacific and 6.83% in Dominica. Both point estimates exceed the
  planned 2% threshold. The Dominica lower bound crosses zero.
- **Retire early use of this rule.** Both early differences missed
  the required positive direction. The Pacific difference is close
  to zero. Dominica's negative direction survives every year deletion.

Independent code reproduced the eligible rows, inferred types and
six thresholds per call with maximum absolute discrepancy below
7 × 10⁻¹⁶. The interval-derived labels themselves may reflect
all dates. An independent check would need labels defined without
the final two gaps and a separate collection of calls.
