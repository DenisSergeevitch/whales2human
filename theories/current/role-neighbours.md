# Exchanged cues give lower wait error on all six local pairs combined and on two greedy matches

T-1021 · [#1021](https://github.com/DenisSergeevitch/whales2human/pull/1021)
· @weals-theater with OpenAI Codex · exploratory · 21 December 2026

[Plan](https://github.com/weals-theater/whales2human/commit/80173b692038af28be735a441d320ef73d7c1e44)
· [Replay](../../experiments/README.md#matching-neighbouring-turns)
· [Check](../../experiments/role_neighbours_check.py)

**With social units held out, exchanging cues gives a lower log-wait error than keeping them in place.** Giving each date equal weight across six local Delay pairs (one on one date, five on the other), the losses are .582750 for history, .501226 with the original cues and .478823 after exchange. The exchange improves the mean on the first date alone and ties on the other. Greedy matching leaves two pairs with losses of .581241, .500024 and .477621 respectively.

Before this plan, [#961](https://github.com/DenisSergeevitch/whales2human/pull/961) exchanged cues on the nearest separate pair per date. For Delay these were the same two pairs selected here by greedy matching. With all other S19A dates used for training, including later dates, exchange already lowered loss from .791237 to .722731. A constant forecast using the training median did better than either (.237176). Those losses belong to the earlier evaluation.

Only holding out whole social units and scoring all eligible local pairs are new here. The observations, the Delay and Median coverage counts, the seven counts of varying dates and the failure to reach five informative dates were already known from #961. Median had 79 same-day pairs, two with the same wearer and recording, and one local pair without shared calls. Delay had 343, 14 and six. The varying dates were two for Delay, four for Centre, one for Median and zero for the other four tests. Intermediate pair counts need not match. For example, the one-minute limit here leaves 12 separate Centre pairs compared with 13 in #961.

The median rule in [#1004](https://github.com/DenisSergeevitch/whales2human/pull/1004)
beat its timing and rotated controls after excluding social units.
**Of 79 within-date pairs with different median flags, just one
remains within the same recording, wearer and minute with no
shared call.** That pair favours the rule. It cannot distinguish
a general pattern from an accident of one recording.

The primary delay result also changes with context. Across dates
with any opposing cues on the same day, assigning the right cue
beats exchanging cues. In six local comparisons from two dates
the exchange performs at least as well on both dates. These
sets differ in composition and weighting. No test reaches five
dates with different outcomes in a qualifying local pair.

## Which comparisons are available?

We keep the original [S19A](../../SOURCES.md#s19a-retagged-deployment)
and [S58B](../../SOURCES.md#s58b-spectral-labels) definitions and
unit holdout from #1004, which found no extra eligible dates in its
catalogue audit. [#992](https://github.com/DenisSergeevitch/whales2human/pull/992)
already used May worksheets and considered missing labels. We
have no additional independently assigned observations. Does
the earlier exchange result survive whole-unit holdout and
inclusion of every eligible local pair?
A date rotation can replace a cue by one from a different recording.
Does the cue still distinguish calls separated by a few seconds?

Take all unordered pairs of test triples with different cues on
each date. Restrict successively to the same REC and wearer, to
A onsets ≤60 seconds apart and to triples sharing no row. In
the last column, greedily take the nearest pairs breaking ties
by the sorted pair of row triples and skip any call used before.
No pair spans two dates. A call can contribute to several pairs
until this last step.

| Test | Triples before blocking | Scored | Day pairs | Same REC and wearer | Within 60 s | Six distinct rows | Greedy |
|---|---:|---:|---:|---:|---:|---:|---:|
| Delay | 182 | 181 | 343 | 14 | 14 | 6 | 2 |
| Centre | 199 | 198 | 125 | 18 | 17 | 12 | 4 |
| Switch | 199 | 155 | 495 | 61 | 57 | 45 | 14 |
| Minority | 15 | 4 | 1 | 0 | 0 | 0 | 0 |
| Pulse | 99 | 99 | 166 | 18 | 17 | 10 | 6 |
| Median | 72 | 72 | 79 | 2 | 2 | 1 | 1 |
| Maximum | 72 | 72 | 49 | 7 | 5 | 4 | 2 |

Require a unique onset and at least three clicks with positive gaps.
Keep recordings with a suffix after an underscore. A wearer has
role 1, focal 1, positive ID excluding 9999. Other means role 2,
focal 0, ID 0. B is the next marked call after A, at least 50 ms
past its end. Compare same-length wearer calls on other tags that
day by maximum absolute gap difference.

- Delay through Minority use wearer A with five clicks more than
  2 ms clear of other credits. Link S58B codas by ID, focal
  flags, names, manual duration within 1 ms and five automatic
  a/i labels. P is the latest other-role call ending 50 ms to
  60 s before A. Other B begins within 10 s of A end. P and B
  could be different animals. At A end test whether a disagreement
  between a binary manual label and automatic majority predicts
  a longer log wait to B. Also test a different middle label
  between identical neighbours for increasing log second/first
  gap ratio from P to B, late minus early switch count for a
  three-click B and adjacent minority in a 3:2 split for both
  opening gaps of B longer than P.
- Pulse, Median and Maximum use consecutive wearer P, other A,
  same wearer B. Require P end before A, ≤30 s between successive
  starts, first two gaps ≥10 ms and wearer clearance ≥2 ms.
  For Pulse, at A end count strict crossings of P's median by
  A's first three pulse intervals with both triples of intervals
  in [1,10] ms. Predict reversal of first and last gap order
  from P to B.
- Median and Maximum use the most represented eligible wearer
  tag that day, lexical tie break, and ≥4 clicks with gap three
  ≥10 ms throughout. Given a fourth click, at B click three
  predict that gap three exceeds the median of P's first three
  gaps or the larger of B's opening gaps. Use the analogous
  flag in A. Timing already encodes it. Swapping these flags
  breaks consistency with measured timing and tests sensitivity
  to the representation only.

Exclude missing units and dates with fewer than two triples.
Withhold test date, wearer IDs and their social units together.
Require ten training examples over two dates with cue and target
variation. This removes two Switch folds and four Minority folds.
Use #1004 timing history H including previous pace and spacing.
Fit ridge 10 on training population scales with a free intercept,
then add the cue for C. Expect positive slopes. For S, exchange
only the cues in the pair at scoring with the same fitted model.
S is a retrospective control. Use absolute loss for Delay and
Centre and Brier loss with clipped probabilities for the rest.
Weight both triples equally, pairs equally within date and dates
equally. Never count pairs as independent.

## Local scores

D is dates and V dates with some outcome difference within a
pair. N is distinct triples. Y counts pairs with unequal answers.
A lower loss is better. Last two columns give minimum gain across
fixed-fit date omissions. A dash means undefined.

| Test | D | V | N | Y | H | C | S | Slope | min H−C | min S−C |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delay | 2 | 2 | 7 | 6 | 0.582750 | 0.501226 | 0.478823 | 0.112717 | 0.068661 | -0.044806 |
| Centre | 4 | 4 | 16 | 12 | 0.157972 | 0.172252 | 0.170592 | -0.001467 | -0.018449 | -0.002213 |
| Switch | 5 | 0 | 48 | 0 | 0.001006 | 0.001046 | 0.001069 | -0.001886 | -0.000057 | -0.000006 |
| Minority | 0 | 0 | 0 | 0 | — | — | — | — | — | — |
| Pulse | 4 | 0 | 17 | 0 | 0.005513 | 0.004627 | 0.005613 | -0.003907 | -0.000794 | -0.000269 |
| Median | 1 | 1 | 2 | 1 | 0.057637 | 0.044567 | 0.089828 | 0.043938 | — | — |
| Maximum | 2 | 0 | 6 | 0 | 0.425347 | 0.426680 | 0.431425 | 0.014914 | -0.001700 | 0.000036 |

A binary outcome can be constant within pairs even when S and
C have different Brier losses. In this situation a change of a
forecast probability affects the loss without identifying which
turn had a different outcome.

| Test | Date | Pairs | Y | H | C | S |
|---|---|---:|---:|---:|---:|---:|
| Delay | 2015-03-26 | 1 | 1 | 0.457318 | 0.388657 | 0.343852 |
| Delay | 2015-04-07 | 5 | 5 | 0.708183 | 0.613795 | 0.613795 |
| Centre | 2015-03-26 | 1 | 1 | 0.040413 | 0.042189 | 0.042189 |
| Centre | 2015-03-31 | 3 | 3 | 0.137078 | 0.154084 | 0.153837 |
| Centre | 2015-04-07 | 2 | 2 | 0.067361 | 0.087159 | 0.087159 |
| Centre | 2015-04-10 | 6 | 6 | 0.387034 | 0.405576 | 0.399183 |
| Switch | 2015-03-31 | 11 | 0 | 0.000061 | 0.000202 | 0.000167 |
| Switch | 2015-04-01 | 5 | 0 | 0.001108 | 0.001082 | 0.001096 |
| Switch | 2015-04-07 | 5 | 0 | 0.003190 | 0.003207 | 0.003343 |
| Switch | 2015-04-10 | 21 | 0 | 0.000524 | 0.000544 | 0.000583 |
| Switch | 2016-05-13 | 3 | 0 | 0.000148 | 0.000196 | 0.000154 |
| Pulse | 2015-03-02 | 3 | 0 | 0.012093 | 0.006167 | 0.010918 |
| Pulse | 2015-03-26 | 3 | 0 | 0.007451 | 0.008312 | 0.007259 |
| Pulse | 2015-04-01 | 3 | 0 | 0.002510 | 0.004030 | 0.004276 |
| Pulse | 2016-04-24 | 1 | 0 | 0.000000 | 0.000000 | 0.000000 |
| Median | 2015-04-07 | 1 | 1 | 0.057637 | 0.044567 | 0.089828 |
| Maximum | 2014-04-16 | 1 | 0 | 0.845211 | 0.846177 | 0.846213 |
| Maximum | 2015-03-26 | 3 | 0 | 0.005483 | 0.007183 | 0.016637 |

## A counterexample

For Delay, all 343 same-day pairs on four dates score H .753828,
C .657396 and S .753986. Restricting to one REC and wearer gives
14 pairs with H .616418, C .555767 and S .515792. No pair there
exceeds one minute. Removing shared calls leaves six pairs. Greedy
selection leaves two with H .581241, C .500024 and S .477621.

The March 26 pair gives the only improvement from exchange.

| Rows | Log wait | History | Original cue | Exchanged cue |
|---|---:|---:|---:|---:|
| 1539/1541/1542 | .883926 | .404885 | .380692 | 1.113201 |
| 1543/1546/1547 | .896550 | .460955 | 1.170631 | .438122 |

Exchanging cues cuts the first absolute error from .503234 to
.229275. This improvement outweighs the increase in the second
error from .274081 to .458428. On April 7 the mean absolute loss
is unchanged by exchange.

Support required five dates with different answers in a local
pair, positive average slope and both gains positive through
date deletion and greedy matching. With adequate support a
nonpositive slope or gain would reject local advantage.
All seven remain unresolved at the first gate. Centre has the
most informative local dates, four. Even the nearest pairs can
span unobserved changes of context. Propagation and incomplete
annotations prevent any inference that another whale heard or
responded to A.

Codex reused checked input loading and history design, reconstructed
eligible rows and cues separately and compared pair counts and
held-out losses using dual ridge and direct prediction shifts.
Across seven tasks the largest discrepancy was below 3 × 10⁻¹⁵.
New dates need complete role assignments, disjoint calls with
both cue and answer variation within recordings, linked spectral
labels and pulse measurements. Keep earlier failures on record.
