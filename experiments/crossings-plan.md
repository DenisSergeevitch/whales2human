# Can five opening cues beat transferring the next interval directly?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

These are the five unresolved [crossings](https://github.com/weals-theater/whales2human/blob/97639483678c911d4da0b50276bd02feb87e31c3/experiments/cue-tests/all.tsv)
from 50 comparisons. We know the original scores, the two date
formats in Dominica, these archives from other questions and
[#885](https://github.com/DenisSergeevitch/whales2human/pull/885).
We have not scored the controls or transfers below.

At click five, conditional on six marks, let a through e be log
intervals in seconds, t the log sum of the first four raw intervals.
Preserve the original added cue and target in each row.

| Key | Cue | Target |
| --- | --- | --- |
| three-step-wave | −abs(d−a) | −abs(e−b) |
| even-relay | d−b | e > max(a,c) |
| rank-hollow | min(a,d)−max(b,c) | −abs(e−(b+c)/2) |
| hinge-repeat | abs(d−a) | (c−b)(e−d) > 0 |
| horizon-step | max(b,c)−max(a,d) | abs(e−(c+d)/2)−abs(e−(a+b)/2) |

Train separately on [S01 DominicaCodas](../SOURCES.md#s01-dominica-dialogues)
and [S02 v2](../SOURCES.md#s02-pacific-codas). Test each on the other
and on [S782M Mediterranean](https://osf.io/download/hvj6k/)
(SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`).
Also test both on [S03](../SOURCES.md#s03-galapagos-codas), excluding
any dates occurring anywhere in S02. These are separate test archives,
used previously on other tasks. Use valid dates with ≥2 qualifying
rows, six or more clicks and positive finite first five gaps. Infer
S03 eligibility from the five gaps alone. Ignore types and labels.

Fit ridge with training population scaling, free intercept and
slope penalty 10. Reproduce a,b,c,d,t with and without the cue.
Repeat adding the three absolute consecutive changes to both fits.
A rival uses no fitted cue. Take the 25 nearest training rows in
a,b,c,d standardized by training SD, squared Euclidean distance,
ties by CSV order. For each test row substitute each donor e into
the target, retaining that test opening. Predict the median or
binary event rate. This respects the target's dependence on known
intervals. Also use the training median or prevalence. The d−b
cue is already a linear combination. Any ridge gain for it can
reflect the penalty alone.

Average absolute errors or clipped Brier losses by date, then dates
equally. Require ≥30 cases on ≥5 dates and ≥8 per binary class.
Retire each proposed transfer if the stronger fit with the cue
fails to beat the stronger base, donor or constant on any supported
transfer. Advance only if supported on all six transfers with ≥1%
gain over every rival, positive gains after every date omission and
positive lower 95% limits in 9,999 bootstrap draws of scored dates.
Otherwise open. Preserve all five decisions, an individual miss and
an independent recount. No sender, listener, endpoint prediction
or adjustment for multiple comparisons.
