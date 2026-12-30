# Which rules could ever succeed on this catalogue?

[Result](../theories/failed/missing-mark.md) · [original plan](missing-mark-plan.md) · [transfer test](missing-mark-transfer.md) · [replay](README.md#one-missing-interior-click)

Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues), DSWP and Project CETI. The EC1 2005–12 catalogue supplies 1,741 H, 1,036 other fives and 486 recorded fours across 77 calendar dates. None fails the 10 ms gap floor. There are 1,740, 1,035 and 486 distinct gap vectors respectively. Count each recorded row once, without interpreting catalogue order as temporal order (#1459). There are no vessel flags, test years or receiver outcomes in this calculation.

## How to verify an optimum

Around each four-click description put a closed box allowing independent errors up to δ of the span in each interior time fraction. Join an H to a rival when any view from each can give the same reading. Equivalently both coordinates differ by at most 2δ in a single pair of views. The midpoint respects time order. Each edge forces at least one endpoint to lose its guarantee. Conversely, after sacrificing rows that touch every edge, accept the union of all remaining H boxes. No remaining rival can pass. This proves that minimizing the weight of the sacrificed rows solves the problem exactly.

For balanced accuracy charge 1,522 for each H lost and 1,741 for each rival exposed. The [graph calculation](missing_mark_graph.py) verifies both a set covering every edge at minimum cost and an equal flow through conflicting pairs that cannot exceed any such cost. With δ=.005 there are 44,118 edges involving 1,733 H and 890 rivals. One optimum sacrifices 296 H across 62 dates and 304 rivals across 51 dates. Its score is 1 − 979776/5299604. Leaving out each date separately and solving afresh gives .81040 to .82375, with extremes on omitting 19 April 2008 and 2 April 2010. This checks concentration. It never predicts the omitted day.

| δ | Best balanced accuracy | H guaranteed with zero rival errors |
| ---: | ---: | ---: |
| 0 | .999713 | 1,740 |
| .001 | .892080 | 912 |
| .0025 | .854237 | 232 |
| .005 | .815123 | 8 |
| .01 | .736341 | 0 |
| .02 | .647479 | 0 |
| .05 | .501971 | 0 |

**Post hoc threshold.** The optimum is monotone as edges accumulate. The [frontier check](missing_mark_frontier.py) examines the distinct exact pair thresholds between .005 and .01. One additional edge at 6859/1158507 ≈ .0059205512 changes the best score from .8000194 to .7997322. No physical error estimate is implied.

### Which information matters?

At .005, keeping only four-mark rivals gives .818952, keeping only other fives .850782. If the lost rank is fixed in advance at 2, 3 or 4 the optima are .930847, .903431 and .922427. If all three must succeed but the decoder sees the proposed rank, the best score is .836061. Recorded fours remain possible under **each** rank. A truthful “no loss” indicator on genuine fours would provide extra information.

For expected accuracy over hidden loss positions give each five three scenarios and replicate each four with the same weights. Under equal weights the optimum is .875198. With relative weights 3:1:1, 1:3:1 or 1:1:3 it is .879810, .865180 or .883478. The unequal weights were selected after scoring. In this calculation each scenario can succeed separately.

| Additional span information | Span alone | Span and fractions at .005 | H guaranteed jointly with zero errors |
| --- | ---: | ---: | ---: |
| Exact 50 ms band | .854102 | .902530 | 1,125 |
| Exact duration | .906516 | .977595 | 1,654 |
| ±5 ms | .852667 | .918989 | 1,319 |
| ±20 ms | .842526 | .895264 | 1,015 |
| ±100 ms | .780941 | .871508 | 477 |

The exact band is floor(span in seconds × 20). The replay prints every band, plus diagnostic 1 and 10 ms errors. At ±5 ms span alone guarantees only 356 H with zero errors. The joint calculation treats duration and fractions as independently bounded, even though real measurement errors can be coupled.

Instead use the three nonzero arrival times from a known onset. Independent 1, 5 and 10 ms allowances give .964258, .887729 and .874836. If onset can also err independently by 5 ms, the middle result becomes .878859. With an uncertain onset, two lists of four marks can match after a translation exactly when all four intervals of permissible translation intersect. Equivalently each pairwise time difference must agree within four times the single-mark error.

## Why a pooled 5% cap can mislead

The rest is **post hoc**. A possible false alarm means at least one allowed observation is called H. Each hit requires every allowed observation of that H to pass. Use fractions only at δ=.005. Write x for exposed fours, y for exposed other fives and T for guaranteed H.

- At x+y ≤ 76, **T ≤ 593**, attained with x=62 and y=14. Every optimum has these counts. This charges 12.76% of fours but only 1.35% of other fives.
- At x ≤ 24 and y ≤ 51, **T ≤ 399**, attained with both limits tight. If the original count is known to be five, only the second rival group remains and **T ≤ 1,216**, attained at y=51.
- Keep all recorded fours and weight the other fives by a common entry fraction p between zero and one. The cap becomes 20(x+py) ≤ 486+1036p. A single rule valid for every p needs only the endpoints x ≤ 24 and x+y ≤ 76. The exact best is **400**, with x=24 and y=52. This models relative weights, without estimating a loss rate or allowing different p for each individual rival.
- Any rule satisfying the cap for even one p must satisfy it at one endpoint because the inequality is affine. At the zero endpoint even unlimited y permits at most 445 hits. Thus to reach 593 the pooled endpoint must pass, forcing (62,14). Substituting these counts shows 593 hits require **p ≥ 377/378** and that this suffices.

The [certificate](missing_mark_caps.py) lists permitted rival indices, then checks how many H have no neighbor outside them. For the upper bounds charge positive integer prices for missed H, exposed fours and exposed fives. The minimum weighted cover is a lower bound on that cost. Subtract the most the remaining permissions could pay to bound missed H. When fixing a permission, either forbid it and discard its H neighbors or allow it and remove its incident edges. Rows exceeding any remaining budget are already impossible. At the pooled optimum 27 successive permissions are necessary. Three further inequalities exclude x ≤ 61, y ≤ 13 and T ≥ 594. With x ≤ 24 a 14-leaf tree proves maxima 398, 399 and 400 for total budgets 74, 75 and 76. A separate [integer search](missing_mark_limit.py) recovers the pooled maximum in 57 nodes.

For arbitrary mixtures of whole rules with an **expected** 5% cap, the best hit fraction is 491657/1323160 ≈ .371578. The supporting inequality is 76(1741−T)+577(x+y) ≥ 127060. Mix the (false alarms, hits) pairs (20,221) and (96,798), using the latter with probability 561/760. At δ=.01 the best mixed fraction falls to .254978. A single draw can exceed the cap.

## Could an irrelevant number help?

[Additional plan](missing-mark-clock-plan.md) · [exact expectation](missing_mark_clock.py). The prior scores were known. Keep fixed the 24 four and 52 five permissions from the 400-hit solution. Add one number with ±20 ms uncertainty to each original row, keeping it unchanged across deletion views. Compare the real span with an independent draw from the pooled 3,263 spans and a random permutation of those spans. For each realized catalogue accept exactly the boxes of H rows having no conflicts outside the permissions.

| Permissions | Fractions alone | With real span | With independent draws, mean | With permutation, mean |
| --- | ---: | ---: | ---: | ---: |
| Fixed 76 | 400 | 1,142 | 806.60 | 807.33 |
| None | 8 | 1,015 | 585.12 | 586.11 |

Real span alone gives 249 hits for either permission set. Independent numbers alone give 0.124 and 0.110 expected hits respectively. For an H with d distinct remaining rivals, fix the drawn center and count k of N spans farther than 40 ms. Its survival probability is (k/N)ᵈ, or C(k,d)/C(N−1,d) for permutation. Average over centers and sum over H. Exhaustive toy assignments test duplicates and boundary contact.

If the rule is fixed **before** fresh independent draws, fix any common auxiliary center. The resulting shape-only rule obeys 1741−T+10x ≥ 1536 by the four-only flow. Averaging over that common center gives the same expected row totals as independent draws by linearity. Requiring robustness to auxiliary error can only reduce hits or increase exposures. Even allowing permissions to vary, a 5% cap in expectation at p=0 gives E[x] ≤ 24.3 and **E[T] ≤ 448**. The fitted independent control exceeds this by 358.60. Real span adds 335.40 over the fitted independent mean. This difference is descriptive. It cannot correct for memorization or establish transfer.
