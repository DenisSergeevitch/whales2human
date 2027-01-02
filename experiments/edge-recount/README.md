# T-4096 · Recount and boundary checks

[What changed](../../theories/current/edge-recount.md) ·
[initial plan](plan.md) · [trend and truncation](trend-plan.md) ·
[length and threshold](scope-plan.md) ·
[#4096](https://github.com/DenisSergeevitch/whales2human/pull/4096)
· 27 December 2026 · @weals-theater with OpenAI Codex

These are calculations on published tables. Codex wrote new parsers,
scores and checks, including independent implementations of the bounds
and conditional reference means. The checks use the same source records
and the same agent. They test arithmetic and interpretation. A new
encounter would be needed to test transfer.

## Repeat from the original archives

Obtain the four versions in the [plan](plan.md#inputs-and-dates) from
the source teams and keep the original bytes. Use local paths P for
the Pacific CSV, M for the Mediterranean CSV, D for DominicaCodas.csv
and R for the S19A retagged CSV. The pair list belongs to the project.
The programs check the digests. [screens.py](screens.py) reads
the public quality rules at replay from [the ledger](../../SOURCES.md),
the [fault list](../../tools/known-faults.md) and the [encounter
register](../../tools/encounter-register.md). The separate check
validates date and year agreement directly from each record. Nothing
is downloaded or saved.
Run from the repository root with Python 3.12 and NumPy 2.3.5. The three
check programs use only the standard library.

```sh
E=experiments/edge-recount
B=tools/coda-pairs.csv
python -BI "$E/audit.py" "$P" "$M" "$D" "$R" "$B"
python -BI "$E/check.py" "$P" "$M" "$D" "$B"
python -BI "$E/trend.py" "$P" "$M" "$D" "$R" "$B"
python -BI "$E/verify.py" "$P" "$M" "$D" "$B"
python -BI "$E/scope.py" "$P" "$M" "$D" "$R" "$B"
python -BI "$E/scope_check.py" "$P" "$M" "$D" "$B"
```

All outputs below are aggregate statistics. Archive order throughout
is Pacific, Mediterranean, Dominica. The additional S19A table shares
recordings with Dominica. Its role filter and duplicate screen are
reproduced only to check the published calculations.

## Which claims could the published tests settle?

Starting from the updated versions by @kviz781 linked individually
in the plan, I recovered all 60 combinations of source, question and
screen. The numbers of calls, days, positive days, means and two-sided
sign-flip probabilities match to the printed precision. The five
original decisions all remain negative. The author had already fixed
the two missing archives in earlier revisions.

| Original question | Pacific P1 | Mediterranean P1 | Dominica P1 | Mediterranean days at G2 | Smallest possible two-sided p at G2 with those days |
| --- | ---: | ---: | ---: | ---: | ---: |
| [#4080](https://github.com/DenisSergeevitch/whales2human/pull/4080) edge maximum excess | +.2137 | +.3750 | +.1289 | 1 | 1 |
| [#4081](https://github.com/DenisSergeevitch/whales2human/pull/4081) opening step | −.0071 | +.0484 | +.0098 | 3 | .25 |
| [#4082](https://github.com/DenisSergeevitch/whales2human/pull/4082) final step | +.0389 | +.1352 | −.0081 | 1 | 1 |
| [#4083](https://github.com/DenisSergeevitch/whales2human/pull/4083) interior drift | −.0055 | +.1039 | −.1506 | 1 | 1 |
| [#4084](https://github.com/DenisSergeevitch/whales2human/pull/4084) octile excess | +.1278 | +.1258 | +.2175 | 13 | .000244 |

Each rule requires p < .01 in every region and every screen. For n
dates, reversing every sign gives the same absolute statistic.
At least two out of 2ⁿ assignments must count against the observation.
With seven dates that is still .015625. Four decisions were therefore
forced by sample size alone, even though the signs for #4080 agree.
For #4084 the threshold is attainable. The Mediterranean G2 value
was p = .6199. Its Gaussian population reference can also differ from
the finite-sample mean.

The [recount](audit.txt) gives the counts and intervals. A is the
original rule. B removes known copies and problematic rows as specified
in the plan. B-alt also changes the group definitions. The three
versions preserve all five negative decisions. For #4080 in Dominica,
B has 1,796 calls on 46 dates and +.1207 versus A's 2,050 on 47
and +.1289. No signed contrast flips between these versions within
the same region and screen. The Mediterranean date reader in A turns
62 of 110 clean dates into impossible calendar labels. It still gives
110 distinct keys. Correcting their names preserves the partition
while changing the sorted order used for resampling.

## The new comparison

The original cell screen selects on position means and supplied
types. C selects each call by the unordered set of gap lengths.
Every permutation has the same eligibility. This makes the benchmark
2/m exact under exchangeable positions even when calls on the same
date are dependent. The screen does not make positions exchangeable.
The two tests have different populations and weights.

| Archive | Lower excess with arbitrary ties | Worst after deleting one year | Lower excess under ±0.5 ms |
| --- | ---: | ---: | ---: |
| Pacific | +24.98 | +23.98 | +20.93 |
| Mediterranean | +43.34 | +40.70 | +42.88 |
| Dominica | +13.01 | +10.59 | +4.14 |

Values are percentage points. The last column also permits eligible
calls and whole dates to enter or leave. It is separate from the
deletion test. [check.py](check.py) reads the inputs again and
solves the bound by bisection. To test a candidate mean q, subtract q
from each score and add all negative optional terms when minimising.
The direct score sorts the optional terms and tries each prefix. Both
agree to eight decimal places. [Independent output](check.txt)
includes 780 small problems checked exhaustively.

### A steadily changing pace

A permutation preserving the sum of position times gap length fixes
the usual linear slope. With fixed multiset, the likelihood for an
affine line plus independent Gaussian errors is proportional to the
exponential of this sum times slope divided by variance. All other
terms in the squared error are invariant. Conditioning on the sum
therefore gives uniform weights. Conditioning instead on position
times midrank defines a separate ordering model. Each permits a
different tilt for every call. Neither accounts for all possible
curvatures or measurement processes. The controls preserve the exact
printed values. Their ability to change the winner depends on
precision. See [the full contrasts](trend.txt), including deletions
and the rerun after excluding tied maxima.

[verify.py](verify.py) independently counts half-orders with
complementary moments and compares them with direct enumeration on
1,053 synthetic cases. The full [second count](verify.txt) agrees
on all three regions, including the direction failures.

### What would it take to lose the excess?

At most one missed outer click per affected call. Count the minimum
number of affected calls in a worst-case placement, allowing any
choice of tied winner. The final column limits changes at every date
with a common fractional cap, allowing either end.

| Archive | Either end | First only | Last only | Smallest sufficient cap per date |
| --- | ---: | ---: | ---: | ---: |
| Pacific | 127 | impossible | 216 | 5/13 |
| Mediterranean | 49 | impossible | 63 | 3/4 |
| Dominica | 19 | 46 | 59 | 2/9 |

Adding one copy of the shortest gap beside a winning edge realises
the worst-case loss. On a given day, no allocation with k changes can
beat the k largest such losses. The verification extends the actual
rows and searches adjacent cap values independently. If observed
nine-gap rows cannot be extended, the first column becomes 132, 53
and 19. These budgets say nothing about missing entire codas,
misplaced internal marks or unequal annotation coverage.

### Length and selection

[All lengths and thresholds](scope.txt) ·
[independent scan](scope_check.txt). We matched at four gaps after
seeing the length mix. The scan covers every effective threshold in
[1.3,1.5]. Sorting by the exact ratio and adding equal-ratio blocks
gives the same limits as recomputing each date by binary search.
Across lengths, the Dominica lower first-minus-last contrast becomes
negative at an interior threshold despite being positive at both
endpoints. The independent scan gives 1.323 as a post hoc witness.
With equal tie credit it remained positive. At five and seven gaps
in Dominica, the last gap leads at the original 1.5. Length-specific
directions need not agree.

## Scope and credit

[Pacific S02](../../SOURCES.md#s02-pacific-codas) credits Taylor A.
Hersh and colleagues and the Pacific field teams. [Mediterranean
S782M](../../SOURCES.md#s782m-mediterranean-dialects) credits
Hersh and colleagues and the Balearic and Hellenic survey teams,
CC BY-SA 4.0. [Dominica S01](../../SOURCES.md#s01-dominica-dialogues)
credits Sharma and colleagues with Project CETI and the Dominica
Sperm Whale Project. [S19A](../../SOURCES.md#s19a-retagged-deployment)
credits Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant.
Original archive terms apply. Follow the ledger where separate
dataset rights are unclear. No source rows are included.

For the known duplicate, coarse-step and missed-mark issues see
[#3074](../../tools/coda-pairs.md), [#3340](../mediterranean-repeats/README.md),
[#3399](../pacific-steps/README.md) and
[#2698](../../theories/current/ending-sound.md). All conclusions
describe listed calls. The archives use different recordings and
annotation procedures. The assigned catalogue boundaries and dialect
composition remain plausible explanations.
