# T-4274 · How much of a click-count repeat survives a local exchange?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[Question and example](../../theories/current/count-bursts.md) ·
[PR](https://github.com/DenisSergeevitch/whales2human/pull/4274)

**The broad rank result reproduces. The five-point local repeat
prediction fails.** When we exchange just two successive calls of
the same role at a time, even the original rank score changes
little on average. A direct copying mechanism and a slowly changing
repertoire could both survive such a restricted exchange.

## Run

From the repository root with Python 3.12.14, NumPy 2.3.5 and
SciPy 1.16.2, supply a local path in place of `S19A.csv`.

```sh
python -I experiments/count-bursts/bursts.py S19A.csv
python -I experiments/count-bursts/score.py S19A.csv
```

[Dominica Sperm Whale Project](../../SOURCES.md#s19a-retagged-deployment)
recordings via Assayag, Gero, Paradise and Diamant,
[retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Separate data terms unclear, link only. The programs verify the
[planned hash](plan.md#locked-input-and-reproduction) and
[@lemonleks's linked views](../../tools/coda-pairs.md),
[register](../../tools/coda-pairs.csv) SHA-256 after LF normalization
`61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.
All dates have been used. Related S01 records overlap and add no
replication. This is a retrospective check of recording order.

## First calculation

Times below are local commit and calculation times in UTC. The public
supplement links were added later. The [main plan](https://github.com/weals-theater/whales2human/blob/f910f4cbff26f0da05ba27bbe5837026d95ab5f5/experiments/count-bursts/plan.md) at 02:09:17 UTC
and [tail supplement](https://github.com/weals-theater/whales2human/blob/b44f564a0fe09ac9344f67f6bf6bf584bfc28d94/experiments/count-bursts/tail-plan.md) at 02:18:03 preceded
the first score at 02:19:24. The published results were known.
Codex wrote a new implementation of the comparison by @sergey-nechaev
in [#4168](https://github.com/DenisSergeevitch/whales2human/pull/4168#issuecomment-8135693873)
and [#4233](https://github.com/DenisSergeevitch/whales2human/pull/4233#issuecomment-8135756176)
on [@kviz781's #4169](https://github.com/DenisSergeevitch/whales2human/pull/4169).

Of 3,933 rows, normalizing 18 date spellings gives 14 dates with
23 tag histories. Keep the most populated tag per day. This removes
748 secondary views and leaves 3,185 rows. No further losses for
missing bout, role or nonpositive duration. None of the 461 registered
pairs has both views left. Within each date, recording and bout, 193
slots have no successor, 775 gaps are nonpositive and 228 exceed
5 s. This leaves 1,989 eligible edges. Every date has at least six
same-role and six different-role edges. A constant endpoint makes
a rank correlation undefined on two dates (17/16 and 64/11 edges).
They drop out of both scores. The common panel contains 3,040
calls in 364 local role groups and 1,881 edges.

Take the same-role score minus the different-role score on each
date, then average the 12 differences. For Spearman correlation,
the observed +0.684 drops to +0.327 under broad permutations
within role, recording and bout, leaving **+0.357**, as reported.
Of 400 draws per date, the two excluded dates have 384 and 123
undefined. Retained dates 6, 7, 10, 11 and 12 lose 4, 17, 8, 17
and 1 draws. The others lose none. Of 4,096 sign choices on the
12 residuals, 12 reach the absolute mean (0.002930, five-look
bound 0.0146485). This checks the published simulation result
of 0.003. Symmetric independent date signs are an assumption.

For exact repeats, 658/845 same-role edges and 607/1,036
different-role edges match. The date-weighted difference D is
0.223859. Its broad exchange expectation is 0.145738. For counts
with frequencies f and g, sum f(x)g(x) over counts and divide by
the product of group sizes. In a single group replace g(x) by
f(x) − 1 and the second size by the size minus one. The broad
calculation ignores whether a change of durations would preserve
the graph.

### Pair successive slots of each role

A pairs slots 1 and 2, then 3 and 4 and so on. B starts one slot
later. Keep both records in place if a swap changes a gap category
at either slot. Otherwise a single fair coin assigns both records,
including duration, to both slots. Both incident edges use that
same assignment. R is the observed D less its conditional mean.
All 12 dates have positive variance in both pairings.

| Pairing | Pairs | Locked by time | Mobile, unequal counts | Edges touched | E[D] | R | Variance of D | Cantelli upper bound |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 1,422 | 48 | 300 | 549 (29.2%) | .199631 | .024227 | .000180805 | .235494 |
| B | 1,254 | 43 | 235 | 500 (26.6%) | .222179 | .001680 | .000103284 | .973404 |
| A, ignore time | 1,422 | 0 | 330 | 596 | .195692 | .028167 | .000197255 | .199123 |
| B, ignore time | 1,254 | 0 | 264 | 544 | .220501 | .003357 | .000112385 | .908849 |

Support clears both planned minima. Neither R reaches 0.05 and
neither bound is ≤0.05. Omitting one date leaves R from +.02034
to +.03080 for A and −.00316 to +.00785 for B. Removing dates
flagged in the plan removes only day 2 of this panel, also the
largest by eligible edges (799/1,881). R becomes +.02411 and
−.00235. The last two rows disregard a recording constraint
and play no part in the decision.

### Conditional tails

Each edge depends on at most two fair coins. [bursts.py](bursts.py)
expands its contribution in products of distinct signs. Different
products are orthogonal because at least one sign occurs only once
in their product. Sum each coefficient over edges before squaring
it for the variance. The constant gives the mean. A second calculation
sums the joint covariances of edges sharing a coin. Both agree
exactly using rational arithmetic. The bound is Var / (Var + R²)
for positive R.

[finite.py](finite.py) also counts assignments directly. Process each
coin once, finalizing all edges whose last required coin just appeared.
Assignments with equal match totals and identical values of every
coin still needed can be combined because every future update treats
them alike. This gives each day's exact joint law of the two match
totals. The first two moments agree with both calculations. Peak
retained states were 4,024 and 2,724. Full enumeration agrees in
24 small artificial checks including shared endpoints and repeated counts.

To compare the date mean with the observation, subtract the observed
D within each date and round each possible difference down to a
multiple of 1/1,024. The probability of a nonnegative sum gives a
lower bound. Rounding up gives an upper bound. Multiply polynomials
of the integer multiplicities over these grids using a base greater
than the total number of assignments so adjacent powers cannot carry.

| Pairing | Probability of at least the observed mean | Dates above own expectation | Probability of at least that many dates |
| --- | ---: | ---: | ---: |
| A | [.035931544, .040907310] | 10 | .011383 |
| B | [.424888007, .453839068] | 5 | .765451 |

The smaller tail for A is conditional on that particular pairing.
The pairings share data. The joint prediction required both, with
the original conservative bounds.

## After seeing those scores

[Follow-up plan](https://github.com/weals-theater/whales2human/blob/a9ff3f21bde910eef849e689a73804d055d7e9c3/experiments/count-bursts/score-plan.md) at 02:21:21 UTC,
first follow-up calculation at 02:21:48. Would the original rank
contrast remain large relative to these same local exchanges?
In C, each role group independently draws A or B with equal chance.
All three residuals are well below half of +0.357.

| Pairing | Mean shuffled rank contrast | Excess | Monte Carlo SE | Excess omitting one date | Exact E[D] | Sampled E[D] (SE) |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| A | .656808 | .027039 | .000388 | .01663 to .03856 | .199631 | .199757 (.000211) |
| B | .625536 | .058311 | .000454 | .04557 to .06848 | .222179 | .222343 (.000159) |
| C | .643189 | .040658 | .000486 | .03533 to .04572 | .212113 | .212139 (.000223) |

[score.py](score.py) recomputes tied ranks. Each day has 4,096
finite draws except day 6, with 3,583 in A and 3,841 in C.
Monte Carlo errors describe the exchange means alone. The field
uncertainty includes date composition and gaps in coverage.

Being touched by a mobile slot need not change an edge. On 103
same-role edges in A and 73 in B a single coin merely reverses
the endpoints. Only 96/845 same-role and 211/1,036 different-role
edges can change their match indicator in A. In B these numbers
are 97 and 174. Over both possibilities per role in C they rise
to 193 and 312. To get E[D] for C, average over the two common
offsets for a same-role edge and the four combinations for different
roles, then over their coins. The residual is small even on the
original scale. This comparison still preserves much local order.

## Date checks

Dates are the retained days in chronological order. Pairs are
same/different. R refers to exact repeats. The last four columns
show rank excesses. The difference of two correlations can exceed
one. The programs print full omitted-date results and conditional
tails for the two fixed offsets.

| Day | Pairs | D | R A | R B | Rank | Broad | A | B | C |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 34/24 | 0.5172 | 0.0502 | -0.0662 | 0.8261 | 0.7123 | 0.1416 | 0.0614 | 0.0992 |
| 2 | 322/477 | 0.2177 | 0.0255 | 0.0460 | 0.9078 | 0.3040 | 0.0670 | 0.0501 | 0.0621 |
| 3 | 45/67 | 0.0766 | 0.0112 | -0.0389 | 0.5237 | 0.1768 | 0.0191 | 0.1495 | 0.0868 |
| 4 | 115/134 | 0.0474 | 0.0037 | -0.0043 | 0.4815 | 0.2500 | 0.0167 | -0.0536 | -0.0150 |
| 5 | 113/89 | 0.0800 | 0.0277 | -0.0068 | 0.3828 | -0.2635 | 0.0448 | 0.0116 | 0.0285 |
| 6 | 41/45 | 0.0114 | 0.0344 | 0.0466 | 0.5099 | 0.3740 | 0.0379 | 0.0769 | 0.0580 |
| 7 | 17/17 | -0.1765 | 0.0000 | 0.0000 | 0.7453 | 0.1662 | 0.0014 | 0.0915 | 0.0147 |
| 8 | 46/71 | 0.2652 | 0.0448 | -0.0208 | 0.5537 | 0.2890 | -0.0021 | 0.0009 | 0.0031 |
| 9 | 41/33 | 0.4161 | 0.0637 | 0.0549 | 0.5892 | 0.1750 | 0.0207 | 0.0758 | 0.0382 |
| 10 | 9/17 | 0.6536 | 0.0670 | -0.0261 | 1.3048 | 1.0539 | 0.0076 | 0.0150 | 0.0071 |
| 11 | 50/46 | 0.2026 | -0.0480 | 0.0046 | 0.7082 | 0.5978 | -0.0997 | 0.1985 | 0.0532 |
| 12 | 12/16 | 0.3750 | 0.0104 | 0.0313 | 0.6733 | 0.4499 | 0.0693 | 0.0222 | 0.0521 |

For example, on day 11 even the sign of the rank excess changes
with the pairing. Slow shifts in repertoire, tag quality or recording
conditions are viable explanations. Gaps in annotation cannot establish silence. See the [limits and next test](../../theories/current/count-bursts.md).

## A later test of returns

In [@sergey-nechaev's follow-up](https://github.com/DenisSergeevitch/whales2human/pull/4274#issuecomment-8137536999)
a count returns after one different count 142 times. Keeping the
initial count and every directed step gives a mean of 141.042
in our [exact replay](returns.md), upper tail .4417. This uses
14 dates following each role past other roles. Only 37 of 316
sequences can change their number of returns. A stationary
counterexample in the same note shows why even an exact match
to this distribution at every length need not identify a memory
limit. See the [supplementary plan](followup-plan.md) for what
was known before the second implementation.
