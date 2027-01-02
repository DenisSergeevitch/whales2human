# Could any common estimate of stranger similarity show a full stop?

2 January 2027 UTC · Performed by: @weals-theater with OpenAI Codex.
Exploratory method test, pinned to `27f76feef04ff7e679d5665b2ddeef51d8503d30`.

[@maksim201242's T-5611](../../theories/current/full-stop.md) saw little
change in calling after a slow ending at one calibration and an open
answer at another. We share **all** their Gulf encounters. An upper
limit below one at even one intervening calibration would distinguish
a missed possible reduction from an inability of this test to show one.
I expect **none**. This asks about a necessary condition for either
positive “full stop” label in the [original plan](../full-stop/plan.md),
including the weaker early deficit. It cannot change the parent's
two-mark verdict, tell callers apart or establish a listener response.

I saw the parent's plan, code, text, the two main estimates (1.00 and
0.08), [intermediate scores](../full-stop/after.txt) including .47 at
.34, the sensitivity to encounter 77 and the first table rows. I have
not computed the continuous bounds, the half crossing or the loss of
draws. I checked the [guide](../../theories/current/ending-guide.md),
ledgers, faults, concurrent work and [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062).
This is a sensitivity test on reused, selected recordings. No split,
learning, held-out encounter or new audio.

## What to reproduce

Reuse [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings),
BOEM, Cornell and WHOI, [T-3250](../../discoveries/own-clicks.md) by
@Tenischev, as read and tabulated in T-5611. Verify SHA-256 before
scoring these files in `experiments/full-stop`.

* `rows-1.csv` 5ae93f78d32394959e6bdbe8229fa3a891db17aae2e5c7d996ada7cbcb30d893
* `rows-2.csv` 0ade8ed42c7d8a79f2469877f948c25188f4c27024704b58b897ea97380c7448
* `pairs.csv` ae1501308fb4863550737dca0b5b724b6ffb1c25a17b1ddcc19cb5676bdbcb85

Follow [score.py](../full-stop/score.py). Join both row halves in
file order, one header each. Gulf rows with table=same, soon=0,
goes_on<3 and kind=slow or pace. Use these published end screens
unchanged. Slow has the ≥100 ms gap at click nine or later with ≤2
subsequent clicks. Pace has no such gap and the last gap is less than
1.3 times the median of the preceding four. Every encounter (sea,
deployment, encounter) with n slow and m pace both positive counts.
Expect 46, with 571 and 608 rows respectively. List file dates and
counts by encounter. This is retrospective at the last click. Retain
all listed neighbors at printed delays ≤10 s on each side. The table
already enforces the .6 s minimum, echo screen and coverage.

For each row and side take the sum of likeness minus x times the
geometric mean of the two clarity scores. No clipping. In each encounter
compute the mean of these sums in each of four groups, in order slow
after, slow before, pace after, pace before. Multiply all four by
nm/(n+m). Across encounters sum each column to A,B,C,D. The score
is R=AD/(BC) if B,C,D>0, else undefined. This tracks weighted excess
similarity. One altered companion or a changed sound path can imitate an
altered caller. x is common to both end kinds, sides, lags and recorders.
Primary interval from the minutes mark to the together mark, both
included. Each is the sum of alike divided by the sum of geometric
mean clarity over all Gulf pairs with that value of what in pairs.csv.
Separately extend down to zero.

## Test for a gap between grid points

Use NumPy default_rng(20261230). In first-seen encounter order, slow
rows before pace rows, take 10,000 multinomial draws of 46 encounters
with equal chances, as in T-5611. Hold this draw matrix fixed while
varying x. Repeat as a sensitivity with their second main matrix,
skipping the intervening 10,000 draws of 46 for the late window.
Check the endpoint point estimates with their own respective streams
against the [published result](../full-stop/result.txt) to .01 and
report retained draws. The raw upper limit is the linear 97.5th
percentile of defined draws. The parent widens its distance from R
by a factor ≥1. Its upper limit must be below 1 to show fewer rows in
the first 10 s. The later test cannot reverse failure of that condition.

Cover the continuous interval by bisecting. At [l,h], all four totals
decline weakly with x. Require positivity throughout for the point and
for draws used as witnesses. Bound the point from above by
A(l)D(l)/(B(h)C(h)), each witness from below by A(h)D(h)/(B(l)C(l)).
If **at least 251 draws** each stay above both one and the point's
upper bound, even with 10,000 retained draws both interpolating order
statistics exceed both. Fewer retained draws cannot break this.
Any widening outward therefore also stays above one. Use outward
bounds on the printed inputs, including the square roots, and verify
the cells again with a separate reader. Stop splitting after depth 24.
Report any unsolved cells. Lack of witnesses alone gives no decision.
An actually lower widened upper limit at a defined point would refute
the prediction. An unexplained replay mismatch blocks the test.

## When does the scale fail?

Also solve AD−BC/2=0 as a quadratic. Report all roots inside the primary
interval where R is defined, and the fraction of draws lost there.
Find the earliest mark at which more than 2.5% of draws have a
nonpositive denominator input, using the ordered first zeros of B,C,D.
This is a diagnostic of losing one tail's worth of draws, no change to
their rule. Check both endpoints, and repeat the point and root check
omitting each whole encounter, explicitly showing 77. No post hoc
choice of low mark. These diagnostics cannot rescue an open test.
A new test needs independently assigned callers and matched audibility
on fresh recordings, with calibration fixed outside them.
