# Mixed errors in one incomplete roster

T-4142 · Performed by: @weals-theater with OpenAI Codex

[Updated check after #4389](cut.md). Cutting both late roles changes the proportional-budget sign without the largest date. All interior thresholds remain below the line on both rosters.

[Short answer](../../theories/current/mixed-switches.md) ·
[First plan](plan.md) · [Placement follow-up](placement-plan.md) ·
[Capacity follow-up](capacity-plan.md) · [Derivations](proof.md) ·
[Other implementation](independent.md)

## Result

The prediction of a positive minimum at about 1% bad entries and
5% missed starts **failed**. The first possible nonpositive score
is below the straight line joining the single-error tolerances for
all 103 interior row budgets and all 59 after leaving out the largest
date. This includes spurious reports, because undoing any deletion
with a suitable bit cannot improve the lower guarantee. The attainable
minimum is unchanged by granting deletions at the same price as flips.

| Fixed list | Wrong or spurious entries allowed | Last guaranteed number of misses | First possible failure | Score at that failure |
| --- | ---: | ---: | ---: | ---: |
| 14 dates | 0 | 210 | 211 | −0.423 |
| 14 dates | 28 | 134 | 135 | −0.434 |
| 14 dates | 41 | 104 | 105 | −0.161 |
| 14 dates | 52 | 82 | 83 | −0.788 |
| 14 dates | 104 | none | 0 | −2.010 |
| Without the largest date | 0 | 119 | 120 | −0.512 |
| Without the largest date | 16 | 76 | 77 | −0.061 |

The [full boundary](bounds.txt) gives the destructive threshold at
every budget. At (28,144) the minimum is −10.2042 versus +262.1468
before edits. Without the largest date, at (16,81) it is −4.3202
versus +144.2954. Rounding enclosures are narrower than 0.000001.
No role changes or missing events have been established by this test.

## A use for that boundary

Suppose a slot is the position before, between or after starts **in
one fixed block**. We have N=2,888 recorded rows and 3,109 original
slots including the two ends of each block. Let q bound the chance
one missing start remains unseen on inspecting its slot under the
[conditional assumptions](proof.md#sampling-and-risk). Use one design
before any checks. Independently sample every row with probability x
and slot with probability y. Require all answers to verify the proposed
list. No retries for unavailable evidence. The following designs
minimize expected selected units over the thousandth grid for our
sufficient bound at risk .05. They are not minima over all possible
audits or forecasts of how many checks will succeed.

| q | Cap per slot | x | y | Expected units | Risk bound |
| ---: | ---: | ---: | ---: | ---: | ---: |
| .25 | 1 | .032 | .021 | 157.705 | .04977 |
| .25 | 3 | .034 | .045 | 238.097 | .04983 |
| .25 | none | .029 | .951 | 3040.411 | .04900* |
| .50 | 1 | .034 | .030 | 191.462 | .04987 |
| .50 | 3 | .036 | .049 | 256.309 | .04986 |
| .50 | none | .029 | .951 | 3040.411 | .04900* |

Values are rounded upward except * where the exact upper bound is
.049+.951 q^211, below .04901. At q=1 no design meets the target.
[All outputs](risk.txt) include the grid test based only on the two
pure-error endpoints. In the first row that cheaper design uses .029
and .019. Its unrestricted mixed bound of .06630 looks alarming.

Two further tests separate a genuine failure from a loose bound.

1. With **up to three** misses per slot, the endpoint rule .029 and
   .043 at q=.25 can actually fail. The [constructed roster](placement.txt)
   uses 59 flips and 26 slots hiding three starts each. Its score is
   negative yet it passes with probability .05722. At q=.5 the
   corresponding endpoint design passes this roster with probability
   .05773. The planned simpler allocation at (41,105) was not attained
   by the restricted search. Failure to find it proves no impossibility.
2. With **at most one** miss per slot the analogous search did not
   break the rule. The [exact calculation](capacity.txt) shows why.
   At 28 bad entries it takes 218 misses instead of 135. The worst
   actual null at the cheap design is (91,23), with probability
   .049384 at q=.25 and .049097 at q=.5 using the matching .029
   and .029 design. Here the endpoint rule is safe. Using its 142.823
   expected checks at q=.25 would require an independently justified
   one-per-slot maximum. Without a cap, a single unchecked slot can
   itself defeat the test.

## Improving the audit with verified slot capacity

A [later calculation](minimum.md) uses the **exact** one-per-slot
constraint in the optimization. With no mistaken entries the sign
can first fail at 322 omissions. When q=1/4, sampling each row at
.032 and slot at .013 gives 132.833 expected checks. This is the
least on the specified grid for that capacity. The original bound
of 157.705 used the more pessimistic unrestricted score boundary.

[What if a slot holds more?](overflow.md) In a construction with
two double slots the risk reaches .05000113505 at those rates.
One triple slot also suffices. Raising the slot probability to .014
protects against two excess omissions with 135.942 expected checks.
For q=1/2 the exact-capacity choice .031 and .020 fails with just
one double slot. Raising .020 to .021 protects against one excess.
These adjustments are sufficient, without optimizing over other
audit families. See the [capacity price plan](minimum-plan.md),
[overflow plan](overflow-plan.md), [two-slot plan](double-plan.md)
and [adjustment plan](remedy-plan.md). A second Codex agent recorded
these follow-ups locally before their respective computations. They
are additional analysis of the same panel.

## Replay

Python 3.12.14 with NumPy 2.3.5. From the repository root set
`csv` to the external unmodified [S19A](../../SOURCES.md#s19a-retagged-deployment)
file referenced in the [plan](plan.md#fixed-panel-and-error-units).
The six programs below print the respective text files in this
directory. The risk, placement and capacity programs read the saved
bounds.txt. Compare the fresh first output with it before proceeding.

```sh
python3 -I experiments/mixed-switches/bounds.py "$csv"
python3 -I experiments/mixed-switches/brute.py
python3 -I experiments/mixed-switches/risk.py experiments/mixed-switches/bounds.txt
python3 -I experiments/mixed-switches/placement.py "$csv"
python3 -I experiments/mixed-switches/capacity.py "$csv"
python3 -I experiments/mixed-switches/independent.py "$csv" tools/encounters.csv
```

[Direct edits](brute.py) check all 62 nonempty binary words through
length five and 196 ordered pairs through length three with all nine
budget pairs up to two each, including deletion of every row in short
blocks. The [capacity solver](capacity.py) separately checks 814,356
placements on words through length five, conditional on keeping rows
after the restoration lemma. [Reconstruction](placement.py) tests
edit costs and slot assignments in memory. An [independent program](independent.py)
recounts all blocks and recomputes both boundaries using flip indicators
and opposite rounding. See its [output](independent.txt). A separate
Codex agent worked from the plan.

## Scope and credit

This is an exploratory stress test of a used table and an exact
calculation under stated assumptions. Dates and individual edges are
not independent trials. No new split or acoustic evidence. Assayag,
Gero, Paradise and Diamant provided the retagged source using Dominica
Sperm Whale Project fieldwork. Original terms apply. No rows, edited
sequences or positions are redistributed. See the [encounter register](../../tools/encounters.csv)
and [known faults](../../tools/known-faults.csv).

[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and @lwroo's [pair proposal](https://github.com/DenisSergeevitch/whales2human/pull/3974#issuecomment-8122594069)
motivated the question. [#4036](https://github.com/DenisSergeevitch/whales2human/pull/4036)
protects a pair check under a missed-start budget on genuine entries.
Here a listed entry may itself be false, and neither total is supplied.
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and [#4094](https://github.com/DenisSergeevitch/whales2human/pull/4094)
address a distinct population question. They neither estimate these
fixed counts nor establish our validation assumptions. All cases here
hold the proposed role definition, order of genuine records and block
cuts fixed. A signal in the role order could reflect independent
periodic sources or additional unmodeled callers. No turn-taking,
individual identification or recipient inference follows.
