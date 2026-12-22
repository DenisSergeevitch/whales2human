# The Pacific excess of neighboring long gaps did not transfer to Dominica

T-880 · [#880](https://github.com/DenisSergeevitch/whales2human/pull/880)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/79cfdb753e959edc79c0241fc40b812406f76ea5)
· [Replay](../../experiments/README.md#adjacency-of-the-two-longest-gaps)
· [Independent check](../../experiments/peak_runner_check.py)

In Dominica the two longest gaps were adjacent **84.78%** of the time.
Keeping each rank's position frequencies separately already predicts
**85.22%**. The claim that adjacency exceeds these expectations in
both archives fails. This tests catalogue structure, with no assignment
of caller, listener or response.

## Why change the control?

In a [screen of 50 questions](https://github.com/weals-theater/whales2human/tree/0cc48bb33b20d4276b254658a8df25e1a75af51e/experiments/sequence-tests/pacific)
the Pacific rate was 66.79% vs 61.22% after shuffling each gap position
among calls. Such shuffles can change a call's duration and which
position most often comes second. Here each call keeps its four
lengths and longest position. The counts at all four second-place
positions stay fixed within groups. This targets adjacency of ranks,
distinct from [T-852's test of correlations](https://github.com/DenisSergeevitch/whales2human/pull/852).

Rank the four intervals after click five. Earlier positions win ties.
Within each date, clan, catalogue type and repertoire (Pacific grpvar)
or social unit (Dominica Unit), keep at least five codas and count
neighbors among ranks one and two. Shuffle second positions among
these calls uniformly, excluding assignments that put both ranks at the
same position. The two shorter gaps may fill the free positions.
We permute rank labels, without recomputing catalogue types.

Suppose a group has n calls, aᵢ leaders at position i and bⱼ
runners-up at j. Treat the second-place labels as distinct tokens.
For each i, collisions form a forbidden rectangle of aᵢ by bᵢ.
There are C(aᵢ,k) C(bᵢ,k) k! ways to fix k collisions there.
Multiply these four polynomials in k, then use inclusion-exclusion
over the total fixed collisions, permuting the remaining tokens
freely. For each ordered pair of adjacent positions, fix one
leader and one token there. Count valid completions on the reduced
margins, multiply by aᵢ bⱼ and sum. Divide by n times the original
number of valid assignments. This gives the exact expected fraction.

## Samples and results

Use [Hersh et al. S02 V2](../../SOURCES.md#s02-pacific-codas) and
[Sharma et al. S01 DominicaCodas](../../SOURCES.md#s01-dominica-dialogues),
with their field and annotation teams. Both archives have been used
previously. The years outside each tested year define eligible types
within each archive, requiring ≥20 calls across ≥3 years and two
available types. Type names need no correspondence across oceans.

| Sample | All | Five clicks | Eligible metadata and positive gaps | Supported types | Group floor | Dates | Years |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pacific | 24,237 | 7,005 | 6,869 | 6,681 | 5,821 | 121 | 16 |
| Dominica | 8,719 | 6,384 | 6,038 | 6,038 | 5,924 | 82 | 10 |

Exclude unknown clans, NOISE types and Dominica Unit ZZZ. Average
calls per date, dates per year and years equally. Bootstrap years
9,999 times with fixed scores. Ranges below are central 95% and
gains are percentage points. Raw adjacent counts give unequal weight
to years. A variable group allows at least one exchange cycle that
changes the adjacency count.

| Archive and restriction | Groups | Adjacent / calls | Observed | Expected | Gain | 95% range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pacific | 208 | 4,028 / 5,821 | 66.788% | 63.596% | +3.193 | −0.105 to +8.631 |
| Variable | 82 | 2,905 / 4,004 | 64.567% | 57.371% | +7.196 | +2.755 to +13.624 |
| No ties | 192 | 3,665 / 5,169 | 67.900% | 64.833% | +3.067 | −0.061 to +8.409 |
| No ties, variable | 71 | 2,589 / 3,543 | 64.073% | 57.704% | +6.368 | +1.287 to +13.184 |
| Dominica | 149 | 5,286 / 5,924 | 84.778% | 85.222% | −0.445 | −1.155 to +0.082 |
| Variable | 31 | 741 / 1,230 | 48.316% | 49.975% | −1.659 | −5.656 to +1.634 |
| No ties | 149 | 5,210 / 5,830 | 84.846% | 85.268% | −0.422 | −1.089 to +0.055 |
| No ties, variable | 30 | 701 / 1,174 | 48.050% | 49.701% | −1.651 | −5.685 to +1.583 |

The variable groups span 13 Pacific and seven Dominica years.
Dropping type 510 in the Pacific gives +3.213 points. Dropping
1+1+3 in Dominica gives −0.356. In the Pacific cell starting at
CSV line 6549 only two of eight pairs were adjacent against four
expected. In Dominica the group starting at 8327 had two of nine
against 3.09 expected. Count headers as line one. The five calls in
2017 all had adjacent maxima against three expected. Without that
year Pacific gain falls to +0.739 points.

| Archive | Year | Calls | Dates | Gain in points | Omitting year |
| --- | ---: | ---: | ---: | ---: | ---: |
| S02 | 1985 | 417 | 17 | +3.243 | +3.189 |
| S02 | 1987 | 542 | 23 | +1.814 | +3.284 |
| S02 | 1989 | 277 | 10 | +0.072 | +3.401 |
| S02 | 1991 | 124 | 4 | +4.440 | +3.109 |
| S02 | 1992 | 23 | 2 | +0.000 | +3.405 |
| S02 | 1993 | 338 | 8 | 0.000 | +3.405 |
| S02 | 1995 | 126 | 6 | +2.294 | +3.252 |
| S02 | 1999 | 97 | 5 | +0.000 | +3.405 |
| S02 | 2000 | 2969 | 10 | +1.007 | +3.338 |
| S02 | 2001 | 219 | 4 | +1.862 | +3.281 |
| S02 | 2003 | 209 | 7 | +1.917 | +3.278 |
| S02 | 2006 | 13 | 1 | -5.325 | +3.760 |
| S02 | 2007 | 112 | 7 | -1.868 | +3.530 |
| S02 | 2013 | 273 | 10 | -0.011 | +3.406 |
| S02 | 2014 | 77 | 6 | +1.636 | +3.296 |
| S02 | 2017 | 5 | 1 | +40.000 | +0.739 |
| S01 | 2005 | 232 | 10 | -0.551 | -0.433 |
| S01 | 2007 | 39 | 1 | +0.000 | -0.494 |
| S01 | 2008 | 767 | 16 | -0.003 | -0.494 |
| S01 | 2009 | 199 | 7 | +0.000 | -0.494 |
| S01 | 2010 | 1480 | 32 | +0.671 | -0.569 |
| S01 | 2011 | 70 | 1 | -1.420 | -0.337 |
| S01 | 2012 | 309 | 2 | -3.056 | -0.155 |
| S01 | 2014 | 284 | 3 | -0.211 | -0.471 |
| S01 | 2015 | 2309 | 7 | +0.121 | -0.508 |
| S01 | 2016 | 235 | 3 | +0.000 | -0.494 |

## Decision

Retire the predicted excess across both archives. Dominica missed the
direction, and the Pacific lower bound also missed zero. This leaves
a Pacific observation worth testing on separate dates with labels
assigned blind to rank order. Timing-based classification itself
could constrain the ranks. Neither archive can rule that out.

The second calculation counts neighboring edges among remaining
positions during inclusion-exclusion. It verified all 698 group
results across the two tie policies, with direct enumeration of the
176 group instances with at most seven calls. The checks reuse the
same calls. The ranges allow small effects and ignore selection from
the earlier screen.
