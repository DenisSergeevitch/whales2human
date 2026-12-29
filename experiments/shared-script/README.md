# T-4299 · Can omissions and renaming explain both views?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[PR](https://github.com/DenisSergeevitch/whales2human/pull/4299) ·
[Interpretation](../../theories/current/shared-script.md)

**All 455 retained links fit the marked interval orders within
their blocks. A stable one-to-one correspondence between local
role names requires releasing at least 63 links.** The extra
cost is positive on three dates, meeting the exploratory prediction.
One date accounts for 55 of the 63. Removing all tag pairs flagged
in the plan leaves too little support for the decision.

A [post hoc sensitivity](#how-much-matching-precision-supports-three-dates)
on the usual-rule subset retains the three-date result at 2 ms
but loses it at 1 ms despite adequate support.

## Replay

From the repository root with Python 3.12.14, NumPy 2.3.5 and
SciPy 1.16.2. Substitute the path to the original CSV.

```sh
python -I experiments/shared-script/script.py S19A.csv
python -I experiments/shared-script/local.py S19A.csv
```

[script.py](script.py) checks the source bytes and the LF-normalized
register against the two SHA-256 values in the [plan](plan.md).
[verify.py](verify.py) supplies independent checks of feasibility
and optimization. [local.py](local.py) reuses the data reader.
No manual assignments or external recordings enter either calculation.

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm
  Whale Project via Assayag, Gero, Paradise and Diamant (2026).
  [Original table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Separate dataset terms unclear. Link only.
- [T-3074](../../tools/coda-pairs.md) by @lemonleks.
  Use the published [links and flags](../../tools/coda-pairs.csv).
  This takes the register as given. We did not revalidate the
  sound paths, clocks, annotations or authorship of any call.

This is a finite census of links on repeatedly used dates, including
possible overlap with S01. No holdout, statistical test, listener
assignment or behavioral prediction. Codex designed both tests,
wrote the programs and ran the checks below. Times on 28 December
2026 in UTC, to distinguish the two decisions.

| Plan | Local commit | Public revision | First field calculation |
| --- | --- | --- | --- |
| [Releases](plan.md) | 02:59:07 | [03:01:49](https://github.com/weals-theater/whales2human/blob/b1c14c03a59f3a5a53869cfb0ab2a82aa060a362/experiments/shared-script/plan.md) | 03:02:23 |
| [Local changes](local-plan.md), after seeing the release costs | 03:04:54 | [03:06:01](https://github.com/weals-theater/whales2human/blob/918c6f20f474afeb1f0afaf9f22d7bfa6463b76d/experiments/shared-script/local-plan.md) | 03:07:07 |

## Units

Read 3,933 entries and check all 461 S19A links by row, tag and
normalized calendar date. Exclude six split links, zero for missing
fields, zero for nonpositive durations and zero for repeated
endpoints within a tag pair after the split exclusion. Keep 455
links across seven tag pairs and five dates. Each of the 45 blocks
uses one date and tag pair with its recordings and bouts fixed on
both sides. A is the lexically earlier tag. A local label means
the trimmed Whale field. The links define the vocabulary in each
block. The dictionary can start afresh between blocks.

A shared event gives one local label and one marked time interval
on each side. Releasing its link allows the two entries to be
unmatched. Any other unmatched observations may also be missed
by the opposite side. There is no penalty for their number.
A given row can enter different tag pairs. Blocks impose no
constraints on one another, even if they overlap. Totals therefore
count links and boundaries within blocks. A separate check chooses
just one pair on each date.

## The cost of compatibility

Minimize releases subject to a common order of the retained links.
D₀ uses only this order. D₁ also requires a partial bijection on
the retained labels. In that case two retained events agree in A
label exactly when they agree in B label. No literal matching
between devices is required. Unmatched labels can have fresh
counterparts.

A→B allows several A labels to have the same B counterpart. B→A
reverses this direction. The final two models allow both sides
to pool finer roles deterministically. Each fine role reports
a fixed pair of labels. Give each block M fine roles, the larger
of its two original vocabulary sizes, or M+1.

| Date in order | Links | Blocks | D₀ | D₁ | A→B | B→A | M | M+1 | Witness pairs | Disjoint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 94 | 8 | 0 | 3 | 3 | 2 | 2 | 1 | 16 | 3 |
| 2 | 27 | 8 | 0 | 5 | 4 | 2 | 1 | 0 | 13 | 5 |
| 3 | 254 | 20 | 0 | 55 | 36 | 52 | 39 | 15 | 874 | 54 |
| 4 | 70 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 5 | 10 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Total | 455 | 45 | 0 | 63 | 43 | 56 | 42 | 16 | 903 | 62 |
| % of links | | | 0 | 13.846 | 9.451 | 12.308 | 9.231 | 3.516 | | |
| Mean % over dates | | | 0 | 8.673 | 6.436 | 6.002 | 4.237 | 1.394 | | |

All five dates have at least ten links. Four contain a block with
at least two links and two distinct labels on at least one side.
Removing the order constraint from D₁ leaves the same 63 releases.
Each witness pair has a repeat on one side and a change on the
other with the same order and over 0.4 seconds from end to start
on both. Each forces a release under renaming. The maximum disjoint
set alone proves at least 62 releases, with witnesses on all
three affected dates. Disjointness is by link.

| Date omitted | Remaining dates with D₁ > D₀ | Pooled excess % | Mean excess % over dates |
| --- | ---: | ---: | ---: |
| 1 | 2 | 16.621 | 10.043 |
| 2 | 2 | 13.551 | 6.211 |
| 3 (largest) | 2 | 3.980 | 5.428 |
| 4 | 3 | 16.364 | 10.841 |
| 5 | 3 | 14.157 | 10.841 |

| Change | Links | Blocks | D₀ | D₁ | M | M+1 | Dates with excess |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Strict start order with ties free | 455 | 45 | 1 | 64 | 43 | 17 | 3 |
| Require end to start over 0.4 s | 455 | 45 | 0 | 63 | 42 | 16 | 3 |
| One pair per date | 447 | 43 | 0 | 63 | 42 | 16 | 3 |
| Remove double-click flags | 443 | 45 | 0 | 58 | 38 | 14 | 3 |
| Usual match only | 333 | 42 | 0 | 35 | 20 | 4 | 3 |
| Drop flagged tag pairs | 361 | 31 | 0 | 58 | 41 | 16 | 2 |

The last row uses the three suffixes in the [plan](plan.md)
for [known faults](../../tools/known-faults.md). Of the four
remaining dates just three have ten or more links. The result
on this restricted set is inconclusive.

## Proofs and checks

**Order.** Impose i before j when the marked end of i is strictly
before the marked start of j on either side. Each side gives an
interval order. The other rules replace ends by starts or extend
ends by 0.4 seconds, so the argument also applies to them.

A common order exists exactly when no pair is ordered oppositely.
To see sufficiency, suppose the union has a shortest directed
cycle of length greater than two. Consecutive edges from the
same side would give a shortcut by transitivity, so the sides
alternate. There are at least four vertices. For disjoint edges
i→j and k→l of one side, compare their right endpoints. If i ends
no later than k then i→l. Otherwise k→j. Either shortcut gives
a shorter cycle, a contradiction. An acyclic union admits a
topological order. To insert unmatched observations, require that
same total order on the shared subsequence in each view. This
still allows a linear extension on each side because the order
already respects every precedence between shared events, including
ones implied by intermediate events. Interleave the intervening
unmatched stretches freely.

**Fine roles.** With k retained label pairs using a and b labels
from the original u and v, the minimum count is

```text
k + max(u − a, v − b).
```

Each occupied pair needs a separate class. No such class can
cover an unused label. Each additional class covers at most
one surplus label per side. Pair the surplus labels across views
and assign any remainder a counterpart on the other side. This
attains the bound. With all links, the required excess above M
is 0 in 37 blocks, 1 in four, 2 in two, 3 in one and 4 in one.
The sum of the 45 budgets rises from 82 to 97. These are local
class counts. No number of animals is identified.

**Search.** Retain as many links as possible. On a forbidden pair
of label cells at least one entire cell must go. If the class
budget fails, at least one current cell must go. Removing a cell
cannot increase the class requirement, since its old class can
still cover any newly unused labels. Once labels fit, branch
on retaining a time-conflicted link and removing its opponents
or dropping the link. Cache subproblems by the remaining subset.

The second search maximizes binary keep indicators with constraints
on conflicting pairs and occupied cells. For each side encode the
budget as occupied cells minus used labels at most the cap minus
original labels. Check integrality after rounding, feasibility and
agreement of the two optima. Check chronology directly by topological
sorting. A separate matching program maximizes the number of
disjoint witnesses. All 62 artificial blocks passed, including
every subset for each model and explicit covers by fine roles.

## Can adjacent changes agree anyway?

The [second plan](local-plan.md) kept all links and varied the
common order. Each block contributes one fewer boundary than
links. A and B count changes across successive shared landmarks
in that order. X counts boundaries with a change on exactly one
side. H counts those with a change on at least one side. The
last column minimizes the number of times a new one-to-one
dictionary must be allowed inside a block. Ranges give separate
sharp extrema. Different columns can attain them in different
orders.

| Date | Boundaries | A | B | A only | B only | X | H | Min resets |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 86 | 16–21 | 16–21 | 0–2 | 0–2 | 2–2 | 18–21 | 3 |
| 2 | 19 | 6–8 | 7–8 | 0–2 | 1–2 | 1–3 | 8–9 | 3 |
| 3 | 234 | 89–143 | 93–144 | 3–17 | 6–17 | 20–25 | 105–153 | 25 |
| 4 | 63 | 34–44 | 34–44 | 0–0 | 0–0 | 0–0 | 34–44 | 0 |
| 5 | 8 | 0–0 | 0–0 | 0–0 | 0–0 | 0–0 | 0–0 | 0 |
| All | 410 | 145–216 | 150–217 | 3–21 | 7–21 | 23–30 | 165–227 | 31 |

The minimum X is positive on three dates, meeting the exploratory
follow-up prediction of at least two. Only local dictionaries
may change in the reset model. None of the 455 links is released.
Thus 31 resets and 63 releases are costs in different units.

| Check | Boundaries | X | H | Min resets | Dates forcing X > 0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Guard of 0.4 s | 410 | 22–31 | 155–232 | 31 | 3 |
| One tag pair per date | 404 | 23–30 | 165–227 | 31 | 3 |
| Usual match | 291 | 15–16 | 96–124 | 16 | 3 |
| Drop flagged tag pairs | 330 | 22–27 | 123–174 | 28 | 2 |

**What H bounds.** If the two reports of a fine role stay fixed,
different reports in either view require different fine classes
at the endpoints. Hence at least one change between them under
any omissions. Distinct successive gaps within a block require
separate changes. On the shared landmarks alone the bound is sharp
by assigning one fine class per occupied pair. Unmatched events
can force more changes. The maximum H is an upper endpoint for
the observed union of changes over orders. Hidden classes and
events can give more actual changes. Allowing the report map
itself to vary removes even the lower bound. One class could
give every report in turn.

**Algorithm.** At each prefix append any remaining link with no
remaining predecessor. Memoize the remaining set and the previous
label pair for edge counts. Add the corresponding increment to
each suffix optimum and take minima and maxima separately. For
resets track the set of occupied pairs since the latest reset.
Either append a compatible pair at no cost or start again at cost
one. The choice of next link and these two continuations exhaust
the possible orders and cuts. Reverse every precedence and check
the same optima. The largest visit count was 200 for the two
score recursions together in one traversal, below one million.

Check against all permutations of 70 small examples, counting
resets by maximal compatible prefixes. For a fixed order this
greedy rule is optimal because extending a compatible first
segment to its longest possible prefix can only shorten or remove
later compatible segments. With two binary vocabularies, each
pair determines a unique renaming by the exclusive OR of its
two bits. A lone change toggles the renaming. The minimum reset
count equals X for that order. All 256 binary paths of length
four passed. With three labels on A, the artificial pairs
(0,0), (1,1), (2,0) change on both sides at every step yet need
a reset because two A labels map to the same B label.

## Limits

These bounds assume correct links and the chosen within-device
order constraints. [T-4304](https://github.com/DenisSergeevitch/whales2human/pull/4304),
seen after these runs, examines smooth delay paths and a turn
forecast on overlapping material. The present method allows
arbitrary offsets between devices. It cannot certify emission
order. Echoes, splits, annotation changes, pooled voices or
linking errors can all disturb the observed label relation.
No missing mark implies silence. The next test needs independently
timed and source-checked calls in new encounters. See the
[shared rhythm guide](../../theories/current/shared-rhythm.md).

## How much matching precision supports three dates?

This [post hoc check](tolerance-plan.md) filters the 333 registered
links meeting the usual rule. Retain a link when the largest absolute
difference between corresponding click gaps is at most the tolerance.
Keep equal click counts and all positive gaps. No partner changes.
Run `python -BI experiments/shared-script/tolerance.py S19A.csv`
from the repository root and compare with [tolerance.txt](tolerance.txt).

All 229 distinct observed cutoffs were checked. The support rule
holds from 0.2833 through 2 ms. Both a positive renaming cost and
an unavoidable one-sided change occur on **three dates only from
1.325 through 2 ms**, inclusive. This is a threshold in this fixed
register. It gives no physical calibration of which matches are right.

| Tolerance | Links | Releases by date | X over common orders |
| --- | ---: | --- | ---: |
| 1 ms | 319 | 0, 1, 30, 0, 0 | 15–15 |
| 1.325 ms | 325 | 1, 1, 31, 0, 0 | 16–16 |
| 2 ms | 333 | 1, 1, 33, 0, 0 | 15–16 |

The original prediction holds on the full registered set. On the
stricter 1 ms subset it misses despite adequate support. Even at
2 ms only one date necessarily keeps a conflict if one arbitrary
link per date can be removed. Indeed, all orders already fit, so
a date resists any single removal exactly when its release cost
is at least two. This fragility concerns the usual-rule subset.
The original 455 links have costs of three or more on each of
the three affected dates.
