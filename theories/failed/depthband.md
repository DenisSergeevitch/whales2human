# T-734 · Can a brief rise in pressure fluctuations locate a marked nonwearer start among three times?

The correct time won **159/525 then 78/188**. Equal-date rates were 30.94% and 46.81%, so only the later set passed 40%. Only 18 later hits survived both 0.2 s timing shifts. Retire this rule.

[Plan](../../experiments/depthband-plan.md) · [Replay](../../experiments/README.md#depthband) · [#734](https://github.com/DenisSergeevitch/whales2human/pull/734) · @weals-theater with OpenAI Codex · 2026-12-21

An exploratory test for [T01](../current/dive-intention.md), related to [#286](https://github.com/DenisSergeevitch/whales2human/pull/286), [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) and [#653](https://github.com/DenisSergeevitch/whales2human/pull/653). These recordings have been studied repeatedly. We kept the original score and decision requirements. Extra descriptive checks after scoring do not change them.

## Could a listener's pressure trace give away a call?

A short disturbance at the time of a call could make the recorded depth trace less smooth. Movement during a bout or surface waves could do the same. At each nonwearer onset compare three candidate times, five seconds before, the marked start and five seconds after. This retrospective test uses future data. It cannot make a live prediction or identify a source of the disturbance.

For each time split the preceding two seconds and the subsequent two seconds separately into four half-second bins. Average pressure depth in each bin. With means a, b, c and d, roughness in metres is the mean of the absolute values of a − 2b + c and b − 2c + d. Rank candidates by roughness after minus roughness before. This cancels a constant slope on equally spaced bin centres. Native sample counts can differ at 12.5 Hz. This score is neither acceleration nor a direct measure of a body movement.

The largest increase wins, sharing credit if tied. There were no shared centre wins. Prior uses only the preceding roughness. Displaced repeats the triplet 15 s earlier. The first five dates are development. The last five use the same rule. Each row counts wins.

| Date | Tag | Starts | 5 s before | Actual | 5 s after | Prior | Displaced | Wearer hits / starts |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-24 | 114b | 21 | 8 | 8 | 5 | 5 | 6 | 10/27 |
| 2014-04-29 | 119b | 38 | 16 | 11 | 11 | 16 | 7 | 4/15 |
| 2015-03-19 | 078a | 98 | 35 | 24 | 39 | 34 | 27 | 15/59 |
| 2015-03-26 | 085a | 174 | 55 | 57 | 62 | 61 | 54 | 62/165 |
| 2015-03-31 | 090b | 194 | 76 | 59 | 59 | 65 | 59 | 10/25 |
| 2015-04-01 | 091a | 48 | 19 | 20 | 9 | 12 | 12 | 10/35 |
| 2015-04-07 | 097a | 25 | 10 | 10 | 5 | 12 | 10 | 4/11 |
| 2015-04-10 | 100b | 87 | 36 | 33 | 18 | 28 | 32 | 12/38 |
| 2016-05-12 | 133a | 10 | 2 | 7 | 1 | 1 | 5 | 7/20 |
| 2016-05-13 | 134a | 18 | 4 | 8 | 6 | 4 | 5 | 4/11 |

| Equal-date rates | Development | Later |
| --- | ---: | ---: |
| At marked onset | 30.94% | 46.81% |
| Prior roughness only | 33.83% | 27.48% |
| Triplet 15 s earlier | 27.20% | 35.91% |
| Wearer starts | 33.34% | 33.58% |
| Clock 0.2 s earlier | 40.13% | 33.38% |
| Clock 0.2 s later | 34.49% | 36.39% |
| Disjoint triplets | 33.06% | 44.74% |
| No competing click | 32.33% | 47.92% |

## Why the later advantage is insufficient

Both sets exceeded the 50 cases and four dates required. Success also required ≥40% on each set, exceeding one third on most dates and beating both prior and displaced controls by ≥3 percentage points. Just one development date exceeded one third. All five later dates did. Omitting any one date gives 29.15–32.55% then 41.01–49.03%.

If each of three positions can equally serve as the correct one, rotate all answers on a date together. Across the 243 configurations per set, 197 then 6 met or exceeded the observed date mean. This calibration requires exchangeable positions. Common movement trends and nearby calls could violate that assumption. The later comparison is suggestive on reused dates and failed to generalize across sets.

After scoring, intersect the actual wins with both planned clock perturbations in the case output. Only **56/159 and 18/78** remained wins with both changes. The shifts are stress tests, not estimates of clock error. On S19A line 3404 the respective rises were −2.49, +28.50 and −40.32 mm. On line 3408 the earlier time won by just 1.17 mm over the true onset. The shift results make it risky to infer a sharp response.

## Coverage

There were 657 / 256 nonwearer starts (3,872 / 1,537 clicks). Exclude 132 / 67 with a competing marked start within 0.25 s on either side and 0 / 1 without full finite coverage for all comparisons. This leaves 525 / 188 in 53 / 31 recording segments. Other marked starts may fall in the comparison windows. Dropping starts with a reconstructible click by another row within 0.25 s of onset leaves 382 / 167, using up to 40 gaps per row. Greedily separating starts by 14 s leaves 171 / 73 with nonoverlapping primary triplets.

Among 391 / 174 wearer starts (2,142 / 1,010 clicks), exclude 45 / 6 disputed credits, 55 / 51 close starts and 0 / 2 without full coverage. The comparison retains 291 / 115 in 39 / 23 segments. A wearer can produce a call while moving differently from a potential listener.

## Attribution and decision

Use [Assayag et al. and DSWP, S19A](../../SOURCES.md#s19a-retagged-deployment) with [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture). Require agreement of Focal and the local wearer code 1. A nonwearer label makes the tag wearer a possible recipient. The [T-207 screen](../../experiments/translator/README.md#selection-and-motion-labels) and its five additional pairs identify disputed wearer credits. Do not use them as wearer controls. Keep all starts as potential competitors. A role does not identify an individual. We cannot resolve direct paths, echoes, travel times, hearing or missing annotations. No time gap proves silence.

One view per date keeps duplicate tags out of the score. Recording segments need not be independent encounters. Individuals recur across dates. The later recordings are already used and cannot provide fresh replication. This retrospective timing test cannot separate a body movement from tag motion or pressure noise.

OpenAI Codex designed, implemented and replayed this analysis twice with identical output. A separate implementation with integer time indices, direct four-bin arithmetic and explicit ranking reproduced all 1,119 triplets across the two roles, including controls, within 1e−8. This checks arithmetic on the same recordings. Check synchronized clocks and independent sensor channels in new encounters.
